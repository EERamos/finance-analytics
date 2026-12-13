#!/usr/bin/env python3
"""CXXIV. Margen corporativo no financiero sobre valor añadido.

FRED serie a serie trimestral SAAR desde 1947: A455RC1Q027SBEA
(valor añadido bruto no financiero), A463RC1Q027SBEA
(beneficios antes de impuestos con IVA/CCAdj),
W328RC1Q027SBEA (tras impuestos), A460RC1Q027SBEA
(compensación), B465RC1Q027SBEA (impuestos),
B467RC1Q027SBEA (dividendos netos), A466RD3Q052SBEA
(beneficio por unidad real), A454RC1Q027SBEA (VA financiero),
CPATAX/GDI solo contraste y GDPC1/USREC, más SPY trimestral.
La cuota de beneficio CPATAX/GDI ya mandó en la LXX (ola 17);
aquí el denominador es el valor añadido no financiero:
margen tras/antes de impuestos, cuota salarial dentro del VA,
tipo efectivo y payout. No es margen S&P 500 ni ventas.
Buckets de margen (rezago 1 trimestre) -> PIB real +4t,
SPY +4t y recesión (solapado).
Uso: macro/corporate_margin_valueadded.py [--refresh]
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
from common.fred_wave28 import load_fred28, SOURCE as FRED_SOURCE

BUCKETS = [("Margen <8%", -np.inf, 8), ("8–11%", 8, 11),
           ("11–13%", 11, 13), ("Margen >13%", 13, np.inf)]


def bucket_of(margin_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= margin_pct < hi or (hi == np.inf
                                     and margin_pct >= lo):
            return name
    return BUCKETS[0][0]


def margin_pct(profit_busd: float, value_added_busd: float) -> float:
    """Margen = beneficio / valor añadido bruto (%)."""
    return round(profit_busd / value_added_busd * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    va = quarterly(fred["A455RC1Q027SBEA"])
    pre = quarterly(fred["A463RC1Q027SBEA"])
    after = quarterly(fred["W328RC1Q027SBEA"])
    comp = quarterly(fred["A460RC1Q027SBEA"])
    tax = quarterly(fred["B465RC1Q027SBEA"])
    div = quarterly(fred["B467RC1Q027SBEA"])
    unit = quarterly(fred["A466RD3Q052SBEA"])
    va_fin = quarterly(fred["A454RC1Q027SBEA"])
    cpatx, gdi = quarterly(fred["CPATAX"]), quarterly(fred["GDI"])
    gdpc1 = quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    margin_after = after / va * 100
    margin_pre = pre / va * 100
    comp_share = comp / va * 100
    tax_rate = tax / pre * 100
    payout = div / after * 100
    fin_share = va_fin / (va_fin + va) * 100
    share_gdi = cpatx / gdi * 100
    after_yoy = after.pct_change(4) * 100
    va_yoy = va.pct_change(4) * 100

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": margin_after.shift(1), "gdp": gdp_fwd4,
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "gdp", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "margin_median_pct": round(float(seg["x"].median()), 2),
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
        seg = margin_after[lo:hi].dropna()
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "margin_median_pct": round(float(seg.median()), 2),
            "margin_end_pct": round(float(seg.iloc[-1]), 2),
            "comp_median_pct": round(float(comp_share[lo:hi].median()), 2),
            "tax_median_pct": round(float(tax_rate[lo:hi].median()), 2),
            "payout_median_pct": round(float(payout[lo:hi].median()), 2)})

    last = va.dropna().index[-1]
    cur = {
        "asof": str(last.date()),
        "va_busd": round(float(va.loc[last]), 1),
        "margin_after_pct": margin_pct(float(after.loc[last]),
                                       float(va.loc[last])),
        "margin_percentile": pctile(margin_after,
                                    float(margin_after.loc[last])),
        "margin_max_pct": round(float(margin_after.max()), 2),
        "margin_max_date": str(margin_after.idxmax().date()),
        "margin_min_pct": round(float(margin_after.min()), 2),
        "margin_min_date": str(margin_after.idxmin().date()),
        "margin_median_pct": round(float(margin_after.median()), 2),
        "margin_pre_pct": round(float(margin_pre.loc[last]), 2),
        "comp_share_pct": round(float(comp_share.loc[last]), 2),
        "tax_rate_pct": round(float(tax_rate.loc[last]), 2),
        "payout_pct": round(float(payout.loc[last]), 2),
        "retained_pct": round(100 - float(payout.loc[last]), 2),
        "unit_profit": round(float(unit.loc[last]), 3),
        "fin_share_pct": round(float(fin_share.loc[last]), 2),
        "share_gdi_pct": round(float(share_gdi.loc[last]), 2),
        "after_yoy_pct": round(float(after_yoy.loc[last]), 2),
        "va_yoy_pct": round(float(va_yoy.loc[last]), 2),
        "quarters": int(len(df)),
        "corr_margin_comp": round(float(
            margin_after.corr(comp_share)), 3),
        "corr_margin_after_yoy": round(float(
            margin_after.corr(after_yoy)), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(margin_after.loc[last])),
    }
    grid = []
    for v in (5, 8, 9.5, 11, 12, 13, 15, 17):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"margin_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"margin": margin_after, "pre": margin_pre,
                          "comp": comp_share}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "A455RC1Q027SBEA, A463RC1Q027SBEA, "
                           "W328RC1Q027SBEA, A460RC1Q027SBEA, "
                           "B465RC1Q027SBEA, B467RC1Q027SBEA, "
                           "A466RD3Q052SBEA, A454RC1Q027SBEA, "
                           "CPATAX, GDI, GDPC1, USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "margen = beneficio no financiero / valor "
                         "añadido bruto no financiero (distinto de "
                         "la cuota CPATAX/GDI de la LXX, ola 17, y "
                         "del margen sobre ventas del S&P 500); "
                         "buckets rezagados 1 trimestre, forward "
                         "solapado, SPY submuestra desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "margin": col("margin"), "pre": col("pre"),
                   "comp": col("comp")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    ids = ["A455RC1Q027SBEA", "A463RC1Q027SBEA", "W328RC1Q027SBEA",
           "A460RC1Q027SBEA", "B465RC1Q027SBEA", "B467RC1Q027SBEA",
           "A466RD3Q052SBEA", "A454RC1Q027SBEA", "CPATAX", "GDI",
           "GDPC1", "USREC"]
    fred = load_fred28(ids, refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave28.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "corpmargin_summary.json", out)
    write_js(ROOT / "docs" / "corpmargin-data.js", "CORPMARGIN_DATA", out)
    c = out["current"]
    print(f"Margen no financiero al {c['asof']}: tras impuestos "
          f"{c['margin_after_pct']}% del VA (p{c['margin_percentile']}, "
          f"máx {c['margin_max_pct']}% en {c['margin_max_date']}), "
          f"antes {c['margin_pre_pct']}%, compensación "
          f"{c['comp_share_pct']}%, tipo efectivo {c['tax_rate_pct']}%, "
          f"payout {c['payout_pct']}%, cuota GDI contraste "
          f"{c['share_gdi_pct']}%; forward SPY {c['corr_forward_spy']}; "
          f"buckets SPY+4t {[b['spy_fwd4_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
