#!/usr/bin/env python3
"""LII. Ratio cobre/oro vs rendimiento 10 años: ¿señal de crecimiento?

El relato: cobre = industria, oro = refugio; su ratio «predice» el
10 años. Test honesto con futuros continuos yfinance HG=F (cobre
$/lb) y GC=F (oro $/oz) mensuales desde 2000-09 contra DGS10 FRED
(media mensual). Correlación de niveles (sospechosa: series con
tendencia), de cambios a 12 meses, por eras, lead-lag y falsas
señales (cuartiles del cambio del ratio -> cambio forward del
rendimiento). Oro LBMA en FRED (GOLDAMGBD228NLBM) falló al
verificar 2026-12-13: por eso futuro continuo, con roll.
Escenario: cambio 12m supuesto del ratio -> bucket histórico.
Uso: .venv/bin/python macro/copper_gold_ratio.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.fred_wave11 import pctile
from common.fred_wave13 import load_fred13, SOURCE as FRED_SOURCE

ERAS = [("2000–2009", "2000-09-30", "2009-12-31"),
        ("2010–2019", "2010-01-31", "2019-12-31"),
        ("2020–2026", "2020-01-31", "2026-11-30")]
BUCKETS = [("<−20%", -np.inf, -20), ("−20 a −5%", -20, -5),
           ("−5 a +5%", -5, 5), ("+5 a +20%", 5, 20),
           (">+20%", 20, np.inf)]


def bucket_of(ratio_chg_pct: float) -> str:
    """Etiqueta del bucket de cambio 12m del ratio cobre/oro."""
    for name, lo, hi in BUCKETS:
        if lo <= ratio_chg_pct < hi or (hi == np.inf
                                        and ratio_chg_pct >= lo):
            return name
    return BUCKETS[0][0]


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    px = prices[["HG=F", "GC=F"]].resample("ME").last()
    px = px[(px.index >= pd.Timestamp("2000-09-01"))
            & (px.index <= pd.Timestamp("2026-11-30"))].dropna()
    ratio = px["HG=F"] / px["GC=F"] * 1000  # escala legible
    dgs10_m = fred["DGS10"].dropna().resample("ME").mean()
    df = pd.DataFrame({"ratio": ratio, "y10": dgs10_m}).dropna()
    df["ratio_chg12"] = (df["ratio"] / df["ratio"].shift(12) - 1) * 100
    df["y_chg12_pp"] = df["y10"] - df["y10"].shift(12)
    d = df.dropna().copy()
    eras = []
    for name, a, b in ERAS:
        seg = d[(d.index >= a) & (d.index <= b)]
        eras.append({
            "era": name, "months": int(len(seg)),
            "corr_levels": round(float(seg["ratio"].corr(seg["y10"])), 3),
            "corr_changes12": round(
                float(seg["ratio_chg12"].corr(seg["y_chg12_pp"])), 3),
            "ratio_chg_median_pct": round(
                float(seg["ratio_chg12"].median()), 1),
            "y_chg_median_pp": round(float(seg["y_chg12_pp"].median()), 2)})
    roll_corr = d["ratio_chg12"].rolling(36).corr(d["y_chg12_pp"]).dropna()
    buckets = []
    for name, lo, hi in BUCKETS:
        mask = (d["ratio_chg12"] >= lo) & (d["ratio_chg12"] < hi)
        g = d[mask]
        f6 = (d["y10"].shift(-6) - d["y10"])[mask].dropna()
        f12 = (d["y10"].shift(-12) - d["y10"])[mask].dropna()
        buckets.append({
            "bucket": name, "months": int(len(g)),
            "y_chg12_same_median_pp": round(
                float(g["y_chg12_pp"].median()), 2),
            "y_fwd6_median_pp": round(float(f6.median()), 2)
            if len(f6) else None,
            "y_fwd12_median_pp": round(float(f12.median()), 2)
            if len(f12) else None,
            "pct_y_up_fwd12": round(float((f12 > 0).mean()) * 100, 1)
            if len(f12) else None})
    grid = []
    for v in (-30, -20, -10, 0, 10, 20, 30):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"ratio_chg_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "y_fwd12_median_pp": b["y_fwd12_median_pp"],
                     "pct_y_up_fwd12": b["pct_y_up_fwd12"]})
    lead = []
    for lag in (-12, -6, -3, 0, 3, 6, 12):
        dd = pd.DataFrame({"x": d["ratio_chg12"],
                           "y": d["y_chg12_pp"].shift(-lag)}).dropna()
        lead.append({"lag_months": lag, "n": int(len(dd)),
                     "corr": round(float(dd["x"].corr(dd["y"])), 3)})
    # falsas señales: ratio sube fuerte (>20% 12m) y el 10a cae a 12m
    strong_up = d[d["ratio_chg12"] > 20]
    fwd_up = (d["y10"].shift(-12) - d["y10"])[strong_up.index].dropna()
    strong_dn = d[d["ratio_chg12"] < -20]
    fwd_dn = (d["y10"].shift(-12) - d["y10"])[strong_dn.index].dropna()
    cur = {
        "asof_month": str(df.index[-1].date()),
        "start_month": str(df.index[0].date()),
        "months": int(len(df)),
        "ratio_x1000": round(float(df["ratio"].iloc[-1]), 3),
        "ratio_percentile": pctile(df["ratio"],
                                   float(df["ratio"].iloc[-1])),
        "ratio_max": round(float(df["ratio"].max()), 3),
        "ratio_max_date": str(df["ratio"].idxmax().date()),
        "ratio_min": round(float(df["ratio"].min()), 3),
        "ratio_min_date": str(df["ratio"].idxmin().date()),
        "ratio_chg12_pct": round(float(d["ratio_chg12"].iloc[-1]), 1),
        "y10_pct": round(float(df["y10"].iloc[-1]), 2),
        "y_chg12_pp": round(float(d["y_chg12_pp"].iloc[-1]), 2),
        "corr_levels": round(float(df["ratio"].corr(df["y10"])), 3),
        "corr_changes12": round(
            float(d["ratio_chg12"].corr(d["y_chg12_pp"])), 3),
        "roll36_corr_current": round(float(roll_corr.iloc[-1]), 3),
        "roll36_corr_median": round(float(roll_corr.median()), 3),
        "roll36_corr_min": round(float(roll_corr.min()), 3),
        "roll36_pct_negative": round(
            float((roll_corr < 0).mean()) * 100, 1),
        "strong_up_months": int(len(fwd_up)),
        "strong_up_false_pct": round(
            float((fwd_up <= 0).mean()) * 100, 1) if len(fwd_up) else None,
        "strong_dn_months": int(len(fwd_dn)),
        "strong_dn_false_pct": round(
            float((fwd_dn >= 0).mean()) * 100, 1) if len(fwd_dn) else None,
    }
    ratio_idx = df["ratio"] / df["ratio"].iloc[0] * 100
    return {
        "meta": {"source": SOURCE + "; " + FRED_SOURCE,
                 "series": "HG=F, GC=F, DGS10",
                 "cutoff": cur["asof_month"],
                 "note": "futuros continuos (roll, no spot); ratio "
                         "x1000 solo escala; DGS10 media mensual; "
                         "corr. de niveles con tendencia = sospechosa; "
                         "forward solapado descriptivo"},
        "current": cur, "eras": eras, "buckets": buckets,
        "scenario_grid": grid, "lead_lag": lead,
        "series": {"dates": [str(x.date()) for x in df.index],
                   "ratio_index": [round(float(v), 1) for v in ratio_idx],
                   "y10": [round(float(v), 2) for v in df["y10"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred13(["DGS10"], refresh=args.refresh)
    prices = load(["RSP", "SPY", "HG=F", "GC=F"], refresh=False,
                  cache_name="cache_wave13.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "coppergold_summary.json", out)
    write_js(ROOT / "docs" / "coppergold-data.js", "COPPERGOLD_DATA", out)
    c = out["current"]
    print(f"Cu/Au x1000 {c['ratio_x1000']} ({c['asof_month']}, pct "
          f"{c['ratio_percentile']}, 12m {c['ratio_chg12_pct']}%) "
          f"10a {c['y10_pct']}% corr cambios {c['corr_changes12']} "
          f"niveles {c['corr_levels']}")


if __name__ == "__main__":
    main()
