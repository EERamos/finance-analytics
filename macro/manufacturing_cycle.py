#!/usr/bin/env python3
"""LV. Ciclo manufacturero sin ISM: producción, capacidad, pedidos.

NAPM (ISM manufacturero) ya no responde en FRED (verificado
2026-12-13, serie retirada): proxies reales FRED mensuales IPMAN
(producción industrial manufacturera, índice), TCU/CUMFNS
(utilización de capacidad total/manufacturera, %) y DGORDER
(pedidos nuevos de bienes duraderos). Interanual de IPMAN y de
DGORDER (media 3m), buckets -> SPY forward 12m (yfinance mensual,
macro rezagada 1 mes por publicación, solapado) y lead-lag.
Sin EPS: no hay serie gratuita verificada de beneficios en el repo
(Shiller detenido en 2023); SPY es el proxy declarado.
Escenario: IPMAN interanual supuesto -> bucket.
Uso: macro/manufacturing_cycle.py [--refresh]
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
from common.fred_wave14 import load_fred14, SOURCE as FRED_SOURCE

BUCKETS = [("Contracción (<−5%)", -np.inf, -5), ("−5 a 0%", -5, 0),
           ("0 a +3%", 0, 3), ("Expansión (>+3%)", 3, np.inf)]


def bucket_of(ipman_yoy_pct: float) -> str:
    """Etiqueta del bucket de IPMAN interanual."""
    for name, lo, hi in BUCKETS:
        if lo <= ipman_yoy_pct < hi or (hi == np.inf
                                        and ipman_yoy_pct >= lo):
            return name
    return BUCKETS[0][0]


def lead_lag(x: pd.Series, y: pd.Series, lags) -> list[dict]:
    """corr(x hoy, y en t+rezago); rezago positivo = x adelanta."""
    out = []
    for lag in lags:
        d = pd.DataFrame({"x": x, "y": y.shift(-lag)}).dropna()
        out.append({"lag_months": int(lag), "n": int(len(d)),
                    "corr": round(float(d["x"].corr(d["y"])), 3)})
    return out


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    ipman = monthly(fred["IPMAN"])
    tcu, cumfns = monthly(fred["TCU"]), monthly(fred["CUMFNS"])
    dg = monthly(fred["DGORDER"])
    ip_yoy = (ipman / ipman.shift(12) - 1) * 100
    dg_yoy = (dg.rolling(3).mean() / dg.rolling(3).mean().shift(12)
              - 1) * 100
    spy = prices["SPY"].dropna().resample("ME").last().dropna()
    spy = spy[spy.index <= pd.Timestamp("2026-11-30")]
    spy_ret12 = (spy / spy.shift(12) - 1) * 100

    df = pd.DataFrame({"ip_yoy": ip_yoy.shift(1),  # rezago publicación
                       "tcu": tcu.shift(1), "spy": spy}).dropna()
    df["spy_fwd12"] = (df["spy"].shift(-12) / df["spy"] - 1) * 100
    df["spy_fwd6"] = (df["spy"].shift(-6) / df["spy"] - 1) * 100
    buckets = []
    for name, lo, hi in BUCKETS:
        mask = (df["ip_yoy"] >= lo) & (df["ip_yoy"] < hi)
        f12, f6 = df["spy_fwd12"][mask].dropna(), df["spy_fwd6"][mask].dropna()
        buckets.append({
            "bucket": name, "months": int(mask.sum()),
            "spy_fwd6_median_pct": round(float(f6.median()), 2)
            if len(f6) else None,
            "spy_fwd12_median_pct": round(float(f12.median()), 2)
            if len(f12) else None,
            "spy_fwd12_pct_positive": round(float((f12 > 0).mean()) * 100, 1)
            if len(f12) else None})
    grid = []
    for v in (-10, -5, -2, 0, 2, 4, 6):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"ipman_yoy_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "spy_fwd12_median_pct": b["spy_fwd12_median_pct"],
                     "spy_fwd12_pct_positive":
                         b["spy_fwd12_pct_positive"]})
    ll = lead_lag(ip_yoy, spy_ret12, (-12, -6, -3, 0, 3, 6, 12))
    # TCU: nivel alto = ¿techo cíclico? buckets por terciles fijos
    tcu_buckets = []
    for name, lo, hi in [("TCU <75%", -np.inf, 75), ("75–80%", 75, 80),
                         ("TCU >80%", 80, np.inf)]:
        mask = (df["tcu"] >= lo) & (df["tcu"] < hi)
        f12 = df["spy_fwd12"][mask].dropna()
        tcu_buckets.append({
            "bucket": name, "months": int(mask.sum()),
            "spy_fwd12_median_pct": round(float(f12.median()), 2)
            if len(f12) else None,
            "spy_fwd12_pct_positive": round(float((f12 > 0).mean()) * 100, 1)
            if len(f12) else None})
    ip_cur = ip_yoy.dropna()
    cur = {
        "ipman_yoy_pct": round(float(ip_cur.iloc[-1]), 2),
        "ipman_asof": str(ip_cur.index[-1].date()),
        "ipman_yoy_percentile": pctile(ip_cur, float(ip_cur.iloc[-1])),
        "ipman_yoy_median_pct": round(float(ip_cur.median()), 2),
        "ipman_yoy_min_pct": round(float(ip_cur.min()), 1),
        "ipman_yoy_min_date": str(ip_cur.idxmin().date()),
        "tcu_pct": round(float(tcu.dropna().iloc[-1]), 1),
        "tcu_percentile": pctile(tcu, float(tcu.dropna().iloc[-1])),
        "tcu_median_pct": round(float(tcu.median()), 1),
        "tcu_max_pct": round(float(tcu.max()), 1),
        "tcu_max_date": str(tcu.idxmax().date()),
        "cumfns_pct": round(float(cumfns.dropna().iloc[-1]), 1),
        "dgorder_yoy_pct": round(float(dg_yoy.dropna().iloc[-1]), 2),
        "dgorder_asof": str(dg_yoy.dropna().index[-1].date()),
        "months_ipman_negative_yoy": int((ip_cur < 0).sum()),
        "pct_months_ipman_negative": round(float((ip_cur < 0).mean()) * 100, 1),
        "corr_ip_yoy_spy_fwd12": round(float(
            df["ip_yoy"].corr(df["spy_fwd12"])), 3),
        "corr_ip_yoy_spy_same12": round(float(
            pd.DataFrame({"x": ip_yoy, "y": spy_ret12}).dropna()
            .corr().iloc[0, 1]), 3),
        "common_start": str(df.index[0].date()),
        "common_months": int(len(df)),
    }
    chart = pd.DataFrame({"ip_yoy": ip_yoy, "dg_yoy": dg_yoy})
    chart = chart[chart.index >= "1993-01-31"]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "IPMAN, TCU, CUMFNS, DGORDER (FRED); SPY "
                           "(yfinance mensual). NAPM/ISM retirado de "
                           "FRED: proxies, no ISM",
                 "cutoff": cur["ipman_asof"],
                 "note": "IPMAN/TCU revisables; DGORDER nominal y "
                         "volátil (media 3m interanual); forward "
                         "solapado con macro rezagada 1 mes; sin EPS"},
        "current": cur, "buckets": buckets, "tcu_buckets": tcu_buckets,
        "scenario_grid": grid, "lead_lag": ll,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "ip_yoy": [None if pd.isna(v) else round(float(v), 2)
                              for v in chart["ip_yoy"]],
                   "dg_yoy": [None if pd.isna(v) else round(float(v), 2)
                              for v in chart["dg_yoy"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred14(["IPMAN", "TCU", "CUMFNS", "DGORDER"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave14.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "manufacturing_summary.json", out)
    write_js(ROOT / "docs" / "manufacturing-data.js",
             "MANUFACTURING_DATA", out)
    c = out["current"]
    print(f"IPMAN i.a. {c['ipman_yoy_pct']}% ({c['ipman_asof']}, pct "
          f"{c['ipman_yoy_percentile']}) TCU {c['tcu_pct']}% (pct "
          f"{c['tcu_percentile']}) DGORDER i.a. {c['dgorder_yoy_pct']}% "
          f"corr fwd12 {c['corr_ip_yoy_spy_fwd12']}")


if __name__ == "__main__":
    main()
