#!/usr/bin/env python3
"""CLXXIX. Transporte PCE por dentro: vehículo contra público.

FRED serie a serie nominal ANUAL NSA (miles M):
DMVSRC1A027NBEA servicios de vehículo de motor,
DVMRRC1A027NBEA mantenimiento y reparación,
DOVSRC1A027NBEA otros servicios de vehículo,
DPUBRC1A027NBEA transporte público, DAITRC1A027NBEA
aéreo, DGRDRC1A027NBEA terrestre, DTRSRC1A027NBEA
transporte total, desde 1929 hasta 2025; PCE/PCES
mensuales promediados al año como denominadores
(declarado, desde 1959). Pivote declarado: el detalle
trimestral no existe en FRED (DMVS/DVMR/DOVS/DPUB
trimestrales muertos verificados 2026-12-13); el
total trimestral ya está en CLXIII y la composición
PCE en CLI: aquí dentro de transporte, anual.
Vehículo+público suman el total y mantenimiento+otros
suman vehículo (comprobado); agua = público − aéreo
− terrestre (residuo calculado declarado).
Buckets de cuota de vehículo en transporte (rezago 1
año) -> SPY +1 año y recesión en el año siguiente.
Uso: macro/pce_transport_detail.py [--refresh]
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
from common.fred_wave41 import load_fred41, SOURCE as FRED_SOURCE

BUCKETS = [("Vehículo <50% transporte", -np.inf, 50),
           ("50–60%", 50, 60), ("60–70%", 60, 70),
           ("Vehículo >70% transporte", 70, np.inf)]


def bucket_of(vehicle_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= vehicle_pct < hi or (hi == np.inf
                                      and vehicle_pct >= lo):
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
    vehicle = annual(fred["DMVSRC1A027NBEA"])
    maint = annual(fred["DVMRRC1A027NBEA"])
    other_v = annual(fred["DOVSRC1A027NBEA"])
    public = annual(fred["DPUBRC1A027NBEA"])
    air = annual(fred["DAITRC1A027NBEA"])
    ground = annual(fred["DGRDRC1A027NBEA"])
    total = annual(fred["DTRSRC1A027NBEA"])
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

    common = pd.DataFrame({"vehicle": vehicle, "maint": maint,
                           "other_v": other_v, "public": public,
                           "air": air, "ground": ground,
                           "total": total}).dropna()
    common["parts_sum"] = common["vehicle"] + common["public"]
    common["vehicle_parts_sum"] = common["maint"] + common["other_v"]
    common["water"] = common["public"] - common["air"] - common["ground"]
    for c in ("vehicle", "public", "maint", "air"):
        common[c + "_total"] = common[c] / common["total"] * 100
    common["maint_vehicle"] = common["maint"] / common["vehicle"] * 100
    common["other_vehicle"] = common["other_v"] / common["vehicle"] * 100
    common["air_public"] = common["air"] / common["public"] * 100
    common["ground_public"] = common["ground"] / common["public"] * 100
    common["water_public"] = common["water"] / common["public"] * 100
    common["ratio_vehicle_public"] = common["vehicle"] / common["public"]
    common["total_pce"] = (common["total"]
                           / pce_y.reindex(common.index) * 100)
    common["vehicle_pce"] = (common["vehicle"]
                             / pce_y.reindex(common.index) * 100)
    common["public_pce"] = (common["public"]
                            / pce_y.reindex(common.index) * 100)
    common["total_serv"] = (common["total"]
                            / serv_y.reindex(common.index) * 100)

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["vehicle_total"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "vehicle_median_pct": (round(float(seg["x"].median()), 2)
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
            "vehicle_median_pct": round(float(seg["vehicle_total"].median()), 2),
            "public_median_pct": round(float(seg["public_total"].median()), 2),
            "maint_median_pct": round(float(seg["maint_vehicle"].median()), 2),
            "air_median_pct": round(float(seg["air_public"].median()), 2),
            "total_pce_median_pct": (round(
                float(seg["total_pce"].median()), 2)
                if seg["total_pce"].notna().any() else None),
            "ratio_median": round(float(seg["ratio_vehicle_public"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "vehicle_bn": round(float(common.loc[last, "vehicle"]), 1),
        "maint_bn": round(float(common.loc[last, "maint"]), 1),
        "other_v_bn": round(float(common.loc[last, "other_v"]), 1),
        "public_bn": round(float(common.loc[last, "public"]), 1),
        "air_bn": round(float(common.loc[last, "air"]), 1),
        "ground_bn": round(float(common.loc[last, "ground"]), 1),
        "water_bn": round(float(common.loc[last, "water"]), 1),
        "total_bn": round(float(common.loc[last, "total"]), 1),
        "parts_sum_bn": round(float(common.loc[last, "parts_sum"]), 1),
        "vehicle_parts_sum_bn": round(
            float(common.loc[last, "vehicle_parts_sum"]), 1),
        "vehicle_total_pct": share_pct(float(common.loc[last, "vehicle"]),
                                       float(common.loc[last, "total"])),
        "public_total_pct": share_pct(float(common.loc[last, "public"]),
                                      float(common.loc[last, "total"])),
        "maint_total_pct": share_pct(float(common.loc[last, "maint"]),
                                     float(common.loc[last, "total"])),
        "air_total_pct": share_pct(float(common.loc[last, "air"]),
                                   float(common.loc[last, "total"])),
        "maint_vehicle_pct": round(float(common.loc[last, "maint_vehicle"]), 2),
        "other_vehicle_pct": round(float(common.loc[last, "other_vehicle"]), 2),
        "air_public_pct": round(float(common.loc[last, "air_public"]), 2),
        "ground_public_pct": round(float(common.loc[last, "ground_public"]), 2),
        "water_public_pct": round(float(common.loc[last, "water_public"]), 2),
        "ratio_vehicle_public": round(
            float(common.loc[last, "ratio_vehicle_public"]), 3),
        "vehicle_percentile": pctile(common["vehicle_total"],
                                     float(common.loc[last, "vehicle_total"])),
        "vehicle_max_pct": round(float(common["vehicle_total"].max()), 2),
        "vehicle_max_year": int(common["vehicle_total"].idxmax()),
        "vehicle_min_pct": round(float(common["vehicle_total"].min()), 2),
        "vehicle_min_year": int(common["vehicle_total"].idxmin()),
        "total_pce_pct": round(float(common.loc[last, "total_pce"]), 2),
        "vehicle_pce_pct": round(float(common.loc[last, "vehicle_pce"]), 2),
        "public_pce_pct": round(float(common.loc[last, "public_pce"]), 2),
        "total_serv_pct": round(float(common.loc[last, "total_serv"]), 2),
        "vehicle_yoy_pct": yoy(common["vehicle"]),
        "public_yoy_pct": yoy(common["public"]),
        "maint_yoy_pct": yoy(common["maint"]),
        "air_yoy_pct": yoy(common["air"]),
        "total_yoy_pct": yoy(common["total"]),
        "years": int(len(df)),
        "corr_vehicle_public": round(float(common["vehicle_total"].corr(
            common["public_total"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "vehicle_total"])),
    }
    grid = []
    for v in (40.0, 50.0, 55.0, 60.0, 65.0, 70.0, 75.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"vehicle_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["vehicle_total", "public_total", "maint_total",
                    "air_total"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DMVSRC1A027NBEA, DVMRRC1A027NBEA, "
                           "DOVSRC1A027NBEA, DPUBRC1A027NBEA, "
                           "DAITRC1A027NBEA, DGRDRC1A027NBEA, "
                           "DTRSRC1A027NBEA anual; PCE, PCES, "
                           "USREC; SPY anual",
                 "cutoff": cur["asof"],
                 "note": "detalle transporte nominal ANUAL "
                         "(precio incluido); pivote "
                         "declarado: detalle trimestral "
                         "inexistente en FRED; denominadores "
                         "PCE/PCES mensuales promediados al "
                         "año; total trimestral ya en CLXIII; "
                         "agua residuo calculado; buckets "
                         "rezago 1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "vehicle": col("vehicle_total"),
                   "public": col("public_total"),
                   "maint": col("maint_total"),
                   "air": col("air_total")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred41(["DMVSRC1A027NBEA", "DVMRRC1A027NBEA",
                        "DOVSRC1A027NBEA", "DPUBRC1A027NBEA",
                        "DAITRC1A027NBEA", "DGRDRC1A027NBEA",
                        "DTRSRC1A027NBEA", "PCE", "PCES", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave41.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pcetransport_summary.json", out)
    write_js(ROOT / "docs" / "pcetransport-data.js",
             "PCETRANSPORT_DATA", out)
    c = out["current"]
    print(f"Transporte PCE anual {c['asof']}: vehículo "
          f"{c['vehicle_total_pct']}% del total (ratio "
          f"{c['ratio_vehicle_public']}x, p{c['vehicle_percentile']}) vs "
          f"público {c['public_total_pct']}%, mantenimiento "
          f"{c['maint_vehicle_pct']}% de vehículo, aéreo "
          f"{c['air_public_pct']}% de público; total "
          f"{c['total_pce_pct']}% del PCE; i.a. vehículo "
          f"{c['vehicle_yoy_pct']}% público {c['public_yoy_pct']}%; "
          f"forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
