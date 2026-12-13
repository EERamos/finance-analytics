#!/usr/bin/env python3
"""XLII. Vivienda: inicios y permisos (FRED, datos reales).

HOUST (inicios, miles, tasa anualizada SAAR) y PERMIT (permisos,
miles SAAR) mensuales; MORTGAGE30US (hipoteca fija 30a, semanal).
Permisos adelantan a inicios; se mide correlación con rezagos,
caídas desde máximos (2006 y post-2022), relación con el tipo
hipotecario y SPY forward 12m según inicios interanuales rezagados.
Escenario modelo: cuota mensual por 100.000 de préstamo a 30 años
según tipo (aritmética etiquetada, sin impuestos/seguros).
Uso: .venv/bin/python macro/housing_starts.py [--refresh]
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


def monthly_payment(principal: float, annual_rate_pct: float,
                    years: int = 30) -> float:
    r = annual_rate_pct / 100 / 12
    n = years * 12
    if r == 0:
        return principal / n
    return principal * r / (1 - (1 + r) ** -n)


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    starts, permits = monthly(fred["HOUST"]), monthly(fred["PERMIT"])
    mort_w = fred["MORTGAGE30US"].dropna()
    mort_m = mort_w.resample("ME").last().dropna()
    spy = spy_monthly(prices)
    common = pd.DataFrame({"starts": starts, "permits": permits}).dropna()
    yoy = common.pct_change(12) * 100
    regime = pd.Series(np.where(yoy["starts"] >= 0,
                                "Inicios i.a. ≥0%", "Inicios i.a. <0%"),
                       index=yoy.index).dropna()
    lead_corr = {f"lag_{k}m": round(float(
        common["permits"].shift(k).corr(common["starts"])), 3)
        for k in (0, 1, 2, 3, 6)}
    yoy_corr = {f"lag_{k}m": round(float(
        yoy["permits"].shift(k).corr(yoy["starts"])), 3)
        for k in (0, 1, 2, 3, 6)}
    mort_chg = mort_m.diff(12)
    cur = {
        "asof_month": str(common.index[-1].date()),
        "starts_k_saar": int(common["starts"].iloc[-1]),
        "permits_k_saar": int(common["permits"].iloc[-1]),
        "starts_yoy_pct": round(float(yoy["starts"].iloc[-1]), 1),
        "permits_yoy_pct": round(float(yoy["permits"].iloc[-1]), 1),
        "starts_percentile": pctile(starts, float(starts.iloc[-1])),
        "permits_percentile": pctile(permits, float(permits.iloc[-1])),
        "starts_peak_k": int(starts.max()),
        "starts_peak_date": str(starts.idxmax().date()),
        "starts_vs_peak_pct": round(
            (float(starts.iloc[-1]) / float(starts.max()) - 1) * 100, 1),
        "starts_trough_k": int(starts.min()),
        "starts_trough_date": str(starts.idxmin().date()),
        "permits_minus_starts_k": int(common["permits"].iloc[-1]
                                      - common["starts"].iloc[-1]),
        "mortgage30_asof": str(mort_w.index[-1].date()),
        "mortgage30_pct": round(float(mort_w.iloc[-1]), 2),
        "mortgage30_percentile": pctile(mort_w, float(mort_w.iloc[-1])),
        "mortgage30_max_pct": round(float(mort_w.max()), 2),
        "mortgage30_max_date": str(mort_w.idxmax().date()),
        "payment_per_100k": round(monthly_payment(
            100_000, float(mort_w.iloc[-1])), 2),
    }
    stats = {
        "lead_corr_levels": lead_corr, "lead_corr_yoy": yoy_corr,
        "corr_starts_yoy_vs_mortgage_chg12": round(float(
            yoy["starts"].corr(mort_chg.reindex(yoy.index))), 3),
        "pct_months_starts_yoy_negative": round(
            float((yoy["starts"] < 0).mean()) * 100, 1),
        "starts_median_k": int(starts.median()),
        "permits_median_k": int(permits.median()),
    }
    grid = [{"rate_pct": round(float(x), 1),
             "payment_per_100k": round(monthly_payment(100_000, float(x)), 2),
             "total_interest_per_100k": round(
                 monthly_payment(100_000, float(x)) * 360 - 100_000, 2)}
            for x in np.arange(3.0, 10.01, 0.5)]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "HOUST, PERMIT (miles SAAR), MORTGAGE30US",
                 "cutoff_month": cur["asof_month"],
                 "note": "SAAR = tasa anualizada desestacionalizada; "
                         "régimen rezagado 1 mes para forward SPY; "
                         "cuota = modelo sin impuestos ni seguros"},
        "current": cur, "stats": stats,
        "forward_12m_by_starts_yoy": forward_by_regime(regime, spy),
        "scenario_grid": grid,
        "series": {"dates": [str(d.date()) for d in common.index],
                   "starts": [int(v) for v in common["starts"]],
                   "permits": [int(v) for v in common["permits"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred11(["HOUST", "PERMIT", "MORTGAGE30US"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=False, cache_name="cache_wave10.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "housing_summary.json", out)
    write_js(ROOT / "docs" / "housing-data.js", "HOUSING_DATA", out)
    c = out["current"]
    print(f"inicios {c['starts_k_saar']}k permisos {c['permits_k_saar']}k "
          f"({c['asof_month']}) hipoteca30 {c['mortgage30_pct']}%")


if __name__ == "__main__":
    main()
