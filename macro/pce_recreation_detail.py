#!/usr/bin/env python3
"""CLXXXIII. Recreación PCE por dentro: bienes contra servicios.

FRED serie a serie trimestral SAAR nominal (miles M):
DREQRC1Q027SBEA bienes recreativos y vehículos
(duraderos) y DRCARC1Q027SBEA servicios de recreación,
desde 1959 hasta 2026-07-01, vivos verificados
2026-12-13; PCE/PCEDG/PCES (PCED muerto en FRED, verificado 2026-12-13) mensuales promediados al
trimestre como denominadores (declarado), GDP/GDPC1/
USREC, SPY trimestral. Servicios como cuota del PCE
ya en CLXIII y composición PCE en CLI: aquí
bienes+servicios = recreación total calculada
(declarado, no es una serie FRED única) y su
composición interna bienes contra servicios.
Buckets de cuota de bienes en recreación total
(rezago 1 trimestre) -> PIB real +4t, SPY +4t y
recesión en 4t (solapado).
Uso: macro/pce_recreation_detail.py [--refresh]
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
from common.fred_wave42 import load_fred42, SOURCE as FRED_SOURCE

BUCKETS = [("Bienes <42% recreación", -np.inf, 42),
           ("42–47%", 42, 47), ("47–52%", 47, 52),
           ("Bienes >52% recreación", 52, np.inf)]


def bucket_of(goods_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= goods_pct < hi or (hi == np.inf
                                    and goods_pct >= lo):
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
    goods = quarterly(fred["DREQRC1Q027SBEA"])
    serv = quarterly(fred["DRCARC1Q027SBEA"])
    gdp = quarterly(fred["GDP"])
    gdpc1 = quarterly(fred["GDPC1"])
    pce_m = monthly(fred["PCE"])
    pce_q = pce_m.resample("QE").mean()
    dur_q = monthly(fred["PCEDG"]).resample("QE").mean()
    serv_q = monthly(fred["PCES"]).resample("QE").mean()
    counts = pce_m.resample("QE").count()
    ok = counts >= 3
    pce_q, dur_q, serv_q = pce_q[ok], dur_q[ok], serv_q[ok]
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    common = pd.DataFrame({"goods": goods, "serv": serv,
                           "gdp": gdp}).dropna()
    common["total"] = common["goods"] + common["serv"]
    for c in ("goods", "serv"):
        common[c + "_total"] = common[c] / common["total"] * 100
    common["ratio_goods_serv"] = common["goods"] / common["serv"]
    common["total_pce"] = (common["total"]
                           / pce_q.reindex(common.index) * 100)
    common["goods_pce"] = (common["goods"]
                           / pce_q.reindex(common.index) * 100)
    common["serv_pce"] = (common["serv"]
                          / pce_q.reindex(common.index) * 100)
    common["goods_dur"] = (common["goods"]
                           / dur_q.reindex(common.index) * 100)
    common["serv_serv"] = (common["serv"]
                           / serv_q.reindex(common.index) * 100)
    common["total_gdp"] = common["total"] / common["gdp"] * 100

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": common["goods_total"].shift(1),
                       "gdp": gdp_fwd4, "spy": spy_fwd4,
                       "rec": rec_fwd4}).dropna(subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "goods_median_pct": (round(float(seg["x"].median()), 2)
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
            "goods_median_pct": round(float(seg["goods_total"].median()), 2),
            "serv_median_pct": round(float(seg["serv_total"].median()), 2),
            "total_pce_median_pct": round(float(seg["total_pce"].median()), 2),
            "goods_dur_median_pct": round(float(seg["goods_dur"].median()), 2),
            "ratio_median": round(float(seg["ratio_goods_serv"].median()), 3)})

    last = common.index[-1]
    yoy = lambda s: round(float((s.loc[last] / s.shift(4).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last.date()),
        "goods_bn": round(float(common.loc[last, "goods"]), 1),
        "serv_bn": round(float(common.loc[last, "serv"]), 1),
        "total_bn": round(float(common.loc[last, "total"]), 1),
        "goods_total_pct": share_pct(float(common.loc[last, "goods"]),
                                     float(common.loc[last, "total"])),
        "serv_total_pct": share_pct(float(common.loc[last, "serv"]),
                                    float(common.loc[last, "total"])),
        "ratio_goods_serv": round(float(common.loc[last, "ratio_goods_serv"]), 3),
        "goods_percentile": pctile(common["goods_total"],
                                   float(common.loc[last, "goods_total"])),
        "goods_max_pct": round(float(common["goods_total"].max()), 2),
        "goods_max_date": str(common["goods_total"].idxmax().date()),
        "goods_min_pct": round(float(common["goods_total"].min()), 2),
        "goods_min_date": str(common["goods_total"].idxmin().date()),
        "total_pce_pct": round(float(common.loc[last, "total_pce"]), 2),
        "goods_pce_pct": round(float(common.loc[last, "goods_pce"]), 2),
        "serv_pce_pct": round(float(common.loc[last, "serv_pce"]), 2),
        "goods_dur_pct": round(float(common.loc[last, "goods_dur"]), 2),
        "serv_serv_pct": round(float(common.loc[last, "serv_serv"]), 2),
        "total_gdp_pct": round(float(common.loc[last, "total_gdp"]), 2),
        "goods_yoy_pct": yoy(common["goods"]),
        "serv_yoy_pct": yoy(common["serv"]),
        "total_yoy_pct": yoy(common["total"]),
        "quarters": int(len(df)),
        "corr_goods_serv": round(float(common["goods_total"].corr(
            common["serv_total"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "goods_total"])),
    }
    grid = []
    for v in (38.0, 42.0, 45.0, 47.0, 50.0, 52.0, 56.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"goods_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["goods_total", "serv_total", "total_pce"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DREQRC1Q027SBEA, DRCARC1Q027SBEA, "
                           "PCE, PCEDG, PCES, GDP, GDPC1, "
                           "USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "recreación nominal trimestral "
                         "(precio incluido); total = "
                         "bienes+servicios calculado "
                         "declarado; servicios/PCE ya en "
                         "CLXIII, composición en CLI; "
                         "denominadores mensuales "
                         "promediados al trimestre; "
                         "buckets rezago 1 trimestre, "
                         "forward solapado, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "goods": col("goods_total"),
                   "serv": col("serv_total"),
                   "totalpce": col("total_pce")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred42(["DREQRC1Q027SBEA", "DRCARC1Q027SBEA",
                        "PCE", "PCEDG", "PCES", "GDP", "GDPC1",
                        "USREC"], refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave42.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pcerecgoods_summary.json", out)
    write_js(ROOT / "docs" / "pcerecgoods-data.js",
             "PCERECGOODS_DATA", out)
    c = out["current"]
    print(f"Recreación PCE al {c['asof']}: bienes "
          f"{c['goods_total_pct']}% del total calculado "
          f"(ratio {c['ratio_goods_serv']}x, "
          f"p{c['goods_percentile']}) vs servicios "
          f"{c['serv_total_pct']}%; total {c['total_pce_pct']}% "
          f"del PCE; i.a. bienes {c['goods_yoy_pct']}% "
          f"servicios {c['serv_yoy_pct']}%; "
          f"forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
