#!/usr/bin/env python3
"""CCXXXVI. Estructuras: educación contra energía.

FRED serie a serie nominal ANUAL NSA (miles M):
W044RC1A027NBEA educativa y vocacional (dentro de
otras estructuras W004RC1A027NBEA) y
W028RC1A027NBEA energía (power, dentro de
W003RC1A027NBEA energía y comunicación),
B009RC1A027NBEA estructuras total, desde 1929 hasta
2025, vivos verificados 2026-12-13; USREC, SPY
anual. Educación ya fue contra salud en CLXXXVIII,
oficina en CLXXXIV, manufactura en CCXXVIII y
comercial en CCXXXII; energía contra comunicación
en CLXXXXII, minería en CLXXVI y manufactura en
CCXVI: el par directo educación/energía es nuevo y
cruza padres distintos (educación dentro de otras,
energía dentro de energía y comunicación). Anual
declarado. Buckets de cuota de energía en
educación+energía (rezago 1 año) -> SPY +1 año y
recesión en el año siguiente.
Uso: macro/structures_education_power.py [--refresh]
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
from common.fred_wave55 import load_fred55, SOURCE as FRED_SOURCE

BUCKETS = [("Energía <70% educación+energía", -np.inf, 70),
           ("70–82%", 70, 82), ("82–90%", 82, 90),
           ("Energía >90% educación+energía", 90, np.inf)]


def bucket_of(power_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= power_pct < hi or (hi == np.inf
                                     and power_pct >= lo):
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
    educ = annual(fred["W044RC1A027NBEA"])
    power = annual(fred["W028RC1A027NBEA"])
    other = annual(fred["W004RC1A027NBEA"])
    parent = annual(fred["W003RC1A027NBEA"])
    total = annual(fred["B009RC1A027NBEA"])
    usrec = monthly(fred["USREC"])
    spy_y = prices["SPY"].dropna().resample("YE").last().dropna()
    spy_y.index = spy_y.index.year
    spy_y = spy_y[spy_y.index <= 2025]

    common = pd.DataFrame({"educ": educ, "power": power,
                           "other": other,
                           "parent": parent,
                           "total": total}).dropna()
    common["pair"] = common["educ"] + common["power"]
    common["power_pair"] = common["power"] / common["pair"] * 100
    common["educ_pair"] = common["educ"] / common["pair"] * 100
    common["educ_other"] = (common["educ"]
                                / common["other"] * 100)
    common["power_parent"] = (common["power"]
                                   / common["parent"] * 100)
    common["educ_total"] = common["educ"] / common["total"] * 100
    common["power_total"] = common["power"] / common["total"] * 100
    common["pair_total"] = common["pair"] / common["total"] * 100
    common["ratio_power_educ"] = (common["power"]
                                      / common["educ"])

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["power_pair"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "power_median_pct": (round(float(seg["x"].median()), 2)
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
            "power_pair_median_pct": round(float(seg["power_pair"].median()), 2),
            "educ_pair_median_pct": round(float(seg["educ_pair"].median()), 2),
            "power_total_median_pct": round(float(seg["power_total"].median()), 2),
            "educ_total_median_pct": round(float(seg["educ_total"].median()), 2),
            "pair_total_median_pct": round(float(seg["pair_total"].median()), 2),
            "ratio_median": round(float(seg["ratio_power_educ"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "educ_bn": round(float(common.loc[last, "educ"]), 1),
        "power_bn": round(float(common.loc[last, "power"]), 1),
        "pair_bn": round(float(common.loc[last, "pair"]), 1),
        "other_bn": round(float(common.loc[last, "other"]), 1),
        "parent_bn": round(float(common.loc[last, "parent"]), 1),
        "total_bn": round(float(common.loc[last, "total"]), 1),
        "power_pair_pct": share_pct(float(common.loc[last, "power"]),
                                     float(common.loc[last, "pair"])),
        "educ_pair_pct": share_pct(float(common.loc[last, "educ"]),
                                      float(common.loc[last, "pair"])),
        "educ_other_pct": round(float(common.loc[last, "educ_other"]), 2),
        "power_parent_pct": round(
            float(common.loc[last, "power_parent"]), 2),
        "educ_total_pct": round(float(common.loc[last, "educ_total"]), 2),
        "power_total_pct": round(float(common.loc[last, "power_total"]), 2),
        "pair_total_pct": round(float(common.loc[last, "pair_total"]), 2),
        "ratio_power_educ": round(
            float(common.loc[last, "ratio_power_educ"]), 3),
        "power_percentile": pctile(common["power_pair"],
                                    float(common.loc[last, "power_pair"])),
        "power_max_pct": round(float(common["power_pair"].max()), 2),
        "power_max_year": int(common["power_pair"].idxmax()),
        "power_min_pct": round(float(common["power_pair"].min()), 2),
        "power_min_year": int(common["power_pair"].idxmin()),
        "educ_yoy_pct": yoy(common["educ"]),
        "power_yoy_pct": yoy(common["power"]),
        "other_yoy_pct": yoy(common["other"]),
        "parent_yoy_pct": yoy(common["parent"]),
        "total_yoy_pct": yoy(common["total"]),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "power_pair"])),
    }
    grid = []
    for v in (60.0, 70.0, 78.0, 85.0, 90.0, 96.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"power_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["power_pair", "educ_pair",
                    "power_total", "pair_total"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "W044RC1A027NBEA, W003RC1A027NBEA, "
                           "W028RC1A027NBEA, W004RC1A027NBEA, "
                           "B009RC1A027NBEA anual; USREC; "
                           "SPY anual",
                 "cutoff": cur["asof"],
                 "note": "estructuras nominal ANUAL (precio incluido); educación en CLXXXVIII/CLXXXIV/CCXXVIII/CCXXXII y energía en CLXXXXII/CLXXVI/CCXVI, par educación/energía nuevo; educación dentro de otras W004, energía dentro de W003 energía y comunicación; anual declarado; buckets rezago 1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "power": col("power_pair"),
                   "educ": col("educ_pair"),
                   "powertotal": col("power_total"),
                   "pairtotal": col("pair_total")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred55(["W044RC1A027NBEA", "W003RC1A027NBEA",
                        "W004RC1A027NBEA", "W028RC1A027NBEA",
                        "B009RC1A027NBEA", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave55.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "structeducpower_summary.json", out)
    write_js(ROOT / "docs" / "structeducpower-data.js",
             "STRUCTEDUCPOWER_DATA", out)
    c = out["current"]
    print(f"Estructuras anual {c['asof']}: energía "
          f"{c['power_pair_pct']}% de educación+energía "
          f"(ratio {c['ratio_power_educ']}x, "
          f"p{c['power_percentile']}) vs educación "
          f"{c['educ_pair_pct']}%; par {c['pair_total_pct']}% "
          f"de estructuras; corr SPY +1a {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
