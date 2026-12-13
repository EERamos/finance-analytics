#!/usr/bin/env python3
"""CX. Cuota del comercio electrónico en las ventas minoristas.

FRED serie a serie: ECOMPCTSA (e-commerce como % de las ventas
minoristas totales, trimestral SA desde 1999-10) y ECOMSA
(ventas e-commerce, trimestral SA); ECOMPCT no existe con ese
id en FRED (HTML de error verificado 2026-12-13): la cuota SA
es ECOMPCTSA. Alta frecuencia: MRTSSM454USS (minoristas sin
tienda, mensual; incluye catálogo/TV, no solo online) contra
RSAFS (minoristas totales mensuales). El grupo de control/PCE
ya se cubrió en la sección LXXXIX y autos/concesionarios en la
CV; aquí manda la cuota y su cambio en puntos porcentuales.
Pregunta: ¿la cuota sube por adopción (tendencia) o por ciclo
(el denominador cae en recesión)? Buckets del cambio interanual
de la cuota (pp, rezago 1 trimestre por publicación) -> ventas
minoristas totales +4 trimestres, SPY +4 trimestres y recesión
en 4 trimestres (solapado; pocos trimestres, declarado).
Escenario: cambio supuesto en pp -> bucket.
Uso: macro/ecommerce_retail.py [--refresh]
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
from common.fred_wave25 import load_fred25, SOURCE as FRED_SOURCE

BUCKETS = [("Retroceso (<0 pp)", -np.inf, 0),
           ("Adopción lenta (0–0,5 pp)", 0, 0.5),
           ("Adopción (0,5–1 pp)", 0.5, 1),
           ("Salto (>1 pp)", 1, np.inf)]


def bucket_of(pp_change: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= pp_change < hi or (hi == np.inf
                                    and pp_change >= lo):
            return name
    return BUCKETS[0][0]


def implied_total(ecom_busd: float, share_pct: float) -> float:
    """Ventas minoristas totales implícitas = e-com / cuota."""
    return round(ecom_busd / (share_pct / 100), 1)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    share = quarterly(fred["ECOMPCTSA"])               # % trimestral
    ecom = quarterly(fred["ECOMSA"]) / 1000.0          # miles M/trimestre
    usrec = monthly(fred["USREC"])
    retail_m = monthly(fred["RSAFS"]) / 1000.0         # miles M/mes
    nonstore_m = monthly(fred["MRTSSM454USS"]) / 1000.0
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]         # sin trimestre parcial

    pp_yoy = share.diff(4)
    ecom_yoy = ecom.pct_change(4) * 100
    retail_q = retail_m.resample("QE").mean()
    retail_yoy_q = retail_q.pct_change(4) * 100
    # recesión en los 4 trimestres siguientes (meses USREC)
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    retail_fwd4 = (retail_q.shift(-4) / retail_q - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    df = pd.DataFrame({"pp": pp_yoy.shift(1), "retail": retail_fwd4,
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna()

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["pp"] >= lo) & (df["pp"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "pp_median": round(float(seg["pp"].median()), 2)
                if len(seg) else None,
            "retail_fwd4_median_pct": round(
                float(seg["retail"].median()), 2) if len(seg) else None,
            "spy_fwd4_median_pct": round(
                float(seg["spy"].median()), 2) if len(seg) else None,
            "recession_share_pct": round(
                float(seg["rec"].mean()) * 100, 1) if len(seg) else None})

    nonstore_share = nonstore_m / retail_m * 100
    common_m = pd.DataFrame({
        "gap": (nonstore_m.pct_change(12)
                - retail_m.pct_change(12)) * 100,
        "retail": retail_m.pct_change(12) * 100}).dropna()
    common_q = pd.DataFrame({"pp": pp_yoy,
                             "retail": retail_yoy_q}).dropna()

    eras = []
    for lo, hi, label in [("1999-01-01", "2007-12-31", "1999–2007"),
                          ("2008-01-01", "2019-12-31", "2008–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg = share[lo:hi].dropna()
        if seg.empty:
            continue
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "share_start_pct": round(float(seg.iloc[0]), 1),
            "share_end_pct": round(float(seg.iloc[-1]), 1),
            "pp_yoy_median": round(float(pp_yoy[lo:hi].median()), 2),
            "ecom_yoy_median_pct": round(
                float(ecom_yoy[lo:hi].median()), 1)})

    last = share.index[-1]
    covid_pre = share.loc["2019-12-31"]
    covid_peak = share.loc["2020-06-30"]
    cur = {
        "asof": str(last.date()),
        "share_pct": round(float(share.loc[last]), 1),
        "share_percentile": pctile(share, float(share.loc[last])),
        "share_max_pct": round(float(share.max()), 1),
        "share_max_date": str(share.idxmax().date()),
        "share_start_pct": round(float(share.iloc[0]), 1),
        "share_start_date": str(share.index[0].date()),
        "pp_yoy": round(float(pp_yoy.loc[last]), 2),
        "pp_5y": round(float(share.loc[last]
                             - share.shift(20).loc[last]), 1),
        "ecom_busd_q": round(float(ecom.loc[last]), 1),
        "ecom_yoy_pct": round(float(ecom_yoy.loc[last]), 1),
        "implied_total_busd_q": implied_total(
            float(ecom.loc[last]), float(share.loc[last])),
        "covid_pre_pct": round(float(covid_pre), 1),
        "covid_peak_pct": round(float(covid_peak), 1),
        "covid_jump_pp": round(float(covid_peak - covid_pre), 1),
        "nonstore_share_pct": round(
            float(nonstore_share.dropna().iloc[-1]), 1),
        "nonstore_asof": str(nonstore_share.dropna().index[-1].date()),
        "nonstore_yoy_pct": round(float(
            nonstore_m.pct_change(12).dropna().iloc[-1] * 100), 1),
        "retail_yoy_pct": round(float(
            retail_m.pct_change(12).dropna().iloc[-1] * 100), 1),
        "quarters": int(len(df)),
        "corr_pp_retail": round(float(common_q["pp"].corr(
            common_q["retail"])), 3),
        "corr_forward_spy": round(float(df["pp"].corr(df["spy"])), 3),
        "corr_forward_retail": round(float(df["pp"].corr(
            df["retail"])), 3),
        "corr_nonstore_gap_retail": round(float(common_m["gap"].corr(
            common_m["retail"])), 3),
        "bucket_now": bucket_of(float(pp_yoy.loc[last])),
    }
    grid = []
    for v in (-1, -0.5, 0, 0.25, 0.5, 0.75, 1, 1.5, 2, 3):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"pp_change": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "retail_fwd4_median_pct":
                         b["retail_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"share": share, "pp": pp_yoy}).dropna(
        how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "ECOMPCTSA, ECOMSA, RSAFS, MRTSSM454USS, "
                           "USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "cuota trimestral SA (ECOMPCT no existe "
                         "con ese id en FRED); sin tienda incluye "
                         "catálogo/TV, no solo online; buckets "
                         "rezagados 1 trimestre, forward solapado, "
                         "pocos trimestres"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "share": col("share"), "pp": col("pp")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred25(["ECOMPCTSA", "ECOMSA", "RSAFS",
                        "MRTSSM454USS", "USREC"], refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave25.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "ecommerce_summary.json", out)
    write_js(ROOT / "docs" / "ecommerce-data.js",
             "ECOMMERCE_DATA", out)
    c = out["current"]
    print(f"E-commerce al {c['asof']}: cuota {c['share_pct']}% "
          f"({c['pp_yoy']:+} pp i.a., +{c['pp_5y']} pp en 5 años), "
          f"ventas {c['ecom_busd_q']} miles M/trimestre "
          f"({c['ecom_yoy_pct']}% i.a.); salto COVID "
          f"{c['covid_pre_pct']}%->{c['covid_peak_pct']}%; sin "
          f"tienda {c['nonstore_share_pct']}% del minorista al "
          f"{c['nonstore_asof']}; corr. pp-retail "
          f"{c['corr_pp_retail']}, forward SPY "
          f"{c['corr_forward_spy']}; buckets SPY+4t "
          f"{[b['spy_fwd4_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
