#!/usr/bin/env python3
"""CLXXXXI. Otros servicios PCE por dentro: educación manda poco.

FRED serie a serie nominal ANUAL NSA (miles M):
DOTSRC1A027NBEA otros servicios total, DCOMRC1A027NBEA
comunicación, DTEDRC1A027NBEA servicios de educación y
DPRSRC1A027NBEA servicios profesionales y otros, desde
1929 hasta 2025; el resto (cuidado personal/ropa,
servicios sociales y religiosos, mantenimiento del hogar,
viajes netos al extranjero y demás) es residuo calculado
total − comunicación − educación − profesionales,
declarado, no una serie FRED única. PCE/PCES mensuales
promediados al año como denominadores (declarado, desde
1959). Composición PCE en CLI y servicios en CLV: aquí
dentro de otros servicios, anual. Pivote declarado:
detalle trimestral DCOM/DTED/DPRS inexistente en
FRED (muerto, verificado serie a serie 2026-12-13);
solo el total DOTS trimestral vive. Buckets de cuota de
educación en otros servicios (rezago 1 año) -> SPY +1 año
y recesión en el año siguiente.
Uso: macro/pce_other_detail.py [--refresh]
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

BUCKETS = [("Educación <15% otros serv.", -np.inf, 15),
           ("15–18%", 15, 18), ("18–21%", 18, 21),
           ("Educación >21% otros serv.", 21, np.inf)]


def bucket_of(edu_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= edu_pct < hi or (hi == np.inf
                                  and edu_pct >= lo):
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
    total = annual(fred["DOTSRC1A027NBEA"])
    comm = annual(fred["DCOMRC1A027NBEA"])
    edu = annual(fred["DTEDRC1A027NBEA"])
    prof = annual(fred["DPRSRC1A027NBEA"])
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

    common = pd.DataFrame({"total": total, "comm": comm,
                           "edu": edu, "prof": prof}).dropna()
    common["resid"] = (common["total"] - common["comm"]
                       - common["edu"] - common["prof"])
    for c in ("comm", "edu", "prof", "resid"):
        common[c + "_share"] = common[c] / common["total"] * 100
    common["ratio_edu_comm"] = common["edu"] / common["comm"]
    common["total_pce"] = (common["total"]
                           / pce_y.reindex(common.index) * 100)
    common["edu_pce"] = (common["edu"]
                         / pce_y.reindex(common.index) * 100)
    common["total_serv"] = (common["total"]
                            / serv_y.reindex(common.index) * 100)

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["edu_share"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "edu_median_pct": (round(float(seg["x"].median()), 2)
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
            "comm_median_pct": round(float(seg["comm_share"].median()), 2),
            "edu_median_pct": round(float(seg["edu_share"].median()), 2),
            "prof_median_pct": round(float(seg["prof_share"].median()), 2),
            "resid_median_pct": round(float(seg["resid_share"].median()), 2),
            "total_pce_median_pct": (round(
                float(seg["total_pce"].median()), 2)
                if seg["total_pce"].notna().any() else None),
            "ratio_median": round(float(seg["ratio_edu_comm"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "total_bn": round(float(common.loc[last, "total"]), 1),
        "comm_bn": round(float(common.loc[last, "comm"]), 1),
        "edu_bn": round(float(common.loc[last, "edu"]), 1),
        "prof_bn": round(float(common.loc[last, "prof"]), 1),
        "resid_bn": round(float(common.loc[last, "resid"]), 1),
        "comm_share_pct": share_pct(float(common.loc[last, "comm"]),
                                    float(common.loc[last, "total"])),
        "edu_share_pct": share_pct(float(common.loc[last, "edu"]),
                                   float(common.loc[last, "total"])),
        "prof_share_pct": share_pct(float(common.loc[last, "prof"]),
                                    float(common.loc[last, "total"])),
        "resid_share_pct": round(float(common.loc[last, "resid_share"]), 2),
        "ratio_edu_comm": round(
            float(common.loc[last, "ratio_edu_comm"]), 3),
        "edu_percentile": pctile(common["edu_share"],
                                 float(common.loc[last, "edu_share"])),
        "edu_max_pct": round(float(common["edu_share"].max()), 2),
        "edu_max_year": int(common["edu_share"].idxmax()),
        "edu_min_pct": round(float(common["edu_share"].min()), 2),
        "edu_min_year": int(common["edu_share"].idxmin()),
        "total_pce_pct": round(float(common.loc[last, "total_pce"]), 2),
        "edu_pce_pct": round(float(common.loc[last, "edu_pce"]), 2),
        "total_serv_pct": round(float(common.loc[last, "total_serv"]), 2),
        "total_yoy_pct": yoy(common["total"]),
        "comm_yoy_pct": yoy(common["comm"]),
        "edu_yoy_pct": yoy(common["edu"]),
        "prof_yoy_pct": yoy(common["prof"]),
        "resid_yoy_pct": yoy(common["resid"]),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "edu_share"])),
    }
    grid = []
    for v in (12.0, 15.0, 17.0, 19.5, 21.0, 24.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"edu_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["comm_share", "edu_share", "prof_share", "resid_share"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DOTSRC1A027NBEA, DCOMRC1A027NBEA, "
                           "DTEDRC1A027NBEA, DPRSRC1A027NBEA "
                           "anual; PCE, PCES, USREC; "
                           "SPY anual",
                 "cutoff": cur["asof"],
                 "note": "otros servicios PCE nominal ANUAL "
                         "(precio incluido); pivote declarado: "
                         "detalle trimestral DCOM/DTED/DPRS "
                         "inexistente en FRED, solo total DOTS "
                         "trimestral vive; resto residuo "
                         "calculado declarado, no serie "
                         "FRED única; denominadores "
                         "PCE/PCES mensuales promediados "
                         "al año; composición en CLI y "
                         "servicios en CLV; buckets "
                         "rezago 1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "comm": col("comm_share"),
                   "edu": col("edu_share"),
                   "prof": col("prof_share"),
                   "resid": col("resid_share")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred44(["DOTSRC1A027NBEA", "DCOMRC1A027NBEA",
                        "DTEDRC1A027NBEA", "DPRSRC1A027NBEA",
                        "PCE", "PCES", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave44.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pceother_summary.json", out)
    write_js(ROOT / "docs" / "pceother-data.js",
             "PCEOTHER_DATA", out)
    c = out["current"]
    print(f"Otros servicios PCE anual {c['asof']}: educación "
          f"{c['edu_share_pct']}% del total (ratio "
          f"{c['ratio_edu_comm']}x sobre comunicación, "
          f"p{c['edu_percentile']}) vs comunicación "
          f"{c['comm_share_pct']}%, profesionales "
          f"{c['prof_share_pct']}% y resto residuo "
          f"{c['resid_share_pct']}%; total {c['total_pce_pct']}% "
          f"del PCE; i.a. educación {c['edu_yoy_pct']}% "
          f"comunicación {c['comm_yoy_pct']}% profesionales "
          f"{c['prof_yoy_pct']}%; forward SPY "
          f"{c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
