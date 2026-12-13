#!/usr/bin/env python3
"""XXXII. Diversificación internacional/emergente: SPY vs EFA/EEM.

Datos reales yfinance ajustados (retorno total, USD sin cobertura
de divisa). EFA = desarrollados ex EE. UU. (desde 2001-08-27 en
Yahoo), EEM = emergentes (2003-04-14); el periodo común empieza
2003-09-29 porque AGG (pata de bonos) limita la muestra. Carteras de renta variable con rebalanceo anual y coste
10 pb sobre turnover; rejilla de peso internacional 0-50% de la
renta variable (75% EFA / 25% EEM dentro de la pata intl).
Retenciones en origen, comisiones internas de los ETF (dentro del
precio) e impuestos del inversor no modelados por separado.
Uso: .venv/bin/python risk/international_diversification.py [--refresh]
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

TICKERS = ["SPY", "EFA", "EEM", "AGG"]
LABELS = {"SPY": "SPY · EE. UU.", "EFA": "EFA · desarrollados ex EE. UU.",
          "EEM": "EEM · emergentes", "AGG": "AGG · bonos agregados"}
PORTFOLIOS = {
    "spy100": ("100% SPY", {"SPY": 1.0}),
    "us70": ("70 SPY / 30 EFA", {"SPY": .70, "EFA": .30}),
    "global60": ("60 SPY / 30 EFA / 10 EEM",
                 {"SPY": .60, "EFA": .30, "EEM": .10}),
    "fifty": ("50 SPY / 37.5 EFA / 12.5 EEM",
              {"SPY": .50, "EFA": .375, "EEM": .125}),
    "base6040": ("60/40 SPY/AGG", {"SPY": .60, "AGG": .40}),
    "global6040": ("42 SPY / 13.5 EFA / 4.5 EEM / 40 AGG",
                   {"SPY": .42, "EFA": .135, "EEM": .045, "AGG": .40}),
}
WINDOWS = [("GFC 2007–2009", "2007-10-09", "2009-03-09"),
           ("Euro 2011", "2011-04-29", "2011-10-03"),
           ("COVID 2020", "2020-02-19", "2020-03-23"),
           ("Bear 2022", "2022-01-03", "2022-10-14")]


def beta_vs(rets, ticker, bench="SPY"):
    x, y = rets[bench].values, rets[ticker].values
    return round(float(np.cov(y, x, ddof=1)[0, 1] / np.var(x, ddof=1)), 3)


def rolling_corr_stats(rets, ticker, days=756):
    rc = rets[ticker].rolling(days).corr(rets["SPY"]).dropna()
    return {"days": days, "windows": int(len(rc)),
            "median": round(float(rc.median()), 3),
            "current": round(float(rc.iloc[-1]), 3),
            "min": round(float(rc.min()), 3),
            "max": round(float(rc.max()), 3)}


def calendar_years(px: pd.DataFrame) -> list:
    yearly = px.resample("YE").last()
    rets = yearly.pct_change() * 100
    out = []
    for d, r in rets.iterrows():
        if r.isna().any():
            continue
        out.append({"year": int(d.year),
                    **{t: round(float(r[t]), 2) for t in px.columns}})
    return out


def build(prices: pd.DataFrame) -> dict:
    common = prices.dropna()
    eq = common / common.iloc[0]
    rets = common.pct_change().dropna()
    solo = []
    for t in TICKERS:
        r = {"ticker": t, "label": LABELS[t],
             "inception_in_data": str(prices[t].first_valid_index().date()),
             **equity_stats(eq[t])}
        if t != "SPY":
            r["beta_vs_spy"] = beta_vs(rets, t)
            r["corr_vs_spy"] = round(float(rets[t].corr(rets["SPY"])), 3)
            r["rolling_corr_3y"] = rolling_corr_stats(rets, t)
            r["rolling_vs_spy"] = {f"{y}y": rolling_win_rate(
                common[t], common["SPY"], y) for y in (3, 5, 10)}
        solo.append(r)
    rows, series_eq = [], {}
    for key, (label, w) in PORTFOLIOS.items():
        e, turn = rebalance_annual(common, w)
        series_eq[key] = e
        rows.append({"key": key, "label": label,
                     "turnover_per_year": turn, **equity_stats(e)})
    grid = []
    for pct in range(0, 51, 5):
        w = {"SPY": 1 - pct / 100, "EFA": .75 * pct / 100,
             "EEM": .25 * pct / 100}
        w = {k: v for k, v in w.items() if v > 0}
        e, _ = rebalance_annual(common, w)
        st = equity_stats(e)
        grid.append({"intl_pct": pct, "cagr_pct": st["cagr_pct"],
                     "vol_pct": st["vol_pct"], "sharpe": st["sharpe"],
                     "max_dd_pct": st["max_dd_pct"],
                     "final_multiple": st["final_multiple"]})
    windows = [{"window": n, "start": a, "end": b,
                **{t: window_return(common[t], a, b) for t in TICKERS}}
               for n, a, b in WINDOWS]
    cal = calendar_years(common[TICKERS[:3]])
    intl_wins = sum(1 for c in cal if c["EFA"] > c["SPY"])
    em_wins = sum(1 for c in cal if c["EEM"] > c["SPY"])
    # bloque largo EFA vs SPY desde 2001 (sin EEM/AGG)
    long_px = prices[["SPY", "EFA"]].dropna()
    long_eq = long_px / long_px.iloc[0]
    ratio = (long_eq["EFA"] / long_eq["SPY"])
    ratio_dd = ratio / ratio.cummax() - 1
    long_block = {
        "start": str(long_px.index[0].date()),
        "spy": equity_stats(long_eq["SPY"]),
        "efa": equity_stats(long_eq["EFA"]),
        "ratio_final": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ratio_min": round(float(ratio.min()), 3),
        "ratio_min_date": str(ratio.idxmin().date()),
        "ratio_dd_from_peak_pct": round(float(ratio_dd.iloc[-1]) * 100, 1),
    }
    dates_w, _ = weekly(series_eq["spy100"])
    series = {"dates": dates_w,
              **{k: weekly(series_eq[k])[1]
                 for k in ("spy100", "global60", "fifty")}}
    rd, rv = weekly(ratio)
    return {
        "meta": {"source": SOURCE, "common_start": str(common.index[0].date()),
                 "cutoff": str(common.index[-1].date()),
                 "sessions": int(len(common)),
                 "note": "USD sin cobertura de divisa; EFA desde 2001 y EEM "
                         "desde 2003-04 en Yahoo; el común lo limita AGG "
                         "(2003-09-29). Retorno total ajustado."},
        "solo": solo, "rows": rows, "grid_intl": grid,
        "windows": windows, "calendar": cal,
        "calendar_wins": {"years": len(cal), "efa_beats_spy": intl_wins,
                          "eem_beats_spy": em_wins},
        "long_block": long_block, "series": series,
        "ratio_series": {"dates": rd, "ratio": rv},
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh, cache_name="cache_wave9.csv")
    payload = build(prices)
    write_js(ROOT / "docs/international-data.js", "INTERNATIONAL_DATA", payload)
    write_json(ROOT / "outputs/international_summary.json",
               {k: v for k, v in payload.items()
                if k not in ("series", "ratio_series")})
    for r in payload["rows"]:
        print(r["label"], r["final_multiple"], "x CAGR", r["cagr_pct"],
              "% DD", r["max_dd_pct"], "%")


if __name__ == "__main__":
    main()
