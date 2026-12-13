#!/usr/bin/env python3
"""CLXXX. IP por dentro: originals de entretenimiento directo.

FRED serie a serie trimestral SAAR nominal (miles M):
Y020RC1Q027SBEA originals de entretenimiento,
literarios y artísticos (desde 1947, directo: en
CLXVIII era residuo calculado), B985RC1Q027SBEA
software (desde 1959), Y006RC1Q027SBEA I+D,
Y001RC1Q027SBEA IP total, GDP, GDPC1/USREC, SPY
trimestral, vivos verificados 2026-12-13.
Software/I+D ya en CLXVIII y equipo/IP en CLX: aquí
originals directo y composición completa de la IP
(los tres componentes suman el total, comprobado).
Buckets de cuota de originals en IP (rezago 1
trimestre) -> PIB real +4t, SPY +4t y recesión en 4t
(solapado).
Uso: macro/ip_originals_detail.py [--refresh]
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
from common.fred_wave41 import load_fred41, SOURCE as FRED_SOURCE

BUCKETS = [("Originals <10% IP", -np.inf, 10),
           ("10–20%", 10, 20), ("20–30%", 20, 30),
           ("Originals >30% IP", 30, np.inf)]


def bucket_of(orig_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= orig_pct < hi or (hi == np.inf
                                   and orig_pct >= lo):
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
    orig = quarterly(fred["Y020RC1Q027SBEA"])
    soft = quarterly(fred["B985RC1Q027SBEA"])
    rd = quarterly(fred["Y006RC1Q027SBEA"])
    iptot = quarterly(fred["Y001RC1Q027SBEA"])
    gdp = quarterly(fred["GDP"])
    gdpc1 = quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    common = pd.DataFrame({"orig": orig, "soft": soft, "rd": rd,
                           "iptot": iptot, "gdp": gdp}).dropna()
    common["parts_sum"] = common["orig"] + common["soft"] + common["rd"]
    common["residual"] = common["iptot"] - common["parts_sum"]
    for c in ("orig", "soft", "rd"):
        common[c + "_iptot"] = common[c] / common["iptot"] * 100
        common[c + "_gdp"] = common[c] / common["gdp"] * 100
    common["ratio_orig_soft"] = common["orig"] / common["soft"]
    common["ratio_orig_rd"] = common["orig"] / common["rd"]

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": common["orig_iptot"].shift(1),
                       "gdp": gdp_fwd4, "spy": spy_fwd4,
                       "rec": rec_fwd4}).dropna(subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "orig_median_pct": (round(float(seg["x"].median()), 2)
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
            "orig_iptot_median_pct": round(float(seg["orig_iptot"].median()), 2),
            "soft_iptot_median_pct": round(float(seg["soft_iptot"].median()), 2),
            "rd_iptot_median_pct": round(float(seg["rd_iptot"].median()), 2),
            "orig_gdp_median_pct": round(float(seg["orig_gdp"].median()), 2),
            "ratio_median": round(float(seg["ratio_orig_soft"].median()), 3)})

    last = common.index[-1]
    yoy = lambda s: round(float((s.loc[last] / s.shift(4).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last.date()),
        "orig_bn": round(float(common.loc[last, "orig"]), 1),
        "soft_bn": round(float(common.loc[last, "soft"]), 1),
        "rd_bn": round(float(common.loc[last, "rd"]), 1),
        "iptot_bn": round(float(common.loc[last, "iptot"]), 1),
        "parts_sum_bn": round(float(common.loc[last, "parts_sum"]), 1),
        "residual_bn": round(float(common.loc[last, "residual"]), 3),
        "iptot_gdp_pct": share_pct(float(common.loc[last, "iptot"]),
                                   float(common.loc[last, "gdp"])),
        "orig_iptot_pct": share_pct(float(common.loc[last, "orig"]),
                                    float(common.loc[last, "iptot"])),
        "soft_iptot_pct": share_pct(float(common.loc[last, "soft"]),
                                    float(common.loc[last, "iptot"])),
        "rd_iptot_pct": share_pct(float(common.loc[last, "rd"]),
                                  float(common.loc[last, "iptot"])),
        "orig_gdp_pct": round(float(common.loc[last, "orig_gdp"]), 2),
        "soft_gdp_pct": round(float(common.loc[last, "soft_gdp"]), 2),
        "rd_gdp_pct": round(float(common.loc[last, "rd_gdp"]), 2),
        "ratio_orig_soft": round(float(common.loc[last, "ratio_orig_soft"]), 3),
        "ratio_orig_rd": round(float(common.loc[last, "ratio_orig_rd"]), 3),
        "orig_percentile": pctile(common["orig_iptot"],
                                  float(common.loc[last, "orig_iptot"])),
        "orig_yoy_pct": yoy(common["orig"]),
        "soft_yoy_pct": yoy(common["soft"]),
        "rd_yoy_pct": yoy(common["rd"]),
        "iptot_yoy_pct": yoy(common["iptot"]),
        "orig_max_pct": round(float(common["orig_iptot"].max()), 2),
        "orig_max_date": str(common["orig_iptot"].idxmax().date()),
        "orig_min_pct": round(float(common["orig_iptot"].min()), 2),
        "orig_min_date": str(common["orig_iptot"].idxmin().date()),
        "quarters": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "orig_iptot"])),
    }
    grid = []
    for v in (5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"orig_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["orig_iptot", "soft_iptot", "rd_iptot"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "Y020RC1Q027SBEA, B985RC1Q027SBEA, "
                           "Y006RC1Q027SBEA, Y001RC1Q027SBEA, "
                           "GDP, GDPC1, USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "composición interna nominal de IP "
                         "(precio incluido); originals directo "
                         "Y020 (en CLXVIII era residuo); "
                         "software/I+D en CLXVIII, equipo/IP "
                         "en CLX; buckets rezago 1 "
                         "trimestre, forward solapado, SPY "
                         "desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "orig": col("orig_iptot"),
                   "soft": col("soft_iptot"),
                   "rd": col("rd_iptot")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred41(["Y020RC1Q027SBEA", "B985RC1Q027SBEA",
                        "Y006RC1Q027SBEA", "Y001RC1Q027SBEA",
                        "GDP", "GDPC1", "USREC"], refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave41.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "iporiginals_summary.json", out)
    write_js(ROOT / "docs" / "iporiginals-data.js",
             "IPORIGINALS_DATA", out)
    c = out["current"]
    print(f"IP originals al {c['asof']}: originals "
          f"{c['orig_iptot_pct']}% de IP (p{c['orig_percentile']}, "
          f"ratio vs software {c['ratio_orig_soft']}x), software "
          f"{c['soft_iptot_pct']}%, I+D {c['rd_iptot_pct']}%; "
          f"i.a. originals {c['orig_yoy_pct']}% software "
          f"{c['soft_yoy_pct']}%; forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
