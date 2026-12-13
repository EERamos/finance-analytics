#!/usr/bin/env python3
"""LXXIV. Tasa de ahorro personal e ingreso real; «excess savings».

FRED mensual: PSAVERT (% del ingreso disponible), DSPIC96 (ingreso
disponible real), DSPI (nominal SAAR) y PMSAVE (ahorro $ SAAR).
El «ahorro excedente» NO es una serie oficial: es aritmética
etiquetada contra una línea base supuesta (media de PSAVERT en
2019): excedente mensual = (tasa − base) × DSPI/12, acumulado desde
2020-03. Cambiar la base cambia el titular; por eso el escenario
mueve la tasa supuesta y el texto declara la base. Buckets de tasa
-> crecimiento real del ingreso +12 meses (solapado).
Uso: macro/personal_savings.py [--refresh]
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
from common.fred_wave18 import load_fred18, SOURCE as FRED_SOURCE

BUCKETS = [("Ahorro <4%", -np.inf, 4), ("4–7%", 4, 7),
           ("7–10%", 7, 10), ("Ahorro >10%", 10, np.inf)]
BASELINE_YEAR = "2019"


def bucket_of(rate_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= rate_pct < hi or (hi == np.inf and rate_pct >= lo):
            return name
    return BUCKETS[0][0]


def excess_monthly_bn(rate_pct: float, baseline_pct: float,
                      dspi_saar_bn: float) -> float:
    """Aritmética: (tasa−base) pp del ingreso anual / 12, en miles M."""
    return round((rate_pct - baseline_pct) / 100 * dspi_saar_bn / 12, 1)


def monthly_saving_bn(rate_pct: float, dspi_saar_bn: float) -> float:
    """Aritmética: ahorro mensual implícito a tasa e ingreso dados."""
    return round(rate_pct / 100 * dspi_saar_bn / 12, 1)


def build(fred: pd.DataFrame) -> dict:
    rate = monthly(fred["PSAVERT"])
    rdpi = monthly(fred["DSPIC96"])
    dspi = monthly(fred["DSPI"])            # miles M USD SAAR
    psave = monthly(fred["PMSAVE"])         # miles M USD SAAR
    df = pd.DataFrame({"rate": rate, "rdpi": rdpi, "dspi": dspi,
                       "psave": psave}).dropna()
    rdpi_yoy = (df["rdpi"].pct_change(12) * 100).dropna()
    dspi_yoy = (df["dspi"].pct_change(12) * 100).dropna()

    baseline = float(df["rate"].loc[BASELINE_YEAR].mean())
    excess = ((df["rate"] - baseline) / 100 * df["dspi"] / 12)
    cum = excess.loc["2020-03-01":].cumsum()      # miles M USD
    peak_date = cum.idxmax()

    fwd12 = (df["rdpi"].shift(-12) / df["rdpi"] - 1) * 100
    buckets = []
    for name, lo, hi in BUCKETS:
        m = (df["rate"] >= lo) & (df["rate"] < hi)
        buckets.append({
            "bucket": name, "months": int(m.sum()),
            "rate_median_pct": round(float(df.loc[m, "rate"].median()), 1),
            "rdpi_fwd12_median_pct": round(float(fwd12[m].median()), 2),
            "rdpi_fwd12_pct_positive": round(
                float((fwd12[m].dropna() > 0).mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("1959-01-01", "1979-12-31", "1959–1979"),
                          ("1980-01-01", "1999-12-31", "1980–1999"),
                          ("2000-01-01", "2019-12-31", "2000–2019"),
                          ("2020-01-01", "2021-12-31", "2020–2021"),
                          ("2022-01-01", None, "2022–corte")]:
        seg = df[lo:hi]
        eras.append({
            "era": label,
            "rate_mean_pct": round(float(seg["rate"].mean()), 1),
            "rate_min_pct": round(float(seg["rate"].min()), 1),
            "rate_max_pct": round(float(seg["rate"].max()), 1),
            "rdpi_yoy_mean_pct": round(
                float(rdpi_yoy[lo:hi].mean()), 2)})

    cur = {
        "asof": str(df.index[-1].date()),
        "rate_pct": round(float(df["rate"].iloc[-1]), 1),
        "rate_percentile": pctile(df["rate"], float(df["rate"].iloc[-1])),
        "rate_median_pct": round(float(df["rate"].median()), 1),
        "rate_max_pct": round(float(df["rate"].max()), 1),
        "rate_max_date": str(df["rate"].idxmax().date()),
        "rate_min_pct": round(float(df["rate"].min()), 1),
        "rate_min_date": str(df["rate"].idxmin().date()),
        "rate_2019_mean_pct": round(baseline, 2),
        "rate_2020_04_pct": round(float(df["rate"].asof("2020-04-30")), 1),
        "rdpi_yoy_pct": round(float(rdpi_yoy.iloc[-1]), 2),
        "rdpi_yoy_median_pct": round(float(rdpi_yoy.median()), 2),
        "dspi_yoy_pct": round(float(dspi_yoy.iloc[-1]), 2),
        "dspi_trn_saar": round(float(df["dspi"].iloc[-1]) / 1000, 2),
        "psave_bn_saar": round(float(df["psave"].iloc[-1]), 0),
        "excess_peak_trn": round(float(cum.max()) / 1000, 2),
        "excess_peak_date": str(peak_date.date()),
        "excess_now_trn": round(float(cum.iloc[-1]) / 1000, 2),
        "excess_drawn_trn": round(
            float(cum.max() - cum.iloc[-1]) / 1000, 2),
        "corr_rate_rdpi_fwd12": round(
            float(df["rate"].corr(fwd12)), 3),
        "months": int(len(df)),
    }
    grid = []
    for v in (0, 2, 4, 6, 8, 10, 12):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({
            "rate_pct": v, "bucket": b["bucket"], "months": b["months"],
            "monthly_saving_bn": monthly_saving_bn(
                v, float(df["dspi"].iloc[-1])),
            "excess_monthly_bn": excess_monthly_bn(
                v, baseline, float(df["dspi"].iloc[-1])),
            "rdpi_fwd12_median_pct": b["rdpi_fwd12_median_pct"]})
    chart = pd.DataFrame({"rate": df["rate"], "rdpi_yoy": rdpi_yoy})
    chart = chart.loc["1990-01-01":].dropna()
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "PSAVERT, DSPIC96, DSPI, PMSAVE",
                 "cutoff": cur["asof"],
                 "note": "excedente = aritmética contra base 2019 "
                         "(media PSAVERT), acumulado desde 2020-03; "
                         "no es serie oficial; buckets solapados; "
                         "gráfica desde 1990"},
        "current": cur, "eras": eras, "buckets": buckets,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "rate": [round(float(v), 1) for v in chart["rate"]],
                   "rdpi_yoy": [round(float(v), 2)
                                for v in chart["rdpi_yoy"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred18(["PSAVERT", "DSPIC96", "DSPI", "PMSAVE"],
                       refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "savings_summary.json", out)
    write_js(ROOT / "docs" / "savings-data.js", "SAVINGS_DATA", out)
    c = out["current"]
    print(f"ahorro {c['rate_pct']}% (percentil {c['rate_percentile']}, "
          f"mediana {c['rate_median_pct']}%) al {c['asof']}; ingreso "
          f"real {c['rdpi_yoy_pct']}% i.a.; excedente vs 2019 pico "
          f"{c['excess_peak_trn']} billones ({c['excess_peak_date']}), "
          f"hoy {c['excess_now_trn']}")


if __name__ == "__main__":
    main()
