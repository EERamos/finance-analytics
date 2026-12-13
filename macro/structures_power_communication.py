#!/usr/bin/env python3
"""CLXXXXII. Estructuras por dentro: energía contra comunicación.

FRED serie a serie nominal ANUAL NSA (miles M):
W028RC1A027NBEA energía (power) y C314RC1A027NBEA
comunicación, padre W003RC1A027NBEA energía y
comunicaciones (identidad energía + comunicación =
padre), B009RC1A027NBEA estructuras total, desde 1929
hasta 2025, vivos verificados 2026-12-13; USREC, SPY
anual. Detalle trimestral W028/C314 muerto en FRED
(verificado serie a serie 2026-12-13): anual declarado.
El padre trimestral contra minería ya está en CLXXVI y
salud/educación en CLXXXVIII: aquí dentro del par
energía+comunicación. Buckets de cuota de energía en
energía+comunicación (rezago 1 año) -> SPY +1 año y
recesión en el año siguiente.
Uso: macro/structures_power_communication.py [--refresh]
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
from common.fred_wave44 import load_fred44, SOURCE as FRED_SOURCE

BUCKETS = [("Energía <70% energía+comun.", -np.inf, 70),
           ("70–80%", 70, 80), ("80–84%", 80, 84),
           ("Energía >84% energía+comun.", 84, np.inf)]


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
    power = annual(fred["W028RC1A027NBEA"])
    comm = annual(fred["C314RC1A027NBEA"])
    parent = annual(fred["W003RC1A027NBEA"])
    total = annual(fred["B009RC1A027NBEA"])
    usrec = monthly(fred["USREC"])
    spy_y = prices["SPY"].dropna().resample("YE").last().dropna()
    spy_y.index = spy_y.index.year
    spy_y = spy_y[spy_y.index <= 2025]

    common = pd.DataFrame({"power": power, "comm": comm,
                           "parent": parent, "total": total}).dropna()
    common["pair"] = common["power"] + common["comm"]
    common["identity_resid"] = common["parent"] - common["pair"]
    common["power_pair"] = common["power"] / common["pair"] * 100
    common["comm_pair"] = common["comm"] / common["pair"] * 100
    common["power_total"] = common["power"] / common["total"] * 100
    common["comm_total"] = common["comm"] / common["total"] * 100
    common["pair_total"] = common["pair"] / common["total"] * 100
    common["parent_total"] = common["parent"] / common["total"] * 100
    common["ratio_power_comm"] = common["power"] / common["comm"]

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
            "comm_pair_median_pct": round(float(seg["comm_pair"].median()), 2),
            "power_total_median_pct": round(float(seg["power_total"].median()), 2),
            "comm_total_median_pct": round(float(seg["comm_total"].median()), 2),
            "pair_total_median_pct": round(float(seg["pair_total"].median()), 2),
            "ratio_median": round(float(seg["ratio_power_comm"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "power_bn": round(float(common.loc[last, "power"]), 1),
        "comm_bn": round(float(common.loc[last, "comm"]), 1),
        "pair_bn": round(float(common.loc[last, "pair"]), 1),
        "parent_bn": round(float(common.loc[last, "parent"]), 1),
        "total_bn": round(float(common.loc[last, "total"]), 1),
        "power_pair_pct": share_pct(float(common.loc[last, "power"]),
                                    float(common.loc[last, "pair"])),
        "comm_pair_pct": share_pct(float(common.loc[last, "comm"]),
                                   float(common.loc[last, "pair"])),
        "power_total_pct": round(float(common.loc[last, "power_total"]), 2),
        "comm_total_pct": round(float(common.loc[last, "comm_total"]), 2),
        "pair_total_pct": round(float(common.loc[last, "pair_total"]), 2),
        "parent_total_pct": round(float(common.loc[last, "parent_total"]), 2),
        "ratio_power_comm": round(
            float(common.loc[last, "ratio_power_comm"]), 3),
        "power_percentile": pctile(common["power_pair"],
                                   float(common.loc[last, "power_pair"])),
        "power_max_pct": round(float(common["power_pair"].max()), 2),
        "power_max_year": int(common["power_pair"].idxmax()),
        "power_min_pct": round(float(common["power_pair"].min()), 2),
        "power_min_year": int(common["power_pair"].idxmin()),
        "identity_resid_max_bn": round(
            float(common["identity_resid"].abs().max()), 3),
        "power_yoy_pct": yoy(common["power"]),
        "comm_yoy_pct": yoy(common["comm"]),
        "parent_yoy_pct": yoy(common["parent"]),
        "total_yoy_pct": yoy(common["total"]),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "power_pair"])),
    }
    grid = []
    for v in (62.0, 70.0, 75.0, 82.0, 84.0, 86.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"power_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["power_pair", "comm_pair", "power_total", "pair_total"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "W028RC1A027NBEA, C314RC1A027NBEA, "
                           "W003RC1A027NBEA, B009RC1A027NBEA "
                           "anual; USREC; SPY anual",
                 "cutoff": cur["asof"],
                 "note": "estructuras nominal ANUAL (precio "
                         "incluido); detalle trimestral "
                         "W028/C314 inexistente en FRED, "
                         "anual declarado; padre "
                         "trimestral contra minería en "
                         "CLXXVI; buckets rezago 1 año, "
                         "SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "power": col("power_pair"),
                   "comm": col("comm_pair"),
                   "powertotal": col("power_total"),
                   "pairtotal": col("pair_total")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred44(["W028RC1A027NBEA", "C314RC1A027NBEA",
                        "W003RC1A027NBEA", "B009RC1A027NBEA",
                        "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave44.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "structpowcomm_summary.json", out)
    write_js(ROOT / "docs" / "structpowcomm-data.js",
             "STRUCTPOWCOMM_DATA", out)
    c = out["current"]
    print(f"Estructuras anual {c['asof']}: energía "
          f"{c['power_pair_pct']}% de energía+comunicación "
          f"(ratio {c['ratio_power_comm']}x, "
          f"p{c['power_percentile']}) vs comunicación "
          f"{c['comm_pair_pct']}%; par {c['pair_total_pct']}% "
          f"de estructuras; i.a. energía {c['power_yoy_pct']}% "
          f"comunicación {c['comm_yoy_pct']}%; forward SPY "
          f"{c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
