#!/usr/bin/env python3
"""CIX. Gasto en construcción e inversión residencial.

FRED serie a serie: TTLCONS/PRRESCONS/PNRESCONS (gasto en
construcción total/residencial privado/no residencial privado,
SAAR $m, mensual desde 1993), PRFI/GDPC1 (inversión residencial
real y PIB real, trimestral; cuota = cociente de series
encadenadas, aproximada y declarada), USCONS (empleo en
construcción), MORTGAGE30US (hipoteca 30a semanal, media
mensual), HOUST (inicios; ya mandaron en la sección XLII y la
asequibilidad en la LXVI, aquí contraste de unidades contra
dólares), INDPRO/USREC y SPY yfinance mensual sin mes parcial.
Pregunta: ¿el dólar residencial anuncia ciclo (producción,
bolsa, recesión) o coincide con tipos e inicios y llega tarde?
Buckets del interanual residencial (media 3m) rezagados 1 mes
(publicación) -> INDPRO +6m anualizada, SPY +12m y recesión en
12m (solapado). Nominal sin deflactar: parte del «crecimiento»
es precio de construir. Escenario: interanual supuesto -> bucket.
Uso: macro/construction_spending.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.fred_wave11 import monthly, pctile, spy_monthly
from common.fred_wave25 import load_fred25, SOURCE as FRED_SOURCE

BUCKETS = [("Desplome (<−10%)", -np.inf, -10),
           ("Caída (−10–0%)", -10, 0),
           ("Crecimiento (0–10%)", 0, 10),
           ("Boom (>10%)", 10, np.inf)]


def bucket_of(res_yoy_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= res_yoy_pct < hi or (hi == np.inf
                                      and res_yoy_pct >= lo):
            return name
    return BUCKETS[0][0]


def residential_share(res_busd: float, total_busd: float) -> float:
    """Cuota residencial privada del gasto total (%)."""
    return round(res_busd / total_busd * 100, 1)


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    def cal(s):
        return s.reindex(pd.date_range(s.index[0], s.index[-1],
                                       freq="ME"))
    total = cal(monthly(fred["TTLCONS"])) / 1000.0      # miles M SAAR
    res = cal(monthly(fred["PRRESCONS"])) / 1000.0
    nonres = cal(monthly(fred["PNRESCONS"])) / 1000.0
    employ = cal(monthly(fred["USCONS"]))               # miles
    starts = cal(monthly(fred["HOUST"]))                # miles SAAR
    indpro = cal(monthly(fred["INDPRO"]))
    usrec = monthly(fred["USREC"])
    mort = fred["MORTGAGE30US"].dropna().resample("ME").mean()
    mort = mort[mort.index <= "2026-11-30"]
    spy = spy_monthly(prices)

    share = res / total * 100
    res_yoy = res.rolling(3).mean().pct_change(12) * 100
    total_yoy = total.rolling(3).mean().pct_change(12) * 100
    nonres_yoy = nonres.rolling(3).mean().pct_change(12) * 100
    # inversión residencial real / PIB real (trimestral, encadenado)
    prfi = fred["PRFI"].dropna()
    prfi.index = prfi.index.to_period("Q").to_timestamp("Q")
    gdp = fred["GDPC1"].dropna()
    gdp.index = gdp.index.to_period("Q").to_timestamp("Q")
    gdp_share = (prfi / gdp * 100).dropna()
    prfi_yoy = prfi.pct_change(4) * 100

    ind_fwd6 = ((indpro.shift(-6) / indpro) ** 2 - 1) * 100
    spy_fwd12 = (spy.shift(-12) / spy - 1) * 100
    rec_fwd12 = usrec.shift(-1).rolling(12).max().shift(-11)
    df = pd.DataFrame({"res": res_yoy.shift(1), "ind": ind_fwd6,
                       "spy": spy_fwd12, "rec": rec_fwd12}).dropna()

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["res"] >= lo) & (df["res"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "res_median_pct": round(float(seg["res"].median()), 2),
            "indpro_fwd6_median_pct": round(
                float(seg["ind"].median()), 2),
            "spy_fwd12_median_pct": round(
                float(seg["spy"].median()), 2),
            "recession_share_pct": round(
                float(seg["rec"].mean()) * 100, 1)})

    common = pd.DataFrame({
        "res": res_yoy, "starts": starts.pct_change(12) * 100,
        "ind": indpro.pct_change(12) * 100,
        "mort_chg": mort.diff(12),
        "employ": employ.pct_change(12) * 100}).dropna(subset=["res"])
    lags = {k: float(common["res"].corr(common["ind"].shift(-k)))
            for k in range(-12, 13)
            if common["res"].corr(common["ind"].shift(-k)) == 
            common["res"].corr(common["ind"].shift(-k))}
    best_lag = max(lags, key=lambda k: lags[k])

    eras = []
    for lo, hi, label in [("1993-01-01", "1999-12-31", "1993–1999"),
                          ("2000-01-01", "2007-12-31", "2000–2007"),
                          ("2008-01-01", "2019-12-31", "2008–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = res_yoy[lo:hi].dropna()
        if seg.empty:
            continue
        eras.append({
            "era": label, "months": int(len(seg)),
            "res_yoy_median_pct": round(float(seg.median()), 2),
            "share_median_pct": round(float(share[lo:hi].median()), 1),
            "total_median_busd": round(float(total[lo:hi].median()), 0),
            "employ_yoy_median_pct": round(
                float(employ.pct_change(12)[lo:hi].median() * 100), 2)})

    last = total.dropna().index[-1]
    cur = {
        "asof": str(last.date()),
        "total_busd": round(float(total.loc[last]), 1),
        "res_busd": round(float(res.loc[last]), 1),
        "nonres_busd": round(float(nonres.loc[last]), 1),
        "res_share_pct": residential_share(float(res.loc[last]),
                                           float(total.loc[last])),
        "res_share_percentile": pctile(share, float(share.loc[last])),
        "res_share_max_pct": round(float(share.max()), 1),
        "res_share_max_date": str(share.idxmax().date()),
        "total_yoy_pct": round(float(total_yoy.loc[last]), 2),
        "res_yoy_pct": round(float(res_yoy.loc[last]), 2),
        "nonres_yoy_pct": round(float(nonres_yoy.loc[last]), 2),
        "res_yoy_percentile": pctile(res_yoy,
                                     float(res_yoy.loc[last])),
        "gdp_share_pct": round(float(gdp_share.iloc[-1]), 2),
        "gdp_share_asof": str(gdp_share.index[-1].date()),
        "gdp_share_percentile": pctile(gdp_share,
                                       float(gdp_share.iloc[-1])),
        "gdp_share_max_pct": round(float(gdp_share.max()), 2),
        "gdp_share_max_date": str(gdp_share.idxmax().date()),
        "prfi_yoy_pct": round(float(prfi_yoy.dropna().iloc[-1]), 2),
        "employ_k": round(float(employ.dropna().iloc[-1]), 0),
        "employ_yoy_pct": round(
            float(employ.pct_change(12).dropna().iloc[-1] * 100), 2),
        "mortgage_pct": round(float(mort.dropna().iloc[-1]), 2),
        "mortgage_asof": str(mort.dropna().index[-1].date()),
        "starts_k": round(float(starts.dropna().iloc[-1]), 0),
        "starts_yoy_pct": round(
            float(starts.pct_change(12).dropna().iloc[-1] * 100), 2),
        "months": int(len(df)),
        "corr_res_starts": round(float(common["res"].corr(
            common["starts"])), 3),
        "corr_res_indpro": round(float(common["res"].corr(
            common["ind"])), 3),
        "corr_res_mortgage_chg": round(float(common["res"].corr(
            common["mort_chg"])), 3),
        "corr_res_employ": round(float(common["res"].corr(
            common["employ"])), 3),
        "corr_forward_spy": round(float(df["res"].corr(df["spy"])), 3),
        "corr_forward_indpro": round(float(df["res"].corr(
            df["ind"])), 3),
        "best_lag_months": int(best_lag),
        "best_lag_corr": round(lags[best_lag], 3),
        "bucket_now": bucket_of(float(res_yoy.loc[last])),
    }
    grid = []
    for v in (-20, -15, -10, -5, 0, 5, 10, 15, 20):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"res_yoy_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "indpro_fwd6_median_pct":
                         b["indpro_fwd6_median_pct"],
                     "spy_fwd12_median_pct": b["spy_fwd12_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"total": total, "res": res,
                          "nonres": nonres}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 1)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "TTLCONS, PRRESCONS, PNRESCONS, PRFI, "
                           "GDPC1, USCONS, MORTGAGE30US, HOUST, "
                           "INDPRO, USREC; SPY mensual",
                 "cutoff": cur["asof"],
                 "note": "gasto nominal SAAR sin deflactar; cuota "
                         "PRFI/GDPC1 de series encadenadas, "
                         "aproximada; buckets rezagados 1 mes, "
                         "forward solapado; inicios ya en XLII"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "total": col("total"), "res": col("res"),
                   "nonres": col("nonres")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred25(["TTLCONS", "PRRESCONS", "PNRESCONS", "PRFI",
                        "GDPC1", "USCONS", "MORTGAGE30US", "USREC",
                        "HOUST", "INDPRO"], refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave25.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "construction_summary.json", out)
    write_js(ROOT / "docs" / "construction-data.js",
             "CONSTRUCTION_DATA", out)
    c = out["current"]
    print(f"Construcción al {c['asof']}: total {c['total_busd']} "
          f"miles M SAAR ({c['total_yoy_pct']}% i.a.), residencial "
          f"{c['res_busd']} ({c['res_yoy_pct']}%, cuota "
          f"{c['res_share_pct']}%), cuota PIB {c['gdp_share_pct']}% "
          f"al {c['gdp_share_asof']}; corr. con inicios "
          f"{c['corr_res_starts']}, con Δhipoteca "
          f"{c['corr_res_mortgage_chg']}, forward SPY "
          f"{c['corr_forward_spy']}; buckets SPY+12m "
          f"{[b['spy_fwd12_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
