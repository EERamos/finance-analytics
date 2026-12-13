#!/usr/bin/env python3
"""CLII. Inventarios contra inversión fija: el detalle dentro de I.

FRED serie a serie trimestral (pp SAAR, BEA tabla 1.1.2):
A007RY2Q224SBEA (fija), A008RY2Q224SBEA (no residencial),
A009RY2Q224SBEA (estructuras), A011RY2Q224SBEA (residencial),
A014RY2Q224SBEA (inventarios privados), A015RY2Q224SBEA
(inventarios no agrícolas), A006RY2Q224SBEA (I total),
A191RL1Q225SBEA (PIB real %), GDPC1/USREC, SPY trimestral.
Inventarios/PIB ya en CXIV y C/I/G en CXLVIII; aquí qué parte
de I es planta/equipo/vivienda y qué parte es estantería que
revierte. A010 (equipo) muere en 2013 y A012/A013 no existen
en FRED (verificado 2026-12-13): equipo+IP = residuo calculado
no residencial menos estructuras, declarado. Buckets de
contribución de inventarios (rezago 1 trimestre) -> PIB real
+4t, SPY +4t y recesión (solapado).
Uso: macro/inventory_fixed_investment.py [--refresh]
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
from common.fred_wave34 import load_fred34, SOURCE as FRED_SOURCE

BUCKETS = [("Inventarios <−0,5 pp", -np.inf, -0.5), ("−0,5–0 pp", -0.5, 0),
           ("0–0,5 pp", 0, 0.5), ("Inventarios >0,5 pp", 0.5, np.inf)]


def bucket_of(inv_pp: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= inv_pp < hi or (hi == np.inf and inv_pp >= lo):
            return name
    return BUCKETS[0][0]


def equip_ip_pp(nonres_pp: float, structures_pp: float) -> float:
    """Equipo + propiedad intelectual: residuo calculado (pp)."""
    return round(nonres_pp - structures_pp, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    fixed = quarterly(fred["A007RY2Q224SBEA"])
    nonres = quarterly(fred["A008RY2Q224SBEA"])
    struct = quarterly(fred["A009RY2Q224SBEA"])
    resid = quarterly(fred["A011RY2Q224SBEA"])
    inv = quarterly(fred["A014RY2Q224SBEA"])
    nonfarm = quarterly(fred["A015RY2Q224SBEA"])
    total_i = quarterly(fred["A006RY2Q224SBEA"])
    gdp_g = quarterly(fred["A191RL1Q225SBEA"])
    gdpc1 = quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]
    equip = nonres - struct

    common = pd.DataFrame({"fixed": fixed, "nonres": nonres,
                           "struct": struct, "equip": equip,
                           "resid": resid, "inv": inv,
                           "nonfarm": nonfarm, "total": total_i,
                           "gdp": gdp_g}).dropna()
    err_total = (common["fixed"] + common["inv"] - common["total"]).abs()
    err_fixed = (common["nonres"] + common["resid"] - common["fixed"]).abs()

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": inv.shift(1), "gdp": gdp_fwd4,
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "gdp", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "inv_median_pp": round(float(seg["x"].median()), 2),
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
            "fixed_median_pp": round(float(seg["fixed"].median()), 2),
            "nonres_median_pp": round(float(seg["nonres"].median()), 2),
            "resid_median_pp": round(float(seg["resid"].median()), 2),
            "inv_median_pp": round(float(seg["inv"].median()), 2),
            "inv_abs_median_pp": round(float(seg["inv"].abs().median()), 2),
            "total_median_pp": round(float(seg["total"].median()), 2)})

    last = common.index[-1]
    at = lambda c: round(float(common.loc[last, c]), 2)
    cur = {
        "asof": str(last.date()),
        "fixed_pp": at("fixed"), "nonres_pp": at("nonres"),
        "struct_pp": at("struct"),
        "equip_ip_pp": equip_ip_pp(float(common.loc[last, "nonres"]),
                                   float(common.loc[last, "struct"])),
        "resid_pp": at("resid"), "inv_pp": at("inv"),
        "nonfarm_inv_pp": at("nonfarm"), "total_i_pp": at("total"),
        "gdp_pct": at("gdp"),
        "inv_percentile": pctile(inv, float(inv.loc[last])),
        "fixed_percentile": pctile(fixed, float(fixed.loc[last])),
        "fixed_median_pp": round(float(fixed.median()), 2),
        "inv_median_pp": round(float(inv.median()), 2),
        "nonres_median_pp": round(float(nonres.median()), 2),
        "resid_median_pp": round(float(resid.median()), 2),
        "equip_median_pp": round(float(equip.median()), 2),
        "struct_median_pp": round(float(struct.median()), 2),
        "inv_abs_median_pp": round(float(inv.abs().median()), 2),
        "fixed_abs_median_pp": round(float(fixed.abs().median()), 2),
        "inv_positive_pct": round(float((inv > 0).mean()) * 100, 1),
        "fixed_positive_pct": round(float((fixed > 0).mean()) * 100, 1),
        "inv_max_pp": round(float(inv.max()), 2),
        "inv_max_date": str(inv.idxmax().date()),
        "inv_min_pp": round(float(inv.min()), 2),
        "inv_min_date": str(inv.idxmin().date()),
        "identity_total_max_err_pp": round(float(err_total.max()), 2),
        "identity_fixed_max_err_pp": round(float(err_fixed.max()), 2),
        "quarters": int(len(df)),
        "corr_inv_fixed": round(float(common["inv"].corr(common["fixed"])), 3),
        "corr_inv_gdp": round(float(common["inv"].corr(common["gdp"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(inv.loc[last])),
    }
    grid = []
    for v in (-2.0, -1.0, -0.5, -0.25, 0.0, 0.25, 0.5, 1.0, 2.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"inv_pp": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["fixed", "nonres", "resid", "inv", "total"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "A007/A008/A009/A011/A014/A015/A006/"
                           "A191RY2Q224SBEA, GDPC1, USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "contribuciones pp SAAR dentro de I "
                         "(inventarios/PIB ya en CXIV, C/I/G en "
                         "CXLVIII); equipo+IP residuo calculado "
                         "(A010 muere 2013, A012/A013 no existen); "
                         "buckets rezagados 1 trimestre, forward "
                         "solapado, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "fixed": col("fixed"), "nonres": col("nonres"),
                   "resid": col("resid"), "inv": col("inv"),
                   "total": col("total")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    ids = ["A007RY2Q224SBEA", "A008RY2Q224SBEA", "A009RY2Q224SBEA",
           "A011RY2Q224SBEA", "A014RY2Q224SBEA", "A015RY2Q224SBEA",
           "A006RY2Q224SBEA", "A191RL1Q225SBEA", "GDPC1", "USREC"]
    fred = load_fred34(ids, refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave34.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "invfixed_summary.json", out)
    write_js(ROOT / "docs" / "invfixed-data.js", "INVFIXED_DATA", out)
    c = out["current"]
    print(f"I al {c['asof']}: fija {c['fixed_pp']} pp (no resid. "
          f"{c['nonres_pp']}: estructuras {c['struct_pp']} + equipo/IP "
          f"{c['equip_ip_pp']}; resid. {c['resid_pp']}) + inventarios "
          f"{c['inv_pp']} pp (p{c['inv_percentile']}) = I "
          f"{c['total_i_pp']} pp, PIB {c['gdp_pct']}% SAAR; forward "
          f"SPY {c['corr_forward_spy']}; buckets SPY+4t "
          f"{[b['spy_fwd4_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
