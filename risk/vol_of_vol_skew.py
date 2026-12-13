#!/usr/bin/env python3
"""LVII. Volatilidad de la volatilidad y coste de la cola: VVIX/SKEW.

yfinance diario: ^VVIX (volatilidad implícita del VIX, desde 2007),
^SKEW (índice CBOE de sesgo, desde 1990: cuánto más caras son las
puts fuera de dinero frente a calls), ^VIX y SPY. Mensual fin de
mes: buckets de VVIX y de SKEW -> SPY forward 1/3/6 meses y peor
caída intraperiodo a 6 meses (diario), solapado. Pregunta honesta:
¿nivel alto de SKEW/VVIX anticipa caídas, o solo marca que la
protección ya es cara cuando todos la quieren? Sin precios de
opciones: VVIX/SKEW son índices, no el coste ejecutable de una put.
Escenario: VVIX supuesto -> bucket histórico.
Uso: risk/vol_of_vol_skew.py [--refresh]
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

VVIX_BUCKETS = [("VVIX <80", -np.inf, 80), ("80–100", 80, 100),
                ("100–120", 100, 120), ("VVIX >120", 120, np.inf)]
SKEW_BUCKETS = [("SKEW <120", -np.inf, 120), ("120–135", 120, 135),
                ("135–150", 135, 150), ("SKEW >150", 150, np.inf)]


def bucket_of(value: float, buckets=VVIX_BUCKETS) -> str:
    """Etiqueta del bucket de VVIX (o SKEW si se pasa su lista)."""
    for name, lo, hi in buckets:
        if lo <= value < hi or (hi == np.inf and value >= lo):
            return name
    return buckets[0][0]


def forward_stats(df: pd.DataFrame, col: str, buckets) -> list[dict]:
    out = []
    for name, lo, hi in buckets:
        mask = (df[col] >= lo) & (df[col] < hi)
        row = {"bucket": name, "months": int(mask.sum())}
        for h in (1, 3, 6):
            f = df[f"fwd{h}"][mask].dropna()
            row[f"spy_fwd{h}m_median_pct"] = (
                round(float(f.median()), 2) if len(f) else None)
            row[f"spy_fwd{h}m_pct_negative"] = (
                round(float((f < 0).mean()) * 100, 1) if len(f) else None)
        w = df["worst_dd_6m"][mask].dropna()
        row["worst_dd_6m_median_pct"] = (round(float(w.median()), 2)
                                         if len(w) else None)
        out.append(row)
    return out


def build(prices: pd.DataFrame) -> dict:
    px = prices[["^VVIX", "^SKEW", "^VIX", "SPY"]].copy()
    monthly = px.resample("ME").last()
    monthly = monthly[monthly.index <= pd.Timestamp("2026-11-30")]
    spy_d = px["SPY"].dropna()
    # peor caída desde el cierre de fin de mes en los 6 meses siguientes
    worst = []
    for t in monthly.index:
        seg = spy_d[(spy_d.index > t)
                    & (spy_d.index <= t + pd.DateOffset(months=6))]
        base = monthly.loc[t, "SPY"]
        worst.append(float(seg.min() / base - 1) * 100
                     if len(seg) > 60 and pd.notna(base) else np.nan)
    monthly["worst_dd_6m"] = worst
    for h in (1, 3, 6):
        monthly[f"fwd{h}"] = (monthly["SPY"].shift(-h)
                              / monthly["SPY"] - 1) * 100
    vvix_df = monthly.dropna(subset=["^VVIX"])
    skew_df = monthly.dropna(subset=["^SKEW", "SPY"])
    vvix_buckets = forward_stats(vvix_df, "^VVIX", VVIX_BUCKETS)
    skew_buckets = forward_stats(skew_df, "^SKEW", SKEW_BUCKETS)
    grid = []
    for v in (70, 80, 90, 100, 110, 120, 140):
        b = next(x for x in vvix_buckets
                 if x["bucket"] == bucket_of(v))
        grid.append({"vvix": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "spy_fwd6m_median_pct": b["spy_fwd6m_median_pct"],
                     "worst_dd_6m_median_pct":
                         b["worst_dd_6m_median_pct"]})

    def stats(col: str) -> dict:
        s = px[col].dropna()
        return {"current": round(float(s.iloc[-1]), 2),
                "asof": str(s.index[-1].date()),
                "percentile": pctile(s, float(s.iloc[-1])),
                "median": round(float(s.median()), 1),
                "max": round(float(s.max()), 1),
                "max_date": str(s.idxmax().date()),
                "min": round(float(s.min()), 1),
                "start": str(s.index[0].date())}
    vv, sk, vx = stats("^VVIX"), stats("^SKEW"), stats("^VIX")
    cur = {
        "vvix": vv, "skew": sk, "vix": vx,
        "vvix_vix_ratio": round(vv["current"] / vx["current"], 2),
        "corr_vvix_fwd6": round(float(
            vvix_df["^VVIX"].corr(vvix_df["fwd6"])), 3),
        "corr_skew_fwd6": round(float(
            skew_df["^SKEW"].corr(skew_df["fwd6"])), 3),
        "corr_vvix_worst_dd6": round(float(
            vvix_df["^VVIX"].corr(vvix_df["worst_dd_6m"])), 3),
        "corr_skew_worst_dd6": round(float(
            skew_df["^SKEW"].corr(skew_df["worst_dd_6m"])), 3),
        "corr_vvix_vix_daily": round(float(
            px[["^VVIX", "^VIX"]].dropna().corr().iloc[0, 1]), 3),
        "vvix_months": int(len(vvix_df)), "skew_months": int(len(skew_df)),
    }
    chart = monthly[monthly.index >= "2007-01-31"]
    return {
        "meta": {"source": SOURCE,
                 "series": "^VVIX (desde 2007), ^SKEW (desde 1990), "
                           "^VIX, SPY ajustado; mensual fin de mes",
                 "cutoff": vv["asof"],
                 "note": "índices CBOE vía Yahoo, no precios de puts "
                         "ejecutables; forward solapado; VVIX no "
                         "cubre la GFC completa en mensual desde 2007 "
                         "(sí 2008-09)"},
        "current": cur, "vvix_buckets": vvix_buckets,
        "skew_buckets": skew_buckets, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "vvix": [None if pd.isna(v) else round(float(v), 1)
                            for v in chart["^VVIX"]],
                   "skew": [None if pd.isna(v) else round(float(v), 1)
                            for v in chart["^SKEW"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(["SPY", "MXN=X", "^VVIX", "^SKEW", "^VIX"],
                  refresh=args.refresh, cache_name="cache_wave14.csv")
    out = build(prices)
    write_json(ROOT / "outputs" / "tailhedge_summary.json", out)
    write_js(ROOT / "docs" / "tailhedge-data.js", "TAILHEDGE_DATA", out)
    c = out["current"]
    print(f"VVIX {c['vvix']['current']} (pct {c['vvix']['percentile']}, "
          f"{c['vvix']['asof']}) SKEW {c['skew']['current']} (pct "
          f"{c['skew']['percentile']}) VIX {c['vix']['current']} "
          f"corr VVIX-fwd6 {c['corr_vvix_fwd6']} SKEW-fwd6 "
          f"{c['corr_skew_fwd6']}")


if __name__ == "__main__":
    main()
