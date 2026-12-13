#!/usr/bin/env python3
"""LXV. Dinero y liquidez: M2, balance de la Fed y reservas vs SPY.

FRED: M2SL (M2 mensual, miles de millones USD), WALCL (activos
totales de la Fed, semanal en millones USD -> billones), WRESBAL
(saldos de reservas, semanal millones USD) y RRPONTSYD (repo
inverso overnight, diario en miles de millones USD). SPY mensual
yfinance (sin mes parcial). Pregunta honesta: ¿el crecimiento de
M2 o del balance adelanta a la bolsa, o solo coincide con el ciclo
de crisis? Correlaciones contemporáneas y forward, buckets por
crecimiento interanual del balance (QE/QT como signo, no como
etiqueta oficial) con SPY +12m rezagando el dato macro 1 mes
(solapado). M2 se redefinió en 2020 (ahorros incluidos): el salto
de nivel de 2020 no es «imprimir», se declara.
Uso: macro/money_liquidity.py [--refresh]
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
from common.fred_wave16 import load_fred16, SOURCE as FRED_SOURCE

BUCKETS = [("Balance <−5% i.a. (QT)", -np.inf, -5),
           ("−5–0% i.a.", -5, 0), ("0–10% i.a.", 0, 10),
           ("Balance >10% i.a. (QE)", 10, np.inf)]


def bucket_of(walcl_yoy_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= walcl_yoy_pct < hi or (hi == np.inf
                                        and walcl_yoy_pct >= lo):
            return name
    return BUCKETS[0][0]


def monthly_last(s: pd.Series) -> pd.Series:
    """Serie semanal/diaria FRED -> último dato de cada mes."""
    s = s.dropna().resample("ME").last().dropna()
    return s


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    m2 = monthly(fred["M2SL"]) / 1000.0            # billones USD
    walcl = monthly_last(fred["WALCL"]) / 1e6      # millones -> billones
    reserves = monthly_last(fred["WRESBAL"]) / 1e6
    onrrp = monthly_last(fred["RRPONTSYD"]) / 1000.0  # miles M -> billones
    spy = spy_monthly(prices)

    def yoy(s): return (s.pct_change(12) * 100).dropna()
    m2_yoy, walcl_yoy = yoy(m2), yoy(walcl)
    spy_12m = (spy.pct_change(12) * 100).dropna()
    spy_fwd12 = (spy.shift(-12) / spy - 1) * 100

    # buckets QE/QT: dato de balance rezagado 1 mes (publicación)
    df = pd.DataFrame({"walcl_yoy": walcl_yoy.shift(1),
                       "fwd": spy_fwd12}).dropna()
    buckets = []
    for name, lo, hi in BUCKETS:
        m = (df["walcl_yoy"] >= lo) & (df["walcl_yoy"] < hi)
        buckets.append({
            "bucket": name, "months": int(m.sum()),
            "spy_fwd12_median_pct": round(float(df.loc[m, "fwd"]
                                                .median()), 2),
            "spy_fwd12_mean_pct": round(float(df.loc[m, "fwd"]
                                              .mean()), 2),
            "pct_positive": round(float((df.loc[m, "fwd"] > 0)
                                        .mean()) * 100, 1)})
    # buckets M2 -> SPY forward (para el escenario)
    m2_buckets = []
    dfm = pd.DataFrame({"m2_yoy": m2_yoy.shift(1),
                        "fwd": spy_fwd12}).dropna()
    for name, lo, hi in [("M2 <0% i.a.", -np.inf, 0), ("0–5%", 0, 5),
                         ("5–10%", 5, 10), ("M2 >10% i.a.", 10, np.inf)]:
        m = (dfm["m2_yoy"] >= lo) & (dfm["m2_yoy"] < hi)
        m2_buckets.append({
            "bucket": name, "months": int(m.sum()),
            "spy_fwd12_median_pct": round(float(dfm.loc[m, "fwd"]
                                                .median()), 2),
            "pct_positive": round(float((dfm.loc[m, "fwd"] > 0)
                                        .mean()) * 100, 1)})

    def corr(a, b):
        d = pd.DataFrame({"a": a, "b": b}).dropna()
        return round(float(d["a"].corr(d["b"])), 3), int(len(d))

    c_m2_same, n_m2 = corr(m2_yoy, spy_12m)
    c_m2_fwd, _ = corr(m2_yoy.shift(1), spy_fwd12)
    c_w_same, n_w = corr(walcl_yoy, spy_12m)
    c_w_fwd, _ = corr(walcl_yoy.shift(1), spy_fwd12)

    peak_w = walcl.idxmax()
    cur = {
        "m2_trn": round(float(m2.iloc[-1]), 2),
        "m2_asof": str(m2.index[-1].date()),
        "m2_yoy_pct": round(float(m2_yoy.iloc[-1]), 2),
        "m2_yoy_percentile": pctile(m2_yoy, float(m2_yoy.iloc[-1])),
        "m2_yoy_max_pct": round(float(m2_yoy.max()), 1),
        "m2_yoy_max_date": str(m2_yoy.idxmax().date()),
        "m2_yoy_min_pct": round(float(m2_yoy.min()), 1),
        "m2_yoy_min_date": str(m2_yoy.idxmin().date()),
        "m2_pct_months_negative_yoy": round(
            float((m2_yoy < 0).mean()) * 100, 1),
        "walcl_trn": round(float(walcl.iloc[-1]), 2),
        "walcl_asof": str(fred["WALCL"].dropna().index[-1].date()),
        "walcl_yoy_pct": round(float(walcl_yoy.iloc[-1]), 2),
        "walcl_peak_trn": round(float(walcl.max()), 2),
        "walcl_peak_date": str(peak_w.date()),
        "walcl_vs_peak_pct": round(
            float(walcl.iloc[-1] / walcl.max() - 1) * 100, 1),
        "walcl_2007_trn": round(
            float(walcl.asof(pd.Timestamp("2007-12-31"))), 2),
        "reserves_trn": round(float(reserves.iloc[-1]), 2),
        "reserves_asof": str(fred["WRESBAL"].dropna().index[-1].date()),
        "reserves_peak_trn": round(float(reserves.max()), 2),
        "reserves_peak_date": str(reserves.idxmax().date()),
        "onrrp_busd": round(float(onrrp.iloc[-1]) * 1000, 2),
        "onrrp_asof": str(fred["RRPONTSYD"].dropna().index[-1].date()),
        "onrrp_peak_trn": round(float(onrrp.max()), 2),
        "onrrp_peak_date": str(onrrp.idxmax().date()),
        "corr_m2_spy_same_12m": c_m2_same,
        "corr_m2_spy_fwd12": c_m2_fwd,
        "corr_walcl_spy_same_12m": c_w_same,
        "corr_walcl_spy_fwd12": c_w_fwd,
        "months_m2": n_m2, "months_walcl": n_w,
        "spy_asof": str(spy.index[-1].date()),
    }
    grid = []
    for g in (-5, 0, 2.5, 5, 7.5, 10, 15, 20, 25):
        b = next(x for x in m2_buckets
                 if x["bucket"] == ("M2 <0% i.a." if g < 0 else
                                    "0–5%" if g < 5 else
                                    "5–10%" if g < 10
                                    else "M2 >10% i.a."))
        grid.append({"m2_yoy_pct": g, "bucket": b["bucket"],
                     "months": b["months"],
                     "spy_fwd12_median_pct": b["spy_fwd12_median_pct"],
                     "pct_positive": b["pct_positive"]})
    chart_idx = m2_yoy[m2_yoy.index >= "1990-01-01"].index
    walcl_chart = walcl_yoy.reindex(chart_idx)
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "M2SL, WALCL, WRESBAL, RRPONTSYD, SPY",
                 "cutoff": cur["walcl_asof"],
                 "note": "M2 redefinida en 2020 (cuentas de ahorro "
                         "incluidas: salto de nivel, no emisión); "
                         "QE/QT = signo del crecimiento interanual "
                         "del balance, no etiqueta oficial; forward "
                         "solapado con macro rezagada 1 mes"},
        "current": cur, "buckets": buckets, "m2_buckets": m2_buckets,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart_idx],
                   "m2_yoy": [round(float(v), 2)
                              for v in m2_yoy.reindex(chart_idx)],
                   "walcl_yoy": [None if pd.isna(v)
                                 else round(float(v), 2)
                                 for v in walcl_chart]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred16(["M2SL", "WALCL", "WRESBAL", "RRPONTSYD"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave16.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "liquidity_summary.json", out)
    write_js(ROOT / "docs" / "liquidity-data.js", "LIQUIDITY_DATA", out)
    c = out["current"]
    print(f"M2 {c['m2_trn']} billones {c['m2_yoy_pct']}% i.a. "
          f"({c['m2_asof']}) balance Fed {c['walcl_trn']} billones "
          f"({c['walcl_vs_peak_pct']}% vs pico) reservas "
          f"{c['reserves_trn']} ON RRP {c['onrrp_busd']} mil M "
          f"corr M2-SPY fwd {c['corr_m2_spy_fwd12']}")


if __name__ == "__main__":
    main()
