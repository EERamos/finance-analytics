#!/usr/bin/env python3
"""XX. Aristócratas del dividendo (NOBL) vs proxy de recompra (PKW).

Datos reales yfinance, precios ajustados (retorno total: dividendos
reinvertidos, comisiones del ETF ya descontadas en el precio). PKW es
un proxy cotizado de empresas recompradoras, NO el buyback yield
contable: no hay fuente gratuita verificada de recompras agregadas en
el repo y no se finge una. Periodo común desde el inicio de NOBL.
Uso: .venv/bin/python strategies/dividend_vs_buyback.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.finance_stats import equity_stats, weekly, window_return, rolling_win_rate

TICKERS = ["NOBL", "PKW", "SCHD", "SPY"]
LABELS = {"NOBL": "NOBL · aristócratas del dividendo",
          "PKW": "PKW · proxy de recompra (buyback)",
          "SCHD": "SCHD · dividendo calidad",
          "SPY": "SPY · mercado"}
WINDOWS = [("COVID 2020", "2020-02-19", "2020-03-23"),
           ("Bear 2022", "2022-01-03", "2022-10-14"),
           ("Últimos 3 años", None, None)]  # se rellena con el corte


def build(prices: pd.DataFrame) -> dict:
    common = prices.dropna()
    eq = common / common.iloc[0]
    rows = []
    for t in TICKERS:
        r = {"ticker": t, "label": LABELS[t],
             "inception_in_data": str(prices[t].first_valid_index().date()),
             **equity_stats(eq[t])}
        rows.append(r)
    cutoff = common.index[-1]
    wins = []
    for name, a, b in WINDOWS:
        if a is None:
            a, b = str((cutoff - pd.DateOffset(years=3)).date()), str(cutoff.date())
        wins.append({"window": name, "start": a, "end": b,
                     **{t: window_return(common[t], a, b) for t in TICKERS}})
    dates, _ = weekly(eq["SPY"])
    series = {"dates": dates}
    for t in TICKERS:
        series[t.lower()] = weekly(eq[t])[1]
    corr = eq.pct_change().corr()
    return {
        "meta": {"source": SOURCE, "cutoff": str(cutoff.date()),
                 "common_start": str(common.index[0].date()),
                 "sessions": int(len(common)),
                 "note": "Retorno total (ajustado). PKW = proxy cotizado de "
                         "recompra, no buyback yield contable."},
        "rows": rows, "windows": wins, "series": series,
        "rolling_3y": {t: rolling_win_rate(eq[t], eq["SPY"], 3)
                       for t in TICKERS if t != "SPY"},
        "corr_vs_spy": {t: round(float(corr.loc[t, "SPY"]), 3)
                        for t in TICKERS if t != "SPY"},
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh, cache_name="cache_wave6.csv")
    payload = build(prices)
    write_js(ROOT / "docs/dividend-data.js", "DIVIDEND_DATA", payload)
    write_json(ROOT / "outputs/dividend_summary.json",
               {k: v for k, v in payload.items() if k != "series"})
    for r in payload["rows"]:
        print(r["ticker"], r["final_multiple"], "x CAGR", r["cagr_pct"],
              "% DD", r["max_dd_pct"], "%")
    print("corte", payload["meta"]["cutoff"], "desde", payload["meta"]["common_start"])


if __name__ == "__main__":
    main()
