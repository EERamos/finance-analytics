#!/usr/bin/env python3
"""XCIX. Pedidos core de capex: NEWORDER/ANDEVS contra SPY forward.

FRED mensual serie a serie: NEWORDER (pedidos nuevos de bienes
de capital no defensa sin aviones: el proxy clásico de inversión
empresarial en equipo), ANDEVS (envíos del mismo agregado, lo
que entra en el PIB), DGORDER (duraderos totales, con aviones y
defensa) e INDPRO/USREC. DGORDER ya apareció como proxy
manufacturero en la sección LV; aquí manda el core capex y la
pregunta es otra: ¿los pedidos de inversión adelantan a la bolsa
o solo coinciden con el ciclo? Interanual de la media de 3 meses
(nominal, sin deflactar: declarado), regímenes rezagados 1 mes
(publicación), SPY forward 12m, INDPRO forward 6m anualizado y
recesión en 12m (solapado). SPY yfinance ajustado mensual sin
mes parcial. Escenario: interanual supuesto -> bucket.
Uso: macro/capex_orders.py [--refresh]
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
from common.fred_wave23 import load_fred23, SOURCE as FRED_SOURCE

BUCKETS = [("Contracción (<−5%)", -np.inf, -5),
           ("Plano (−5–0%)", -5, 0),
           ("Crecimiento (0–5%)", 0, 5),
           ("Boom (>5%)", 5, np.inf)]


def bucket_of(yoy_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= yoy_pct < hi or (hi == np.inf and yoy_pct >= lo):
            return name
    return BUCKETS[0][0]


def yoy3m(s: pd.Series) -> pd.Series:
    """Interanual % de la media móvil de 3 meses."""
    m = s.rolling(3).mean()
    return (m / m.shift(12) - 1) * 100


def orders_shipments_gap(orders_yoy: float, ship_yoy: float) -> float:
    """Brecha pedidos − envíos (pp): cartera por entregar implícita."""
    return round(orders_yoy - ship_yoy, 2)


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    new = monthly(fred["NEWORDER"])
    ship = monthly(fred["ANDEVS"])
    dg = monthly(fred["DGORDER"])
    ind = monthly(fred["INDPRO"])
    usrec = monthly(fred["USREC"])
    spy = spy_monthly(prices)

    new_yoy, ship_yoy, dg_yoy = yoy3m(new), yoy3m(ship), yoy3m(dg)
    spy_fwd12 = (spy.shift(-12) / spy - 1) * 100
    spy_yoy = (spy / spy.shift(12) - 1) * 100
    ind_fwd6 = ((ind.shift(-6) / ind) ** 2 - 1) * 100
    rec_fwd12 = usrec.shift(-1).rolling(12).max().shift(-11)
    df = pd.DataFrame({"yoy": new_yoy.shift(1), "spy": spy_fwd12,
                       "ind": ind_fwd6, "rec": rec_fwd12}).dropna()

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["yoy"] >= lo) & (df["yoy"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "yoy_median_pct": round(float(seg["yoy"].median()), 2),
            "spy_fwd12_median_pct": round(float(seg["spy"].median()), 2),
            "spy_fwd12_mean_pct": round(float(seg["spy"].mean()), 2),
            "indpro_fwd6_median_pct": round(
                float(seg["ind"].median()), 2),
            "recession_share_pct": round(
                float(seg["rec"].mean()) * 100, 1)})

    # correlaciones: contemporánea, forward y mejor rezago
    # (corr(pedidos hoy, SPY en t+rezago); positivo = pedidos adelantan)
    common = pd.DataFrame({"yoy": new_yoy, "spy": spy_yoy}).dropna()
    lags = {k: float(common["yoy"].corr(common["spy"].shift(-k)))
            for k in range(-12, 13)}
    best_lag = max(lags, key=lambda k: lags[k])

    eras = []
    for lo, hi, label in [("1993-01-01", "2007-12-31", "1993–2007"),
                          ("2008-01-01", "2019-12-31", "2008–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg = new_yoy[lo:hi].dropna()
        eras.append({
            "era": label, "months": int(len(seg)),
            "new_yoy_median_pct": round(float(seg.median()), 2),
            "ship_yoy_median_pct": round(
                float(ship_yoy[lo:hi].median()), 2),
            "dg_yoy_median_pct": round(float(dg_yoy[lo:hi].median()), 2),
            "share_negative_pct": round(
                float((seg < 0).mean()) * 100, 1)})

    cur = {
        "asof": str(new.index[-1].date()),
        "neworder_musd": int(new.iloc[-1]),
        "shipments_musd": int(ship.iloc[-1]),
        "dgorder_musd": int(dg.iloc[-1]),
        "new_yoy_pct": round(float(new_yoy.iloc[-1]), 2),
        "new_yoy_percentile": pctile(new_yoy, float(new_yoy.iloc[-1])),
        "ship_yoy_pct": round(float(ship_yoy.iloc[-1]), 2),
        "dg_yoy_pct": round(float(dg_yoy.iloc[-1]), 2),
        "gap_pp": orders_shipments_gap(float(new_yoy.iloc[-1]),
                                       float(ship_yoy.iloc[-1])),
        "new_peak_musd": int(new.max()),
        "new_peak_date": str(new.idxmax().date()),
        "new_yoy_min_pct": round(float(new_yoy.min()), 2),
        "new_yoy_min_date": str(new_yoy.idxmin().date()),
        "new_yoy_max_pct": round(float(new_yoy.max()), 2),
        "new_yoy_max_date": str(new_yoy.idxmax().date()),
        "share_negative_pct": round(
            float((new_yoy.dropna() < 0).mean()) * 100, 1),
        "months": int(len(df)),
        "corr_contemp": round(float(common["yoy"].corr(
            common["spy"])), 3),
        "corr_forward12": round(float(df["yoy"].corr(df["spy"])), 3),
        "corr_indpro_fwd6": round(float(df["yoy"].corr(df["ind"])), 3),
        "best_lag_months": int(best_lag),
        "best_lag_corr": round(lags[best_lag], 3),
        "bucket_now": bucket_of(float(new_yoy.iloc[-1])),
    }
    grid = []
    for v in (-15, -10, -5, -2.5, 0, 2.5, 5, 10, 15):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"new_yoy_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "spy_fwd12_median_pct": b["spy_fwd12_median_pct"],
                     "indpro_fwd6_median_pct":
                         b["indpro_fwd6_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"new": new_yoy, "ship": ship_yoy,
                          "dg": dg_yoy}).dropna()
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "NEWORDER, ANDEVS, DGORDER, INDPRO, "
                           "USREC; SPY mensual",
                 "cutoff": cur["asof"],
                 "note": "core capex nominal sin deflactar, media "
                         "3m interanual; regímenes rezagados 1 mes "
                         "por publicación; forward solapado; "
                         "DGORDER ya fue proxy en la sección LV"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "new": col("new"), "ship": col("ship"),
                   "dg": col("dg")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred23(["NEWORDER", "ANDEVS", "DGORDER", "INDPRO",
                        "USREC"], refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave23.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "capex_summary.json", out)
    write_js(ROOT / "docs" / "capex-data.js", "CAPEX_DATA", out)
    c = out["current"]
    print(f"Core capex al {c['asof']}: pedidos {c['neworder_musd']} "
          f"M USD ({c['new_yoy_pct']}% i.a. media 3m, percentil "
          f"{c['new_yoy_percentile']}), envíos {c['ship_yoy_pct']}%, "
          f"duraderos {c['dg_yoy_pct']}%; corr. contemporánea "
          f"{c['corr_contemp']}, forward12 {c['corr_forward12']}, "
          f"mejor rezago {c['best_lag_months']}m "
          f"({c['best_lag_corr']}); buckets SPY fwd12 "
          f"{[b['spy_fwd12_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
