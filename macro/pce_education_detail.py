#!/usr/bin/env python3
"""CCXI. Educación PCE por dentro: la universidad manda.

FRED serie a serie nominal ANUAL NSA (miles M):
DTEDRC1A027NBEA educación 1929→2025 dentro de
otros servicios DOTSRC1A027NBEA; detalle
DHEDRC1A027NBEA educación superior,
DNEHRC1A027NBEA guardería, primaria y secundaria y
DVEDRC1A027NBEA escuelas comerciales y
vocacionales 1929→2025, vivos verificados
2026-12-13 e identidad superior+guardería/primaria/
secundaria+vocacional = educación verificada 2025
(residuo 0,001 por redondeo). Pivote verificado
2026-12-13: el detalle trimestral DTED/DHED no
existe en FRED (devuelve HTML de error); anual
declarado. Educación ya salió en CLXXXXI como una
cuota de otros servicios: aquí dentro del rubro.
PCE/PCES mensuales promediados al año como
denominadores. Buckets de cuota de educación
superior en educación (rezago 1 año) -> SPY +1 año
y recesión al año siguiente.
Uso: macro/pce_education_detail.py [--refresh]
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
from common.fred_wave49 import load_fred49, SOURCE as FRED_SOURCE

BUCKETS = [("Superior <50% educación", -np.inf, 50),
           ("50–57%", 50, 57), ("57–62%", 57, 62),
           ("Superior >62% educación", 62, np.inf)]


def bucket_of(higher_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= higher_pct < hi or (hi == np.inf
                                       and higher_pct >= lo):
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
    edu = annual(fred["DTEDRC1A027NBEA"])
    higher = annual(fred["DHEDRC1A027NBEA"])
    nursery = annual(fred["DNEHRC1A027NBEA"])
    vocational = annual(fred["DVEDRC1A027NBEA"])
    other = annual(fred["DOTSRC1A027NBEA"])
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

    common = pd.DataFrame({"edu": edu, "higher": higher,
                           "nursery": nursery,
                           "vocational": vocational,
                           "other": other}).dropna()
    common["resid"] = (common["edu"] - common["higher"]
                       - common["nursery"] - common["vocational"])
    for c in ("higher", "nursery", "vocational"):
        common[c + "_edu"] = common[c] / common["edu"] * 100
    common["edu_other"] = common["edu"] / common["other"] * 100
    common["edu_pce"] = (common["edu"]
                         / pce_y.reindex(common.index) * 100)
    common["higher_pce"] = (common["higher"]
                            / pce_y.reindex(common.index) * 100)
    common["ratio_higher_nursery"] = (common["higher"]
                                      / common["nursery"])

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["higher_edu"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "higher_median_pct": (round(float(seg["x"].median()), 2)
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
            "higher_edu_median_pct": round(float(seg["higher_edu"].median()), 2),
            "nursery_edu_median_pct": round(float(seg["nursery_edu"].median()), 2),
            "vocational_edu_median_pct": round(float(seg["vocational_edu"].median()), 2),
            "edu_other_median_pct": round(float(seg["edu_other"].median()), 2),
            "edu_pce_median_pct": (round(float(seg["edu_pce"].median()), 2)
                                   if seg["edu_pce"].notna().any() else None),
            "ratio_median": round(float(seg["ratio_higher_nursery"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "edu_bn": round(float(common.loc[last, "edu"]), 1),
        "higher_bn": round(float(common.loc[last, "higher"]), 1),
        "nursery_bn": round(float(common.loc[last, "nursery"]), 1),
        "vocational_bn": round(float(common.loc[last, "vocational"]), 1),
        "resid_bn": round(float(common.loc[last, "resid"]), 3),
        "other_bn": round(float(common.loc[last, "other"]), 1),
        "higher_edu_pct": share_pct(float(common.loc[last, "higher"]),
                                    float(common.loc[last, "edu"])),
        "nursery_edu_pct": share_pct(float(common.loc[last, "nursery"]),
                                     float(common.loc[last, "edu"])),
        "vocational_edu_pct": share_pct(float(common.loc[last, "vocational"]),
                                        float(common.loc[last, "edu"])),
        "edu_other_pct": round(float(common.loc[last, "edu_other"]), 2),
        "edu_pce_pct": round(float(common.loc[last, "edu_pce"]), 2),
        "higher_pce_pct": round(float(common.loc[last, "higher_pce"]), 2),
        "ratio_higher_nursery": round(
            float(common.loc[last, "ratio_higher_nursery"]), 3),
        "higher_percentile": pctile(common["higher_edu"],
                                    float(common.loc[last, "higher_edu"])),
        "higher_max_pct": round(float(common["higher_edu"].max()), 2),
        "higher_max_year": int(common["higher_edu"].idxmax()),
        "vocational_max_pct": round(float(common["vocational_edu"].max()), 2),
        "vocational_max_year": int(common["vocational_edu"].idxmax()),
        "edu_yoy_pct": yoy(common["edu"]),
        "higher_yoy_pct": yoy(common["higher"]),
        "nursery_yoy_pct": yoy(common["nursery"]),
        "vocational_yoy_pct": yoy(common["vocational"]),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "higher_edu"])),
    }
    grid = []
    for v in (45.0, 50.0, 54.0, 57.0, 60.0, 65.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"higher_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["higher_edu", "nursery_edu",
                    "vocational_edu", "edu_other"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DTEDRC1A027NBEA, DHEDRC1A027NBEA, "
                           "DNEHRC1A027NBEA, DVEDRC1A027NBEA, "
                           "DOTSRC1A027NBEA anual; PCE, PCES, "
                           "USREC; SPY anual",
                 "cutoff": cur["asof"],
                 "note": "educación PCE nominal ANUAL "
                         "(precio incluido); pivote declarado: "
                         "detalle trimestral DTED/DHED "
                         "inexistente en FRED, anual desde "
                         "1929; identidad superior+guardería/"
                         "primaria/secundaria+vocacional "
                         "= educación (residuo 0,001 en 2025); "
                         "educación en CLXXXXI como cuota; "
                         "denominadores PCE/PCES mensuales "
                         "promediados al año; buckets rezago "
                         "1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "higher": col("higher_edu"),
                   "nursery": col("nursery_edu"),
                   "vocational": col("vocational_edu"),
                   "eduother": col("edu_other")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred49(["DTEDRC1A027NBEA", "DHEDRC1A027NBEA",
                        "DNEHRC1A027NBEA", "DVEDRC1A027NBEA",
                        "DOTSRC1A027NBEA", "PCE", "PCES", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave49.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pceedu_summary.json", out)
    write_js(ROOT / "docs" / "pceedu-data.js",
             "PCEEDU_DATA", out)
    c = out["current"]
    print(f"Educación PCE anual {c['asof']}: "
          f"{c['edu_bn']} miles M, superior {c['higher_edu_pct']}% "
          f"(p{c['higher_percentile']}), guardería/primaria/sec. "
          f"{c['nursery_edu_pct']}%, vocacional "
          f"{c['vocational_edu_pct']}%; {c['edu_other_pct']}% de "
          f"otros servicios y {c['edu_pce_pct']}% del PCE; "
          f"forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
