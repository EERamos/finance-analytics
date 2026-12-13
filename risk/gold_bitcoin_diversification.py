#!/usr/bin/env python3
"""XXI. Oro (GLD) y bitcoin (BTC-USD) como diversificadores de SPY.

Datos reales yfinance ajustados. Carteras rebalanceadas cada año
(primera sesión), coste 10 pb sobre el turnover del rebalanceo.
BTC cotiza 7 días: se muestrea en sesiones de SPY (cierre del día),
así el fin de semana entra en el retorno del lunes. Periodo común
desde el inicio de BTC en Yahoo; bloque extra solo-oro desde GLD.
Sin custodia, spreads de exchange ni impuestos: declarado.
Uso: .venv/bin/python risk/gold_bitcoin_diversification.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.finance_stats import equity_stats, weekly, window_return

COST_BP = 10
PORTFOLIOS = {
    "spy100": ("100% SPY", {"SPY": 1.0}),
    "gold10": ("90% SPY + 10% oro", {"SPY": .90, "GLD": .10}),
    "btc5": ("95% SPY + 5% BTC", {"SPY": .95, "BTC-USD": .05}),
    "btc10": ("90% SPY + 10% BTC", {"SPY": .90, "BTC-USD": .10}),
    "mix": ("90% SPY + 5% oro + 5% BTC", {"SPY": .90, "GLD": .05, "BTC-USD": .05}),
}


def rebalance(prices: pd.DataFrame, weights: dict, cost_bp: float = COST_BP):
    """Equity con rebalanceo anual a pesos objetivo; coste sobre turnover."""
    cols = list(weights)
    rets = prices[cols].pct_change().fillna(0.0)
    w = np.array([weights[c] for c in cols], dtype=float)
    holdings = w.copy()          # valor por pata, capital inicial 1
    equity, turnover_total = [], 0.0
    years_seen = set()
    for i, (date, r) in enumerate(rets.iterrows()):
        if i > 0:
            holdings = holdings * (1 + r.to_numpy())
        total = holdings.sum()
        if date.year not in years_seen and i > 0:
            target = w * total
            turnover = float(np.abs(target - holdings).sum() / 2 / total)
            turnover_total += turnover
            total *= (1 - turnover * cost_bp / 1e4)
            holdings = w * total
        years_seen.add(date.year)
        equity.append(holdings.sum())
    eq = pd.Series(equity, index=prices.index)
    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
    return eq, round(turnover_total / yrs, 3)


def build(prices: pd.DataFrame) -> dict:
    spy_dates = prices["SPY"].dropna().index
    px = prices.reindex(spy_dates)
    common = px.dropna()                      # desde BTC
    rows, series_eq = [], {}
    for key, (label, w) in PORTFOLIOS.items():
        eq, turn = rebalance(common, w)
        series_eq[key] = eq
        rows.append({"key": key, "label": label, "turnover_per_year": turn,
                     **equity_stats(eq)})
    # rejilla BTC 0-10% (resto SPY) para el deslizador
    grid = []
    for btc_pct in range(0, 11):
        eq, turn = rebalance(common, {"SPY": 1 - btc_pct / 100,
                                      "BTC-USD": btc_pct / 100})
        st = equity_stats(eq)
        grid.append({"btc_pct": btc_pct, "cagr_pct": st["cagr_pct"],
                     "vol_pct": st["vol_pct"], "sharpe": st["sharpe"],
                     "max_dd_pct": st["max_dd_pct"],
                     "final_multiple": st["final_multiple"]})
    # bloque largo solo oro (sin BTC): desde GLD
    gold_px = px[["SPY", "GLD"]].dropna()
    gold_rows = []
    for label, w in [("100% SPY", {"SPY": 1.0}),
                     ("90% SPY + 10% oro", {"SPY": .9, "GLD": .1}),
                     ("80% SPY + 20% oro", {"SPY": .8, "GLD": .2})]:
        eq, turn = rebalance(gold_px, w)
        gold_rows.append({"label": label, "turnover_per_year": turn,
                          **equity_stats(eq)})
    rets = common.pct_change()
    corr = rets.corr()
    dates, _ = weekly(series_eq["spy100"])
    series = {"dates": dates,
              **{k: weekly(v)[1] for k, v in series_eq.items()}}
    windows = []
    for name, a, b in [("COVID 2020", "2020-02-19", "2020-03-23"),
                       ("Bear 2022", "2022-01-03", "2022-10-14")]:
        windows.append({"window": name, "start": a, "end": b,
                        **{t: window_return(common[t], a, b)
                           for t in ["SPY", "GLD", "BTC-USD"]}})
    solo = {}
    for t in ["SPY", "GLD", "BTC-USD"]:
        solo[t] = equity_stats(common[t] / common[t].iloc[0])
    return {
        "meta": {"source": SOURCE, "cutoff": str(common.index[-1].date()),
                 "common_start": str(common.index[0].date()),
                 "sessions": int(len(common)), "cost_bp": COST_BP,
                 "btc_inception_in_data": str(prices["BTC-USD"].first_valid_index().date()),
                 "gld_inception_in_data": str(prices["GLD"].first_valid_index().date()),
                 "note": "BTC muestreado en sesiones SPY; rebalanceo anual; "
                         "sin custodia/spreads/impuestos."},
        "rows": rows, "btc_grid": grid, "gold_long": gold_rows,
        "solo": solo, "windows": windows, "series": series,
        "corr_vs_spy": {"GLD": round(float(corr.loc["GLD", "SPY"]), 3),
                        "BTC-USD": round(float(corr.loc["BTC-USD", "SPY"]), 3)},
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(["SPY", "GLD", "BTC-USD"], refresh=args.refresh,
                  cache_name="cache_wave6.csv")
    payload = build(prices)
    write_js(ROOT / "docs/goldbtc-data.js", "GOLDBTC_DATA", payload)
    write_json(ROOT / "outputs/goldbtc_summary.json",
               {k: v for k, v in payload.items() if k != "series"})
    for r in payload["rows"]:
        print(r["label"], r["final_multiple"], "x CAGR", r["cagr_pct"],
              "% DD", r["max_dd_pct"], "%")
    print("corte", payload["meta"]["cutoff"], "desde", payload["meta"]["common_start"])


if __name__ == "__main__":
    main()
