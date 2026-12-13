#!/usr/bin/env python3
"""Volatilidad implícita vs realizada y prima de riesgo de varianza.

^VIX = volatilidad implícita anualizada (%) de opciones del S&P 500 a
30 días. Se compara con la volatilidad realizada de SPY:
  - RV pasada 21 sesiones: desv. típica de retornos log diarios de las
    últimas 21 sesiones × √252 × 100 (lo que ya pasó).
  - RV futura 21 sesiones: lo mismo con las 21 sesiones SIGUIENTES
    (lo que el VIX intentaba anticipar; solo calculable ex post).
Prima (ex post) = VIX_t − RV_futura_t. Si suele ser positiva, quien
vende opciones/volatilidad cobró de media más de lo que luego se movió
el mercado — a cambio de asumir las colas (2020, 2008).
Límites, sin maquillaje:
  - El VIX es del S&P 500, NO de SOXL. No hay historia gratuita de
    volatilidad implícita de SOXL: yfinance solo expone la cadena de
    opciones vigente (comprobado 2026-12-13), sin historia. Por eso
    SOXL aparece solo con su volatilidad REALIZADA, como contexto del
    decay, nunca como «IV de SOXL».
  - RV con cierres diarios ignora el movimiento intradía; el VIX usa
    opciones de 30 días naturales ≈ 21 sesiones, aproximación estándar.
  - La prima media esconde la asimetría: meses de calma ganando poco,
    crisis perdiendo mucho (ver peores lecturas).
Datos: yfinance (^VIX desde 1990; SPY desde 1993; la comparación arranca
con SPY). Análisis/educación únicamente — no es asesoramiento.
Uso: python risk/vol_premium.py [--refresh]
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from risk_data import load_risk_prices, series_payload, write_js  # noqa: E402

WIN = 21


def realized_vol(price: pd.Series, win: int = WIN) -> pd.Series:
    """RV anualizada (%) trailing: stdev de retornos log × √252."""
    logret = np.log(price / price.shift(1))
    return logret.rolling(win).std() * np.sqrt(252) * 100


def forward_realized_vol(price: pd.Series, win: int = WIN) -> pd.Series:
    """RV de las `win` sesiones siguientes (ex post, sin look-ahead útil)."""
    return realized_vol(price, win).shift(-win)


def _stats(s: pd.Series) -> dict:
    s = s.dropna()
    return {"mean": round(float(s.mean()), 1), "median": round(float(s.median()), 1),
            "p10": round(float(s.quantile(0.10)), 1),
            "p90": round(float(s.quantile(0.90)), 1),
            "max": round(float(s.max()), 1), "max_date": str(s.idxmax().date()),
            "min": round(float(s.min()), 1), "min_date": str(s.idxmin().date())}


def analyse(px: pd.DataFrame) -> dict:
    df = pd.DataFrame(index=px.index)
    df["VIX"] = px["VIX"]
    # cada serie sobre su propio calendario: el índice unión tiene huecos
    # (días en que cotiza ^VIX y no SPY) que envenenarían la ventana rodante
    df["RV"] = realized_vol(px["SPY"].dropna())
    df["RVFWD"] = forward_realized_vol(px["SPY"].dropna())
    df["SOXLRV"] = realized_vol(px["SOXL"].dropna())
    df["SPREAD_PAST"] = df["VIX"] - df["RV"]      # VIX vs lo ya ocurrido
    df["PREMIUM"] = df["VIX"] - df["RVFWD"]       # prima ex post
    core = df.dropna(subset=["VIX", "RV"])
    prem = df.dropna(subset=["PREMIUM"])
    out = {
        "start": str(core.index[0].date()), "end": str(core.index[-1].date()),
        "cutoff": str(px[["SPY", "VIX"]].dropna(how="all").index[-1].date()),
        "vix": _stats(core["VIX"]), "rv21": _stats(core["RV"]),
        "spread_vs_past": {**_stats(core["SPREAD_PAST"]),
                           "pct_time_positive": round(
                               float((core["SPREAD_PAST"] > 0).mean()) * 100, 1)},
        "premium_expost": {**_stats(prem["PREMIUM"]),
                           "pct_time_positive": round(
                               float((prem["PREMIUM"] > 0).mean()) * 100, 1),
                           "n_obs": int(len(prem))},
        "corr_vix_rv_past": round(float(core["VIX"].corr(core["RV"])), 2),
        "corr_vix_rv_fwd": round(float(prem["VIX"].corr(prem["RVFWD"])), 2),
        "vix_now": round(float(core["VIX"].iloc[-1]), 1),
        "rv_now": round(float(core["RV"].iloc[-1]), 1),
        "soxl_rv": {**_stats(df["SOXLRV"]),
                    "start": str(df["SOXLRV"].dropna().index[0].date())},
        "spy_rv_same_window_median": round(float(
            df["RV"].loc[df["SOXLRV"].dropna().index].median()), 1),
        "by_decade": [],
        "worst_premium_days": [
            {"date": str(d.date()), "premium": round(float(v), 1),
             "vix": round(float(prem.loc[d, "VIX"]), 1),
             "rv_fwd": round(float(prem.loc[d, "RVFWD"]), 1)}
            for d, v in prem["PREMIUM"].nsmallest(5).items()],
    }
    for decade, g in prem.groupby(prem.index.year // 10 * 10):
        if len(g) < 200:
            continue
        out["by_decade"].append({
            "decade": f"{int(decade)}s", "n": int(len(g)),
            "vix_median": round(float(g["VIX"].median()), 1),
            "rv_fwd_median": round(float(g["RVFWD"].median()), 1),
            "premium_median": round(float(g["PREMIUM"].median()), 1),
            "premium_mean": round(float(g["PREMIUM"].mean()), 1),
            "pct_positive": round(float((g["PREMIUM"] > 0).mean()) * 100, 1)})
    out["series"] = series_payload(df, ["VIX", "RV", "RVFWD", "SOXLRV"], nd=2)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    px, source = load_risk_prices(refresh=args.refresh)
    res = analyse(px)
    res["source"] = source
    write_js("vol", "VOL_DATA", res)
    print(json.dumps({k: v for k, v in res.items() if k != "series"},
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
