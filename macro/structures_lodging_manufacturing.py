#!/usr/bin/env python3
"""CCXX. Estructuras: alojamiento contra manufactura.

FRED serie a serie nominal ANUAL NSA (miles M):
W045RC1A027NBEA alojamiento (dentro de otras
estructuras W004RC1A027NBEA) y C307RC1A027NBEA
manufactura, W001RC1A027NBEA comercial y salud
contexto, B009RC1A027NBEA estructuras total, desde
1929 hasta 2025, vivos verificados 2026-12-13;
USREC, SPY anual. Pivote verificado y declarado:
comercial contra manufactura ya salió en CLXIV
(trimestral desde 1958) y CCVIII (anual desde 1929),
así que el par es alojamiento contra manufactura.
Alojamiento ya fue contra oficina en CLXXXIV y contra
salud en CLXXXXVI; manufactura contra energía en
CCXVI, minería en CCXII y comercial en CLXIV/CCVIII:
el par directo alojamiento/manufactura es nuevo y
cruza padres distintos. Detalle trimestral de
alojamiento inexistente en FRED (CLXXXXVI): anual
declarado. Buckets de cuota de manufactura en
alojamiento+manufactura (rezago 1 año) -> SPY +1 año
y recesión en el año siguiente.
Uso: macro/structures_lodging_manufacturing.py [--refresh]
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
from common.fred_wave51 import load_fred51, SOURCE as FRED_SOURCE

BUCKETS = [("Manufactura <60% aloj.+manuf.", -np.inf, 60),
           ("60–75%", 60, 75), ("75–85%", 75, 85),
           ("Manufactura >85% aloj.+manuf.", 85, np.inf)]


def bucket_of(manuf_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= manuf_pct < hi or (hi == np.inf
                                     and manuf_pct >= lo):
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
    lodging = annual(fred["W045RC1A027NBEA"])
    manuf = annual(fred["C307RC1A027NBEA"])
    other = annual(fred["W004RC1A027NBEA"])
    comm = annual(fred["W001RC1A027NBEA"])
    total = annual(fred["B009RC1A027NBEA"])
    usrec = monthly(fred["USREC"])
    spy_y = prices["SPY"].dropna().resample("YE").last().dropna()
    spy_y.index = spy_y.index.year
    spy_y = spy_y[spy_y.index <= 2025]

    common = pd.DataFrame({"lodging": lodging, "manuf": manuf,
                           "other": other,
                           "comm": comm,
                           "total": total}).dropna()
    common["pair"] = common["lodging"] + common["manuf"]
    common["manuf_pair"] = common["manuf"] / common["pair"] * 100
    common["lodging_pair"] = common["lodging"] / common["pair"] * 100
    common["lodging_other"] = (common["lodging"]
                               / common["other"] * 100)
    common["manuf_comm"] = (common["manuf"]
                                   / common["comm"] * 100)
    common["lodging_total"] = common["lodging"] / common["total"] * 100
    common["manuf_total"] = common["manuf"] / common["total"] * 100
    common["pair_total"] = common["pair"] / common["total"] * 100
    common["ratio_manuf_lodging"] = (common["manuf"]
                                      / common["lodging"])

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["manuf_pair"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "manuf_median_pct": (round(float(seg["x"].median()), 2)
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
            "manuf_pair_median_pct": round(float(seg["manuf_pair"].median()), 2),
            "lodging_pair_median_pct": round(float(seg["lodging_pair"].median()), 2),
            "manuf_total_median_pct": round(float(seg["manuf_total"].median()), 2),
            "lodging_total_median_pct": round(float(seg["lodging_total"].median()), 2),
            "pair_total_median_pct": round(float(seg["pair_total"].median()), 2),
            "ratio_median": round(float(seg["ratio_manuf_lodging"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "lodging_bn": round(float(common.loc[last, "lodging"]), 1),
        "manuf_bn": round(float(common.loc[last, "manuf"]), 1),
        "pair_bn": round(float(common.loc[last, "pair"]), 1),
        "other_bn": round(float(common.loc[last, "other"]), 1),
        "comm_bn": round(float(common.loc[last, "comm"]), 1),
        "total_bn": round(float(common.loc[last, "total"]), 1),
        "manuf_pair_pct": share_pct(float(common.loc[last, "manuf"]),
                                     float(common.loc[last, "pair"])),
        "lodging_pair_pct": share_pct(float(common.loc[last, "lodging"]),
                                      float(common.loc[last, "pair"])),
        "lodging_other_pct": round(float(common.loc[last, "lodging_other"]), 2),
        "manuf_comm_pct": round(
            float(common.loc[last, "manuf_comm"]), 2),
        "lodging_total_pct": round(float(common.loc[last, "lodging_total"]), 2),
        "manuf_total_pct": round(float(common.loc[last, "manuf_total"]), 2),
        "pair_total_pct": round(float(common.loc[last, "pair_total"]), 2),
        "ratio_manuf_lodging": round(
            float(common.loc[last, "ratio_manuf_lodging"]), 3),
        "manuf_percentile": pctile(common["manuf_pair"],
                                    float(common.loc[last, "manuf_pair"])),
        "manuf_max_pct": round(float(common["manuf_pair"].max()), 2),
        "manuf_max_year": int(common["manuf_pair"].idxmax()),
        "manuf_min_pct": round(float(common["manuf_pair"].min()), 2),
        "manuf_min_year": int(common["manuf_pair"].idxmin()),
        "lodging_yoy_pct": yoy(common["lodging"]),
        "manuf_yoy_pct": yoy(common["manuf"]),
        "other_yoy_pct": yoy(common["other"]),
        "comm_yoy_pct": yoy(common["comm"]),
        "total_yoy_pct": yoy(common["total"]),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "manuf_pair"])),
    }
    grid = []
    for v in (50.0, 60.0, 68.0, 75.0, 82.0, 90.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"manuf_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["manuf_pair", "lodging_pair",
                    "manuf_total", "pair_total"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "W045RC1A027NBEA, C307RC1A027NBEA, "
                           "W004RC1A027NBEA, W001RC1A027NBEA, "
                           "B009RC1A027NBEA anual; USREC; "
                           "SPY anual",
                 "cutoff": cur["asof"],
                 "note": "estructuras nominal ANUAL (precio "
                         "incluido); pivote declarado: "
                         "comercial/manufactura ya en "
                         "CLXIV/CCVIII, par alojamiento/"
                         "manufactura nuevo; alojamiento en "
                         "CLXXXIV/CLXXXXVI y manufactura en "
                         "CCXII/CCXVI; detalle trimestral de "
                         "alojamiento inexistente en FRED, "
                         "anual declarado; buckets rezago "
                         "1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "manuf": col("manuf_pair"),
                   "lodging": col("lodging_pair"),
                   "manuftotal": col("manuf_total"),
                   "pairtotal": col("pair_total")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred51(["W045RC1A027NBEA", "C307RC1A027NBEA",
                        "W004RC1A027NBEA", "W001RC1A027NBEA",
                        "B009RC1A027NBEA", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave51.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "structlodgmanuf_summary.json", out)
    write_js(ROOT / "docs" / "structlodgmanuf-data.js",
             "STRUCTLODGMANUF_DATA", out)
    c = out["current"]
    print(f"Estructuras anual {c['asof']}: manufactura "
          f"{c['manuf_pair_pct']}% de alojamiento+manufactura "
          f"(ratio {c['ratio_manuf_lodging']}x, "
          f"p{c['manuf_percentile']}) vs alojamiento "
          f"{c['lodging_pair_pct']}%; par {c['pair_total_pct']}% "
          f"de estructuras; corr SPY +1a {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
