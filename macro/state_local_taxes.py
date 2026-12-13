#!/usr/bin/env python3
"""CXXXIV. Impuestos estatales/locales: composición fiscal.

FRED serie a serie trimestral SAAR: W070RC1Q027SBEA (impuestos
corrientes estatales/locales), W071RC1Q027SBEA (personales),
W072RC1Q027SBEA (producción e importaciones), B248RC1Q027SBEA
(ventas, desde 1958), B249RC1Q027SBEA (propiedad, desde 1958),
W023RC1Q027SBEA/SLEXPND (ingresos/gasto, contraste), GDP/GDPC1/
USREC, más SPY trimestral. Los flujos de gobierno ya mandaron en
la CXXIX (ola 29); aquí manda de qué impuestos vive el nivel
estatal/local: propiedad y ventas contra renta personal.
Corporativo = residuo etiquetado total-personales-producción;
otros de producción = residuo producción-ventas-propiedad
(B250RC1Q027SBEA devuelve HTML de error, verificado 2026-12-13).
Buckets de impuestos/PIB (rezago 1 trimestre) -> PIB real +4t,
SPY +4t y recesión (solapado).
Uso: macro/state_local_taxes.py [--refresh]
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

BUCKETS = [("Impuestos E/L <6,5% PIB", -np.inf, 6.5), ("6,5–7,5%", 6.5, 7.5),
           ("7,5–8,5%", 7.5, 8.5), ("Impuestos E/L >8,5% PIB", 8.5, np.inf)]


def bucket_of(tax_share_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= tax_share_pct < hi or (hi == np.inf
                                        and tax_share_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part_busd: float, total_busd: float) -> float:
    """Cuota de un componente en el total (%)."""
    return round(part_busd / total_busd * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    tax = quarterly(fred["W070RC1Q027SBEA"])
    pers = quarterly(fred["W071RC1Q027SBEA"])
    prod = quarterly(fred["W072RC1Q027SBEA"])
    sales = quarterly(fred["B248RC1Q027SBEA"])
    prop = quarterly(fred["B249RC1Q027SBEA"])
    rec, exp = quarterly(fred["W023RC1Q027SBEA"]), quarterly(fred["SLEXPND"])
    gdp, gdpc1 = quarterly(fred["GDP"]), quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    corp = tax - pers - prod  # residuo etiquetado
    other_prod = prod - sales - prop  # residuo etiquetado, desde 1958
    tax_gdp, pers_s = tax / gdp * 100, pers / tax * 100
    prod_s, corp_s = prod / tax * 100, corp / tax * 100
    sales_s, prop_s = sales / tax * 100, prop / tax * 100
    other_s = other_prod / tax * 100
    tax_rec = tax / rec * 100

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": tax_gdp.shift(1), "gdp": gdp_fwd4,
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "gdp", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "tax_median_pct": round(float(seg["x"].median()), 2),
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
        seg = tax_gdp[lo:hi].dropna()
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "tax_gdp_median_pct": round(float(seg.median()), 2),
            "tax_gdp_end_pct": round(float(seg.iloc[-1]), 2),
            "pers_median_pct": round(float(pers_s[lo:hi].median()), 2),
            "prop_median_pct": (round(float(prop_s[lo:hi].median()), 2)
                                if prop_s[lo:hi].notna().any() else None),
            "sales_median_pct": (round(float(sales_s[lo:hi].median()), 2)
                                 if sales_s[lo:hi].notna().any() else None)})

    last = tax.dropna().index[-1]
    cur = {
        "asof": str(last.date()),
        "tax_busd": round(float(tax.loc[last]), 1),
        "tax_gdp_pct": share_pct(float(tax.loc[last]), float(gdp.loc[last])),
        "tax_gdp_percentile": pctile(tax_gdp, float(tax_gdp.loc[last])),
        "tax_gdp_max_pct": round(float(tax_gdp.max()), 2),
        "tax_gdp_max_date": str(tax_gdp.idxmax().date()),
        "tax_gdp_min_pct": round(float(tax_gdp.min()), 2),
        "tax_gdp_min_date": str(tax_gdp.idxmin().date()),
        "tax_gdp_median_pct": round(float(tax_gdp.median()), 2),
        "pers_share_pct": round(float(pers_s.loc[last]), 2),
        "prod_share_pct": round(float(prod_s.loc[last]), 2),
        "corp_share_pct": round(float(corp_s.loc[last]), 2),
        "sales_share_pct": round(float(sales_s.loc[last]), 2),
        "prop_share_pct": round(float(prop_s.loc[last]), 2),
        "prop_share_max_pct": round(float(prop_s.max()), 2),
        "prop_share_max_date": str(prop_s.idxmax().date()),
        "other_prod_share_pct": round(float(other_s.loc[last]), 2),
        "tax_receipts_pct": round(float(tax_rec.loc[last]), 2),
        "tax_yoy_pct": round(float(tax.pct_change(4).loc[last] * 100), 2),
        "pers_yoy_pct": round(float(pers.pct_change(4).loc[last] * 100), 2),
        "prop_yoy_pct": round(float(prop.pct_change(4).loc[last] * 100), 2),
        "sales_yoy_pct": round(float(sales.pct_change(4).loc[last] * 100), 2),
        "quarters": int(len(df)),
        "corr_prop_pers_share": round(float(prop_s.corr(pers_s)), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(tax_gdp.loc[last])),
    }
    grid = []
    for v in (5.5, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"tax_gdp_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"prop": prop_s, "sales": sales_s,
                          "pers": pers_s}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "W070RC1Q027SBEA, W071RC1Q027SBEA, "
                           "W072RC1Q027SBEA, B248RC1Q027SBEA, "
                           "B249RC1Q027SBEA, W023RC1Q027SBEA, "
                           "SLEXPND, GDP, GDPC1, USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "composición fiscal estatal/local (flujos "
                         "de gobierno ya en CXXIX); corporativo y "
                         "otros de producción residuos etiquetados; "
                         "ventas/propiedad desde 1958; buckets "
                         "rezagados 1 trimestre, forward solapado, "
                         "SPY submuestra desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "prop": col("prop"), "sales": col("sales"),
                   "pers": col("pers")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    ids = ["W070RC1Q027SBEA", "W071RC1Q027SBEA", "W072RC1Q027SBEA",
           "B248RC1Q027SBEA", "B249RC1Q027SBEA", "W023RC1Q027SBEA",
           "SLEXPND", "GDP", "GDPC1", "USREC"]
    fred = load_fred30(ids, refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave30.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "statelocaltax_summary.json", out)
    write_js(ROOT / "docs" / "statelocaltax-data.js",
             "STATELOCALTAX_DATA", out)
    c = out["current"]
    print(f"Impuestos E/L al {c['asof']}: {c['tax_gdp_pct']}% PIB "
          f"(p{c['tax_gdp_percentile']}, máx {c['tax_gdp_max_pct']}% en "
          f"{c['tax_gdp_max_date']}); composición propiedad "
          f"{c['prop_share_pct']}%, ventas {c['sales_share_pct']}%, "
          f"personales {c['pers_share_pct']}%, corporativo residuo "
          f"{c['corp_share_pct']}%; forward SPY {c['corr_forward_spy']}; "
          f"buckets SPY+4t {[b['spy_fwd4_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
