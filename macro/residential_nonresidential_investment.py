#!/usr/bin/env python3
"""CLVI. Inversión residencial contra no residencial / PIB.

FRED serie a serie trimestral SAAR nominal (miles M): PRFI
(residencial privada), PNFI (no residencial), GDP nominal,
GDPC1/USREC, SPY trimestral, desde 1947. PNFI/PIB ya en
CXXV y PRFI en CIX mezclado con GDPC1 real: aquí ambas
nominales contra GDP, cuotas del PIB y de la inversión
fija (residencial + no residencial, identidad declarada).
A011RC1Q027SBEA/A007RC1Q027SBEA devuelven error en FRED
(verificado 2026-12-13): no se fingen. Buckets de cuota
residencial/PIB (rezago 1 trimestre) -> PIB real +4t, SPY
+4t y recesión en 4t (solapado).
Uso: macro/residential_nonresidential_investment.py [--refresh]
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
from common.fred_wave35 import load_fred35, SOURCE as FRED_SOURCE

BUCKETS = [("Residencial <3,5% PIB", -np.inf, 3.5), ("3,5–4,5%", 3.5, 4.5),
           ("4,5–5,5%", 4.5, 5.5), ("Residencial >5,5% PIB", 5.5, np.inf)]


def bucket_of(resid_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= resid_pct < hi or (hi == np.inf
                                    and resid_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part: float, total: float) -> float:
    """Cuota nominal sobre el PIB o la fija (%)."""
    return round(part / total * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    resid = quarterly(fred["PRFI"])
    nonres = quarterly(fred["PNFI"])
    gdp = quarterly(fred["GDP"])
    gdpc1 = quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    common = pd.DataFrame({"resid": resid, "nonres": nonres,
                           "gdp": gdp}).dropna()
    common["fixed"] = common["resid"] + common["nonres"]
    for c in ("resid", "nonres", "fixed"):
        common[c + "_gdp"] = common[c] / common["gdp"] * 100
    common["resid_fixed"] = common["resid"] / common["fixed"] * 100
    common["ratio"] = common["nonres"] / common["resid"]

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": common["resid_gdp"].shift(1),
                       "gdp": gdp_fwd4, "spy": spy_fwd4,
                       "rec": rec_fwd4}).dropna(subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "resid_median_pct": round(float(seg["x"].median()), 2),
            "gdp_fwd4_median_pct": round(float(seg["gdp"].median()), 2),
            "spy_quarters": int(seg["spy"].notna().sum()),
            "spy_fwd4_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": round(float(seg["rec"].mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("1947-01-01", "1969-12-31", "1947–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2019-12-31", "1990–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = common[lo:hi]
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "resid_median_pct": round(float(seg["resid_gdp"].median()), 2),
            "nonres_median_pct": round(float(seg["nonres_gdp"].median()), 2),
            "fixed_median_pct": round(float(seg["fixed_gdp"].median()), 2),
            "resid_fixed_median_pct": round(float(
                seg["resid_fixed"].median()), 2)})

    last = common.index[-1]
    yoy = lambda s: round(float((s.loc[last] / s.shift(4).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last.date()),
        "resid_bn": round(float(common.loc[last, "resid"]), 1),
        "nonres_bn": round(float(common.loc[last, "nonres"]), 1),
        "gdp_bn": round(float(common.loc[last, "gdp"]), 1),
        "resid_gdp_pct": share_pct(float(common.loc[last, "resid"]),
                                   float(common.loc[last, "gdp"])),
        "nonres_gdp_pct": share_pct(float(common.loc[last, "nonres"]),
                                    float(common.loc[last, "gdp"])),
        "fixed_gdp_pct": share_pct(float(common.loc[last, "fixed"]),
                                   float(common.loc[last, "gdp"])),
        "resid_fixed_pct": share_pct(float(common.loc[last, "resid"]),
                                     float(common.loc[last, "fixed"])),
        "ratio_nonres_resid": round(float(common.loc[last, "ratio"]), 2),
        "resid_percentile": pctile(common["resid_gdp"],
                                   float(common.loc[last, "resid_gdp"])),
        "nonres_percentile": pctile(common["nonres_gdp"],
                                    float(common.loc[last, "nonres_gdp"])),
        "resid_yoy_pct": yoy(common["resid"]),
        "nonres_yoy_pct": yoy(common["nonres"]),
        "gdp_yoy_pct": yoy(common["gdp"]),
        "resid_max_pct": round(float(common["resid_gdp"].max()), 2),
        "resid_max_date": str(common["resid_gdp"].idxmax().date()),
        "resid_min_pct": round(float(common["resid_gdp"].min()), 2),
        "resid_min_date": str(common["resid_gdp"].idxmin().date()),
        "nonres_max_pct": round(float(common["nonres_gdp"].max()), 2),
        "nonres_max_date": str(common["nonres_gdp"].idxmax().date()),
        "quarters": int(len(df)),
        "corr_resid_nonres": round(float(common["resid_gdp"].corr(
            common["nonres_gdp"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "resid_gdp"])),
    }
    grid = []
    for v in (2.5, 3.5, 4.0, 4.5, 5.0, 5.5, 6.5):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"resid_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["resid_gdp", "nonres_gdp", "fixed_gdp"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "PRFI, PNFI, GDP, GDPC1, USREC; "
                           "SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "cuotas nominales del PIB (precio "
                         "incluido); fija = residencial + no "
                         "residencial; PNFI/PIB en CXXV, PRFI "
                         "en CIX; buckets rezago 1 trimestre, "
                         "forward solapado, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "resid": col("resid_gdp"),
                   "nonres": col("nonres_gdp"),
                   "fixed": col("fixed_gdp")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred35(["PRFI", "PNFI", "GDP", "GDPC1", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave35.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "residnonres_summary.json", out)
    write_js(ROOT / "docs" / "residnonres-data.js",
             "RESIDNONRES_DATA", out)
    c = out["current"]
    print(f"Inversión al {c['asof']}: residencial {c['resid_gdp_pct']}% "
          f"del PIB (p{c['resid_percentile']}) + no residencial "
          f"{c['nonres_gdp_pct']}% (p{c['nonres_percentile']}) = fija "
          f"{c['fixed_gdp_pct']}%; residencial {c['resid_fixed_pct']}% "
          f"de la fija; i.a. resid {c['resid_yoy_pct']}% no resid "
          f"{c['nonres_yoy_pct']}%; forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
