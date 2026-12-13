#!/usr/bin/env python3
"""LXX. Beneficios corporativos y cuota de beneficio (margen macro).

FRED trimestral (BEA, SAAR): CP beneficios antes de impuestos con
ajustes IVA/CCAdj, CPATAX después de impuestos, GDP y GDI. Cuota
de beneficio = CPATAX/GDI (y CP/GDP como contraste; los ajustes
difieren entre CP y CPATAX, así que CP−CPATAX NO es «el impuesto»:
no se publica esa resta). No es el margen neto del S&P 500: es
toda la economía corporativa sobre el ingreso interno. Buckets de
cuota -> cambio de la cuota +4/+12 trimestres (reversión) y SPY
forward 4/12 trimestres con la cuota rezagada 1 trimestre
(publicación BEA; solapado, descriptivo, sin claim predictivo).
Uso: macro/corporate_profits.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.fred_wave11 import pctile
from common.fred_wave17 import load_fred17, SOURCE as FRED_SOURCE

BUCKETS = [("Cuota <6%", -np.inf, 6), ("6–8%", 6, 8),
           ("8–10%", 8, 10), ("Cuota >10%", 10, np.inf)]


def bucket_of(share_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= share_pct < hi or (hi == np.inf
                                    and share_pct >= lo):
            return name
    return BUCKETS[0][0]


def profit_share(profits: float, income: float) -> float:
    """Aritmética: beneficios / ingreso, en %."""
    return round(profits / income * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp()
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    cp, cpa = quarterly(fred["CP"]), quarterly(fred["CPATAX"])
    gdp, gdi = quarterly(fred["GDP"]), quarterly(fred["GDI"])
    share = (cpa / gdi * 100).dropna()          # cuota tras impuestos
    share_pre = (cp / gdp * 100).dropna()
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q.index = spy_q.index.to_period("Q").to_timestamp()
    spy_q = spy_q[spy_q.index <= share.index[-1]]

    df = pd.DataFrame({
        "share": share,
        "chg4": share.shift(-4) - share,
        "chg12": share.shift(-12) - share,
        # SPY forward desde el trimestre siguiente a conocer la cuota
        "spy_fwd4": (spy_q.shift(-5) / spy_q.shift(-1) - 1) * 100,
        "spy_fwd12": (spy_q.shift(-13) / spy_q.shift(-1) - 1) * 100,
    })
    buckets = []
    for name, lo, hi in BUCKETS:
        m = (df["share"] >= lo) & (df["share"] < hi)
        sub = df[m]
        buckets.append({
            "bucket": name, "quarters": int(m.sum()),
            "share_median_pct": round(
                float(sub["share"].median()), 2),
            "share_change_fwd4q_median_pp": round(
                float(sub["chg4"].median()), 2),
            "share_change_fwd12q_median_pp": round(
                float(sub["chg12"].median()), 2),
            "spy_quarters": int(sub["spy_fwd4"].notna().sum()),
            "spy_fwd4q_median_pct": round(
                float(sub["spy_fwd4"].median()), 2),
            "spy_fwd12q_median_pct": round(
                float(sub["spy_fwd12"].median()), 2),
            "spy_fwd4q_pct_positive": round(
                float((sub["spy_fwd4"].dropna() > 0).mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("1947-01-01", "1969-12-31", "1947–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2007-12-31", "1990–2007"),
                          ("2008-01-01", "2019-12-31", "2008–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = share[lo:hi] if hi else share[lo:]
        eras.append({"era": label,
                     "share_mean_pct": round(float(seg.mean()), 2),
                     "share_max_pct": round(float(seg.max()), 2),
                     "share_end_pct": round(float(seg.iloc[-1]), 2)})

    def at(s, date): return round(float(s.asof(pd.Timestamp(date))), 2)
    spy_df = df.dropna(subset=["spy_fwd4"])
    cur = {
        "asof": str(share.index[-1].date()),
        "cp_trn": round(float(cp.iloc[-1]) / 1000, 3),
        "cpatx_trn": round(float(cpa.iloc[-1]) / 1000, 3),
        "share_pct": round(float(share.iloc[-1]), 2),
        "share_percentile": pctile(share, float(share.iloc[-1])),
        "share_max_pct": round(float(share.max()), 2),
        "share_max_date": str(share.idxmax().date()),
        "share_median_pct": round(float(share.median()), 2),
        "share_min_pct": round(float(share.min()), 2),
        "share_min_date": str(share.idxmin().date()),
        "share_pre_gdp_pct": round(float(share_pre.iloc[-1]), 2),
        "share_pre_max_pct": round(float(share_pre.max()), 2),
        "share_1970_pct": at(share, "1970-01-01"),
        "share_2000_pct": at(share, "2000-01-01"),
        "share_2007_pct": at(share, "2007-10-01"),
        "share_2019_pct": at(share, "2019-10-01"),
        "cp_yoy_pct": round(float(cp.pct_change(4).iloc[-1]) * 100, 2),
        "cpatx_yoy_pct": round(
            float(cpa.pct_change(4).iloc[-1]) * 100, 2),
        "gdp_yoy_pct": round(
            float(gdp.pct_change(4).iloc[-1]) * 100, 2),
        "gdi_yoy_pct": round(
            float(gdi.pct_change(4).iloc[-1]) * 100, 2),
        "quarters": int(len(share)),
        "spy_quarters": int(len(spy_df)),
        "corr_share_spy_fwd4": round(
            float(spy_df["share"].corr(spy_df["spy_fwd4"])), 3),
        "corr_share_spy_fwd12": round(
            float(df.dropna(subset=["spy_fwd12"])["share"].corr(
                df.dropna(subset=["spy_fwd12"])["spy_fwd12"])), 3),
        "corr_share_change_fwd12": round(
            float(df.dropna(subset=["chg12"])["share"].corr(
                df.dropna(subset=["chg12"])["chg12"])), 3),
    }
    grid = []
    for v in (4, 6, 8, 10, 12, 14):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "share_change_fwd12q_median_pp":
                         b["share_change_fwd12q_median_pp"],
                     "spy_fwd4q_median_pct":
                         b["spy_fwd4q_median_pct"]})
    chart = pd.DataFrame({"share": share, "pre": share_pre}).dropna()
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "CP, CPATAX, GDP, GDI; SPY yfinance",
                 "cutoff": cur["asof"],
                 "note": "cuota = CPATAX/GDI (toda la economía "
                         "corporativa, no margen S&P 500); CP lleva "
                         "ajustes IVA/CCAdj y CPATAX no es su resta "
                         "fiscal; SPY forward con cuota rezagada 1T, "
                         "solapado"},
        "current": cur, "eras": eras, "buckets": buckets,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "share": [round(float(v), 2)
                             for v in chart["share"]],
                   "share_pre": [round(float(v), 2)
                                 for v in chart["pre"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred17(["CP", "CPATAX", "GDP", "GDI"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave17.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "corpprofits_summary.json", out)
    write_js(ROOT / "docs" / "corpprofits-data.js",
             "CORPPROFITS_DATA", out)
    c = out["current"]
    print(f"beneficios CP {c['cp_trn']} billones SAAR "
          f"({c['cp_yoy_pct']}% i.a.), cuota CPATAX/GDI "
          f"{c['share_pct']}% (percentil {c['share_percentile']}, "
          f"mediana {c['share_median_pct']}%) al {c['asof']}")


if __name__ == "__main__":
    main()
