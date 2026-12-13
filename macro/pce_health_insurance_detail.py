#!/usr/bin/env python3
"""CCXV. Seguro neto de salud PCE por dentro: lo médico manda.

FRED serie a serie nominal ANUAL NSA (miles M):
DHINRC1A027NBEA seguro neto de salud 1929→2025
(283,828 en 2025); detalle desde 1959
DMINRC1A027NBEA atención médica y hospitalización
(242,375), DPWCRC1A027NBEA compensación laboral
(workers' compensation, 36,593) y DIINRC1A027NBEA
pérdida de ingresos (4,860), identidad
médica+compensación+pérdida = total verificada 2025
(residuo 0,000), vivos verificados 2026-12-13.
Denominadores DHLCRC1A027NBEA salud PCE (el seguro
neto vive dentro del resto de CLXXI) y PCE/PCES
mensuales promediados al año. Pivote verificado
2026-12-13: el detalle trimestral DHIN no existe en
FRED (devuelve HTML de error); anual declarado, y el
detalle solo desde 1959 aunque el total es desde
1929. Seguros PCE en CLXXXVII y salud por dentro en
CLXXI: aquí dentro del seguro neto de salud, que es
prima menos prestaciones, no gasto médico bruto.
Buckets de cuota médica en el total (rezago 1 año)
-> SPY +1 año y recesión al año siguiente.
Uso: macro/pce_health_insurance_detail.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.fred_wave11 import monthly, pctile
from common.fred_wave50 import load_fred50, SOURCE as FRED_SOURCE

BUCKETS = [("Médica <75% seguro neto", -np.inf, 75),
           ("75–82%", 75, 82), ("82–88%", 82, 88),
           ("Médica >88% seguro neto", 88, np.inf)]


def bucket_of(medical_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= medical_pct < hi or (hi == np.inf
                                       and medical_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part: float, total: float) -> float:
    """Cuota porcentual redondeada a 2 decimales."""
    return round(part / total * 100, 2)


def annual(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.year
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    total = annual(fred["DHINRC1A027NBEA"])
    medical = annual(fred["DMINRC1A027NBEA"])
    workers = annual(fred["DPWCRC1A027NBEA"])
    income = annual(fred["DIINRC1A027NBEA"])
    health = annual(fred["DHLCRC1A027NBEA"])
    pce_m, serv_m = monthly(fred["PCE"]), monthly(fred["PCES"])
    pce_y = pce_m.groupby(pce_m.index.year).mean()
    serv_y = serv_m.groupby(serv_m.index.year).mean()
    counts = pce_m.groupby(pce_m.index.year).count()
    pce_y = pce_y[counts.reindex(pce_y.index) >= 12]
    serv_y = serv_y[counts.reindex(serv_y.index) >= 12]
    usrec = monthly(fred["USREC"])
    spy_y = prices["SPY"].dropna().resample("YE").last().dropna()
    spy_y.index = spy_y.index.year
    spy_y = spy_y[spy_y.index <= 2025]

    common = pd.DataFrame({"total": total, "medical": medical,
                           "workers": workers,
                           "income": income,
                           "health": health}).dropna()
    common["resid"] = (common["total"] - common["medical"]
                       - common["workers"] - common["income"])
    for c in ("medical", "workers", "income"):
        common[c + "_total"] = common[c] / common["total"] * 100
    common["total_health"] = common["total"] / common["health"] * 100
    common["total_pce"] = (common["total"]
                         / pce_y.reindex(common.index) * 100)
    common["medical_pce"] = (common["medical"]
                            / pce_y.reindex(common.index) * 100)
    common["ratio_medical_workers"] = (common["medical"]
                                      / common["workers"])

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["medical_total"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "medical_median_pct": (round(float(seg["x"].median()), 2)
                                    if len(seg) else None),
            "spy_years": int(seg["spy"].notna().sum()),
            "spy_fwd1_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": (round(float(seg["rec"].mean()) * 100, 1)
                                    if len(seg) else None)})

    eras = []
    for lo, hi, label in [(1959, 1969, "1959–1969"),
                          (1970, 1989, "1970–1989"),
                          (1990, 2019, "1990–2019"),
                          (2020, None, "2020–corte")]:
        seg = common.loc[lo:hi]
        eras.append({
            "era": label, "years": int(len(seg)),
            "medical_total_median_pct": round(float(seg["medical_total"].median()), 2),
            "workers_total_median_pct": round(float(seg["workers_total"].median()), 2),
            "income_total_median_pct": round(float(seg["income_total"].median()), 2),
            "total_health_median_pct": round(float(seg["total_health"].median()), 2),
            "total_pce_median_pct": (round(float(seg["total_pce"].median()), 2)
                                   if seg["total_pce"].notna().any() else None),
            "ratio_median": round(float(seg["ratio_medical_workers"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "total_bn": round(float(common.loc[last, "total"]), 1),
        "medical_bn": round(float(common.loc[last, "medical"]), 1),
        "workers_bn": round(float(common.loc[last, "workers"]), 1),
        "income_bn": round(float(common.loc[last, "income"]), 1),
        "resid_bn": round(float(common.loc[last, "resid"]), 3) + 0.0,
        "health_bn": round(float(common.loc[last, "health"]), 1),
        "medical_total_pct": share_pct(float(common.loc[last, "medical"]),
                                    float(common.loc[last, "total"])),
        "workers_total_pct": share_pct(float(common.loc[last, "workers"]),
                                     float(common.loc[last, "total"])),
        "income_total_pct": share_pct(float(common.loc[last, "income"]),
                                        float(common.loc[last, "total"])),
        "total_health_pct": round(float(common.loc[last, "total_health"]), 2),
        "total_pce_pct": round(float(common.loc[last, "total_pce"]), 2),
        "medical_pce_pct": round(float(common.loc[last, "medical_pce"]), 2),
        "ratio_medical_workers": round(
            float(common.loc[last, "ratio_medical_workers"]), 3),
        "medical_percentile": pctile(common["medical_total"],
                                    float(common.loc[last, "medical_total"])),
        "medical_max_pct": round(float(common["medical_total"].max()), 2),
        "medical_max_year": int(common["medical_total"].idxmax()),
        "workers_max_pct": round(float(common["workers_total"].max()), 2),
        "workers_max_year": int(common["workers_total"].idxmax()),
        "total_yoy_pct": yoy(common["total"]),
        "medical_yoy_pct": yoy(common["medical"]),
        "workers_yoy_pct": yoy(common["workers"]),
        "income_yoy_pct": yoy(common["income"]),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "medical_total"])),
    }
    grid = []
    for v in (70.0, 75.0, 79.0, 82.0, 85.0, 90.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"medical_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["medical_total", "workers_total",
                    "income_total", "total_health"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DHINRC1A027NBEA, DMINRC1A027NBEA, "
                           "DPWCRC1A027NBEA, DIINRC1A027NBEA, "
                           "DHLCRC1A027NBEA anual; PCE, PCES, "
                           "USREC; SPY anual",
                 "cutoff": cur["asof"],
                 "note": "seguro neto de salud PCE nominal ANUAL "
                         "(prima menos prestaciones, no gasto "
                         "médico bruto); pivote declarado: "
                         "detalle trimestral DHIN "
                         "inexistente en FRED, total desde "
                         "1929 y detalle desde 1959; "
                         "identidad médica+compensación+"
                         "pérdida = total (residuo 0,000 en "
                         "2025); salud por dentro en CLXXI "
                         "y seguros en CLXXXVII; "
                         "denominadores PCE/PCES mensuales "
                         "promediados al año; buckets rezago "
                         "1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "medical": col("medical_total"),
                   "workers": col("workers_total"),
                   "income": col("income_total"),
                   "totalhealth": col("total_health")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred50(["DHINRC1A027NBEA", "DMINRC1A027NBEA",
                        "DPWCRC1A027NBEA", "DIINRC1A027NBEA",
                        "DHLCRC1A027NBEA", "PCE", "PCES", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave50.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pcehins_summary.json", out)
    write_js(ROOT / "docs" / "pcehins-data.js",
             "PCEHINS_DATA", out)
    c = out["current"]
    print(f"Seguro neto salud PCE anual {c['asof']}: "
          f"{c['total_bn']} miles M, médica {c['medical_total_pct']}% "
          f"(p{c['medical_percentile']}), compensación laboral "
          f"{c['workers_total_pct']}%, pérdida ingresos "
          f"{c['income_total_pct']}%; {c['total_health_pct']}% de la "
          f"salud PCE y {c['total_pce_pct']}% del PCE; "
          f"forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
