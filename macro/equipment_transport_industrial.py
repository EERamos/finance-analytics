#!/usr/bin/env python3
"""CLXXII. Equipo por dentro: transporte contra industrial.

FRED serie a serie trimestral SAAR nominal (miles M):
A681RC1Q027SBEA equipo de transporte y A680RC1Q027SBEA
equipo industrial desde 1947, Y034RC1Q027SBEA equipo de
procesamiento de información, A862RC1Q027SBEA otro
equipo, Y033RC1Q027SBEA equipo total (los cuatro
componentes suman el total), GDP/GDPC1/USREC, SPY
trimestral. Equipo/IP ya en CLX, cuotas del PIB en
CXXV e IP por dentro en CLXVIII: aquí dentro del
equipo (transporte contra industrial, con información
y otro como contexto de composición). Buckets de cuota
de transporte en transporte+industrial (rezago 1
trimestre) -> PIB real +4t, SPY +4t y recesión en 4t
(solapado).
Uso: macro/equipment_transport_industrial.py [--refresh]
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
from common.fred_wave39 import load_fred39, SOURCE as FRED_SOURCE

BUCKETS = [("Transporte <40% transp.+ind.", -np.inf, 40),
           ("40–45%", 40, 45), ("45–50%", 45, 50),
           ("Transporte >50% transp.+ind.", 50, np.inf)]


def bucket_of(trans_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= trans_pct < hi or (hi == np.inf
                                    and trans_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part: float, total: float) -> float:
    """Cuota porcentual redondeada a 2 decimales."""
    return round(part / total * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    trans = quarterly(fred["A681RC1Q027SBEA"])
    ind = quarterly(fred["A680RC1Q027SBEA"])
    info = quarterly(fred["Y034RC1Q027SBEA"])
    other = quarterly(fred["A862RC1Q027SBEA"])
    equip = quarterly(fred["Y033RC1Q027SBEA"])
    gdp = quarterly(fred["GDP"])
    gdpc1 = quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    common = pd.DataFrame({"trans": trans, "ind": ind,
                           "info": info, "other": other,
                           "equip": equip, "gdp": gdp}).dropna()
    common["parts_sum"] = (common["trans"] + common["ind"]
                           + common["info"] + common["other"])
    common["trans_ind"] = common["trans"] + common["ind"]
    for c in ("trans", "ind", "info", "other"):
        common[c + "_equip"] = common[c] / common["equip"] * 100
        common[c + "_gdp"] = common[c] / common["gdp"] * 100
    common["trans_transind"] = (common["trans"]
                                / common["trans_ind"] * 100)
    common["ind_transind"] = common["ind"] / common["trans_ind"] * 100
    common["ratio_trans_ind"] = common["trans"] / common["ind"]
    common["equip_gdp"] = common["equip"] / common["gdp"] * 100

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": common["trans_transind"].shift(1),
                       "gdp": gdp_fwd4, "spy": spy_fwd4,
                       "rec": rec_fwd4}).dropna(subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "trans_median_pct": (round(float(seg["x"].median()), 2)
                                 if len(seg) else None),
            "gdp_fwd4_median_pct": (round(float(seg["gdp"].median()), 2)
                                    if seg["gdp"].notna().any() else None),
            "spy_quarters": int(seg["spy"].notna().sum()),
            "spy_fwd4_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": (round(float(seg["rec"].mean()) * 100, 1)
                                    if len(seg) else None)})

    eras = []
    for lo, hi, label in [("1947-01-01", "1969-12-31", "1947–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2019-12-31", "1990–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = common[lo:hi]
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "trans_median_pct": round(float(seg["trans_equip"].median()), 2),
            "ind_median_pct": round(float(seg["ind_equip"].median()), 2),
            "info_median_pct": round(float(seg["info_equip"].median()), 2),
            "other_median_pct": round(float(seg["other_equip"].median()), 2),
            "trans_transind_median_pct": round(
                float(seg["trans_transind"].median()), 2),
            "ratio_median": round(float(seg["ratio_trans_ind"].median()), 3)})

    last = common.index[-1]
    yoy = lambda s: round(float((s.loc[last] / s.shift(4).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last.date()),
        "trans_bn": round(float(common.loc[last, "trans"]), 1),
        "ind_bn": round(float(common.loc[last, "ind"]), 1),
        "info_bn": round(float(common.loc[last, "info"]), 1),
        "other_bn": round(float(common.loc[last, "other"]), 1),
        "equip_bn": round(float(common.loc[last, "equip"]), 1),
        "parts_sum_bn": round(float(common.loc[last, "parts_sum"]), 1),
        "trans_equip_pct": share_pct(float(common.loc[last, "trans"]),
                                     float(common.loc[last, "equip"])),
        "ind_equip_pct": share_pct(float(common.loc[last, "ind"]),
                                   float(common.loc[last, "equip"])),
        "info_equip_pct": share_pct(float(common.loc[last, "info"]),
                                    float(common.loc[last, "equip"])),
        "other_equip_pct": share_pct(float(common.loc[last, "other"]),
                                     float(common.loc[last, "equip"])),
        "trans_transind_pct": round(float(common.loc[last, "trans_transind"]), 2),
        "ind_transind_pct": round(float(common.loc[last, "ind_transind"]), 2),
        "ratio_trans_ind": round(float(common.loc[last, "ratio_trans_ind"]), 3),
        "trans_percentile": pctile(common["trans_transind"],
                                   float(common.loc[last, "trans_transind"])),
        "trans_max_pct": round(float(common["trans_transind"].max()), 2),
        "trans_max_date": str(common["trans_transind"].idxmax().date()),
        "trans_min_pct": round(float(common["trans_transind"].min()), 2),
        "trans_min_date": str(common["trans_transind"].idxmin().date()),
        "equip_gdp_pct": round(float(common.loc[last, "equip_gdp"]), 2),
        "trans_gdp_pct": round(float(common.loc[last, "trans_gdp"]), 2),
        "ind_gdp_pct": round(float(common.loc[last, "ind_gdp"]), 2),
        "info_gdp_pct": round(float(common.loc[last, "info_gdp"]), 2),
        "trans_yoy_pct": yoy(common["trans"]),
        "ind_yoy_pct": yoy(common["ind"]),
        "info_yoy_pct": yoy(common["info"]),
        "other_yoy_pct": yoy(common["other"]),
        "equip_yoy_pct": yoy(common["equip"]),
        "quarters": int(len(df)),
        "corr_trans_ind": round(float(common["trans_equip"].corr(
            common["ind_equip"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "trans_transind"])),
    }
    grid = []
    for v in (30.0, 35.0, 40.0, 45.0, 50.0, 55.0, 60.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"trans_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["trans_equip", "ind_equip", "info_equip",
                    "other_equip"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "A681RC1Q027SBEA, A680RC1Q027SBEA, "
                           "Y034RC1Q027SBEA, A862RC1Q027SBEA, "
                           "Y033RC1Q027SBEA, GDP, GDPC1, "
                           "USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "composición interna nominal del "
                         "equipo (precio incluido); los "
                         "cuatro componentes suman Y033; "
                         "equipo/IP en CLX, IP por dentro en "
                         "CLXVIII, cuotas del PIB en CXXV; "
                         "buckets rezago 1 trimestre, "
                         "forward solapado, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "trans": col("trans_equip"),
                   "ind": col("ind_equip"),
                   "info": col("info_equip"),
                   "other": col("other_equip")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred39(["A681RC1Q027SBEA", "A680RC1Q027SBEA",
                        "Y034RC1Q027SBEA", "A862RC1Q027SBEA",
                        "Y033RC1Q027SBEA", "GDP", "GDPC1", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave39.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "equipdetail_summary.json", out)
    write_js(ROOT / "docs" / "equipdetail-data.js",
             "EQUIPDETAIL_DATA", out)
    c = out["current"]
    print(f"Equipo al {c['asof']}: transporte "
          f"{c['trans_equip_pct']}% del equipo "
          f"({c['trans_transind_pct']}% de transp.+ind., ratio "
          f"{c['ratio_trans_ind']}x) vs industrial "
          f"{c['ind_equip_pct']}%, información "
          f"{c['info_equip_pct']}%, otro {c['other_equip_pct']}%; "
          f"i.a. transporte {c['trans_yoy_pct']}% industrial "
          f"{c['ind_yoy_pct']}% información {c['info_yoy_pct']}%; "
          f"forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
