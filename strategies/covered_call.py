#!/usr/bin/env python3
"""XXXIV. Covered call honesto: JEPI y QYLD contra SPY/QQQ.

Datos reales yfinance: precios ajustados (retorno total con
distribuciones reinvertidas) para el retorno, y precios sin
ajustar + distribuciones para descomponer yield vs erosión del
NAV. JEPI desde 2020-05-21 en Yahoo (sin GFC ni 2018; sí incluye
el bear 2022), QYLD desde 2013-12-12 contra QQQ. JEPQ (2022) solo
como fila extra en su periodo corto, declarado.
La distribución NO es retorno: parte puede ser devolución de
capital y el NAV puede erosionar. Sin impuestos (las
distribuciones suelen tributar peor que la ganancia de capital a
largo plazo; no modelado). Captura mensual vs índice.
Uso: .venv/bin/python strategies/covered_call.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.finance_stats import (equity_stats, weekly, window_return,
                                  rolling_win_rate, rebalance_annual)

TICKERS = ["SPY", "JEPI", "QQQ", "QYLD", "JEPQ"]
LABELS = {"SPY": "SPY · S&P 500", "JEPI": "JEPI · covered call S&P",
          "QQQ": "QQQ · Nasdaq-100", "QYLD": "QYLD · covered call Nasdaq",
          "JEPQ": "JEPQ · covered call Nasdaq (desde 2022)"}
DIST_CACHE = ROOT / "data" / "cache_wave9_dist.csv"


def capture(monthly: pd.DataFrame, ticker: str, bench: str) -> dict:
    up = monthly[monthly[bench] > 0]
    down = monthly[monthly[bench] < 0]
    return {"up_capture_pct": round(
                float(up[ticker].mean() / up[bench].mean()) * 100, 1),
            "down_capture_pct": round(
                float(down[ticker].mean() / down[bench].mean()) * 100, 1),
            "up_months": int(len(up)), "down_months": int(len(down))}


def load_distributions(refresh: bool = False) -> pd.DataFrame:
    """Precio sin ajustar al corte + distribuciones por ticker.

    Caché gitignored con una fila por ticker: primer/último precio
    sin ajustar, suma de distribuciones y suma últimos 12 meses.
    """
    if DIST_CACHE.exists() and not refresh:
        df = pd.read_csv(DIST_CACHE, index_col=0)
        if all(t in df.index for t in TICKERS):
            return df
    import yfinance as yf
    rows = {}
    for t in TICKERS:
        tk = yf.Ticker(t)
        hist = tk.history(period="max", auto_adjust=False)
        div = tk.dividends
        if hist.empty or div.empty:
            raise RuntimeError(f"sin historia/distribuciones: {t}")
        last12 = div[div.index > div.index[-1] - pd.Timedelta(days=365)]
        rows[t] = {
            "first_date": str(hist.index[0].date()),
            "first_close_unadj": float(hist["Close"].iloc[0]),
            "last_date": str(hist.index[-1].date()),
            "last_close_unadj": float(hist["Close"].iloc[-1]),
            "dist_count": int(len(div)),
            "dist_sum": float(div.sum()),
            "dist_last12m": float(last12.sum()),
        }
    df = pd.DataFrame(rows).T
    DIST_CACHE.parent.mkdir(exist_ok=True)
    df.to_csv(DIST_CACHE)
    return df


def decomposition(dist: pd.DataFrame, ticker: str) -> dict:
    r = dist.loc[ticker]
    first, last = float(r["first_close_unadj"]), float(r["last_close_unadj"])
    return {
        "first_date": str(r["first_date"]), "last_date": str(r["last_date"]),
        "price_first": round(first, 2), "price_last": round(last, 2),
        "price_change_pct": round((last / first - 1) * 100, 1),
        "dist_count": int(r["dist_count"]),
        "dist_sum_per_share": round(float(r["dist_sum"]), 2),
        "dist_sum_vs_first_price_pct": round(
            float(r["dist_sum"]) / first * 100, 1),
        "trailing12m_dist_per_share": round(float(r["dist_last12m"]), 3),
        "trailing12m_yield_pct": round(
            float(r["dist_last12m"]) / last * 100, 2),
    }


def block(prices: pd.DataFrame, tickers: list, bench: str) -> dict:
    px = prices[tickers].dropna()
    eq = px / px.iloc[0]
    rets = px.pct_change().dropna()
    monthly = px.resample("ME").last().pct_change().dropna()
    solo = []
    for t in tickers:
        r = {"ticker": t, "label": LABELS[t],
             "inception_in_data": str(prices[t].first_valid_index().date()),
             **equity_stats(eq[t])}
        if t != bench:
            r["beta_vs_bench"] = round(float(
                np.cov(rets[t].values, rets[bench].values, ddof=1)[0, 1]
                / np.var(rets[bench].values, ddof=1)), 3)
            r["corr_vs_bench"] = round(float(rets[t].corr(rets[bench])), 3)
            r.update(capture(monthly, t, bench))
            r["rolling_vs_bench"] = {f"{y}y": rolling_win_rate(
                px[t], px[bench], y) for y in (1, 3)}
        solo.append(r)
    cal = []
    yearly = px.resample("YE").last().pct_change() * 100
    for d, row in yearly.iterrows():
        if row.isna().any() or d.year == px.index[-1].year:
            continue
        cal.append({"year": int(d.year),
                    **{t: round(float(row[t]), 2) for t in tickers}})
    return {"start": str(px.index[0].date()),
            "cutoff": str(px.index[-1].date()),
            "sessions": int(len(px)), "bench": bench,
            "solo": solo, "calendar": cal, "_eq": eq}


def build(prices: pd.DataFrame, dist: pd.DataFrame) -> dict:
    jepi = block(prices, ["SPY", "JEPI"], "SPY")
    qyld = block(prices, ["QQQ", "QYLD"], "QQQ")
    jepq = block(prices, ["QQQ", "JEPQ"], "QQQ")
    # rejillas de mezcla índice/covered-call (rebalanceo anual 10 pb)
    grids = {}
    for name, (bench, cc) in {"spy_jepi": ("SPY", "JEPI"),
                              "qqq_qyld": ("QQQ", "QYLD")}.items():
        px = prices[[bench, cc]].dropna()
        grid = []
        for pct in range(0, 101, 10):
            w = {bench: 1 - pct / 100, cc: pct / 100}
            w = {k: v for k, v in w.items() if v > 0}
            e, _ = rebalance_annual(px, w)
            st = equity_stats(e)
            grid.append({"cc_pct": pct, "cagr_pct": st["cagr_pct"],
                         "vol_pct": st["vol_pct"], "sharpe": st["sharpe"],
                         "max_dd_pct": st["max_dd_pct"],
                         "final_multiple": st["final_multiple"]})
        grids[name] = grid
    windows = []
    for name, a, b in [("COVID 2020", "2020-02-19", "2020-03-23"),
                       ("Bear 2022", "2022-01-03", "2022-10-14"),
                       ("2023–corte", "2022-12-30", "2026-12-11")]:
        windows.append({"window": name, "start": a, "end": b,
                        **{t: window_return(prices[t], a, b)
                           for t in ("SPY", "JEPI", "QQQ", "QYLD")}})
    series = {}
    for name, blk, cols in (("jepi", jepi, ("SPY", "JEPI")),
                            ("qyld", qyld, ("QQQ", "QYLD"))):
        dates_w, _ = weekly(blk["_eq"][cols[0]])
        series[name] = {"dates": dates_w,
                        **{c.lower(): weekly(blk["_eq"][c])[1] for c in cols}}
    for blk in (jepi, qyld, jepq):
        blk.pop("_eq")
    return {
        "meta": {"source": SOURCE + " + distribuciones yfinance",
                 "cutoff": jepi["cutoff"],
                 "note": "JEPI desde 2020-05-21 y JEPQ desde 2022-05-04 "
                         "en Yahoo: sin GFC. Distribución ≠ retorno; "
                         "sin impuestos."},
        "jepi_block": jepi, "qyld_block": qyld, "jepq_block": jepq,
        "grids": grids, "windows": windows,
        "decomposition": {t: decomposition(dist, t) for t in TICKERS},
        "series": series,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh, cache_name="cache_wave9.csv")
    dist = load_distributions(refresh=args.refresh)
    payload = build(prices, dist)
    write_js(ROOT / "docs/coveredcall-data.js", "COVEREDCALL_DATA", payload)
    write_json(ROOT / "outputs/coveredcall_summary.json",
               {k: v for k, v in payload.items() if k != "series"})
    for blk in ("jepi_block", "qyld_block"):
        for r in payload[blk]["solo"]:
            print(r["ticker"], r["final_multiple"], "x CAGR",
                  r["cagr_pct"], "% vol", r["vol_pct"], "% DD",
                  r["max_dd_pct"], "%")
    for t in ("JEPI", "QYLD"):
        d = payload["decomposition"][t]
        print(t, "precio", d["price_first"], "->", d["price_last"],
              "yield12m", d["trailing12m_yield_pct"], "%")


if __name__ == "__main__":
    main()
