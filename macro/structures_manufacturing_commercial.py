#!/usr/bin/env python3
"""CCVIII. Estructuras por dentro: manufactura vs comercial.

FRED serie a serie nominal ANUAL NSA (miles M):
C307RC1A027NBEA manufactura y W001RC1A027NBEA
comercial y salud, B009RC1A027NBEA estructuras
total, desde 1929 hasta 2025, vivos verificados
2026-12-13; USREC, SPY anual. Duplicado verificado
y declarado: el par trimestral ya salió en CLXIV
desde 1958 (C307/W001 trimestral vivo en FRED);
aquí anual desde 1929 para la vista larga completa,
con la guerra y la posguerra dentro. Comercial
también fue contexto en CLXXVI/CCIV y manufactura
contexto en CLXXVI. Buckets de cuota comercial en
manufactura+comercial (rezago 1 año) -> SPY +1 año
y recesión en el año siguiente.
Uso: macro/structures_manufacturing_commercial.py [--refresh]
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
from common.fred_wave48 import load_fred48, SOURCE as FRED_SOURCE

BUCKETS = [("Comercial <45% manuf.+comercial", -np.inf, 45),
           ("45–55%", 45, 55), ("55–65%", 55, 65),
           ("Comercial >65% manuf.+comercial", 65, np.inf)]


def bucket_of(comm_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= comm_pct < hi or (hi == np.inf
                                   and comm_pct >= lo):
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
    manuf = annual(fred["C307RC1A027NBEA"])
    comm = annual(fred["W001RC1A027NBEA"])
    total = annual(fred["B009RC1A027NBEA"])
    usrec = monthly(fred["USREC"])
    spy_y = prices["SPY"].dropna().resample("YE").last().dropna()
    spy_y.index = spy_y.index.year
    spy_y = spy_y[spy_y.index <= 2025]

    common = pd.DataFrame({"manuf": manuf, "comm": comm,
                           "total": total}).dropna()
    common["pair"] = common["manuf"] + common["comm"]
    common["comm_pair"] = common["comm"] / common["pair"] * 100
    common["manuf_pair"] = common["manuf"] / common["pair"] * 100
    common["comm_total"] = common["comm"] / common["total"] * 100
    common["manuf_total"] = common["manuf"] / common["total"] * 100
    common["pair_total"] = common["pair"] / common["total"] * 100
    common["ratio_comm_manuf"] = common["comm"] / common["manuf"]

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["comm_pair"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "comm_median_pct": (round(float(seg["x"].median()), 2)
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
            "comm_pair_median_pct": round(float(seg["comm_pair"].median()), 2),
            "manuf_pair_median_pct": round(float(seg["manuf_pair"].median()), 2),
            "comm_total_median_pct": round(float(seg["comm_total"].median()), 2),
            "manuf_total_median_pct": round(float(seg["manuf_total"].median()), 2),
            "pair_total_median_pct": round(float(seg["pair_total"].median()), 2),
            "ratio_median": round(float(seg["ratio_comm_manuf"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "manuf_bn": round(float(common.loc[last, "manuf"]), 1),
        "comm_bn": round(float(common.loc[last, "comm"]), 1),
        "pair_bn": round(float(common.loc[last, "pair"]), 1),
        "total_bn": round(float(common.loc[last, "total"]), 1),
        "comm_pair_pct": share_pct(float(common.loc[last, "comm"]),
                                   float(common.loc[last, "pair"])),
        "manuf_pair_pct": share_pct(float(common.loc[last, "manuf"]),
                                    float(common.loc[last, "pair"])),
        "comm_total_pct": round(float(common.loc[last, "comm_total"]), 2),
        "manuf_total_pct": round(float(common.loc[last, "manuf_total"]), 2),
        "pair_total_pct": round(float(common.loc[last, "pair_total"]), 2),
        "ratio_comm_manuf": round(
            float(common.loc[last, "ratio_comm_manuf"]), 3),
        "comm_percentile": pctile(common["comm_pair"],
                                  float(common.loc[last, "comm_pair"])),
        "comm_max_pct": round(float(common["comm_pair"].max()), 2),
        "comm_max_year": int(common["comm_pair"].idxmax()),
        "comm_min_pct": round(float(common["comm_pair"].min()), 2),
        "comm_min_year": int(common["comm_pair"].idxmin()),
        "manuf_yoy_pct": yoy(common["manuf"]),
        "comm_yoy_pct": yoy(common["comm"]),
        "total_yoy_pct": yoy(common["total"]),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "comm_pair"])),
    }
    grid = []
    for v in (35.0, 45.0, 50.0, 55.0, 60.0, 70.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"comm_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["comm_pair", "manuf_pair",
                    "comm_total", "pair_total"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "C307RC1A027NBEA, W001RC1A027NBEA, "
                           "B009RC1A027NBEA anual; USREC; "
                           "SPY anual",
                 "cutoff": cur["asof"],
                 "note": "estructuras nominal ANUAL (precio "
                         "incluido); duplicado declarado: el par "
                         "trimestral ya salió en CLXIV desde "
                         "1958 y vive en FRED, aquí anual desde "
                         "1929 para la vista larga; comercial "
                         "contexto en CLXXVI/CCIV; buckets "
                         "rezago 1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "comm": col("comm_pair"),
                   "manuf": col("manuf_pair"),
                   "commtotal": col("comm_total"),
                   "pairtotal": col("pair_total")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred48(["C307RC1A027NBEA", "W001RC1A027NBEA",
                        "B009RC1A027NBEA", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave48.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "structmanufcomm_summary.json", out)
    write_js(ROOT / "docs" / "structmanufcomm-data.js",
             "STRUCTMANUFCOMM_DATA", out)
    c = out["current"]
    print(f"Estructuras anual {c['asof']}: comercial "
          f"{c['comm_pair_pct']}% de manufactura+comercial "
          f"(ratio {c['ratio_comm_manuf']}x, "
          f"p{c['comm_percentile']}) vs manufactura "
          f"{c['manuf_pair_pct']}%; par {c['pair_total_pct']}% "
          f"de estructuras; corr SPY +1a {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
