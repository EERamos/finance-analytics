#!/usr/bin/env python3
"""CLXIV. Estructuras por dentro: manufactura vs comercial.

FRED serie a serie trimestral SAAR nominal (miles M):
C307RC1Q027SBEA manufactura y W001RC1Q027SBEA comercial
y salud, vivos desde 1958 verificados 2026-12-13;
B009RC1Q027SBEA estructuras total, PNFI, GDP, GDPC1/USREC,
SPY trimestral. Equipo/IP ya en CLX y cuotas del PIB en
CXXV: aquí composición interna de estructuras (manufactura,
comercial y resto como residuo calculado: energía,
minería, comunicaciones y otras) y manufactura+comercial.
Buckets de cuota comercial en manufactura+comercial
(rezago 1 trimestre) -> PIB real +4t, SPY +4t y recesión
en 4t (solapado).
Uso: macro/structures_detail.py [--refresh]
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
from common.fred_wave37 import load_fred37, SOURCE as FRED_SOURCE

BUCKETS = [("Comercial <55% manuf.+comercial", -np.inf, 55),
           ("55–65%", 55, 65), ("65–75%", 65, 75),
           ("Comercial >75% manuf.+comercial", 75, np.inf)]


def bucket_of(comm_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= comm_pct < hi or (hi == np.inf
                                 and comm_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part: float, total: float) -> float:
    """Cuota nominal interna o del PIB (%)."""
    return round(part / total * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    manuf = quarterly(fred["C307RC1Q027SBEA"])
    comm = quarterly(fred["W001RC1Q027SBEA"])
    structtot = quarterly(fred["B009RC1Q027SBEA"])
    pnfi = quarterly(fred["PNFI"])
    gdp = quarterly(fred["GDP"])
    gdpc1 = quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    common = pd.DataFrame({"manuf": manuf, "comm": comm,
                           "structtot": structtot, "pnfi": pnfi,
                           "gdp": gdp}).dropna()
    common["other"] = (common["structtot"] - common["manuf"]
                       - common["comm"])
    common["manuf_comm"] = common["manuf"] + common["comm"]
    for c in ("manuf", "comm", "other"):
        common[c + "_structtot"] = common[c] / common["structtot"] * 100
        common[c + "_gdp"] = common[c] / common["gdp"] * 100
    common["comm_manufcomm"] = common["comm"] / common["manuf_comm"] * 100
    common["manuf_manufcomm"] = (common["manuf"]
                               / common["manuf_comm"] * 100)
    common["ratio_comm_manuf"] = common["comm"] / common["manuf"]
    # primer trimestre con IP > manufo y cruce sostenido (4t seguidos)
    above = common["comm"] > common["manuf"]
    first_above = above[above].index[0] if above.any() else None
    sustained = above.rolling(4).sum() >= 4
    first_sustained = (sustained[sustained].index[0]
                       if sustained.any() else None)

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": common["comm_manufcomm"].shift(1),
                       "gdp": gdp_fwd4, "spy": spy_fwd4,
                       "rec": rec_fwd4}).dropna(subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "comm_median_pct": round(float(seg["x"].median()), 2),
            "gdp_fwd4_median_pct": round(float(seg["gdp"].median()), 2),
            "spy_quarters": int(seg["spy"].notna().sum()),
            "spy_fwd4_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": round(float(seg["rec"].mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("1958-01-01", "1969-12-31", "1958–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2019-12-31", "1990–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = common[lo:hi]
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "manuf_structtot_median_pct": round(float(seg["manuf_structtot"].median()), 2),
            "comm_structtot_median_pct": round(float(seg["comm_structtot"].median()), 2),
            "other_structtot_median_pct": round(float(seg["other_structtot"].median()), 2),
            "comm_manufcomm_median_pct": round(float(seg["comm_manufcomm"].median()), 2),
            "ratio_median": round(float(seg["ratio_comm_manuf"].median()), 3)})

    last = common.index[-1]
    yoy = lambda s: round(float((s.loc[last] / s.shift(4).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last.date()),
        "manuf_bn": round(float(common.loc[last, "manuf"]), 1),
        "comm_bn": round(float(common.loc[last, "comm"]), 1),
        "other_bn": round(float(common.loc[last, "other"]), 1),
        "structtot_bn": round(float(common.loc[last, "structtot"]), 1),
        "manuf_pnfi_pct": share_pct(float(common.loc[last, "manuf"]),
                                    float(common.loc[last, "pnfi"])),
        "comm_pnfi_pct": share_pct(float(common.loc[last, "comm"]),
                                   float(common.loc[last, "pnfi"])),
        "manuf_structtot_pct": share_pct(float(common.loc[last, "manuf"]),
                                    float(common.loc[last, "structtot"])),
        "comm_structtot_pct": share_pct(float(common.loc[last, "comm"]),
                                 float(common.loc[last, "structtot"])),
        "other_structtot_pct": share_pct(float(common.loc[last, "other"]),
                                     float(common.loc[last, "structtot"])),
        "comm_manufcomm_pct": round(float(common.loc[last, "comm_manufcomm"]), 2),
        "manuf_manufcomm_pct": round(float(common.loc[last, "manuf_manufcomm"]), 2),
        "ratio_comm_manuf": round(float(common.loc[last, "ratio_comm_manuf"]), 3),
        "manuf_gdp_pct": share_pct(float(common.loc[last, "manuf"]),
                                   float(common.loc[last, "gdp"])),
        "comm_gdp_pct": share_pct(float(common.loc[last, "comm"]),
                                float(common.loc[last, "gdp"])),
        "comm_percentile": pctile(common["comm_manufcomm"],
                                float(common.loc[last, "comm_manufcomm"])),
        "manuf_yoy_pct": yoy(common["manuf"]),
        "comm_yoy_pct": yoy(common["comm"]),
        "other_yoy_pct": yoy(common["other"]),
        "structtot_yoy_pct": yoy(common["structtot"]),
        "comm_max_pct": round(float(common["comm_manufcomm"].max()), 2),
        "comm_max_date": str(common["comm_manufcomm"].idxmax().date()),
        "comm_min_pct": round(float(common["comm_manufcomm"].min()), 2),
        "comm_min_date": str(common["comm_manufcomm"].idxmin().date()),
        "first_comm_above_manuf": (str(first_above.date())
                                 if first_above is not None else None),
        "first_sustained_cross": (str(first_sustained.date())
                                  if first_sustained is not None else None),
        "quarters": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "comm_manufcomm"])),
    }
    grid = []
    for v in (45.0, 55.0, 60.0, 65.0, 70.0, 75.0, 85.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"comm_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["manuf_structtot", "comm_structtot", "other_structtot",
                    "comm_manufcomm"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "C307RC1Q027SBEA, W001RC1Q027SBEA, "
                           "B009RC1Q027SBEA, PNFI, GDP, GDPC1, "
                           "USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "composición interna nominal de "
                         "estructuras y de manufactura+comercial "
                         "(precio incluido); resto residuo "
                         "calculado; equipo/IP en CLX, cuotas "
                         "del PIB en CXXV; buckets rezago 1 "
                         "trimestre, forward solapado, SPY "
                         "desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "manuf": col("manuf_structtot"),
                   "comm": col("comm_structtot"),
                   "other": col("other_structtot"),
                   "comm_manufcomm": col("comm_manufcomm")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred37(["C307RC1Q027SBEA", "W001RC1Q027SBEA",
                        "B009RC1Q027SBEA", "PNFI", "GDP",
                        "GDPC1", "USREC"], refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave37.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "manufcomm_summary.json", out)
    write_js(ROOT / "docs" / "manufcomm-data.js", "MANUFCOMM_DATA", out)
    c = out["current"]
    print(f"Estructuras al {c['asof']}: manufactura "
          f"{c['manuf_structtot_pct']}% de estructuras, comercial "
          f"{c['comm_structtot_pct']}%, resto {c['other_structtot_pct']}%; "
          f"comercial {c['comm_manufcomm_pct']}% de manuf.+comercial "
          f"(ratio {c['ratio_comm_manuf']}x, p{c['comm_percentile']}); "
          f"i.a. manufactura {c['manuf_yoy_pct']}% comercial "
          f"{c['comm_yoy_pct']}%; forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
