#!/usr/bin/env python3
"""CLXXXVIII. Estructuras por dentro: salud contra educación.

FRED serie a serie nominal ANUAL NSA (miles M):
W032RC1A027NBEA salud (dentro de comercial y salud
W001RC1A027NBEA) y W044RC1A027NBEA educativa y
vocacional (dentro de otras estructuras
W004RC1A027NBEA), B009RC1A027NBEA estructuras total,
desde 1929 hasta 2025, vivos verificados 2026-12-13;
USREC, SPY anual. Detalle trimestral W032/W044 muerto
en FRED (verificado serie a serie 2026-12-13): anual
declarado. Oficina/educación en CLXXXIV,
manufactura/comercial en CLXIV y energía/minería en
CLXXVI: aquí salud contra educación dentro de sus
padres. Buckets de cuota de salud en salud+educación
(rezago 1 año) -> SPY +1 año y recesión en el año
siguiente.
Uso: macro/structures_health_education.py [--refresh]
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
from common.fred_wave43 import load_fred43, SOURCE as FRED_SOURCE

BUCKETS = [("Salud <60% salud+educ.", -np.inf, 60),
           ("60–70%", 60, 70), ("70–80%", 70, 80),
           ("Salud >80% salud+educ.", 80, np.inf)]


def bucket_of(health_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= health_pct < hi or (hi == np.inf
                                     and health_pct >= lo):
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
    health = annual(fred["W032RC1A027NBEA"])
    education = annual(fred["W044RC1A027NBEA"])
    comm = annual(fred["W001RC1A027NBEA"])
    other = annual(fred["W004RC1A027NBEA"])
    total = annual(fred["B009RC1A027NBEA"])
    usrec = monthly(fred["USREC"])
    spy_y = prices["SPY"].dropna().resample("YE").last().dropna()
    spy_y.index = spy_y.index.year
    spy_y = spy_y[spy_y.index <= 2025]

    common = pd.DataFrame({"health": health, "education": education,
                           "comm": comm, "other": other,
                           "total": total}).dropna()
    common["pair"] = common["health"] + common["education"]
    common["health_pair"] = common["health"] / common["pair"] * 100
    common["education_pair"] = common["education"] / common["pair"] * 100
    common["health_total"] = common["health"] / common["total"] * 100
    common["education_total"] = common["education"] / common["total"] * 100
    common["pair_total"] = common["pair"] / common["total"] * 100
    common["health_comm"] = common["health"] / common["comm"] * 100
    common["education_other"] = common["education"] / common["other"] * 100
    common["comm_total"] = common["comm"] / common["total"] * 100
    common["other_total"] = common["other"] / common["total"] * 100
    common["ratio_health_education"] = common["health"] / common["education"]

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["health_pair"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "health_median_pct": (round(float(seg["x"].median()), 2)
                                  if len(seg) else None),
            "spy_years": int(seg["spy"].notna().sum()),
            "spy_fwd1_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": (round(float(seg["rec"].mean()) * 100, 1)
                                    if len(seg) else None)})

    eras = []
    for lo, hi, label in [(1929, 1969, "1929–1969"),
                          (1970, 1989, "1970–1989"),
                          (1990, 2019, "1990–2019"),
                          (2020, None, "2020–corte")]:
        seg = common.loc[lo:hi]
        eras.append({
            "era": label, "years": int(len(seg)),
            "health_pair_median_pct": round(float(seg["health_pair"].median()), 2),
            "education_pair_median_pct": round(float(seg["education_pair"].median()), 2),
            "health_comm_median_pct": round(float(seg["health_comm"].median()), 2),
            "education_other_median_pct": round(float(seg["education_other"].median()), 2),
            "pair_total_median_pct": round(float(seg["pair_total"].median()), 2),
            "ratio_median": round(float(seg["ratio_health_education"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "health_bn": round(float(common.loc[last, "health"]), 1),
        "education_bn": round(float(common.loc[last, "education"]), 1),
        "pair_bn": round(float(common.loc[last, "pair"]), 1),
        "comm_bn": round(float(common.loc[last, "comm"]), 1),
        "other_bn": round(float(common.loc[last, "other"]), 1),
        "total_bn": round(float(common.loc[last, "total"]), 1),
        "health_pair_pct": share_pct(float(common.loc[last, "health"]),
                                     float(common.loc[last, "pair"])),
        "education_pair_pct": share_pct(float(common.loc[last, "education"]),
                                      float(common.loc[last, "pair"])),
        "health_total_pct": round(float(common.loc[last, "health_total"]), 2),
        "education_total_pct": round(float(common.loc[last, "education_total"]), 2),
        "pair_total_pct": round(float(common.loc[last, "pair_total"]), 2),
        "health_comm_pct": round(float(common.loc[last, "health_comm"]), 2),
        "education_other_pct": round(float(common.loc[last, "education_other"]), 2),
        "comm_total_pct": round(float(common.loc[last, "comm_total"]), 2),
        "other_total_pct": round(float(common.loc[last, "other_total"]), 2),
        "ratio_health_education": round(
            float(common.loc[last, "ratio_health_education"]), 3),
        "health_percentile": pctile(common["health_pair"],
                                    float(common.loc[last, "health_pair"])),
        "health_max_pct": round(float(common["health_pair"].max()), 2),
        "health_max_year": int(common["health_pair"].idxmax()),
        "health_min_pct": round(float(common["health_pair"].min()), 2),
        "health_min_year": int(common["health_pair"].idxmin()),
        "health_yoy_pct": yoy(common["health"]),
        "education_yoy_pct": yoy(common["education"]),
        "comm_yoy_pct": yoy(common["comm"]),
        "other_yoy_pct": yoy(common["other"]),
        "total_yoy_pct": yoy(common["total"]),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "health_pair"])),
    }
    grid = []
    for v in (45.0, 60.0, 65.0, 70.0, 75.0, 80.0, 88.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"health_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["health_pair", "education_pair", "health_comm",
                    "education_other"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "W032RC1A027NBEA, W044RC1A027NBEA, "
                           "W001RC1A027NBEA, W004RC1A027NBEA, "
                           "B009RC1A027NBEA anual; USREC; "
                           "SPY anual",
                 "cutoff": cur["asof"],
                 "note": "estructuras nominal ANUAL (precio "
                         "incluido); detalle trimestral "
                         "W032/W044 inexistente en FRED, "
                         "anual declarado; salud dentro de "
                         "comercial/salud y educación "
                         "dentro de otras; oficina/"
                         "educación en CLXXXIV; buckets "
                         "rezago 1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "health": col("health_pair"),
                   "education": col("education_pair"),
                   "healthcomm": col("health_comm"),
                   "educationother": col("education_other")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred43(["W032RC1A027NBEA", "W044RC1A027NBEA",
                        "W001RC1A027NBEA", "W004RC1A027NBEA",
                        "B009RC1A027NBEA", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave43.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "structhealthed_summary.json", out)
    write_js(ROOT / "docs" / "structhealthed-data.js",
             "STRUCTHEALTHED_DATA", out)
    c = out["current"]
    print(f"Estructuras anual {c['asof']}: salud "
          f"{c['health_pair_pct']}% de salud+educación "
          f"(ratio {c['ratio_health_education']}x, "
          f"p{c['health_percentile']}) vs educación "
          f"{c['education_pair_pct']}%; salud "
          f"{c['health_comm_pct']}% de comercial, educación "
          f"{c['education_other_pct']}% de otras; i.a. salud "
          f"{c['health_yoy_pct']}% educación "
          f"{c['education_yoy_pct']}%; forward SPY "
          f"{c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
