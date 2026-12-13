#!/usr/bin/env python3
"""CXXIX. Ingresos y gasto público como cuota del PIB.

FRED serie a serie trimestral SAAR desde 1947: FGRECPT
(ingresos corrientes federales), FGEXPND (gasto corriente
federal), W006RC1Q027SBEA (ingresos fiscales federales),
W023RC1Q027SBEA (ingresos corrientes estatales/locales),
SLEXPND (gasto estatal/local), GCE/FGCE/SLCE (consumo
público), FYFRGDA188S/FYONGDA188S (año fiscal % PIB,
contraste), GDP/GDPC1/USREC, más SPY trimestral. Deuda y
déficit ya mandaron en la LIX (ola 15); aquí mandan los
flujos brutos: tamaño del Estado federal contra
estatal/local como cuota del PIB. La suma federal +
estatal/local duplica las transferencias intergubernamentales
(grants-in-aid): se etiqueta como suma bruta, no consolidada.
SLRECPT y otros id no existen con ese nombre en FRED
(verificado 2026-12-13, HTML de error): no se fingen.
Buckets de gasto federal/PIB (rezago 1 trimestre) -> PIB
real +4t, SPY +4t y recesión (solapado).
Uso: macro/government_receipts_outlays.py [--refresh]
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
from common.fred_wave29 import load_fred29, SOURCE as FRED_SOURCE

BUCKETS = [("Gasto federal <20% PIB", -np.inf, 20), ("20–23%", 20, 23),
           ("23–26%", 23, 26), ("Gasto federal >26% PIB", 26, np.inf)]


def bucket_of(exp_share_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= exp_share_pct < hi or (hi == np.inf
                                        and exp_share_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part_busd: float, gdp_busd: float) -> float:
    """Cuota de un flujo público en el PIB (%)."""
    return round(part_busd / gdp_busd * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    fed_rec = quarterly(fred["FGRECPT"])
    fed_exp = quarterly(fred["FGEXPND"])
    fed_tax = quarterly(fred["W006RC1Q027SBEA"])
    sl_rec = quarterly(fred["W023RC1Q027SBEA"])
    sl_exp = quarterly(fred["SLEXPND"])
    gce, fgce, slce = (quarterly(fred["GCE"]), quarterly(fred["FGCE"]),
                       quarterly(fred["SLCE"]))
    fy_rec = fred["FYFRGDA188S"].dropna()
    fy_out = fred["FYONGDA188S"].dropna()
    gdp, gdpc1 = quarterly(fred["GDP"]), quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    fed_rec_s, fed_exp_s = fed_rec / gdp * 100, fed_exp / gdp * 100
    sl_rec_s, sl_exp_s = sl_rec / gdp * 100, sl_exp / gdp * 100
    gross_rec_s = (fed_rec + sl_rec) / gdp * 100
    gross_exp_s = (fed_exp + sl_exp) / gdp * 100
    gce_s = gce / gdp * 100
    tax_share = fed_tax / fed_rec * 100
    fed_cons_share = fgce / fed_exp * 100
    sl_cons_share = slce / sl_exp * 100
    fed_saving_s = fed_rec_s - fed_exp_s
    sl_saving_s = sl_rec_s - sl_exp_s

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": fed_exp_s.shift(1), "gdp": gdp_fwd4,
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "gdp", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "exp_median_pct": round(float(seg["x"].median()), 2),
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
        seg = fed_exp_s[lo:hi].dropna()
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "fed_exp_median_pct": round(float(seg.median()), 2),
            "fed_exp_end_pct": round(float(seg.iloc[-1]), 2),
            "fed_rec_median_pct": round(float(fed_rec_s[lo:hi].median()), 2),
            "sl_exp_median_pct": round(float(sl_exp_s[lo:hi].median()), 2),
            "gce_median_pct": round(float(gce_s[lo:hi].median()), 2)})

    last = fed_exp.dropna().index[-1]
    cur = {
        "asof": str(last.date()),
        "gdp_busd": round(float(gdp.loc[last]), 1),
        "fed_rec_share_pct": share_pct(float(fed_rec.loc[last]),
                                       float(gdp.loc[last])),
        "fed_rec_percentile": pctile(fed_rec_s, float(fed_rec_s.loc[last])),
        "fed_exp_share_pct": round(float(fed_exp_s.loc[last]), 2),
        "fed_exp_percentile": pctile(fed_exp_s, float(fed_exp_s.loc[last])),
        "fed_exp_max_pct": round(float(fed_exp_s.max()), 2),
        "fed_exp_max_date": str(fed_exp_s.idxmax().date()),
        "fed_exp_min_pct": round(float(fed_exp_s.min()), 2),
        "fed_exp_min_date": str(fed_exp_s.idxmin().date()),
        "fed_exp_median_pct": round(float(fed_exp_s.median()), 2),
        "fed_rec_max_pct": round(float(fed_rec_s.max()), 2),
        "fed_rec_max_date": str(fed_rec_s.idxmax().date()),
        "sl_rec_share_pct": round(float(sl_rec_s.loc[last]), 2),
        "sl_exp_share_pct": round(float(sl_exp_s.loc[last]), 2),
        "sl_exp_percentile": pctile(sl_exp_s, float(sl_exp_s.loc[last])),
        "gross_rec_share_pct": round(float(gross_rec_s.loc[last]), 2),
        "gross_exp_share_pct": round(float(gross_exp_s.loc[last]), 2),
        "gce_share_pct": round(float(gce_s.loc[last]), 2),
        "tax_share_pct": round(float(tax_share.loc[last]), 2),
        "fed_cons_share_pct": round(float(fed_cons_share.loc[last]), 2),
        "sl_cons_share_pct": round(float(sl_cons_share.loc[last]), 2),
        "fed_saving_share_pct": round(float(fed_saving_s.loc[last]), 2),
        "sl_saving_share_pct": round(float(sl_saving_s.loc[last]), 2),
        "fy_rec_pct": round(float(fy_rec.iloc[-1]), 2),
        "fy_out_pct": round(float(fy_out.iloc[-1]), 2),
        "fy_year": str(fy_rec.index[-1].year),
        "fed_exp_yoy_pct": round(float(fed_exp.pct_change(4).loc[last] * 100), 2),
        "fed_rec_yoy_pct": round(float(fed_rec.pct_change(4).loc[last] * 100), 2),
        "quarters": int(len(df)),
        "corr_exp_rec_share": round(float(fed_exp_s.corr(fed_rec_s)), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(fed_exp_s.loc[last])),
    }
    grid = []
    for v in (16, 19, 20, 22, 23, 25, 26, 29):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"exp_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"fed_rec": fed_rec_s, "fed_exp": fed_exp_s,
                          "sl_exp": sl_exp_s}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "FGRECPT, FGEXPND, W006RC1Q027SBEA, "
                           "W023RC1Q027SBEA, SLEXPND, GCE, FGCE, "
                           "SLCE, FYFRGDA188S, FYONGDA188S, GDP, "
                           "GDPC1, USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "flujos corrientes NIPA como cuota del PIB "
                         "(distinto de deuda/déficit de la LIX, ola "
                         "15); suma federal+estatal/local bruta, "
                         "duplica grants-in-aid, no consolidada; "
                         "buckets rezagados 1 trimestre, forward "
                         "solapado, SPY submuestra desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "fed_rec": col("fed_rec"), "fed_exp": col("fed_exp"),
                   "sl_exp": col("sl_exp")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    ids = ["FGRECPT", "FGEXPND", "W006RC1Q027SBEA", "W023RC1Q027SBEA",
           "SLEXPND", "GCE", "FGCE", "SLCE", "FYFRGDA188S",
           "FYONGDA188S", "GDP", "GDPC1", "USREC"]
    fred = load_fred29(ids, refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave29.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "govflows_summary.json", out)
    write_js(ROOT / "docs" / "govflows-data.js", "GOVFLOWS_DATA", out)
    c = out["current"]
    print(f"Gobierno al {c['asof']}: ingresos federales "
          f"{c['fed_rec_share_pct']}% PIB (p{c['fed_rec_percentile']}), "
          f"gasto federal {c['fed_exp_share_pct']}% (p{c['fed_exp_percentile']}, "
          f"máx {c['fed_exp_max_pct']}% en {c['fed_exp_max_date']}), "
          f"estatal/local {c['sl_rec_share_pct']}%/{c['sl_exp_share_pct']}%, "
          f"suma bruta gasto {c['gross_exp_share_pct']}%, consumo "
          f"{c['gce_share_pct']}%; forward SPY {c['corr_forward_spy']}; "
          f"buckets SPY+4t {[b['spy_fwd4_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
