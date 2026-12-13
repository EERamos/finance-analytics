#!/usr/bin/env python3
"""CV. Ventas de autos y producción de vehículos vs consumidor.

FRED mensual serie a serie: TOTALSA (ventas totales de vehículos,
millones SAAR), ALTSALES (ligeros), IPG3361T3S (producción
industrial de vehículos de motor y partes), UMCSENT (sentimiento
Michigan; el sentimiento ya mandó en la sección XLIII y Michigan
en la LXXXV, aquí contraste del consumidor duradero),
MRTSSM441USS (ventas nominales de concesionarios; el grupo de
control que excluye vehículos ya se cubrió en la LXXXIX),
CUSR0000SETA01/02 (IPC vehículos nuevos/usados), INDPRO/USREC y
SPY yfinance mensual sin mes parcial. Pregunta: ¿el ritmo de
ventas (media 3m SAAR) adelanta producción, bolsa y recesión, o
coincide con el sentimiento y llega tarde? Buckets por nivel
rezagados 1 mes -> producción de vehículos +6m anualizada, SPY
+12m y recesión en 12m (solapado); lead-lag ventas-sentimiento.
Escenario: ritmo supuesto -> bucket.
Uso: macro/auto_sales.py [--refresh]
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
from common.fred_wave24 import load_fred24, SOURCE as FRED_SOURCE

BUCKETS = [("Deprimido (<13 M)", -np.inf, 13),
           ("Flojo (13–15,5 M)", 13, 15.5),
           ("Normal (15,5–17 M)", 15.5, 17),
           ("Caliente (>17 M)", 17, np.inf)]


def bucket_of(saar_m: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= saar_m < hi or (hi == np.inf and saar_m >= lo):
            return name
    return BUCKETS[0][0]


def light_share(light_saar: float, total_saar: float) -> float:
    """Cuota de vehículos ligeros en ventas totales (%)."""
    return round(light_saar / total_saar * 100, 1)


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    total = monthly(fred["TOTALSA"])
    light = monthly(fred["ALTSALES"])
    prod = monthly(fred["IPG3361T3S"])
    sent = monthly(fred["UMCSENT"])
    dealer = monthly(fred["MRTSSM441USS"])
    new_px = monthly(fred["CUSR0000SETA01"])
    used_px = monthly(fred["CUSR0000SETA02"])
    usrec = monthly(fred["USREC"])
    spy = spy_monthly(prices)

    # calendario mensual completo: pct_change(12) debe ser 12 meses,
    # no 12 filas (oct-2025 falta en varias series FRED)
    def cal(s):
        return s.reindex(pd.date_range(s.index[0], s.index[-1],
                                       freq="ME"))
    total, light, prod, sent = cal(total), cal(light), cal(prod), cal(sent)
    dealer, new_px, used_px = cal(dealer), cal(new_px), cal(used_px)
    total3 = total.rolling(3).mean()
    total_yoy = total3.pct_change(12) * 100
    prod_yoy = prod.pct_change(12) * 100
    prod_fwd6 = ((prod.shift(-6) / prod) ** 2 - 1) * 100
    spy_fwd12 = (spy.shift(-12) / spy - 1) * 100
    rec_fwd12 = usrec.shift(-1).rolling(12).max().shift(-11)
    df = pd.DataFrame({"saar": total3.shift(1), "prod": prod_fwd6,
                       "spy": spy_fwd12, "rec": rec_fwd12}).dropna()

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["saar"] >= lo) & (df["saar"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "saar_median_m": round(float(seg["saar"].median()), 2),
            "prod_fwd6_median_pct": round(
                float(seg["prod"].median()), 2),
            "spy_fwd12_median_pct": round(float(seg["spy"].median()), 2),
            "recession_share_pct": round(
                float(seg["rec"].mean()) * 100, 1)})

    common = pd.DataFrame({"sales": total_yoy,
                           "sent": sent.pct_change(12) * 100,
                           "prod": prod_yoy}).dropna()
    lags = {k: float(common["sales"].corr(common["sent"].shift(-k)))
            for k in range(-12, 13)}
    best_lag = max(lags, key=lambda k: lags[k])
    sent_common = pd.DataFrame({"saar": total3, "sent": sent}).dropna()

    eras = []
    for lo, hi, label in [("1976-01-01", "1999-12-31", "1976–1999"),
                          ("2000-01-01", "2007-12-31", "2000–2007"),
                          ("2008-01-01", "2019-12-31", "2008–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = total3[lo:hi].dropna()
        if seg.empty:
            continue
        eras.append({
            "era": label, "months": int(len(seg)),
            "saar_median_m": round(float(seg.median()), 2),
            "saar_max_m": round(float(seg.max()), 2),
            "sent_median": round(float(sent[lo:hi].median()), 1),
            "prod_yoy_median_pct": round(
                float(prod_yoy[lo:hi].median()), 2)})

    last = total.dropna().index[-1]
    cur = {
        "asof": str(last.date()),
        "total_saar_m": round(float(total.loc[last]), 2),
        "total3_saar_m": round(float(total3.loc[last]), 2),
        "total3_percentile": pctile(total3, float(total3.loc[last])),
        "light_saar_m": round(float(light.dropna().iloc[-1]), 2),
        "light_share_pct": light_share(
            float(light.dropna().iloc[-1]), float(total.loc[last])),
        "total_yoy_pct": round(float(total_yoy.loc[last]), 2),
        "prod_index": round(float(prod.dropna().iloc[-1]), 1),
        "prod_asof": str(prod.dropna().index[-1].date()),
        "prod_yoy_pct": round(float(prod_yoy.dropna().iloc[-1]), 2),
        "sentiment": round(float(sent.dropna().iloc[-1]), 1),
        "sentiment_asof": str(sent.dropna().index[-1].date()),
        "sentiment_percentile": pctile(
            sent, float(sent.dropna().iloc[-1])),
        "dealer_yoy_pct": round(float(
            dealer.pct_change(12).dropna().iloc[-1] * 100), 2),
        "new_px_yoy_pct": round(float(
            new_px.pct_change(12).dropna().iloc[-1] * 100), 2),
        "used_px_yoy_pct": round(float(
            used_px.pct_change(12).dropna().iloc[-1] * 100), 2),
        "total_max_m": round(float(total.max()), 2),
        "total_max_date": str(total.idxmax().date()),
        "total_min_m": round(float(total.min()), 2),
        "total_min_date": str(total.idxmin().date()),
        "months": int(len(df)),
        "corr_sales_sent_yoy": round(float(common["sales"].corr(
            common["sent"])), 3),
        "corr_sales_prod_yoy": round(float(common["sales"].corr(
            common["prod"])), 3),
        "corr_saar_sent_level": round(float(sent_common["saar"].corr(
            sent_common["sent"])), 3),
        "corr_forward_spy": round(float(df["saar"].corr(df["spy"])), 3),
        "corr_forward_prod": round(float(df["saar"].corr(df["prod"])), 3),
        "best_lag_months": int(best_lag),
        "best_lag_corr": round(lags[best_lag], 3),
        "bucket_now": bucket_of(float(total3.loc[last])),
    }
    grid = []
    for v in (10, 12, 13, 14, 15, 15.5, 16, 17, 18, 20):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"saar_m": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "prod_fwd6_median_pct": b["prod_fwd6_median_pct"],
                     "spy_fwd12_median_pct": b["spy_fwd12_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"total": total, "light": light,
                          "total3": total3}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "TOTALSA, ALTSALES, IPG3361T3S, UMCSENT, "
                           "MRTSSM441USS, CUSR0000SETA01/02, USREC; "
                           "SPY mensual",
                 "cutoff": cur["asof"],
                 "note": "ventas SAAR millones, media 3m para "
                         "buckets rezagados 1 mes, forward solapado; "
                         "sentimiento ya en XLIII/LXXXV y grupo de "
                         "control sin vehículos en LXXXIX"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "total": col("total"), "light": col("light"),
                   "total3": col("total3")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred24(["TOTALSA", "ALTSALES", "IPG3361T3S",
                        "UMCSENT", "MRTSSM441USS", "CUSR0000SETA01",
                        "CUSR0000SETA02", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave24.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "autosales_summary.json", out)
    write_js(ROOT / "docs" / "autosales-data.js",
             "AUTOSALES_DATA", out)
    c = out["current"]
    print(f"Autos al {c['asof']}: ventas {c['total_saar_m']} M SAAR "
          f"(media 3m {c['total3_saar_m']}, percentil "
          f"{c['total3_percentile']}, {c['total_yoy_pct']}% i.a.), "
          f"ligeros {c['light_share_pct']}%, producción "
          f"{c['prod_yoy_pct']}% i.a., sentimiento {c['sentiment']}; "
          f"corr. ventas-sentimiento {c['corr_sales_sent_yoy']}, "
          f"forward SPY {c['corr_forward_spy']}; buckets SPY+12m "
          f"{[b['spy_fwd12_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
