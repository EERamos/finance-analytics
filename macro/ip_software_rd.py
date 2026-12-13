#!/usr/bin/env python3
"""CLXVIII. IP por dentro: software contra I+D.

FRED serie a serie trimestral SAAR nominal (miles M):
B985RC1Q027SBEA software (desde 1959) y
Y006RC1Q027SBEA investigación y desarrollo (desde
1947), vivos verificados 2026-12-13;
Y001RC1Q027SBEA IP total, GDP, GDPC1/USREC, SPY
trimestral. Equipo/IP ya en CLX y cuotas del PIB en
CXXV: aquí composición interna de la IP (software,
I+D y resto originals de entretenimiento/literarios
como residuo calculado) y software+I+D. Buckets de
cuota I+D en software+I+D (rezago 1 trimestre) ->
PIB real +4t, SPY +4t y recesión en 4t (solapado).
Uso: macro/ip_software_rd.py [--refresh]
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
from common.fred_wave38 import load_fred38, SOURCE as FRED_SOURCE

BUCKETS = [("I+D <40% software+I+D", -np.inf, 40),
           ("40–50%", 40, 50), ("50–60%", 50, 60),
           ("I+D >60% software+I+D", 60, np.inf)]


def bucket_of(rd_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= rd_pct < hi or (hi == np.inf
                                 and rd_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part: float, total: float) -> float:
    """CLXVIII. IP por dentro: software contra I+D.

FRED serie a serie trimestral SAAR nominal (miles M):
B985RC1Q027SBEA software (desde 1959) y
Y006RC1Q027SBEA investigación y desarrollo (desde
1947), vivos verificados 2026-12-13;
Y001RC1Q027SBEA IP total, GDP, GDPC1/USREC, SPY
trimestral. Equipo/IP ya en CLX y cuotas del PIB en
CXXV: aquí composición interna de la IP (software,
I+D y resto originals de entretenimiento/literarios
como residuo calculado) y software+I+D. Buckets de
cuota I+D en software+I+D (rezago 1 trimestre) ->
PIB real +4t, SPY +4t y recesión en 4t (solapado).
Uso: macro/ip_software_rd.py [--refresh]
"""
    return round(part / total * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    soft = quarterly(fred["B985RC1Q027SBEA"])
    rd = quarterly(fred["Y006RC1Q027SBEA"])
    iptot = quarterly(fred["Y001RC1Q027SBEA"])
    gdp = quarterly(fred["GDP"])
    gdpc1 = quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    common = pd.DataFrame({"soft": soft, "rd": rd,
                           "iptot": iptot,
                           "gdp": gdp}).dropna()
    common["orig"] = (common["iptot"] - common["soft"]
                       - common["rd"])
    common["soft_rd"] = common["soft"] + common["rd"]
    for c in ("soft", "rd", "orig"):
        common[c + "_iptot"] = common[c] / common["iptot"] * 100
        common[c + "_gdp"] = common[c] / common["gdp"] * 100
    common["rd_softrd"] = common["rd"] / common["soft_rd"] * 100
    common["soft_softrd"] = (common["soft"]
                               / common["soft_rd"] * 100)
    common["ratio_rd_soft"] = common["rd"] / common["soft"]
    # primer trimestre con I+D > software y cruce sostenido (4t seguidos)
    above = common["rd"] > common["soft"]
    first_above = above[above].index[0] if above.any() else None
    sustained = above.rolling(4).sum() >= 4
    first_sustained = (sustained[sustained].index[0]
                       if sustained.any() else None)

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": common["rd_softrd"].shift(1),
                       "gdp": gdp_fwd4, "spy": spy_fwd4,
                       "rec": rec_fwd4}).dropna(subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "rd_median_pct": (round(float(seg["x"].median()), 2)
                                    if len(seg) else None),
            "gdp_fwd4_median_pct": (round(float(seg["gdp"].median()), 2)
                                    if len(seg) else None),
            "spy_quarters": int(seg["spy"].notna().sum()),
            "spy_fwd4_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": (round(float(seg["rec"].mean()) * 100, 1)
                                    if len(seg) else None)})

    eras = []
    for lo, hi, label in [("1959-01-01", "1969-12-31", "1959–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2019-12-31", "1990–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = common[lo:hi]
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "soft_iptot_median_pct": round(float(seg["soft_iptot"].median()), 2),
            "rd_iptot_median_pct": round(float(seg["rd_iptot"].median()), 2),
            "orig_iptot_median_pct": round(float(seg["orig_iptot"].median()), 2),
            "rd_softrd_median_pct": round(float(seg["rd_softrd"].median()), 2),
            "ratio_median": round(float(seg["ratio_rd_soft"].median()), 3)})

    last = common.index[-1]
    yoy = lambda s: round(float((s.loc[last] / s.shift(4).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last.date()),
        "soft_bn": round(float(common.loc[last, "soft"]), 1),
        "rd_bn": round(float(common.loc[last, "rd"]), 1),
        "orig_bn": round(float(common.loc[last, "orig"]), 1),
        "iptot_bn": round(float(common.loc[last, "iptot"]), 1),
        "iptot_gdp_pct": share_pct(float(common.loc[last, "iptot"]),
                                    float(common.loc[last, "gdp"])),
        "orig_gdp_pct": share_pct(float(common.loc[last, "orig"]),
                                   float(common.loc[last, "gdp"])),
        "soft_iptot_pct": share_pct(float(common.loc[last, "soft"]),
                                    float(common.loc[last, "iptot"])),
        "rd_iptot_pct": share_pct(float(common.loc[last, "rd"]),
                                 float(common.loc[last, "iptot"])),
        "orig_iptot_pct": share_pct(float(common.loc[last, "orig"]),
                                     float(common.loc[last, "iptot"])),
        "rd_softrd_pct": round(float(common.loc[last, "rd_softrd"]), 2),
        "soft_softrd_pct": round(float(common.loc[last, "soft_softrd"]), 2),
        "ratio_rd_soft": round(float(common.loc[last, "ratio_rd_soft"]), 3),
        "soft_gdp_pct": share_pct(float(common.loc[last, "soft"]),
                                   float(common.loc[last, "gdp"])),
        "rd_gdp_pct": share_pct(float(common.loc[last, "rd"]),
                                float(common.loc[last, "gdp"])),
        "rd_percentile": pctile(common["rd_softrd"],
                                float(common.loc[last, "rd_softrd"])),
        "soft_yoy_pct": yoy(common["soft"]),
        "rd_yoy_pct": yoy(common["rd"]),
        "orig_yoy_pct": yoy(common["orig"]),
        "iptot_yoy_pct": yoy(common["iptot"]),
        "rd_max_pct": round(float(common["rd_softrd"].max()), 2),
        "rd_max_date": str(common["rd_softrd"].idxmax().date()),
        "rd_min_pct": round(float(common["rd_softrd"].min()), 2),
        "rd_min_date": str(common["rd_softrd"].idxmin().date()),
        "first_rd_above_soft": (str(first_above.date())
                                 if first_above is not None else None),
        "first_sustained_cross": (str(first_sustained.date())
                                  if first_sustained is not None else None),
        "quarters": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "rd_softrd"])),
    }
    grid = []
    for v in (30.0, 40.0, 45.0, 50.0, 55.0, 60.0, 70.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"rd_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["soft_iptot", "rd_iptot", "orig_iptot",
                    "rd_softrd"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "B985RC1Q027SBEA, Y006RC1Q027SBEA, "
                           "Y001RC1Q027SBEA, GDP, GDPC1, "
                           "USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "composición interna nominal de IP "
                         "y de software+I+D (precio incluido); "
                         "resto originals residuo calculado; "
                         "equipo/IP en CLX, cuotas del PIB en "
                         "CXXV; buckets rezago 1 "
                         "trimestre, forward solapado, SPY "
                         "desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "soft": col("soft_iptot"),
                   "rd": col("rd_iptot"),
                   "orig": col("orig_iptot"),
                   "rd_softrd": col("rd_softrd")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred38(["B985RC1Q027SBEA", "Y006RC1Q027SBEA",
                        "Y001RC1Q027SBEA", "GDP",
                        "GDPC1", "USREC"], refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave38.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "ipdetail_summary.json", out)
    write_js(ROOT / "docs" / "ipdetail-data.js", "IPDETAIL_DATA", out)
    c = out["current"]
    print(f"IP al {c['asof']}: software "
          f"{c['soft_iptot_pct']}% de IP, I+D "
          f"{c['rd_iptot_pct']}%, resto {c['orig_iptot_pct']}%; "
          f"I+D {c['rd_softrd_pct']}% de software+I+D "
          f"(ratio {c['ratio_rd_soft']}x, p{c['rd_percentile']}); "
          f"i.a. software {c['soft_yoy_pct']}% I+D "
          f"{c['rd_yoy_pct']}%; forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
