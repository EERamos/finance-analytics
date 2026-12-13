#!/usr/bin/env python3
"""CXV. Bienes duraderos del consumidor: cuota del PCE y ciclo.

FRED serie a serie: PCEDG/PCE/PCEND/PCES (consumo nominal SAAR
mensual desde 1959: duraderos, total, no duraderos, servicios),
PCEPI (precios PCE), DGDSRA3M086SBEA (índice de precios de
duraderos), PCEC96/PCEDGC96 (real encadenado, desde 2007 en FRED)
y USREC, más SPY yfinance mensual sin mes parcial. PCEDG ya se
sumó como bienes contra el grupo de control en la sección LXXXIX
y autos en la CV; aquí manda la cuota duraderos/PCE: el gasto que
se puede posponer (coche, electrodoméstico) es el más cíclico del
consumo. Pregunta: ¿la cuota alta anuncia recesión o solo marca
que el ciclo ya va maduro? Buckets del interanual real aproximado
de duraderos (nominal deflactado por su índice de precios, media
3m, rezago 1 mes) -> PCE real aprox. +12m, SPY +12m y recesión en
12m (solapado). DPCERO3M086SBEA devuelve HTML de error en FRED
(verificado 2026-12-13): no se finge. Escenario: interanual real
supuesto -> bucket.
Uso: macro/pce_durables_share.py [--refresh]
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
from common.fred_wave26 import load_fred26, SOURCE as FRED_SOURCE

BUCKETS = [("Desplome (<−5%)", -np.inf, -5),
           ("Caída (−5–0%)", -5, 0),
           ("Crecimiento (0–5%)", 0, 5),
           ("Boom (>5%)", 5, np.inf)]


def bucket_of(real_yoy_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= real_yoy_pct < hi or (hi == np.inf
                                       and real_yoy_pct >= lo):
            return name
    return BUCKETS[0][0]


def durables_share(dur_busd: float, pce_busd: float) -> float:
    """Cuota de duraderos en el PCE nominal (%)."""
    return round(dur_busd / pce_busd * 100, 2)


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    def cal(s):
        return s.reindex(pd.date_range(s.index[0], s.index[-1],
                                       freq="ME"))
    dur = cal(monthly(fred["PCEDG"]))             # miles M SAAR
    pce = cal(monthly(fred["PCE"]))
    nondur = cal(monthly(fred["PCEND"]))
    serv = cal(monthly(fred["PCES"]))
    pcepi = cal(monthly(fred["PCEPI"]))
    dur_price = cal(monthly(fred["DGDSRA3M086SBEA"]))
    usrec = monthly(fred["USREC"])
    spy = spy_monthly(prices)
    # real encadenado oficial (desde 2007 en FRED)
    pce_real = cal(monthly(fred["PCEC96"])) / 1000.0
    dur_real_off = cal(monthly(fred["PCEDGC96"])) / 1000.0
    real_share = dur_real_off / pce_real * 100

    share = dur / pce * 100
    nondur_share = nondur / pce * 100
    serv_share = serv / pce * 100
    # real aproximado largo: nominal / índice de precios propio
    dur_real = dur / dur_price * 100
    pce_real_approx = pce / pcepi * 100
    dur_yoy = dur.rolling(3).mean().pct_change(12) * 100
    dur_real_yoy = dur_real.rolling(3).mean().pct_change(12) * 100
    pce_yoy = pce.rolling(3).mean().pct_change(12) * 100
    nondur_yoy = nondur.rolling(3).mean().pct_change(12) * 100
    serv_yoy = serv.rolling(3).mean().pct_change(12) * 100
    dur_price_yoy = dur_price.pct_change(12) * 100
    pcepi_yoy = pcepi.pct_change(12) * 100

    pce_fwd12 = (pce_real_approx.shift(-12)
                 / pce_real_approx - 1) * 100
    spy_fwd12 = (spy.shift(-12) / spy - 1) * 100
    rec_fwd12 = usrec.shift(-1).rolling(12).max().shift(-11)
    # buckets historia completa; SPY solo desde 1993 (submuestra)
    df = pd.DataFrame({"x": dur_real_yoy.shift(1), "pce": pce_fwd12,
                       "spy": spy_fwd12, "rec": rec_fwd12}).dropna(
                           subset=["x", "pce", "rec"])

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "real_median_pct": round(float(seg["x"].median()), 2),
            "pce_fwd12_median_pct": round(
                float(seg["pce"].median()), 2),
            "spy_months": int(seg["spy"].notna().sum()),
            "spy_fwd12_median_pct": round(
                float(seg["spy"].median()), 2),
            "recession_share_pct": round(
                float(seg["rec"].mean()) * 100, 1)})

    common = pd.DataFrame({
        "share": share, "dur_real": dur_real_yoy,
        "pce": pce_yoy, "serv": serv_yoy}).dropna(subset=["dur_real"])
    eras = []
    for lo, hi, label in [("1959-01-01", "1979-12-31", "1959–1979"),
                          ("1980-01-01", "1999-12-31", "1980–1999"),
                          ("2000-01-01", "2019-12-31", "2000–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = share[lo:hi].dropna()
        if seg.empty:
            continue
        eras.append({
            "era": label, "months": int(len(seg)),
            "share_median_pct": round(float(seg.median()), 2),
            "share_end_pct": round(float(seg.iloc[-1]), 2),
            "dur_real_yoy_median_pct": round(
                float(dur_real_yoy[lo:hi].median()), 2),
            "serv_share_median_pct": round(
                float(serv_share[lo:hi].median()), 1)})

    last = dur.dropna().index[-1]
    covid_pre = share.loc["2019-12-31"]
    covid_peak = share["2020-01-01":"2021-12-31"].max()
    cur = {
        "asof": str(last.date()),
        "dur_busd": round(float(dur.loc[last]), 1),
        "pce_busd": round(float(pce.loc[last]), 1),
        "share_pct": durables_share(float(dur.loc[last]),
                                    float(pce.loc[last])),
        "share_percentile": pctile(share, float(share.loc[last])),
        "share_max_pct": round(float(share.max()), 2),
        "share_max_date": str(share.idxmax().date()),
        "share_min_pct": round(float(share.min()), 2),
        "share_min_date": str(share.idxmin().date()),
        "share_pp_yoy": round(float(share.loc[last]
                                    - share.shift(12).loc[last]), 2),
        "nondur_share_pct": round(float(nondur_share.loc[last]), 1),
        "serv_share_pct": round(float(serv_share.loc[last]), 1),
        "dur_yoy_pct": round(float(dur_yoy.loc[last]), 2),
        "dur_real_yoy_pct": round(float(dur_real_yoy.loc[last]), 2),
        "pce_yoy_pct": round(float(pce_yoy.loc[last]), 2),
        "nondur_yoy_pct": round(float(nondur_yoy.loc[last]), 2),
        "serv_yoy_pct": round(float(serv_yoy.loc[last]), 2),
        "dur_price_yoy_pct": round(
            float(dur_price_yoy.loc[last]), 2),
        "pcepi_yoy_pct": round(float(pcepi_yoy.loc[last]), 2),
        "real_share_pct": round(
            float(real_share.dropna().iloc[-1]), 2),
        "real_share_asof": str(real_share.dropna().index[-1].date()),
        "covid_pre_share_pct": round(float(covid_pre), 2),
        "covid_peak_share_pct": round(float(covid_peak), 2),
        "months": int(len(df)),
        "corr_share_pce_yoy": round(float(common["share"].corr(
            common["pce"])), 3),
        "corr_dur_real_pce": round(float(common["dur_real"].corr(
            common["pce"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_months": int(df["spy"].notna().sum()),
        "corr_forward_pce": round(float(df["x"].corr(df["pce"])), 3),
        "bucket_now": bucket_of(float(dur_real_yoy.loc[last])),
    }
    grid = []
    for v in (-15, -10, -5, -2.5, 0, 2.5, 5, 10, 15):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"real_yoy_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "pce_fwd12_median_pct":
                         b["pce_fwd12_median_pct"],
                     "spy_fwd12_median_pct":
                         b["spy_fwd12_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"share": share, "nondur": nondur_share,
                          "serv": serv_share}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "PCEDG, PCE, PCEND, PCES, PCEPI, "
                           "DGDSRA3M086SBEA, PCEC96, PCEDGC96, "
                           "USREC; SPY mensual",
                 "cutoff": cur["asof"],
                 "note": "cuota nominal duraderos/PCE desde 1959; "
                         "real largo aproximado deflactando por el "
                         "índice de precios propio (no encadenado "
                         "oficial, que en FRED empieza en 2007); "
                         "buckets rezagados 1 mes, forward "
                         "solapado, historia completa y SPY submuestra "
                         "desde 1993; bienes ya en LXXXIX, aquí cuota"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "share": col("share"), "nondur": col("nondur"),
                   "serv": col("serv")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred26(["PCEDG", "PCE", "PCEND", "PCES", "PCEPI",
                        "DGDSRA3M086SBEA", "PCEC96", "PCEDGC96",
                        "USREC"], refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave26.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "durables_summary.json", out)
    write_js(ROOT / "docs" / "durables-data.js", "DURABLES_DATA", out)
    c = out["current"]
    print(f"Duraderos al {c['asof']}: cuota {c['share_pct']}% del "
          f"PCE (p{c['share_percentile']}, máx {c['share_max_pct']}% "
          f"en {c['share_max_date']}), nominal {c['dur_yoy_pct']}% "
          f"i.a., real aprox. {c['dur_real_yoy_pct']}%, precio "
          f"{c['dur_price_yoy_pct']}% contra PCEPI "
          f"{c['pcepi_yoy_pct']}%; servicios {c['serv_share_pct']}%; "
          f"forward SPY {c['corr_forward_spy']}; buckets SPY+12m "
          f"{[b['spy_fwd12_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
