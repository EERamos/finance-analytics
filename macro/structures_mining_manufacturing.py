#!/usr/bin/env python3
"""CCXII. Estructuras por dentro: minería vs manufactura.

FRED serie a serie nominal ANUAL NSA (miles M):
E318RC1A027NBEA exploración minera, pozos y minas y
C307RC1A027NBEA manufactura, B009RC1A027NBEA
estructuras total, desde 1929 hasta 2025, vivos
verificados 2026-12-13; USREC, SPY anual. Duplicado
verificado y declarado: minería ya fue contra
energía trimestral en CLXXVI (E318 trimestral vivo
en FRED desde 1958) y manufactura contra comercial
en CLXIV trimestral y CCVIII anual; el par directo
minería/manufactura anual desde 1929 es nuevo, con
la guerra, la posguerra y el boom de shale dentro.
Buckets de cuota minera en minería+manufactura
(rezago 1 año) -> SPY +1 año y recesión en el año
siguiente.
Uso: macro/structures_mining_manufacturing.py [--refresh]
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

BUCKETS = [("Minería <35% minería+manuf.", -np.inf, 35),
           ("35–50%", 35, 50), ("50–65%", 50, 65),
           ("Minería >65% minería+manuf.", 65, np.inf)]


def bucket_of(mining_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= mining_pct < hi or (hi == np.inf
                                   and mining_pct >= lo):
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
    mining = annual(fred["E318RC1A027NBEA"])
    manuf = annual(fred["C307RC1A027NBEA"])
    total = annual(fred["B009RC1A027NBEA"])
    usrec = monthly(fred["USREC"])
    spy_y = prices["SPY"].dropna().resample("YE").last().dropna()
    spy_y.index = spy_y.index.year
    spy_y = spy_y[spy_y.index <= 2025]

    common = pd.DataFrame({"mining": mining, "manuf": manuf,
                           "total": total}).dropna()
    common["pair"] = common["mining"] + common["manuf"]
    common["mining_pair"] = common["mining"] / common["pair"] * 100
    common["manuf_pair"] = common["manuf"] / common["pair"] * 100
    common["mining_total"] = common["mining"] / common["total"] * 100
    common["manuf_total"] = common["manuf"] / common["total"] * 100
    common["pair_total"] = common["pair"] / common["total"] * 100
    common["ratio_manuf_mining"] = common["manuf"] / common["mining"]

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["mining_pair"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "mining_median_pct": (round(float(seg["x"].median()), 2)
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
            "mining_pair_median_pct": round(float(seg["mining_pair"].median()), 2),
            "manuf_pair_median_pct": round(float(seg["manuf_pair"].median()), 2),
            "mining_total_median_pct": round(float(seg["mining_total"].median()), 2),
            "manuf_total_median_pct": round(float(seg["manuf_total"].median()), 2),
            "pair_total_median_pct": round(float(seg["pair_total"].median()), 2),
            "ratio_median": round(float(seg["ratio_manuf_mining"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "mining_bn": round(float(common.loc[last, "mining"]), 1),
        "manuf_bn": round(float(common.loc[last, "manuf"]), 1),
        "pair_bn": round(float(common.loc[last, "pair"]), 1),
        "total_bn": round(float(common.loc[last, "total"]), 1),
        "mining_pair_pct": share_pct(float(common.loc[last, "mining"]),
                                     float(common.loc[last, "pair"])),
        "manuf_pair_pct": share_pct(float(common.loc[last, "manuf"]),
                                    float(common.loc[last, "pair"])),
        "mining_total_pct": round(float(common.loc[last, "mining_total"]), 2),
        "manuf_total_pct": round(float(common.loc[last, "manuf_total"]), 2),
        "pair_total_pct": round(float(common.loc[last, "pair_total"]), 2),
        "ratio_manuf_mining": round(
            float(common.loc[last, "ratio_manuf_mining"]), 3),
        "mining_percentile": pctile(common["mining_pair"],
                                    float(common.loc[last, "mining_pair"])),
        "mining_max_pct": round(float(common["mining_pair"].max()), 2),
        "mining_max_year": int(common["mining_pair"].idxmax()),
        "mining_min_pct": round(float(common["mining_pair"].min()), 2),
        "mining_min_year": int(common["mining_pair"].idxmin()),
        "mining_yoy_pct": yoy(common["mining"]),
        "manuf_yoy_pct": yoy(common["manuf"]),
        "total_yoy_pct": yoy(common["total"]),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "mining_pair"])),
    }
    grid = []
    for v in (30.0, 35.0, 45.0, 55.0, 65.0, 75.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"mining_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["mining_pair", "manuf_pair",
                    "mining_total", "pair_total"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "E318RC1A027NBEA, C307RC1A027NBEA, "
                           "B009RC1A027NBEA anual; USREC; "
                           "SPY anual",
                 "cutoff": cur["asof"],
                 "note": "estructuras nominal ANUAL (precio "
                         "incluido); duplicado declarado: "
                         "minería contra energía trimestral en "
                         "CLXXVI y manufactura contra comercial "
                         "en CLXIV/CCVIII, el par directo "
                         "minería/manufactura anual desde 1929 "
                         "es nuevo; buckets rezago 1 año, SPY "
                         "desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "mining": col("mining_pair"),
                   "manuf": col("manuf_pair"),
                   "miningtotal": col("mining_total"),
                   "pairtotal": col("pair_total")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred49(["E318RC1A027NBEA", "C307RC1A027NBEA",
                        "B009RC1A027NBEA", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave49.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "structminingmanuf_summary.json", out)
    write_js(ROOT / "docs" / "structminingmanuf-data.js",
             "STRUCTMININGMANUF_DATA", out)
    c = out["current"]
    print(f"Estructuras anual {c['asof']}: minería "
          f"{c['mining_pair_pct']}% de minería+manufactura "
          f"(ratio manuf./minería {c['ratio_manuf_mining']}x, "
          f"p{c['mining_percentile']}) vs manufactura "
          f"{c['manuf_pair_pct']}%; par {c['pair_total_pct']}% "
          f"de estructuras; corr SPY +1a {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
