#!/usr/bin/env python3
"""CXLIV. Exportaciones netas: contribución al crecimiento real.

FRED serie a serie trimestral (pp SAAR, BEA tabla 1.1.2):
A019RY2Q224SBEA (contribución exportaciones netas),
A020RY2Q224SBEA (exportaciones), A021RY2Q224SBEA
(importaciones, signo BEA: importar más resta),
A191RL1Q225SBEA (PIB real % SAAR), DPCERY2Q224SBEA
(consumo), A006RY2Q224SBEA (inversión), A822RY2Q224SBEA
(gobierno), GDPC1/USREC, más SPY trimestral. Apertura ya en
CXXX, precios en CXXXV y volúmenes en CXL; aquí manda la
aritmética del PIB: cuánto suma o resta el sector exterior
al crecimiento trimestral. Bienes/servicios por separado
(B253RY/B646RY/B255RY/B656RY) no existen con ese código en
FRED (HTML de error verificado 2026-12-13): no se fingen,
solo total. Buckets de contribución neta (rezago 1
trimestre) -> PIB real +4t, SPY +4t y recesión (solapado).
Uso: macro/net_exports_contribution.py [--refresh]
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
from common.fred_wave32 import load_fred32, SOURCE as FRED_SOURCE

BUCKETS = [("Netas <-0,5 pp", -np.inf, -0.5), ("-0,5–0 pp", -0.5, 0),
           ("0–0,5 pp", 0, 0.5), ("Netas >0,5 pp", 0.5, np.inf)]


def bucket_of(net_pp: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= net_pp < hi or (hi == np.inf and net_pp >= lo):
            return name
    return BUCKETS[0][0]


def domestic_pp(gdp_pct: float, net_pp: float) -> float:
    """Crecimiento sin sector exterior: PIB menos contribución neta."""
    return round(gdp_pct - net_pp, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    net = quarterly(fred["A019RY2Q224SBEA"])
    exp = quarterly(fred["A020RY2Q224SBEA"])
    imp = quarterly(fred["A021RY2Q224SBEA"])
    gdp_g = quarterly(fred["A191RL1Q225SBEA"])
    pce = quarterly(fred["DPCERY2Q224SBEA"])
    inv = quarterly(fred["A006RY2Q224SBEA"])
    gov = quarterly(fred["A822RY2Q224SBEA"])
    gdpc1 = quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    common = pd.DataFrame({"net": net, "exp": exp, "imp": imp,
                           "gdp": gdp_g}).dropna()
    identity_err = (common["exp"] + common["imp"] - common["net"]).abs()
    sum_err = (pce + inv + gov + net - gdp_g).abs()
    net_4q = net.rolling(4).mean()
    abs_net = net.abs()

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": net.shift(1), "gdp": gdp_fwd4,
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "gdp", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "net_median_pp": round(float(seg["x"].median()), 2),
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
        seg = net[lo:hi].dropna()
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "net_median_pp": round(float(seg.median()), 2),
            "net_mean_pp": round(float(seg.mean()), 2),
            "positive_share_pct": round(float((seg > 0).mean()) * 100, 1),
            "gdp_median_pct": round(float(gdp_g[lo:hi].median()), 2),
            "abs_median_pp": round(float(seg.abs().median()), 2)})

    last = net.dropna().index[-1]
    cur = {
        "asof": str(last.date()),
        "net_pp": round(float(net.loc[last]), 2),
        "net_percentile": pctile(net, float(net.loc[last])),
        "exp_pp": round(float(exp.loc[last]), 2),
        "imp_pp": round(float(imp.loc[last]), 2),
        "gdp_pct": round(float(gdp_g.loc[last]), 2),
        "domestic_pp": domestic_pp(float(gdp_g.loc[last]),
                                   float(net.loc[last])),
        "pce_pp": round(float(pce.loc[last]), 2),
        "inv_pp": round(float(inv.loc[last]), 2),
        "gov_pp": round(float(gov.loc[last]), 2),
        "net_4q_mean_pp": round(float(net_4q.loc[last]), 2),
        "net_median_pp": round(float(net.median()), 2),
        "net_mean_pp": round(float(net.mean()), 2),
        "positive_share_pct": round(float((net > 0).mean()) * 100, 1),
        "abs_median_pp": round(float(abs_net.median()), 2),
        "net_max_pp": round(float(net.max()), 2),
        "net_max_date": str(net.idxmax().date()),
        "net_min_pp": round(float(net.min()), 2),
        "net_min_date": str(net.idxmin().date()),
        "identity_max_err_pp": round(float(identity_err.max()), 2),
        "sum_max_err_pp": round(float(sum_err.max()), 2),
        "quarters": int(len(df)),
        "corr_net_gdp": round(float(common["net"].corr(common["gdp"])), 3),
        "corr_exp_imp": round(float(common["exp"].corr(common["imp"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(net.loc[last])),
    }
    grid = []
    for v in (-2.0, -0.5, -0.25, 0.0, 0.25, 0.5, 1.0, 2.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"net_pp": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"net": net, "exp": exp,
                          "imp": imp}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "A019RY2Q224SBEA, A020RY2Q224SBEA, "
                           "A021RY2Q224SBEA, A191RL1Q225SBEA, "
                           "DPCERY2Q224SBEA, A006RY2Q224SBEA, "
                           "A822RY2Q224SBEA, GDPC1, USREC; "
                           "SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "contribución pp SAAR al PIB real "
                         "(apertura ya en CXXX, precios CXXXV, "
                         "volúmenes CXL); bienes/servicios no "
                         "existen con código RY en FRED, solo "
                         "total; buckets rezagados 1 trimestre, "
                         "forward solapado, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "net": col("net"), "exp": col("exp"),
                   "imp": col("imp")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    ids = ["A019RY2Q224SBEA", "A020RY2Q224SBEA", "A021RY2Q224SBEA",
           "A191RL1Q225SBEA", "DPCERY2Q224SBEA", "A006RY2Q224SBEA",
           "A822RY2Q224SBEA", "GDPC1", "USREC"]
    fred = load_fred32(ids, refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave32.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "netexports_summary.json", out)
    write_js(ROOT / "docs" / "netexports-data.js", "NETEXPORTS_DATA", out)
    c = out["current"]
    print(f"Exportaciones netas al {c['asof']}: {c['net_pp']} pp "
          f"(p{c['net_percentile']}, X {c['exp_pp']}, M {c['imp_pp']}) "
          f"con PIB real {c['gdp_pct']}% SAAR (doméstico "
          f"{c['domestic_pp']} pp); mediana histórica "
          f"{c['net_median_pp']} pp, positivas "
          f"{c['positive_share_pct']}%; forward SPY "
          f"{c['corr_forward_spy']}; buckets SPY+4t "
          f"{[b['spy_fwd4_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
