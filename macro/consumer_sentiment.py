#!/usr/bin/env python3
"""XLIII. Sentimiento del consumidor (FRED UMCSENT, datos reales).

Índice Michigan (1966Q1=100). Antes de 1978 la encuesta era
trimestral (huecos en FRED): el análisis mensual usa desde 1978.
Regímenes por nivel (<60 / 60-80 / 80-100 / >100) con SPY forward
12m (régimen rezagado 1 mes, solapado): ¿el pesimismo extremo es
contrarian o aviso? Correlación con paro (UNRATE) y con SPY.
Escenario: nivel supuesto -> mediana histórica forward de su régimen
(consulta de tabla, no predicción).
Uso: .venv/bin/python macro/consumer_sentiment.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.fred_wave11 import (load_fred11, monthly, spy_monthly,
                                forward_by_regime, pctile,
                                SOURCE as FRED_SOURCE)

REGIMES = [("Muy bajo <60", -np.inf, 60), ("Bajo 60–80", 60, 80),
           ("Normal 80–100", 80, 100), ("Alto >100", 100, np.inf)]


def regime_of(level: float) -> str:
    for name, lo, hi in REGIMES:
        if lo <= level < hi:
            return name
    return REGIMES[-1][0]


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    sent_all = monthly(fred["UMCSENT"])
    sent = sent_all[sent_all.index >= "1978-01-01"]
    unrate = monthly(fred["UNRATE"])
    spy = spy_monthly(prices)
    regime = sent.apply(regime_of)
    order = [r[0] for r in REGIMES]
    fwd = sorted(forward_by_regime(regime, spy),
                 key=lambda r: order.index(r["regime"]))
    fwd_by = {r["regime"]: r for r in fwd}
    spy_ret12 = (spy / spy.shift(12) - 1) * 100
    cur = {
        "asof_month": str(sent.index[-1].date()),
        "level": round(float(sent.iloc[-1]), 1),
        "regime": regime_of(float(sent.iloc[-1])),
        "percentile_since_1978": pctile(sent, float(sent.iloc[-1])),
        "median_since_1978": round(float(sent.median()), 1),
        "max_level": round(float(sent.max()), 1),
        "max_date": str(sent.idxmax().date()),
        "min_level": round(float(sent.min()), 1),
        "min_date": str(sent.idxmin().date()),
        "chg_12m_points": round(float(sent.iloc[-1] - sent.iloc[-13]), 1),
        "pct_months_below_60": round(float((sent < 60).mean()) * 100, 1),
        "months_below_60_streak": int(
            (sent.iloc[::-1] < 60).cumprod().sum()),
    }
    stats = {
        "corr_vs_unrate": round(float(sent.corr(
            unrate.reindex(sent.index))), 3),
        "corr_vs_spy_ret12": round(float(sent.corr(
            spy_ret12.reindex(sent.index))), 3),
        "corr_chg12_vs_spy_ret12": round(float(
            sent.diff(12).corr(spy_ret12.reindex(sent.index))), 3),
    }
    grid = [{"level": int(x), "regime": regime_of(float(x)),
             "spy_fwd_median_pct": fwd_by[regime_of(float(x))][
                 "spy_fwd_median_pct"],
             "months": fwd_by[regime_of(float(x))]["months"]}
            for x in range(40, 111, 10)]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "UMCSENT (Michigan, 1966Q1=100), UNRATE",
                 "cutoff_month": cur["asof_month"],
                 "note": "mensual desde 1978 (antes trimestral, con huecos); "
                         "régimen rezagado 1 mes; forward solapado"},
        "current": cur, "stats": stats, "forward_12m_by_regime": fwd,
        "scenario_grid": grid,
        "series": {"dates": [str(d.date()) for d in sent.index],
                   "sentiment": [round(float(v), 1) for v in sent],
                   "median": [cur["median_since_1978"]] * len(sent)},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred11(["UMCSENT", "UNRATE"], refresh=args.refresh)
    prices = load(["SPY"], refresh=False, cache_name="cache_wave10.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "sentiment_summary.json", out)
    write_js(ROOT / "docs" / "sentiment-data.js", "SENTIMENT_DATA", out)
    c = out["current"]
    print(f"UMCSENT {c['level']} ({c['asof_month']}, {c['regime']}, "
          f"percentil {c['percentile_since_1978']})")


if __name__ == "__main__":
    main()
