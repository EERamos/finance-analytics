#!/usr/bin/env python3
"""CXLVIII. Contribuciones domésticas C/I/G al crecimiento real.

FRED serie a serie trimestral (pp SAAR, BEA tabla 1.1.2):
DPCERY2Q224SBEA (consumo C), A006RY2Q224SBEA (inversión I),
A822RY2Q224SBEA (gobierno G), A019RY2Q224SBEA (exportaciones
netas, ya en CXLIV, aquí solo identidad), A191RL1Q225SBEA
(PIB real % SAAR), GDPC1/USREC, más SPY trimestral. Netas ya
en CXLIV y apertura en CXXX; aquí manda el motor doméstico:
cuánto del crecimiento trimestral ponen hogares, inversión
y gobierno, y con qué frecuencia manda cada uno. Buckets de
contribución doméstica C+I+G (rezago 1 trimestre) -> PIB
real +4t, SPY +4t y recesión (solapado).
Uso: macro/domestic_contributions_gdp.py [--refresh]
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
from common.fred_wave33 import load_fred33, SOURCE as FRED_SOURCE

BUCKETS = [("Doméstico <0 pp", -np.inf, 0), ("0–2 pp", 0, 2),
           ("2–3,5 pp", 2, 3.5), ("Doméstico >3,5 pp", 3.5, np.inf)]


def bucket_of(domestic_pp: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= domestic_pp < hi or (hi == np.inf
                                      and domestic_pp >= lo):
            return name
    return BUCKETS[0][0]


def domestic_pp(pce_pp: float, inv_pp: float, gov_pp: float) -> float:
    """Motor doméstico: consumo + inversión + gobierno (pp SAAR)."""
    return round(pce_pp + inv_pp + gov_pp, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    pce = quarterly(fred["DPCERY2Q224SBEA"])
    inv = quarterly(fred["A006RY2Q224SBEA"])
    gov = quarterly(fred["A822RY2Q224SBEA"])
    net = quarterly(fred["A019RY2Q224SBEA"])
    gdp_g = quarterly(fred["A191RL1Q225SBEA"])
    gdpc1 = quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    dom = pce + inv + gov
    common = pd.DataFrame({"pce": pce, "inv": inv, "gov": gov,
                           "net": net, "gdp": gdp_g, "dom": dom}).dropna()
    identity_err = (common["dom"] + common["net"]
                    - common["gdp"]).abs()
    largest = common[["pce", "inv", "gov"]].idxmax(axis=1)

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": dom.shift(1), "gdp": gdp_fwd4,
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "gdp", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "domestic_median_pp": round(float(seg["x"].median()), 2),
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
            "pce_median_pp": round(float(seg["pce"].median()), 2),
            "inv_median_pp": round(float(seg["inv"].median()), 2),
            "gov_median_pp": round(float(seg["gov"].median()), 2),
            "domestic_median_pp": round(float(seg["dom"].median()), 2),
            "gdp_median_pct": round(float(seg["gdp"].median()), 2)})

    last = dom.dropna().index[-1]
    cur = {
        "asof": str(last.date()),
        "pce_pp": round(float(pce.loc[last]), 2),
        "inv_pp": round(float(inv.loc[last]), 2),
        "gov_pp": round(float(gov.loc[last]), 2),
        "domestic_pp": domestic_pp(float(pce.loc[last]),
                                   float(inv.loc[last]),
                                   float(gov.loc[last])),
        "domestic_percentile": pctile(dom, float(dom.loc[last])),
        "net_pp": round(float(net.loc[last]), 2),
        "gdp_pct": round(float(gdp_g.loc[last]), 2),
        "pce_median_pp": round(float(pce.median()), 2),
        "inv_median_pp": round(float(inv.median()), 2),
        "gov_median_pp": round(float(gov.median()), 2),
        "domestic_median_pp": round(float(dom.median()), 2),
        "pce_mean_pp": round(float(pce.mean()), 2),
        "inv_mean_pp": round(float(inv.mean()), 2),
        "gov_mean_pp": round(float(gov.mean()), 2),
        "pce_positive_pct": round(float((pce > 0).mean()) * 100, 1),
        "inv_positive_pct": round(float((inv > 0).mean()) * 100, 1),
        "gov_positive_pct": round(float((gov > 0).mean()) * 100, 1),
        "pce_largest_pct": round(float((largest == "pce").mean()) * 100, 1),
        "inv_largest_pct": round(float((largest == "inv").mean()) * 100, 1),
        "gov_largest_pct": round(float((largest == "gov").mean()) * 100, 1),
        "inv_abs_median_pp": round(float(inv.abs().median()), 2),
        "pce_abs_median_pp": round(float(pce.abs().median()), 2),
        "domestic_max_pp": round(float(dom.max()), 2),
        "domestic_max_date": str(dom.idxmax().date()),
        "domestic_min_pp": round(float(dom.min()), 2),
        "domestic_min_date": str(dom.idxmin().date()),
        "identity_max_err_pp": round(float(identity_err.max()), 2),
        "quarters": int(len(df)),
        "corr_domestic_gdp": round(float(common["dom"].corr(common["gdp"])), 3),
        "corr_pce_inv": round(float(common["pce"].corr(common["inv"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(dom.loc[last])),
    }
    grid = []
    for v in (-2.0, 0.0, 1.0, 2.0, 2.75, 3.5, 4.5, 6.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"domestic_pp": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"pce": pce, "inv": inv,
                          "gov": gov, "domestic": dom}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DPCERY2Q224SBEA, A006RY2Q224SBEA, "
                           "A822RY2Q224SBEA, A019RY2Q224SBEA, "
                           "A191RL1Q225SBEA, GDPC1, USREC; "
                           "SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "contribuciones domésticas pp SAAR al "
                         "PIB real (netas ya en CXLIV, apertura "
                         "CXXX); identidad C+I+G+netas=PIB; "
                         "buckets rezagados 1 trimestre, forward "
                         "solapado, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "pce": col("pce"), "inv": col("inv"),
                   "gov": col("gov"), "domestic": col("domestic")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    ids = ["DPCERY2Q224SBEA", "A006RY2Q224SBEA", "A822RY2Q224SBEA",
           "A019RY2Q224SBEA", "A191RL1Q225SBEA", "GDPC1", "USREC"]
    fred = load_fred33(ids, refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave33.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "domestic_summary.json", out)
    write_js(ROOT / "docs" / "domestic-data.js", "DOMESTIC_DATA", out)
    c = out["current"]
    print(f"Doméstico al {c['asof']}: C {c['pce_pp']} + I {c['inv_pp']} "
          f"+ G {c['gov_pp']} = {c['domestic_pp']} pp "
          f"(p{c['domestic_percentile']}), netas {c['net_pp']} pp, "
          f"PIB real {c['gdp_pct']}% SAAR; medianas C/I/G "
          f"{c['pce_median_pp']}/{c['inv_median_pp']}/"
          f"{c['gov_median_pp']} pp; forward SPY "
          f"{c['corr_forward_spy']}; buckets SPY+4t "
          f"{[b['spy_fwd4_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
