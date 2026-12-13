#!/usr/bin/env python3
"""XXIX. REITs (VNQ) y materias primas (DBC) como diversificadores de
un 60/40 SPY/AGG. Datos reales yfinance ajustados (retorno total).

Periodo común desde DBC (2006 en Yahoo). VNQ son REIT cotizados:
renta inmobiliaria listada, pero con beta de bolsa y sensibilidad a
tipos — no es ladrillo ilíquido tasado. DBC es un ETF de futuros de
materias primas: su retorno mezcla spot, roll yield y colateral, no
es «el precio de las commodities». Carteras con rebalanceo anual y
coste 10 pb sobre turnover; sin impuestos (DBC puede tener
tratamiento fiscal especial en EE. UU.: no modelado).
Uso: .venv/bin/python risk/reit_commodity.py [--refresh]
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
                                  rebalance_annual)

TICKERS = ["SPY", "AGG", "VNQ", "DBC"]
LABELS = {"SPY": "SPY · acciones EE. UU.", "AGG": "AGG · bonos agregados",
          "VNQ": "VNQ · REITs cotizados",
          "DBC": "DBC · futuros de materias primas"}
PORTFOLIOS = {
    "base6040": ("60/40 SPY/AGG", {"SPY": .60, "AGG": .40}),
    "reit10": ("55 SPY / 35 AGG / 10 VNQ", {"SPY": .55, "AGG": .35, "VNQ": .10}),
    "dbc10": ("55 SPY / 35 AGG / 10 DBC", {"SPY": .55, "AGG": .35, "DBC": .10}),
    "both10": ("50 SPY / 30 AGG / 10 VNQ / 10 DBC",
               {"SPY": .50, "AGG": .30, "VNQ": .10, "DBC": .10}),
    "spy100": ("100% SPY", {"SPY": 1.0}),
}
WINDOWS = [("GFC 2007–2009", "2007-10-09", "2009-03-09"),
           ("COVID 2020", "2020-02-19", "2020-03-23"),
           ("Bear 2022", "2022-01-03", "2022-10-14"),
           ("Inflación 2021–2022", "2020-12-31", "2022-12-30")]


def beta_vs(rets: pd.DataFrame, ticker: str, bench: str = "SPY") -> float:
    x, y = rets[bench].values, rets[ticker].values
    return round(float(np.cov(y, x, ddof=1)[0, 1] / np.var(x, ddof=1)), 3)


def rolling_corr_stats(rets: pd.DataFrame, ticker: str,
                       bench: str = "SPY", days: int = 756) -> dict:
    rc = rets[ticker].rolling(days).corr(rets[bench]).dropna()
    return {"days": days, "windows": int(len(rc)),
            "median": round(float(rc.median()), 3),
            "current": round(float(rc.iloc[-1]), 3),
            "min": round(float(rc.min()), 3),
            "max": round(float(rc.max()), 3),
            "pct_positive": round(float((rc > 0).mean()) * 100, 1)}


def build(prices: pd.DataFrame) -> dict:
    common = prices.dropna()
    cutoff = common.index[-1]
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
            r["corr_vs_agg"] = round(float(rets[t].corr(rets["AGG"])), 3)
        solo.append(r)
    rows, series_eq = [], {}
    for key, (label, w) in PORTFOLIOS.items():
        e, turn = rebalance_annual(common, w)
        series_eq[key] = e
        rows.append({"key": key, "label": label,
                     "turnover_per_year": turn, **equity_stats(e)})
    # rejilla: sustituir SPY por DBC (0-20%) manteniendo AGG 40%
    grid_dbc, grid_vnq = [], []
    for pct in range(0, 21, 2):
        for grid, tick in ((grid_dbc, "DBC"), (grid_vnq, "VNQ")):
            w = {"SPY": 0.60 - pct / 100, "AGG": 0.40, tick: pct / 100}
            w = {k: v for k, v in w.items() if v > 0}
            e, _ = rebalance_annual(common, w)
            st = equity_stats(e)
            grid.append({"pct": pct, "cagr_pct": st["cagr_pct"],
                         "vol_pct": st["vol_pct"], "sharpe": st["sharpe"],
                         "max_dd_pct": st["max_dd_pct"],
                         "final_multiple": st["final_multiple"]})
    windows = [{"window": name, "start": a, "end": b,
                **{t: window_return(common[t], a, b) for t in TICKERS}}
               for name, a, b in WINDOWS]
    # bloque largo VNQ vs SPY desde 2004 (antes de DBC)
    vnq_px = prices[["SPY", "VNQ"]].dropna()
    vnq_long = {t: equity_stats(vnq_px[t] / vnq_px[t].iloc[0])
                for t in ("SPY", "VNQ")}
    vnq_long["start"] = str(vnq_px.index[0].date())
    dates, _ = weekly(series_eq["base6040"])
    series = {"dates": dates,
              **{k: weekly(v)[1] for k, v in series_eq.items()}}
    return {
        "meta": {"source": SOURCE, "cutoff": str(cutoff.date()),
                 "common_start": str(common.index[0].date()),
                 "sessions": int(len(common)), "cost_bp": 10,
                 "note": "VNQ = REIT cotizados (beta de bolsa); DBC = "
                         "futuros (spot + roll + colateral)."},
        "solo": solo, "rows": rows, "windows": windows,
        "grid_dbc": grid_dbc, "grid_vnq": grid_vnq,
        "rolling_corr_3y": {t: rolling_corr_stats(rets, t)
                            for t in ("VNQ", "DBC", "AGG")},
        "vnq_long": vnq_long, "series": series,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh, cache_name="cache_wave8.csv")
    payload = build(prices)
    write_js(ROOT / "docs/reitcommodity-data.js", "REITCOMMODITY_DATA", payload)
    write_json(ROOT / "outputs/reitcommodity_summary.json",
               {k: v for k, v in payload.items() if k != "series"})
    for r in payload["rows"]:
        print(r["label"], r["final_multiple"], "x CAGR", r["cagr_pct"],
              "% vol", r["vol_pct"], "% DD", r["max_dd_pct"], "%")
    print("corte", payload["meta"]["cutoff"], "desde",
          payload["meta"]["common_start"])


if __name__ == "__main__":
    main()
