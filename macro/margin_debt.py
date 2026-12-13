#!/usr/bin/env python3
"""XLIV. Deuda de margen FINRA (XLSX público gratuito, datos reales).

Saldos deudores en cuentas de margen de clientes ($ millones,
mensual, FINRA) y saldos libres en efectivo. Nivel nominal sin
deflactar ni escalar por capitalización (límite declarado: crece con
el mercado). Interanual, caídas desde máximos, correlación con SPY
interanual y SPY forward 12m según crecimiento interanual del
margen rezagado. Escenario: variación supuesta -> nivel implícito
(aritmética etiquetada).
Uso: .venv/bin/python macro/margin_debt.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.fred_wave11 import (load_finra, spy_monthly,
                                forward_by_regime, pctile, FINRA_SOURCE)


def implied_level_bn(current_bn: float, change_pct: float) -> float:
    return round(current_bn * (1 + change_pct / 100), 1)


def regime_of(yoy_pct: float) -> str:
    if yoy_pct < 0:
        return "Margen i.a. <0%"
    if yoy_pct < 20:
        return "Margen i.a. 0–20%"
    return "Margen i.a. ≥20%"


def build(finra: pd.DataFrame, prices: pd.DataFrame) -> dict:
    debit = finra["debit_musd"] / 1000.0          # $ mil millones
    free = (finra["free_cash_musd"] + finra["free_margin_musd"]) / 1000.0
    spy = spy_monthly(prices)
    yoy = debit.pct_change(12) * 100
    spy_yoy = (spy / spy.shift(12) - 1) * 100
    regime = yoy.dropna().apply(regime_of)
    # orden fijo de regímenes en la tabla forward
    order = ["Margen i.a. <0%", "Margen i.a. 0–20%", "Margen i.a. ≥20%"]
    fwd = sorted(forward_by_regime(regime, spy),
                 key=lambda r: order.index(r["regime"]))
    dd = (debit / debit.cummax() - 1) * 100
    cur_bn = float(debit.iloc[-1])
    cur = {
        "asof_month": str(debit.index[-1].date()),
        "debit_bn_usd": round(cur_bn, 1),
        "free_credit_bn_usd": round(float(free.iloc[-1]), 1),
        "net_debit_bn_usd": round(cur_bn - float(free.iloc[-1]), 1),
        "yoy_pct": round(float(yoy.iloc[-1]), 1),
        "chg_3m_pct": round(float(debit.iloc[-1] / debit.iloc[-4] - 1) * 100, 1),
        "peak_bn_usd": round(float(debit.max()), 1),
        "peak_date": str(debit.idxmax().date()),
        "vs_peak_pct": round(float(dd.iloc[-1]), 1),
        "percentile_level": pctile(debit, cur_bn),
        "percentile_yoy": pctile(yoy, float(yoy.iloc[-1])),
        "start_month": str(debit.index[0].date()),
        "months": int(len(debit)),
    }
    stats = {
        "corr_yoy_vs_spy_yoy": round(float(
            yoy.corr(spy_yoy.reindex(yoy.index))), 3),
        "worst_dd_pct": round(float(dd.min()), 1),
        "worst_dd_date": str(dd.idxmin().date()),
        "max_yoy_pct": round(float(yoy.max()), 1),
        "max_yoy_date": str(yoy.idxmax().date()),
        "min_yoy_pct": round(float(yoy.min()), 1),
        "min_yoy_date": str(yoy.idxmin().date()),
        "pct_months_yoy_negative": round(float((yoy < 0).mean()) * 100, 1),
    }
    grid = [{"change_pct": int(x),
             "implied_bn_usd": implied_level_bn(cur_bn, float(x))}
            for x in range(-40, 41, 10)]
    return {
        "meta": {"source": FINRA_SOURCE + "; " + SOURCE,
                 "series": "FINRA debit balances + free credit balances",
                 "cutoff_month": cur["asof_month"],
                 "note": "saldos libres con huecos al inicio de la serie FINRA; "
                         "nominal, sin deflactar ni escalar por "
                         "capitalización; régimen rezagado 1 mes; "
                         "forward solapado; FINRA publica con ~3 semanas "
                         "de rezago"},
        "current": cur, "stats": stats, "forward_12m_by_yoy": fwd,
        "scenario_grid": grid,
        "series": {"dates": [str(d.date()) for d in debit.index],
                   "debit_bn": [round(float(v), 1) for v in debit],
                   "free_bn": [round(float(v), 1) if pd.notna(v) else None
                       for v in free]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    finra = load_finra(refresh=args.refresh)
    prices = load(["SPY"], refresh=False, cache_name="cache_wave10.csv")
    out = build(finra, prices)
    write_json(ROOT / "outputs" / "margin_summary.json", out)
    write_js(ROOT / "docs" / "margin-data.js", "MARGIN_DATA", out)
    c = out["current"]
    print(f"margen ${c['debit_bn_usd']}bn ({c['asof_month']}, "
          f"i.a. {c['yoy_pct']}%, vs máximo {c['vs_peak_pct']}%)")


if __name__ == "__main__":
    main()
