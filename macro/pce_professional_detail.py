#!/usr/bin/env python3
"""CCIII. PCE profesional y otros por dentro: legal manda.

FRED serie a serie nominal ANUAL NSA (miles M):
DPRSRC1A027NBEA profesional y otros 1929→2025 dentro
de otros servicios DOTSRC1A027NBEA; detalle
DGALRC1A027NBEA servicios legales y DPRORC1A027NBEA
contabilidad y otros servicios empresariales, ambos
1959→2025, vivos verificados 2026-12-13. El resto
(total − legal − contabilidad) es residuo calculado y
declarado, no una serie FRED única. Pivote verificado
2026-12-13: el detalle trimestral DGAL/DPRO/DPRS no
existe en FRED (devuelve HTML de error); anual
declarado. Otros servicios ya salió en CLXXXXI con
profesionales como una cuota más: aquí dentro del
rubro. PCE/PCES mensuales promediados al año como
denominadores. Buckets de cuota legal en profesional
(rezago 1 año) -> SPY +1 año y recesión al año
siguiente.
Uso: macro/pce_professional_detail.py [--refresh]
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
from common.fred_wave47 import load_fred47, SOURCE as FRED_SOURCE

BUCKETS = [("Legal <40% profesional", -np.inf, 40),
           ("40–50%", 40, 50), ("50–60%", 50, 60),
           ("Legal >60% profesional", 60, np.inf)]


def bucket_of(legal_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= legal_pct < hi or (hi == np.inf
                                    and legal_pct >= lo):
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
    prof = annual(fred["DPRSRC1A027NBEA"])
    legal = annual(fred["DGALRC1A027NBEA"])
    acct = annual(fred["DPRORC1A027NBEA"])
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

    common = pd.DataFrame({"prof": prof, "legal": legal,
                           "acct": acct, "other": other}).dropna()
    common["resid"] = common["prof"] - common["legal"] - common["acct"]
    for c in ("legal", "acct", "resid"):
        common[c + "_prof"] = common[c] / common["prof"] * 100
    common["prof_other"] = common["prof"] / common["other"] * 100
    common["prof_pce"] = (common["prof"]
                          / pce_y.reindex(common.index) * 100)
    common["legal_pce"] = (common["legal"]
                           / pce_y.reindex(common.index) * 100)
    common["ratio_legal_acct"] = common["legal"] / common["acct"]

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["legal_prof"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "legal_median_pct": (round(float(seg["x"].median()), 2)
                                 if len(seg) else None),
            "spy_years": int(seg["spy"].notna().sum()),
            "spy_fwd1_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": (round(float(seg["rec"].mean()) * 100, 1)
                                    if len(seg) else None)})

    eras = []
    for lo, hi, label in [(1959, 1969, "1959–1969"),
                          (1970, 1989, "1970–1989"),
                          (1990, 2019, "1990–2019"),
                          (2020, None, "2020–corte")]:
        seg = common.loc[lo:hi]
        eras.append({
            "era": label, "years": int(len(seg)),
            "legal_prof_median_pct": round(float(seg["legal_prof"].median()), 2),
            "acct_prof_median_pct": round(float(seg["acct_prof"].median()), 2),
            "resid_prof_median_pct": round(float(seg["resid_prof"].median()), 2),
            "prof_other_median_pct": round(float(seg["prof_other"].median()), 2),
            "prof_pce_median_pct": (round(float(seg["prof_pce"].median()), 2)
                                    if seg["prof_pce"].notna().any() else None),
            "ratio_median": round(float(seg["ratio_legal_acct"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "prof_bn": round(float(common.loc[last, "prof"]), 1),
        "legal_bn": round(float(common.loc[last, "legal"]), 1),
        "acct_bn": round(float(common.loc[last, "acct"]), 1),
        "resid_bn": round(float(common.loc[last, "resid"]), 1),
        "other_bn": round(float(common.loc[last, "other"]), 1),
        "legal_prof_pct": share_pct(float(common.loc[last, "legal"]),
                                    float(common.loc[last, "prof"])),
        "acct_prof_pct": share_pct(float(common.loc[last, "acct"]),
                                   float(common.loc[last, "prof"])),
        "resid_prof_pct": share_pct(float(common.loc[last, "resid"]),
                                    float(common.loc[last, "prof"])),
        "prof_other_pct": round(float(common.loc[last, "prof_other"]), 2),
        "prof_pce_pct": round(float(common.loc[last, "prof_pce"]), 2),
        "legal_pce_pct": round(float(common.loc[last, "legal_pce"]), 2),
        "ratio_legal_acct": round(float(common.loc[last, "ratio_legal_acct"]), 3),
        "legal_percentile": pctile(common["legal_prof"],
                                   float(common.loc[last, "legal_prof"])),
        "legal_max_pct": round(float(common["legal_prof"].max()), 2),
        "legal_max_year": int(common["legal_prof"].idxmax()),
        "legal_min_pct": round(float(common["legal_prof"].min()), 2),
        "legal_min_year": int(common["legal_prof"].idxmin()),
        "prof_yoy_pct": yoy(common["prof"]),
        "legal_yoy_pct": yoy(common["legal"]),
        "acct_yoy_pct": yoy(common["acct"]),
        "resid_yoy_pct": yoy(common["resid"]),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "legal_prof"])),
    }
    grid = []
    for v in (30.0, 40.0, 45.0, 50.0, 55.0, 65.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"legal_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["legal_prof", "acct_prof", "resid_prof", "prof_other"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DPRSRC1A027NBEA, DGALRC1A027NBEA, "
                           "DPRORC1A027NBEA, DOTSRC1A027NBEA "
                           "anual; PCE, PCES, USREC; SPY anual",
                 "cutoff": cur["asof"],
                 "note": "PCE profesional y otros nominal ANUAL "
                         "(precio incluido); pivote declarado: "
                         "detalle trimestral DGAL/DPRO/DPRS "
                         "inexistente en FRED, anual desde "
                         "1959 para el detalle; resto residuo "
                         "calculado total-legal-contabilidad, "
                         "declarado; otros servicios en "
                         "CLXXXXI; denominadores PCE/PCES "
                         "mensuales promediados al año; "
                         "buckets rezago 1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "legal": col("legal_prof"),
                   "acct": col("acct_prof"),
                   "resid": col("resid_prof"),
                   "profother": col("prof_other")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred47(["DPRSRC1A027NBEA", "DGALRC1A027NBEA",
                        "DPRORC1A027NBEA", "DOTSRC1A027NBEA",
                        "PCE", "PCES", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave47.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pceprof_summary.json", out)
    write_js(ROOT / "docs" / "pceprof-data.js",
             "PCEPROF_DATA", out)
    c = out["current"]
    print(f"PCE profesional anual {c['asof']}: "
          f"{c['prof_bn']} miles M, legal {c['legal_prof_pct']}% "
          f"(p{c['legal_percentile']}), contabilidad "
          f"{c['acct_prof_pct']}%, resto {c['resid_prof_pct']}%; "
          f"{c['prof_other_pct']}% de otros servicios y "
          f"{c['prof_pce_pct']}% del PCE; forward SPY "
          f"{c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
