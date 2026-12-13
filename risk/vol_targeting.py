#!/usr/bin/env python3
"""Volatility targeting sobre SPY y SOXL (ola 4) — datos reales, sin look-ahead.

Regla: peso w_t = min(1, vol_objetivo / RV_{t-1}), donde RV es la
volatilidad realizada de 21 sesiones (stdev de retornos log diarios,
anualizada x sqrt(252)) calculada SOLO con datos hasta t-1. Sin
apalancamiento (w en [0,1]); el resto en efectivo al 0%. Rebalanceo
diario con coste de 10 pb sobre el cambio de peso |w_t - w_{t-1}|
(primera posición paga coste de entrada). Buy & hold paga un coste
inicial equivalente de 10 pb, como en la ola 1.

Objetivos (fijados a priori, no optimizados): SPY 10/15/20% y
SOXL 30/50/70% — rejilla completa publicada, no solo el ganador.
Datos: caché local de yfinance de la ola 1 (precios ajustados),
corte verificado al ejecutar. Análisis/educación, no asesoramiento.

Uso: python risk/vol_targeting.py
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "strategies"))
import soxl_timing as st  # noqa: E402

COST_BP = 10.0
RV_WINDOW = 21
TARGETS = {"SPY": [0.10, 0.15, 0.20], "SOXL": [0.30, 0.50, 0.70]}
# arranque común SOXL (mismo que ola 1) para comparar en igualdad;
# SPY además desde su historia completa disponible tras la ventana RV.
SOXL_START = "2010-04-16"


def realised_vol(prices: pd.Series, window: int = RV_WINDOW) -> pd.Series:
    """RV anualizada con retornos log de las últimas `window` sesiones.

    El valor en la fecha t usa retornos hasta t inclusive; quien lo use
    para operar en t+1 debe desplazarlo (shift) — ver weights()."""
    logret = np.log(prices / prices.shift(1))
    return logret.rolling(window).std(ddof=1) * np.sqrt(252)


def weights(prices: pd.Series, target: float, cap: float = 1.0) -> pd.Series:
    """Peso para cada sesión t usando RV hasta t-1 (sin look-ahead)."""
    rv_lagged = realised_vol(prices).shift(1)
    w = (target / rv_lagged).clip(upper=cap)
    return w


def run(prices: pd.Series, target: float | None,
        cost_bp: float = COST_BP) -> dict:
    """target=None => buy & hold (w=1). Devuelve stats + equity diaria."""
    prices = prices.dropna()
    ret = prices.pct_change()
    if target is None:
        # mismo arranque que vol targeting: primera sesión con RV rezagada
        w = pd.Series(1.0, index=prices.index).where(
            realised_vol(prices).shift(1).notna())
    else:
        w = weights(prices, target)
    df = pd.DataFrame({"ret": ret, "w": w}).dropna()
    # coste sobre el cambio de peso; entrada inicial desde efectivo
    dw = df["w"].diff().abs()
    dw.iloc[0] = abs(df["w"].iloc[0])
    strat_ret = df["w"] * df["ret"] - (cost_bp / 10000.0) * dw
    equity = (1 + strat_ret).cumprod()
    equity = pd.concat([pd.Series([1.0], index=[df.index[0] - pd.Timedelta(days=1)]),
                        equity])
    dd = equity / equity.cummax() - 1
    years = (df.index[-1] - df.index[0]).days / 365.25
    vol = float(strat_ret.std(ddof=1) * np.sqrt(252))
    sharpe = float(strat_ret.mean() / strat_ret.std(ddof=1) * np.sqrt(252)) \
        if strat_ret.std(ddof=1) > 0 else 0.0
    turnover = float(dw.sum() / years)  # suma |dw| por año
    return {
        "target_vol_pct": None if target is None else round(target * 100, 0),
        "start": str(df.index[0].date()), "end": str(df.index[-1].date()),
        "n_days": int(len(df)),
        "final_multiple": round(float(equity.iloc[-1]), 3),
        "cagr_pct": round(float(equity.iloc[-1] ** (1 / years) - 1) * 100, 2),
        "vol_pct": round(vol * 100, 2),
        "sharpe": round(sharpe, 3),
        "max_drawdown_pct": round(float(dd.min()) * 100, 1),
        "max_dd_date": str(dd.idxmin().date()),
        "mean_weight": round(float(df["w"].mean()), 3),
        "median_weight": round(float(df["w"].median()), 3),
        "pct_days_full_weight": round(100 * float((df["w"] >= 0.999).mean()), 1),
        "pct_days_weight_below_half": round(100 * float((df["w"] < 0.5).mean()), 1),
        "turnover_per_year": round(turnover, 2),
        "total_cost_drag_pct_of_capital": round(
            100 * float(((cost_bp / 10000.0) * dw).sum()), 2),
        "_equity": equity, "_weights": df["w"],
    }


def weekly(series: pd.Series) -> tuple[list, list]:
    key = series.index.isocalendar()
    yw = list(zip(key["year"].astype(int), key["week"].astype(int)))
    keep = [i for i in range(len(series))
            if i == len(series) - 1 or yw[i] != yw[i + 1]]
    return ([str(series.index[i].date()) for i in keep],
            [round(float(series.iloc[i]), 4) for i in keep])


def main() -> int:
    px, source = st.load_prices(refresh=False)
    px = px.sort_index()
    cutoff = str(px.index.max().date())
    assert cutoff == "2026-12-11", cutoff

    out: dict = {}
    weekly_series: dict = {}
    for ticker, targets in TARGETS.items():
        prices = px[ticker].dropna()
        if ticker == "SOXL":
            # historia previa solo para calentar la RV; operar desde SOXL_START
            prices = prices.loc[:]
        rows = []
        bh = run(prices.loc[SOXL_START:] if ticker == "SOXL" else prices, None) \
            if ticker == "SPY" else None
        # Para SOXL el periodo operable arranca en SOXL_START pero la RV
        # usa precios anteriores: run() sobre serie completa y recorte no
        # sirve (equity empezaría antes); se pasa ventana con warm-up y se
        # normaliza. Implementación: operar sobre precios desde 21 sesiones
        # antes de SOXL_START y luego rebasar equity a SOXL_START.
        def run_window(target):
            if ticker != "SOXL":
                return run(prices, target)
            warm = prices.loc[prices.index <= pd.Timestamp(SOXL_START)]
            start_idx = max(0, len(warm) - RV_WINDOW - 2)
            window_prices = prices.iloc[start_idx:]
            r = run(window_prices, target)
            eq = r["_equity"]
            eq = eq.loc[eq.index >= pd.Timestamp(SOXL_START)]
            eq = eq / eq.iloc[0]
            # recomputar stats sobre el tramo publicado
            ret = eq.pct_change().dropna()
            dd = eq / eq.cummax() - 1
            years = (eq.index[-1] - eq.index[0]).days / 365.25
            r.update({
                "start": str(eq.index[0].date()),
                "n_days": int(len(ret)),
                "final_multiple": round(float(eq.iloc[-1]), 3),
                "cagr_pct": round(float(eq.iloc[-1] ** (1 / years) - 1) * 100, 2),
                "vol_pct": round(float(ret.std(ddof=1) * np.sqrt(252)) * 100, 2),
                "sharpe": round(float(ret.mean() / ret.std(ddof=1)
                                      * np.sqrt(252)), 3),
                "max_drawdown_pct": round(float(dd.min()) * 100, 1),
                "max_dd_date": str(dd.idxmin().date()),
                "_equity": eq,
                "_weights": r["_weights"].loc[eq.index[0]:],
            })
            r["mean_weight"] = round(float(r["_weights"].mean()), 3)
            r["median_weight"] = round(float(r["_weights"].median()), 3)
            r["pct_days_full_weight"] = round(
                100 * float((r["_weights"] >= 0.999).mean()), 1)
            r["pct_days_weight_below_half"] = round(
                100 * float((r["_weights"] < 0.5).mean()), 1)
            dw = r["_weights"].diff().abs().fillna(abs(r["_weights"].iloc[0]))
            r["turnover_per_year"] = round(float(dw.sum() / years), 2)
            r["total_cost_drag_pct_of_capital"] = round(
                100 * float(((COST_BP / 10000.0) * dw).sum()), 2)
            return r

        bh = run_window(None)
        rows.append(bh)
        for t in targets:
            rows.append(run_window(t))
        # serie semanal: buy&hold + objetivo central
        mid = targets[1]
        dates_bh, vals_bh = weekly(bh["_equity"])
        dates_vt, vals_vt = weekly(rows[2]["_equity"])
        # alinear a las fechas del buy&hold (misma rejilla semanal aprox.)
        vt = pd.Series(vals_vt, index=pd.to_datetime(dates_vt))
        vt = vt.reindex(pd.to_datetime(dates_bh), method="ffill")
        w_dates, w_vals = weekly(rows[2]["_weights"].astype(float))
        out[ticker] = {
            "targets_pct": [t * 100 for t in targets],
            "rows": [{k: v for k, v in r.items() if not k.startswith("_")}
                     for r in rows],
        }
        weekly_series[ticker] = {
            "dates": dates_bh, "buy_hold": vals_bh,
            "vol_target_mid": [round(float(v), 4) for v in vt],
            "mid_target_pct": mid * 100,
            "weight_dates": w_dates,
            "weight_mid": [round(v, 3) for v in w_vals],
        }

    payload = {
        "meta": {"source": source, "generated_by": "risk/vol_targeting.py",
                 "cutoff": cutoff, "cost_bp_on_weight_change": COST_BP,
                 "rv_window_sessions": RV_WINDOW,
                 "rule": "w_t = min(1, objetivo / RV21 hasta t-1); resto efectivo 0%; sin apalancamiento",
                 "spy_period": "historia completa tras calentar RV",
                 "soxl_period": f"desde {SOXL_START} (RV calentada con precios previos)"},
        "assets": out,
        "weekly_series": weekly_series,
    }
    (ROOT / "docs" / "voltarget-data.js").write_text(
        "window.VOLTARGET_DATA = " + json.dumps(payload) + ";\n",
        encoding="utf-8")
    (ROOT / "outputs" / "voltarget_summary.json").write_text(
        json.dumps({k: v for k, v in payload.items() if k != "weekly_series"},
                   indent=2, ensure_ascii=False), encoding="utf-8")
    for ticker in TARGETS:
        for r in out[ticker]["rows"]:
            print(ticker, r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
