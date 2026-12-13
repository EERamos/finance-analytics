#!/usr/bin/env python3
"""CLXXXIV. Estructuras por dentro: oficina contra alojamiento.

FRED serie a serie nominal ANUAL NSA (miles M):
W031RC1A027NBEA oficina (dentro de comercial y salud
W001RC1A027NBEA) y W045RC1A027NBEA alojamiento
(dentro de otras estructuras W004RC1A027NBEA),
B009RC1A027NBEA estructuras total, desde 1929 hasta
2025, vivos verificados 2026-12-13; USREC, SPY anual.
Pivote declarado: el detalle trimestral no existe en
FRED (W031/W045 trimestrales muertos verificados
2026-12-13); manufactura/comercial trimestral ya en
CLXIV y energía/minería en CLXXVI: aquí oficina
contra alojamiento anual dentro de sus padres.
Buckets de cuota de oficina en oficina+alojamiento
(rezago 1 año) -> SPY +1 año y recesión en el año
siguiente.
Uso: macro/structures_office_lodging.py [--refresh]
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
from common.fred_wave42 import load_fred42, SOURCE as FRED_SOURCE

BUCKETS = [("Oficina <65% of.+aloj.", -np.inf, 65),
           ("65–75%", 65, 75), ("75–82%", 75, 82),
           ("Oficina >82% of.+aloj.", 82, np.inf)]


def bucket_of(office_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= office_pct < hi or (hi == np.inf
                                     and office_pct >= lo):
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
    office = annual(fred["W031RC1A027NBEA"])
    lodging = annual(fred["W045RC1A027NBEA"])
    comm = annual(fred["W001RC1A027NBEA"])
    other = annual(fred["W004RC1A027NBEA"])
    total = annual(fred["B009RC1A027NBEA"])
    usrec = monthly(fred["USREC"])
    spy_y = prices["SPY"].dropna().resample("YE").last().dropna()
    spy_y.index = spy_y.index.year
    spy_y = spy_y[spy_y.index <= 2025]

    common = pd.DataFrame({"office": office, "lodging": lodging,
                           "comm": comm, "other": other,
                           "total": total}).dropna()
    common["pair"] = common["office"] + common["lodging"]
    common["office_pair"] = common["office"] / common["pair"] * 100
    common["lodging_pair"] = common["lodging"] / common["pair"] * 100
    common["office_total"] = common["office"] / common["total"] * 100
    common["lodging_total"] = common["lodging"] / common["total"] * 100
    common["pair_total"] = common["pair"] / common["total"] * 100
    common["office_comm"] = common["office"] / common["comm"] * 100
    common["lodging_other"] = common["lodging"] / common["other"] * 100
    common["comm_total"] = common["comm"] / common["total"] * 100
    common["other_total"] = common["other"] / common["total"] * 100
    common["ratio_office_lodging"] = common["office"] / common["lodging"]

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["office_pair"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "office_median_pct": (round(float(seg["x"].median()), 2)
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
            "office_pair_median_pct": round(float(seg["office_pair"].median()), 2),
            "lodging_pair_median_pct": round(float(seg["lodging_pair"].median()), 2),
            "office_comm_median_pct": round(float(seg["office_comm"].median()), 2),
            "lodging_other_median_pct": round(float(seg["lodging_other"].median()), 2),
            "pair_total_median_pct": round(float(seg["pair_total"].median()), 2),
            "ratio_median": round(float(seg["ratio_office_lodging"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "office_bn": round(float(common.loc[last, "office"]), 1),
        "lodging_bn": round(float(common.loc[last, "lodging"]), 1),
        "pair_bn": round(float(common.loc[last, "pair"]), 1),
        "comm_bn": round(float(common.loc[last, "comm"]), 1),
        "other_bn": round(float(common.loc[last, "other"]), 1),
        "total_bn": round(float(common.loc[last, "total"]), 1),
        "office_pair_pct": share_pct(float(common.loc[last, "office"]),
                                     float(common.loc[last, "pair"])),
        "lodging_pair_pct": share_pct(float(common.loc[last, "lodging"]),
                                      float(common.loc[last, "pair"])),
        "office_total_pct": round(float(common.loc[last, "office_total"]), 2),
        "lodging_total_pct": round(float(common.loc[last, "lodging_total"]), 2),
        "pair_total_pct": round(float(common.loc[last, "pair_total"]), 2),
        "office_comm_pct": round(float(common.loc[last, "office_comm"]), 2),
        "lodging_other_pct": round(float(common.loc[last, "lodging_other"]), 2),
        "comm_total_pct": round(float(common.loc[last, "comm_total"]), 2),
        "other_total_pct": round(float(common.loc[last, "other_total"]), 2),
        "ratio_office_lodging": round(
            float(common.loc[last, "ratio_office_lodging"]), 3),
        "office_percentile": pctile(common["office_pair"],
                                    float(common.loc[last, "office_pair"])),
        "office_max_pct": round(float(common["office_pair"].max()), 2),
        "office_max_year": int(common["office_pair"].idxmax()),
        "office_min_pct": round(float(common["office_pair"].min()), 2),
        "office_min_year": int(common["office_pair"].idxmin()),
        "office_yoy_pct": yoy(common["office"]),
        "lodging_yoy_pct": yoy(common["lodging"]),
        "comm_yoy_pct": yoy(common["comm"]),
        "other_yoy_pct": yoy(common["other"]),
        "total_yoy_pct": yoy(common["total"]),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "office_pair"])),
    }
    grid = []
    for v in (55.0, 65.0, 70.0, 75.0, 80.0, 82.0, 88.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"office_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["office_pair", "lodging_pair", "office_comm",
                    "lodging_other"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "W031RC1A027NBEA, W045RC1A027NBEA, "
                           "W001RC1A027NBEA, W004RC1A027NBEA, "
                           "B009RC1A027NBEA anual; USREC; "
                           "SPY anual",
                 "cutoff": cur["asof"],
                 "note": "estructuras nominal ANUAL (precio "
                         "incluido); pivote declarado: "
                         "detalle trimestral inexistente "
                         "en FRED; oficina dentro de "
                         "comercial/salud y alojamiento "
                         "dentro de otras; manufactura/"
                         "comercial en CLXIV, energía/"
                         "minería en CLXXVI; buckets "
                         "rezago 1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "office": col("office_pair"),
                   "lodging": col("lodging_pair"),
                   "officecomm": col("office_comm"),
                   "lodgingother": col("lodging_other")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred42(["W031RC1A027NBEA", "W045RC1A027NBEA",
                        "W001RC1A027NBEA", "W004RC1A027NBEA",
                        "B009RC1A027NBEA", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave42.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "structoffice_summary.json", out)
    write_js(ROOT / "docs" / "structoffice-data.js",
             "STRUCTOFFICE_DATA", out)
    c = out["current"]
    print(f"Estructuras anual {c['asof']}: oficina "
          f"{c['office_pair_pct']}% de oficina+alojamiento "
          f"(ratio {c['ratio_office_lodging']}x, "
          f"p{c['office_percentile']}) vs alojamiento "
          f"{c['lodging_pair_pct']}%; oficina "
          f"{c['office_comm_pct']}% de comercial, alojamiento "
          f"{c['lodging_other_pct']}% de otras; i.a. oficina "
          f"{c['office_yoy_pct']}% alojamiento "
          f"{c['lodging_yoy_pct']}%; forward SPY "
          f"{c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
