#!/usr/bin/env python3
"""XLVII. Small-cap y value en vivo: fuerza relativa desde 2000.

IWM vs SPY e IWD vs IWF (yfinance ajustado, mensual fin de mes, mes
parcial excluido; común desde que existen los cuatro, 2000). Ratio
relativo indexado, drawdown del ratio (cuánto ha perdido el factor
contra su propio pico relativo), exceso rodante a 3 años anualizado
y por era. Rejilla de mezcla IWM/SPY rebalanceada mensual (sin
costes: etiquetado). Complementa XXIV (factores): aquí el foco es
el régimen relativo actual, no el backtest de cartera.
Uso: .venv/bin/python strategies/small_value_live.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE

TICKERS = ["SPY", "IWM", "IWD", "IWF"]


def max_drawdown(level: pd.Series) -> tuple:
    """(drawdown máximo %, fecha del valle) de una serie de nivel."""
    dd = level / level.cummax() - 1
    return round(float(dd.min()) * 100, 1), str(dd.idxmin().date())


def _stats(monthly: pd.Series) -> dict:
    ret = monthly.pct_change().dropna()
    years = len(ret) / 12
    mult = float(monthly.iloc[-1] / monthly.iloc[0])
    dd, dd_date = max_drawdown(monthly)
    return {"multiple": round(mult, 2),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(ret.std()) * np.sqrt(12) * 100, 1),
            "max_dd_pct": dd, "max_dd_date": dd_date}


def _relative(num: pd.Series, den: pd.Series) -> dict:
    ratio = (num / den)
    ratio = ratio / ratio.iloc[0] * 100
    dd, dd_date = max_drawdown(ratio)
    roll36 = ((num / num.shift(36)) / (den / den.shift(36))) ** (1 / 3) - 1
    roll36 = (roll36 * 100).dropna()
    return {
        "ratio": ratio, "roll36": roll36,
        "current_index": round(float(ratio.iloc[-1]), 1),
        "peak_index": round(float(ratio.max()), 1),
        "peak_date": str(ratio.idxmax().date()),
        "vs_peak_pct": round(float(ratio.iloc[-1] / ratio.max() - 1) * 100, 1),
        "trough_index": round(float(ratio.min()), 1),
        "trough_date": str(ratio.idxmin().date()),
        "max_rel_dd_pct": dd, "max_rel_dd_date": dd_date,
        "roll36_current_pp": round(float(roll36.iloc[-1]), 2),
        "roll36_median_pp": round(float(roll36.median()), 2),
        "roll36_pct_positive": round(float((roll36 > 0).mean()) * 100, 1),
        "roll36_best_pp": round(float(roll36.max()), 2),
        "roll36_best_date": str(roll36.idxmax().date()),
        "roll36_worst_pp": round(float(roll36.min()), 2),
        "roll36_worst_date": str(roll36.idxmin().date()),
        "roll36_n": int(len(roll36)),
    }


def build(prices: pd.DataFrame) -> dict:
    m = prices[TICKERS].resample("ME").last()
    m = m[m.index <= pd.Timestamp("2026-11-30")].dropna()
    rel_small = _relative(m["IWM"], m["SPY"])
    rel_value = _relative(m["IWD"], m["IWF"])
    eras = []
    for name, a, b in [("2000–2009", "2000", "2009"),
                       ("2010–2019", "2010", "2019"),
                       ("2020–2026", "2020", "2026")]:
        seg = m[(m.index.year >= int(a)) & (m.index.year <= int(b))]
        def cagr(col):
            yrs = (len(seg) - 1) / 12
            return (float(seg[col].iloc[-1] / seg[col].iloc[0])
                    ** (1 / yrs) - 1) * 100
        eras.append({"era": name, "months": int(len(seg)),
                     "iwm_minus_spy_cagr_pp": round(cagr("IWM") - cagr("SPY"), 2),
                     "iwd_minus_iwf_cagr_pp": round(cagr("IWD") - cagr("IWF"), 2),
                     "spy_cagr_pct": round(cagr("SPY"), 2)})
    # rejilla mezcla IWM/SPY rebalanceo mensual, sin costes
    rets = m[["SPY", "IWM"]].pct_change().dropna()
    grid = []
    for w in range(0, 101, 10):
        port_ret = (1 - w / 100) * rets["SPY"] + (w / 100) * rets["IWM"]
        level = (1 + port_ret).cumprod() * 100
        level = pd.concat([pd.Series([100.0], index=[m.index[0]]), level])
        st = _stats(level)
        grid.append({"iwm_weight_pct": w, **st})
    cur = {
        "asof_month": str(m.index[-1].date()),
        "start_month": str(m.index[0].date()),
        "months": int(len(m)),
        "small": {k: v for k, v in rel_small.items()
                  if k not in ("ratio", "roll36")},
        "value": {k: v for k, v in rel_value.items()
                  if k not in ("ratio", "roll36")},
    }
    return {
        "meta": {"source": SOURCE, "tickers": ", ".join(TICKERS),
                 "cutoff_month": cur["asof_month"],
                 "note": "Mensual fin de mes, mes parcial excluido; "
                         "mezcla sin costes ni impuestos; ETF proxy, "
                         "no factor académico long-short"},
        "current": cur,
        "assets": {t: _stats(m[t]) for t in TICKERS},
        "eras": eras, "blend_grid": grid,
        "series": {"dates": [str(d.date()) for d in m.index],
                   "iwm_spy": [round(float(v), 1) for v in rel_small["ratio"]],
                   "iwd_iwf": [round(float(v), 1) for v in rel_value["ratio"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS + ["XLE"], refresh=args.refresh,
                  cache_name="cache_wave12.csv")
    out = build(prices)
    write_json(ROOT / "outputs" / "smallvalue_summary.json", out)
    write_js(ROOT / "docs" / "smallvalue-data.js", "SMALLVALUE_DATA", out)
    c = out["current"]
    print(f"común {c['start_month']}→{c['asof_month']} "
          f"IWM/SPY {c['small']['current_index']} "
          f"({c['small']['vs_peak_pct']}% vs pico) "
          f"IWD/IWF {c['value']['current_index']} "
          f"({c['value']['vs_peak_pct']}% vs pico)")


if __name__ == "__main__":
    main()
