#!/usr/bin/env python3
"""Estructura temporal del VIX + payoffs de opciones (matemática pura).

Datos reales: yfinance (Yahoo Finance), niveles de cierre de ^VIX9D (9d),
^VIX (30d), ^VIX3M (3m) y ^VIX6M (6m) — volatilidad implícita del S&P 500
a distintos plazos. Caché gitignored data/cache_vix_term.csv; --refresh
fuerza descarga. Los payoffs (call/put/straddle largos) no usan datos:
son la fórmula de vencimiento, validada aquí contra docs/wave3.js.
Análisis/educación — no es asesoramiento de inversión.

Uso: python risk/options_iv.py [--refresh]
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_vix_term.csv"
TICKERS = {"VIX9D": "^VIX9D", "VIX": "^VIX", "VIX3M": "^VIX3M", "VIX6M": "^VIX6M"}
TENORS = {"VIX9D": 9, "VIX": 30, "VIX3M": 90, "VIX6M": 180}  # días aprox.


def load(refresh: bool = False) -> tuple[pd.DataFrame, str]:
    if not refresh and CACHE.exists():
        return (pd.read_csv(CACHE, parse_dates=["Date"]).set_index("Date"),
                "caché local de yfinance (Yahoo Finance); --refresh actualiza")
    import yfinance as yf
    frames = {}
    for name, t in TICKERS.items():
        df = yf.download(t, period="max", auto_adjust=False, progress=False)
        if df is None or len(df) == 0:
            raise RuntimeError(f"yfinance sin datos para {t}")
        close = df["Close"]
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]
        frames[name] = close.rename(name)
    out = pd.concat(frames.values(), axis=1, sort=True).sort_index()
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(CACHE, index_label="Date")
    return out, "yfinance (Yahoo Finance), niveles de cierre"


def payoff(strategy: str, spot: float, strike: float, premium: float) -> float:
    """P&L al vencimiento por acción. Prima = por opción; straddle paga 2."""
    if strategy == "call":
        return max(spot - strike, 0.0) - premium
    if strategy == "put":
        return max(strike - spot, 0.0) - premium
    if strategy == "straddle":
        return abs(spot - strike) - 2 * premium
    raise ValueError(strategy)


def breakevens(strategy: str, strike: float, premium: float) -> list[float]:
    if strategy == "call":
        return [strike + premium]
    if strategy == "put":
        return [strike - premium]
    return [strike - 2 * premium, strike + 2 * premium]


def curve_on(df: pd.DataFrame, date) -> dict:
    row = df.loc[date]
    return {"date": str(pd.Timestamp(date).date()),
            "values": {k: round(float(row[k]), 2) for k in TICKERS}}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    df, source = load(args.refresh)
    df = df.sort_index()
    starts = {k: str(df[k].first_valid_index().date()) for k in TICKERS}
    common = df.dropna()  # las 4 patas: desde que existe VIX9D (2011)
    slope = common["VIX3M"] - common["VIX"]          # contango si > 0
    front = common["VIX"] - common["VIX9D"]
    latest_date = common.index[-1]
    latest = curve_on(common, latest_date)
    median_curve = {k: round(float(common[k].median()), 2) for k in TICKERS}
    crisis_date = common["VIX"].idxmax()              # peor día del periodo común
    calm_date = common["VIX"].idxmin()
    # pendiente actual en percentil de su historia común
    slope_now = float(slope.iloc[-1])
    slope_pct = float(100 * (slope <= slope_now).mean())
    # curvas de ejemplo por régimen: mediana de días en contango / invertida
    contango_days = common[slope > 0]
    inverted_days = common[slope < 0]

    def median_of(sub):
        return {k: round(float(sub[k].median()), 2) for k in TICKERS}

    payload = {
        "meta": {"source": source, "generated_by": "risk/options_iv.py",
                 "cutoff": str(latest_date.date()), "starts": starts,
                 "tenors_days": TENORS,
                 "note": "VIX = IV del S&P 500; no es IV de SOXL ni de una acción"},
        "common_start": str(common.index[0].date()),
        "n_common": int(len(common)),
        "latest": latest,
        "median_curve": median_curve,
        "crisis_example": curve_on(common, crisis_date),
        "calm_example": curve_on(common, calm_date),
        "median_contango_curve": median_of(contango_days),
        "median_inverted_curve": median_of(inverted_days),
        "stats": {
            "slope_vix3m_minus_vix_now": round(slope_now, 2),
            "slope_median": round(float(slope.median()), 2),
            "slope_percentile_now": round(slope_pct, 1),
            "pct_days_contango_slope_pos": round(100 * float((slope > 0).mean()), 1),
            "pct_days_inverted_slope_neg": round(100 * float((slope < 0).mean()), 1),
            "pct_days_front_up_vix_gt_vix9d": round(100 * float((front > 0).mean()), 1),
            "pct_days_fully_upward": round(100 * float(
                ((common["VIX9D"] < common["VIX"]) &
                 (common["VIX"] < common["VIX3M"]) &
                 (common["VIX3M"] < common["VIX6M"])).mean()), 1),
            "pct_days_fully_downward": round(100 * float(
                ((common["VIX9D"] > common["VIX"]) &
                 (common["VIX"] > common["VIX3M"]) &
                 (common["VIX3M"] > common["VIX6M"])).mean()), 1),
            "vix_median_common": round(float(common["VIX"].median()), 2),
            "vix_max_common": round(float(common["VIX"].max()), 2),
            "vix_min_common": round(float(common["VIX"].min()), 2),
        },
        # referencia de payoff para validar el JS (K=100, prima=5)
        "payoff_reference": {
            s: {"breakevens": breakevens(s, 100.0, 5.0),
                "at_spot": {str(x): payoff(s, float(x), 100.0, 5.0)
                            for x in (80, 90, 100, 110, 120)}}
            for s in ("call", "put", "straddle")},
    }
    (ROOT / "docs" / "vix-term-data.js").write_text(
        "window.VIX_TERM_DATA = " + json.dumps(payload) + ";\n", encoding="utf-8")
    (ROOT / "outputs" / "vix_term_summary.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
