#!/usr/bin/env python3
"""LXVI. Asequibilidad de la vivienda: precio/ingreso y alquiler/OER.

FRED: MSPUS (precio mediano de venta de vivienda nueva, trimestral
USD) / MEHOINUSA672N (ingreso mediano del hogar, anual USD) =
años de ingreso por vivienda (media anual del precio; vivienda
nueva, no todo el parque: se declara). CSUSHPISA (Case-Shiller
nacional mensual) contra DSPI (ingreso disponible) en interanual y
en real (deflactado con CPIAUCSL). Alquiler: CUSR0000SEHA (IPC
alquiler de residencia principal) vs CUSR0000SEHC (OER, alquiler
equivalente del propietario): ambos suavizados por construcción
del BLS; correlaciones por rezago y buckets de la brecha
alquiler−OER -> cambio del OER a 12 meses (solapado). La vivienda
como activo y la hipoteca ya se trataron en XLII/LIV.
Uso: macro/housing_affordability.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import write_js, write_json
from common.fred_wave11 import monthly, pctile
from common.fred_wave16 import load_fred16, SOURCE as FRED_SOURCE

BUCKETS = [("Brecha <−1 pp", -np.inf, -1), ("−1–0 pp", -1, 0),
           ("0–1 pp", 0, 1), ("Brecha >1 pp", 1, np.inf)]


def bucket_of(gap_pp: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= gap_pp < hi or (hi == np.inf and gap_pp >= lo):
            return name
    return BUCKETS[0][0]


def price_income(price_usd: float, income_usd: float) -> float:
    """Años de ingreso mediano por vivienda mediana."""
    return round(price_usd / income_usd, 2)


def build(fred: pd.DataFrame) -> dict:
    cs = monthly(fred["CSUSHPISA"])
    dspi = monthly(fred["DSPI"])               # miles M USD SAAR
    cpi = monthly(fred["CPIAUCSL"])
    rent = monthly(fred["CUSR0000SEHA"])
    oer = monthly(fred["CUSR0000SEHC"])
    # calendario mensual completo para interanuales con huecos
    def full_monthly(s):
        return s.reindex(pd.date_range(s.index[0], s.index[-1],
                                       freq="ME"))
    cs, dspi, cpi, rent, oer = (full_monthly(s)
                                for s in (cs, dspi, cpi, rent, oer))

    price_q = fred["MSPUS"].dropna().copy()
    price_q.index = price_q.index.to_period("Q").to_timestamp()
    price_annual = price_q.groupby(price_q.index.year).mean()
    # MEHOINUSA672N viene en dólares constantes (2025): se pasa a
    # nominal con el IPC medio anual para compararlo con el precio
    # nominal de cada año (CPI-U aproxima el CPI-U-RS de la fuente)
    income_real = fred["MEHOINUSA672N"].dropna().copy()
    income_real.index = income_real.index.year
    cpi_annual = cpi.groupby(cpi.index.year).mean()
    base_year = int(income_real.index[-1])
    income = income_real * cpi_annual / cpi_annual.loc[base_year]
    income = income.dropna()
    ratio = (price_annual / income).dropna()   # años de ingreso

    def yoy(s): return (s.pct_change(12) * 100).dropna()
    cs_yoy, dspi_yoy = yoy(cs), yoy(dspi)
    rent_yoy, oer_yoy = yoy(rent), yoy(oer)
    cs_real = (cs / cpi * 100).dropna()
    gap = (rent_yoy - oer_yoy).dropna()

    lag_corrs = [{"lag_months": int(l),
                  "corr": round(float(rent_yoy.corr(
                      oer_yoy.shift(-l))), 3)}
                 for l in range(-24, 25, 3)]
    best = max(lag_corrs, key=lambda r: r["corr"])

    oer_fwd_change = oer_yoy.shift(-12) - oer_yoy
    buckets = []
    for name, lo, hi in BUCKETS:
        m = (gap >= lo) & (gap < hi)
        buckets.append({
            "bucket": name, "months": int(m.sum()),
            "oer_same_median_pct": round(
                float(oer_yoy[m].median()), 2),
            "oer_change_fwd12_median_pp": round(
                float(oer_fwd_change[m].median()), 2),
            "rent_fwd12_median_pct": round(
                float(rent_yoy.shift(-12).reindex(gap.index)[m].median()), 2)})

    decades = []
    for lo, hi, label in [(1970, 1979, "1970s"), (1980, 1989, "1980s"),
                          (1990, 1999, "1990s"), (2000, 2009, "2000s"),
                          (2010, 2019, "2010s"), (2020, 2100, "2020s")]:
        r = ratio[(ratio.index >= lo) & (ratio.index <= hi)]
        if len(r):
            decades.append({
                "era": label, "years": int(len(r)),
                "ratio_mean": round(float(r.mean()), 2),
                "ratio_max": round(float(r.max()), 2),
                "ratio_end": round(float(r.iloc[-1]), 2)})

    latest_year = int(ratio.index[-1])
    cur = {
        "ratio": round(float(ratio.iloc[-1]), 2),
        "ratio_year": latest_year,
        "ratio_percentile": pctile(ratio, float(ratio.iloc[-1])),
        "ratio_median": round(float(ratio.median()), 2),
        "ratio_max": round(float(ratio.max()), 2),
        "ratio_max_year": int(ratio.idxmax()),
        "ratio_min": round(float(ratio.min()), 2),
        "ratio_min_year": int(ratio.idxmin()),
        "ratio_2006": round(float(ratio.loc[2006]), 2)
        if 2006 in ratio.index else None,
        "ratio_2012": round(float(ratio.loc[2012]), 2)
        if 2012 in ratio.index else None,
        "price_median_usd": round(float(price_annual.loc[latest_year])),
        "income_median_usd": round(float(income.loc[latest_year])),
        "cs_asof": str(cs.dropna().index[-1].date()),
        "cs_yoy_pct": round(float(cs_yoy.iloc[-1]), 2),
        "cs_yoy_percentile": pctile(cs_yoy, float(cs_yoy.iloc[-1])),
        "dspi_yoy_pct": round(float(dspi_yoy.iloc[-1]), 2),
        "cs_vs_income_gap_pp": round(
            float(cs_yoy.iloc[-1] - dspi_yoy.iloc[-1]), 2),
        "cs_real_vs_2006_peak_pct": round(float(
            cs_real.iloc[-1]
            / cs_real[cs_real.index.year == 2006].max() - 1) * 100, 1),
        "cs_real_vs_2012_trough_pct": round(float(
            cs_real.iloc[-1]
            / cs_real[cs_real.index.year == 2012].min() - 1) * 100, 1),
        "rent_yoy_pct": round(float(rent_yoy.iloc[-1]), 2),
        "rent_asof": str(rent_yoy.index[-1].date()),
        "rent_yoy_percentile": pctile(rent_yoy,
                                      float(rent_yoy.iloc[-1])),
        "rent_yoy_max_pct": round(float(rent_yoy.max()), 1),
        "rent_yoy_max_date": str(rent_yoy.idxmax().date()),
        "oer_yoy_pct": round(float(oer_yoy.iloc[-1]), 2),
        "oer_yoy_percentile": pctile(oer_yoy, float(oer_yoy.iloc[-1])),
        "gap_pp": round(float(gap.iloc[-1]), 2),
        "corr_rent_oer_same": round(
            float(rent_yoy.corr(oer_yoy)), 3),
        "best_lag_months": best["lag_months"],
        "best_lag_corr": best["corr"],
        "common_months": int(len(gap)),
    }
    # escenario: variación del precio, ingreso creciendo al ritmo
    # interanual del ingreso disponible al corte (aritmética)
    grid = []
    for chg in (-20, -10, -5, 0, 5, 10, 20):
        new_price = cur["price_median_usd"] * (1 + chg / 100)
        new_income = cur["income_median_usd"] * (
            1 + cur["dspi_yoy_pct"] / 100)
        grid.append({"price_change_pct": chg,
                     "new_ratio": price_income(new_price, new_income),
                     "income_growth_pct": cur["dspi_yoy_pct"]})
    chart_idx = rent_yoy[rent_yoy.index >= "1990-01-01"].index
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "MSPUS, MEHOINUSA672N, CSUSHPISA, DSPI, "
                           "CUSR0000SEHA, CUSR0000SEHC, CPIAUCSL",
                 "cutoff": cur["rent_asof"],
                 "note": "precio mediano de vivienda NUEVA / ingreso "
                         "mediano del hogar (anual; ingreso en "
                         "dólares constantes pasado a nominal con "
                         "IPC medio anual); Case-Shiller es "
                         "índice de reventas, no nivel de precio; "
                         "alquiler y OER del IPC son series "
                         "suavizadas por el BLS, no alquiler de "
                         "mercado en tiempo real"},
        "current": cur, "decades": decades, "buckets": buckets,
        "lag_corrs": lag_corrs, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart_idx],
                   "rent_yoy": [round(float(v), 2)
                                for v in rent_yoy.reindex(chart_idx)],
                   "oer_yoy": [None if pd.isna(v) else round(float(v), 2)
                               for v in oer_yoy.reindex(chart_idx)]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred16(["CSUSHPISA", "DSPI", "MSPUS", "MEHOINUSA672N",
                        "CUSR0000SEHA", "CUSR0000SEHC", "CPIAUCSL"],
                       refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "affordability_summary.json", out)
    write_js(ROOT / "docs" / "affordability-data.js",
             "AFFORDABILITY_DATA", out)
    c = out["current"]
    print(f"precio/ingreso {c['ratio']} años ({c['ratio_year']}, pct "
          f"{c['ratio_percentile']}) Case-Shiller {c['cs_yoy_pct']}% "
          f"i.a. vs ingreso {c['dspi_yoy_pct']}% alquiler "
          f"{c['rent_yoy_pct']}% OER {c['oer_yoy_pct']}% brecha "
          f"{c['gap_pp']} pp mejor rezago {c['best_lag_months']}m")


if __name__ == "__main__":
    main()
