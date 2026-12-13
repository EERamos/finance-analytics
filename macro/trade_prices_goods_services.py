#!/usr/bin/env python3
"""CXXXV. Precios de comercio: bienes contra servicios (BEA).

FRED serie a serie trimestral, índice encadenado 2017=100:
B020RG3Q086SBEA/B253RG3Q086SBEA/B646RG3Q086SBEA (precios de
exportación total/bienes/servicios) y B021RG3Q086SBEA/
B255RG3Q086SBEA/B656RG3Q086SBEA (importación total/bienes/
servicios), GDP/GDPC1/USREC, más SPY trimestral. La apertura
bruta ya mandó en la CXXX y los términos BLS IQ/IR (solo
mercancías) en la CIV; aquí manda si los precios de bienes y
servicios cuentan la misma historia comercial. Términos =
precio exportación / precio importación x100 por bloque.
Buckets de inflación interanual de importación de bienes
(rezago 1 trimestre) -> PIB real +4t, SPY +4t y recesión.
Uso: macro/trade_prices_goods_services.py [--refresh]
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
from common.fred_wave30 import load_fred30, SOURCE as FRED_SOURCE

BUCKETS = [("Precio imp. bienes <-5% i.a.", -np.inf, -5), ("-5–0%", -5, 0),
           ("0–5%", 0, 5), ("Precio imp. bienes >5% i.a.", 5, np.inf)]


def bucket_of(imp_goods_yoy_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= imp_goods_yoy_pct < hi or (hi == np.inf
                                            and imp_goods_yoy_pct >= lo):
            return name
    return BUCKETS[0][0]


def terms_of_trade(export_px: float, import_px: float) -> float:
    """Términos de intercambio = precio X / precio M x100."""
    return round(export_px / import_px * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    exp_t = quarterly(fred["B020RG3Q086SBEA"])
    exp_g = quarterly(fred["B253RG3Q086SBEA"])
    exp_s = quarterly(fred["B646RG3Q086SBEA"])
    imp_t = quarterly(fred["B021RG3Q086SBEA"])
    imp_g = quarterly(fred["B255RG3Q086SBEA"])
    imp_s = quarterly(fred["B656RG3Q086SBEA"])
    gdpc1 = quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    yoy = lambda s: s.pct_change(4) * 100  # noqa: E731
    exp_g_y, imp_g_y = yoy(exp_g), yoy(imp_g)
    exp_s_y, imp_s_y = yoy(exp_s), yoy(imp_s)
    exp_t_y, imp_t_y = yoy(exp_t), yoy(imp_t)
    terms_g = exp_g / imp_g * 100
    terms_s = exp_s / imp_s * 100
    terms_t = exp_t / imp_t * 100
    gap_imp = imp_g_y - imp_s_y

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": imp_g_y.shift(1), "gdp": gdp_fwd4,
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "gdp", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "imp_goods_median_pct": round(float(seg["x"].median()), 2),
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
        seg = imp_g_y[lo:hi].dropna()
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "imp_goods_median_pct": round(float(seg.median()), 2),
            "imp_goods_end_pct": round(float(seg.iloc[-1]), 2),
            "exp_goods_median_pct": round(float(exp_g_y[lo:hi].median()), 2),
            "imp_services_median_pct": round(float(imp_s_y[lo:hi].median()), 2),
            "terms_goods_end": round(float(terms_g[lo:hi].dropna().iloc[-1]), 2)})

    last = exp_t.dropna().index[-1]
    cur = {
        "asof": str(last.date()),
        "exp_goods_yoy_pct": round(float(exp_g_y.loc[last]), 2),
        "imp_goods_yoy_pct": round(float(imp_g_y.loc[last]), 2),
        "imp_goods_percentile": pctile(imp_g_y, float(imp_g_y.loc[last])),
        "exp_services_yoy_pct": round(float(exp_s_y.loc[last]), 2),
        "imp_services_yoy_pct": round(float(imp_s_y.loc[last]), 2),
        "exp_total_yoy_pct": round(float(exp_t_y.loc[last]), 2),
        "imp_total_yoy_pct": round(float(imp_t_y.loc[last]), 2),
        "gap_imp_goods_services_pp": round(float(gap_imp.loc[last]), 2),
        "terms_goods": terms_of_trade(float(exp_g.loc[last]),
                                      float(imp_g.loc[last])),
        "terms_goods_percentile": pctile(terms_g, float(terms_g.loc[last])),
        "terms_goods_max": round(float(terms_g.max()), 2),
        "terms_goods_max_date": str(terms_g.idxmax().date()),
        "terms_services": round(float(terms_s.loc[last]), 2),
        "terms_services_percentile": pctile(terms_s, float(terms_s.loc[last])),
        "terms_total": round(float(terms_t.loc[last]), 2),
        "exp_goods_index": round(float(exp_g.loc[last]), 2),
        "imp_goods_index": round(float(imp_g.loc[last]), 2),
        "exp_services_index": round(float(exp_s.loc[last]), 2),
        "imp_services_index": round(float(imp_s.loc[last]), 2),
        "quarters": int(len(df)),
        "corr_imp_goods_services_yoy": round(float(imp_g_y.corr(imp_s_y)), 3),
        "corr_exp_imp_goods_yoy": round(float(exp_g_y.corr(imp_g_y)), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(imp_g_y.loc[last])),
    }
    grid = []
    for v in (-10, -5, -2, 0, 2, 5, 8, 12):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"imp_goods_yoy_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"exp_goods": exp_g_y, "imp_goods": imp_g_y,
                          "exp_services": exp_s_y,
                          "imp_services": imp_s_y}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "B020RG3Q086SBEA, B253RG3Q086SBEA, "
                           "B646RG3Q086SBEA, B021RG3Q086SBEA, "
                           "B255RG3Q086SBEA, B656RG3Q086SBEA, "
                           "GDPC1, USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "precios BEA encadenados 2017=100 bienes "
                         "contra servicios (apertura ya en CXXX, "
                         "términos BLS IQ/IR en CIV); buckets "
                         "rezagados 1 trimestre, forward solapado, "
                         "SPY submuestra desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "exp_goods": col("exp_goods"),
                   "imp_goods": col("imp_goods"),
                   "exp_services": col("exp_services"),
                   "imp_services": col("imp_services")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    ids = ["B020RG3Q086SBEA", "B253RG3Q086SBEA", "B646RG3Q086SBEA",
           "B021RG3Q086SBEA", "B255RG3Q086SBEA", "B656RG3Q086SBEA",
           "GDPC1", "USREC"]
    fred = load_fred30(ids, refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave30.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "tradeprices_summary.json", out)
    write_js(ROOT / "docs" / "tradeprices-data.js", "TRADEPRICES_DATA", out)
    c = out["current"]
    print(f"Precios comercio al {c['asof']}: X bienes "
          f"{c['exp_goods_yoy_pct']}% i.a., M bienes "
          f"{c['imp_goods_yoy_pct']}% (p{c['imp_goods_percentile']}), "
          f"X servicios {c['exp_services_yoy_pct']}%, M servicios "
          f"{c['imp_services_yoy_pct']}%; términos bienes "
          f"{c['terms_goods']} servicios {c['terms_services']}; "
          f"forward SPY {c['corr_forward_spy']}; buckets SPY+4t "
          f"{[b['spy_fwd4_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
