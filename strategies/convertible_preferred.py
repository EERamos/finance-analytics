#!/usr/bin/env python3
"""XXX. Convertibles (CWB) y preferentes (PFF) como proxies híbridos
entre acción y bono, contra SPY, AGG e HYG. Datos reales yfinance
ajustados (retorno total; el cupón/dividendo va dentro del precio).

Periodo común desde CWB: en Yahoo CWB empieza en 2009-04-16, así que
el periodo común NO incluye el valle de la GFC — se declara y se
añade un bloque largo PFF/HYG/SPY/AGG desde 2007 que sí lo incluye.
CWB = bonos convertibles (delta de acción + crédito); PFF = acciones
preferentes (cupón fijo, call del emisor, duración y crédito, con
peso histórico del sector financiero). Ninguno es «renta fija
segura con upside gratis»: en estrés se comportan como lo que son.
Carteras con rebalanceo anual, coste 10 pb sobre turnover.
Uso: .venv/bin/python strategies/convertible_preferred.py [--refresh]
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
                                  rebalance_annual, rolling_win_rate)

TICKERS = ["CWB", "PFF", "SPY", "AGG", "HYG"]
LABELS = {"CWB": "CWB · bonos convertibles",
          "PFF": "PFF · acciones preferentes",
          "SPY": "SPY · acciones EE. UU.",
          "AGG": "AGG · bonos agregados",
          "HYG": "HYG · bonos high yield"}
PORTFOLIOS = {
    "base6040": ("60/40 SPY/AGG", {"SPY": .60, "AGG": .40}),
    "cwb_bond": ("60 SPY / 20 AGG / 20 CWB",
                 {"SPY": .60, "AGG": .20, "CWB": .20}),
    "pff_bond": ("60 SPY / 20 AGG / 20 PFF",
                 {"SPY": .60, "AGG": .20, "PFF": .20}),
    "cwb_eq": ("50 SPY / 10 CWB / 40 AGG",
               {"SPY": .50, "CWB": .10, "AGG": .40}),
    "pff_eq": ("50 SPY / 10 PFF / 40 AGG",
               {"SPY": .50, "PFF": .10, "AGG": .40}),
}
WINDOWS = [("COVID 2020", "2020-02-19", "2020-03-23"),
           ("Bear 2022", "2022-01-03", "2022-10-14"),
           ("2022 completo", "2021-12-31", "2022-12-30")]
LONG_WINDOWS = [("GFC 2007–2009", "2007-10-09", "2009-03-09"),
                ("COVID 2020", "2020-02-19", "2020-03-23"),
                ("Bear 2022", "2022-01-03", "2022-10-14")]


def beta_corr(rets: pd.DataFrame, ticker: str, bench: str) -> tuple:
    x, y = rets[bench].values, rets[ticker].values
    beta = float(np.cov(y, x, ddof=1)[0, 1] / np.var(x, ddof=1))
    return round(beta, 3), round(float(rets[ticker].corr(rets[bench])), 3)


def capture(monthly: pd.DataFrame, ticker: str, bench: str = "SPY") -> dict:
    """Captura alcista/bajista mensual vs SPY (media en meses de signo)."""
    up = monthly[monthly[bench] > 0]
    down = monthly[monthly[bench] < 0]
    return {
        "up_capture_pct": round(float(up[ticker].mean() / up[bench].mean()) * 100, 1),
        "down_capture_pct": round(float(down[ticker].mean() / down[bench].mean()) * 100, 1),
        "up_months": int(len(up)), "down_months": int(len(down)),
    }


def build(prices: pd.DataFrame) -> dict:
    common = prices.dropna()
    cutoff = common.index[-1]
    eq = common / common.iloc[0]
    rets = common.pct_change().dropna()
    monthly = common.resample("ME").last().pct_change().dropna()
    solo = []
    for t in TICKERS:
        r = {"ticker": t, "label": LABELS[t],
             "inception_in_data": str(prices[t].first_valid_index().date()),
             **equity_stats(eq[t])}
        if t != "SPY":
            r["beta_vs_spy"], r["corr_vs_spy"] = beta_corr(rets, t, "SPY")
        if t != "AGG":
            r["beta_vs_agg"], r["corr_vs_agg"] = beta_corr(rets, t, "AGG")
        if t in ("CWB", "PFF", "HYG"):
            r.update(capture(monthly, t))
            r["rolling_3y_vs_spy"] = rolling_win_rate(eq[t], eq["SPY"], 3)
            r["rolling_3y_vs_agg"] = rolling_win_rate(eq[t], eq["AGG"], 3)
        solo.append(r)
    rows, series_eq = [], {}
    for key, (label, w) in PORTFOLIOS.items():
        e, turn = rebalance_annual(common, w)
        series_eq[key] = e
        rows.append({"key": key, "label": label,
                     "turnover_per_year": turn, **equity_stats(e)})
    # rejilla: CWB sustituye a AGG dentro del 40% de bonos (0-40%)
    grid = []
    for pct in range(0, 41, 5):
        w = {"SPY": .60, "AGG": .40 - pct / 100, "CWB": pct / 100}
        w = {k: v for k, v in w.items() if v > 0}
        e, _ = rebalance_annual(common, w)
        st = equity_stats(e)
        grid.append({"cwb_pct": pct, "cagr_pct": st["cagr_pct"],
                     "vol_pct": st["vol_pct"], "sharpe": st["sharpe"],
                     "max_dd_pct": st["max_dd_pct"],
                     "final_multiple": st["final_multiple"]})
    windows = [{"window": n, "start": a, "end": b,
                **{t: window_return(common[t], a, b) for t in TICKERS}}
               for n, a, b in WINDOWS]
    # bloque largo sin CWB (desde HYG/PFF, incluye GFC)
    long_px = prices[["PFF", "SPY", "AGG", "HYG"]].dropna()
    long_solo = {t: equity_stats(long_px[t] / long_px[t].iloc[0])
                 for t in long_px.columns}
    long_windows = [{"window": n, "start": a, "end": b,
                     **{t: window_return(long_px[t], a, b)
                        for t in long_px.columns}}
                    for n, a, b in LONG_WINDOWS]
    dates, _ = weekly(series_eq["base6040"])
    series = {"dates": dates, **{k: weekly(v)[1] for k, v in series_eq.items()},
              "cwb": weekly(eq["CWB"])[1], "pff": weekly(eq["PFF"])[1],
              "spy": weekly(eq["SPY"])[1]}
    return {
        "meta": {"source": SOURCE, "cutoff": str(cutoff.date()),
                 "common_start": str(common.index[0].date()),
                 "sessions": int(len(common)), "cost_bp": 10,
                 "long_start": str(long_px.index[0].date()),
                 "note": "CWB en Yahoo desde 2009-04-16: el periodo común "
                         "no incluye el valle GFC; bloque largo desde 2007."},
        "solo": solo, "rows": rows, "windows": windows, "grid_cwb": grid,
        "long_solo": long_solo, "long_windows": long_windows,
        "series": series,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh, cache_name="cache_wave8.csv")
    payload = build(prices)
    write_js(ROOT / "docs/convertible-data.js", "CONVERTIBLE_DATA", payload)
    write_json(ROOT / "outputs/convertible_summary.json",
               {k: v for k, v in payload.items() if k != "series"})
    for r in payload["solo"]:
        print(r["ticker"], r["final_multiple"], "x CAGR", r["cagr_pct"],
              "% vol", r["vol_pct"], "% DD", r["max_dd_pct"], "%")
    print("corte", payload["meta"]["cutoff"], "desde",
          payload["meta"]["common_start"])


if __name__ == "__main__":
    main()
