#!/usr/bin/env python3
"""XXIV. Factores con proxies cotizados: tamaño (IWM) y valor/crecimiento
(IWD/IWF) frente a SPY. Datos reales yfinance, precios ajustados
(retorno total). Son ETF que siguen índices Russell: NO son los factores
académicos SMB/HML (long-short, sin costes de implementación), y su
composición cambia con cada reconstitución. Periodo común desde 2000.
Uso: .venv/bin/python strategies/factor_proxies.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.finance_stats import equity_stats, weekly, window_return, rolling_win_rate

TICKERS = ["IWM", "IWD", "IWF", "SPY"]
LABELS = {"IWM": "IWM · small cap (Russell 2000)",
          "IWD": "IWD · valor large cap (Russell 1000 Value)",
          "IWF": "IWF · crecimiento large cap (Russell 1000 Growth)",
          "SPY": "SPY · mercado (S&P 500)"}
WINDOWS = [("GFC 2007–2009", "2007-10-09", "2009-03-09"),
           ("COVID 2020", "2020-02-19", "2020-03-23"),
           ("Bear 2022", "2022-01-03", "2022-10-14"),
           ("Últimos 10 años", None, None)]
ERAS = [("2000–2009", "2000-05-26", "2009-12-31"),
        ("2010–2019", "2009-12-31", "2019-12-31"),
        ("2020–corte", "2019-12-31", None)]


def beta_alpha(rets: pd.DataFrame, ticker: str, bench: str = "SPY") -> dict:
    """OLS diaria retorno ~ alfa + beta·SPY (rf=0, descriptivo)."""
    x, y = rets[bench].values, rets[ticker].values
    beta = float(np.cov(y, x, ddof=1)[0, 1] / np.var(x, ddof=1))
    alpha_d = float(y.mean() - beta * x.mean())
    resid = y - (alpha_d + beta * x)
    return {"beta_vs_spy": round(beta, 3),
            "alpha_ann_pct": round(alpha_d * 252 * 100, 2),
            "tracking_err_pct": round(float((y - x).std() * np.sqrt(252)) * 100, 2),
            "resid_vol_pct": round(float(resid.std() * np.sqrt(252)) * 100, 2)}


def build(prices: pd.DataFrame) -> dict:
    common = prices.dropna()
    eq = common / common.iloc[0]
    rets = eq.pct_change().dropna()
    cutoff = common.index[-1]
    rows = []
    for t in TICKERS:
        r = {"ticker": t, "label": LABELS[t],
             "inception_in_data": str(prices[t].first_valid_index().date()),
             **equity_stats(eq[t])}
        if t != "SPY":
            r.update(beta_alpha(rets, t))
            r["corr_vs_spy"] = round(float(rets[t].corr(rets["SPY"])), 3)
        rows.append(r)
    wins = []
    for name, a, b in WINDOWS:
        if a is None:
            a, b = str((cutoff - pd.DateOffset(years=10)).date()), str(cutoff.date())
        wins.append({"window": name, "start": a, "end": b,
                     **{t: window_return(common[t], a, b) for t in TICKERS}})
    eras = []
    for name, a, b in ERAS:
        b = b or str(cutoff.date())
        eras.append({"era": name, "start": a, "end": b,
                     **{t: window_return(common[t], a, b) for t in TICKERS}})
    # ratios relativos normalizados a 1 al inicio del periodo común
    ratio_vg = (common["IWD"] / common["IWF"]); ratio_vg = ratio_vg / ratio_vg.iloc[0]
    ratio_sm = (common["IWM"] / common["SPY"]); ratio_sm = ratio_sm / ratio_sm.iloc[0]
    def ratio_stats(s: pd.Series) -> dict:
        return {"final": round(float(s.iloc[-1]), 3),
                "max": round(float(s.max()), 3), "max_date": str(s.idxmax().date()),
                "min": round(float(s.min()), 3), "min_date": str(s.idxmin().date()),
                "pct_from_max": round(float(s.iloc[-1] / s.max() - 1) * 100, 1)}
    dates, _ = weekly(eq["SPY"])
    series = {"dates": dates}
    for t in TICKERS:
        series[t.lower()] = weekly(eq[t])[1]
    series["ratio_iwd_iwf"] = weekly(ratio_vg)[1]
    series["ratio_iwm_spy"] = weekly(ratio_sm)[1]
    # años naturales: conteo de años en que cada proxy bate a SPY
    yearly = common.resample("YE").last().pct_change().dropna()
    year_wins = {t: {"years": int(len(yearly)),
                     "beat_spy_years": int((yearly[t] > yearly["SPY"]).sum())}
                 for t in TICKERS if t != "SPY"}
    return {
        "meta": {"source": SOURCE, "cutoff": str(cutoff.date()),
                 "common_start": str(common.index[0].date()),
                 "sessions": int(len(common)),
                 "note": "Proxies cotizados Russell, no factores SMB/HML "
                         "académicos long-short."},
        "rows": rows, "windows": wins, "eras": eras, "series": series,
        "rolling": {t: {f"{y}y": rolling_win_rate(eq[t], eq["SPY"], y)
                        for y in (3, 5, 10)} for t in TICKERS if t != "SPY"},
        "ratios": {"iwd_iwf": ratio_stats(ratio_vg),
                   "iwm_spy": ratio_stats(ratio_sm)},
        "year_wins": year_wins,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh, cache_name="cache_wave7.csv")
    payload = build(prices)
    write_js(ROOT / "docs/factor-data.js", "FACTOR_DATA", payload)
    write_json(ROOT / "outputs/factor_summary.json",
               {k: v for k, v in payload.items() if k != "series"})
    for r in payload["rows"]:
        print(r["ticker"], r["final_multiple"], "x CAGR", r["cagr_pct"],
              "% DD", r["max_dd_pct"], "%")
    print("corte", payload["meta"]["cutoff"], "desde", payload["meta"]["common_start"])


if __name__ == "__main__":
    main()
