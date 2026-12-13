#!/usr/bin/env python3
"""CLXXV. Vivienda PCE por dentro: propietario contra inquilino.

FRED serie a serie nominal ANUAL NSA (miles M):
DHSGRC1A027NBEA vivienda y DUTLRC1A027NBEA suministros
del hogar (utilities) desde 1929, DTENRC1A027NBEA
alquiler de inquilino, DOWNRC1A027NBEA alquiler
imputado del propietario, DELCRC1A027NBEA electricidad,
DHUTRC1A027NBEA vivienda+suministros total;
PCE/PCES mensuales promediados al año como
denominadores (declarado, desde 1959). Pivote
declarado: el detalle trimestral no existe en FRED
(códigos DHSG/DUTL/DTEN/DOWN/DELC trimestrales muertos
verificados 2026-12-13); el total trimestral ya está
en CLV y la composición PCE en CLI: aquí dentro de
vivienda+suministros, anual. Resto vivienda = vivienda
− inquilino − propietario (residuo: granjas, grupos);
resto suministros = suministros − electricidad (gas,
agua/alcantarillado/basura, otros combustibles).
Buckets de cuota del propietario en
propietario+inquilino (rezago 1 año) -> SPY +1 año y
recesión en el año siguiente.
Uso: macro/pce_housing_detail.py [--refresh]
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
from common.fred_wave40 import load_fred40, SOURCE as FRED_SOURCE

BUCKETS = [("Propietario <60% prop.+inq.", -np.inf, 60),
           ("60–70%", 60, 70), ("70–75%", 70, 75),
           ("Propietario >75% prop.+inq.", 75, np.inf)]


def bucket_of(owner_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= owner_pct < hi or (hi == np.inf
                                    and owner_pct >= lo):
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
    housing = annual(fred["DHSGRC1A027NBEA"])
    util = annual(fred["DUTLRC1A027NBEA"])
    tenant = annual(fred["DTENRC1A027NBEA"])
    owner = annual(fred["DOWNRC1A027NBEA"])
    elec = annual(fred["DELCRC1A027NBEA"])
    total = annual(fred["DHUTRC1A027NBEA"])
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

    common = pd.DataFrame({"housing": housing, "util": util,
                           "tenant": tenant, "owner": owner,
                           "elec": elec, "total": total}).dropna()
    common["parts_sum"] = common["housing"] + common["util"]
    common["rest_housing"] = (common["housing"]
                              - common["tenant"] - common["owner"])
    common["rest_util"] = common["util"] - common["elec"]
    common["owner_tenant"] = common["owner"] + common["tenant"]
    for c in ("owner", "tenant", "util", "elec"):
        common[c + "_total"] = common[c] / common["total"] * 100
    common["housing_total"] = common["housing"] / common["total"] * 100
    common["owner_housing"] = common["owner"] / common["housing"] * 100
    common["tenant_housing"] = common["tenant"] / common["housing"] * 100
    common["elec_util"] = common["elec"] / common["util"] * 100
    common["owner_ownertenant"] = (common["owner"]
                                   / common["owner_tenant"] * 100)
    common["ratio_owner_tenant"] = common["owner"] / common["tenant"]
    common["total_pce"] = (common["total"]
                           / pce_y.reindex(common.index) * 100)
    common["housing_pce"] = (common["housing"]
                             / pce_y.reindex(common.index) * 100)
    common["util_pce"] = (common["util"]
                          / pce_y.reindex(common.index) * 100)
    common["total_serv"] = (common["total"]
                            / serv_y.reindex(common.index) * 100)

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["owner_ownertenant"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "owner_median_pct": (round(float(seg["x"].median()), 2)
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
            "owner_median_pct": round(float(seg["owner_total"].median()), 2),
            "tenant_median_pct": round(float(seg["tenant_total"].median()), 2),
            "util_median_pct": round(float(seg["util_total"].median()), 2),
            "owner_ownertenant_median_pct": round(
                float(seg["owner_ownertenant"].median()), 2),
            "total_pce_median_pct": (round(
                float(seg["total_pce"].median()), 2)
                if seg["total_pce"].notna().any() else None),
            "ratio_median": round(float(seg["ratio_owner_tenant"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "housing_bn": round(float(common.loc[last, "housing"]), 1),
        "util_bn": round(float(common.loc[last, "util"]), 1),
        "tenant_bn": round(float(common.loc[last, "tenant"]), 1),
        "owner_bn": round(float(common.loc[last, "owner"]), 1),
        "elec_bn": round(float(common.loc[last, "elec"]), 1),
        "total_bn": round(float(common.loc[last, "total"]), 1),
        "parts_sum_bn": round(float(common.loc[last, "parts_sum"]), 1),
        "rest_housing_bn": round(float(common.loc[last, "rest_housing"]), 1),
        "rest_util_bn": round(float(common.loc[last, "rest_util"]), 1),
        "housing_total_pct": share_pct(float(common.loc[last, "housing"]),
                                       float(common.loc[last, "total"])),
        "util_total_pct": share_pct(float(common.loc[last, "util"]),
                                    float(common.loc[last, "total"])),
        "owner_total_pct": share_pct(float(common.loc[last, "owner"]),
                                     float(common.loc[last, "total"])),
        "tenant_total_pct": share_pct(float(common.loc[last, "tenant"]),
                                      float(common.loc[last, "total"])),
        "owner_housing_pct": round(float(common.loc[last, "owner_housing"]), 2),
        "tenant_housing_pct": round(float(common.loc[last, "tenant_housing"]), 2),
        "elec_util_pct": round(float(common.loc[last, "elec_util"]), 2),
        "owner_ownertenant_pct": round(
            float(common.loc[last, "owner_ownertenant"]), 2),
        "ratio_owner_tenant": round(
            float(common.loc[last, "ratio_owner_tenant"]), 3),
        "owner_percentile": pctile(common["owner_ownertenant"],
                                   float(common.loc[last,
                                                    "owner_ownertenant"])),
        "owner_max_pct": round(float(common["owner_ownertenant"].max()), 2),
        "owner_max_year": int(common["owner_ownertenant"].idxmax()),
        "owner_min_pct": round(float(common["owner_ownertenant"].min()), 2),
        "owner_min_year": int(common["owner_ownertenant"].idxmin()),
        "total_pce_pct": round(float(common.loc[last, "total_pce"]), 2),
        "housing_pce_pct": round(float(common.loc[last, "housing_pce"]), 2),
        "util_pce_pct": round(float(common.loc[last, "util_pce"]), 2),
        "total_serv_pct": round(float(common.loc[last, "total_serv"]), 2),
        "owner_yoy_pct": yoy(common["owner"]),
        "tenant_yoy_pct": yoy(common["tenant"]),
        "util_yoy_pct": yoy(common["util"]),
        "elec_yoy_pct": yoy(common["elec"]),
        "total_yoy_pct": yoy(common["total"]),
        "years": int(len(df)),
        "corr_owner_tenant": round(float(common["owner_total"].corr(
            common["tenant_total"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last,
                                                 "owner_ownertenant"])),
    }
    grid = []
    for v in (50.0, 55.0, 60.0, 65.0, 70.0, 75.0, 80.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"owner_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["owner_total", "tenant_total", "util_total"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DHSGRC1A027NBEA, DUTLRC1A027NBEA, "
                           "DTENRC1A027NBEA, DOWNRC1A027NBEA, "
                           "DELCRC1A027NBEA, DHUTRC1A027NBEA "
                           "anual; PCE, PCES, USREC; SPY anual",
                 "cutoff": cur["asof"],
                 "note": "detalle vivienda+suministros nominal "
                         "ANUAL (precio incluido, alquiler "
                         "imputado no es caja); pivote "
                         "declarado: detalle trimestral "
                         "inexistente en FRED; denominadores "
                         "PCE/PCES mensuales promediados al "
                         "año; total trimestral ya en CLV; "
                         "restos residuos calculados; buckets "
                         "rezago 1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "owner": col("owner_total"),
                   "tenant": col("tenant_total"),
                   "util": col("util_total")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred40(["DHSGRC1A027NBEA", "DUTLRC1A027NBEA",
                        "DTENRC1A027NBEA", "DOWNRC1A027NBEA",
                        "DELCRC1A027NBEA", "DHUTRC1A027NBEA",
                        "PCE", "PCES", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave40.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pcehousing_summary.json", out)
    write_js(ROOT / "docs" / "pcehousing-data.js",
             "PCEHOUSING_DATA", out)
    c = out["current"]
    print(f"Vivienda PCE anual {c['asof']}: propietario imputado "
          f"{c['owner_total_pct']}% del total "
          f"({c['owner_ownertenant_pct']}% de prop.+inq., ratio "
          f"{c['ratio_owner_tenant']}x) vs inquilino "
          f"{c['tenant_total_pct']}%, suministros "
          f"{c['util_total_pct']}% (electricidad "
          f"{c['elec_util_pct']}% de suministros); total "
          f"{c['total_pce_pct']}% del PCE; i.a. propietario "
          f"{c['owner_yoy_pct']}% inquilino {c['tenant_yoy_pct']}% "
          f"suministros {c['util_yoy_pct']}%; "
          f"forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
