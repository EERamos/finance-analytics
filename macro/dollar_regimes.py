#!/usr/bin/env python3
"""XXXVII. Dólar (DXY) por regímenes: quién gana con dólar fuerte.

Fuentes reales:
- yfinance DX-Y.NYB = índice dólar ICE (DXY, desde 1971; cesta
  EUR/JPY/GBP/CAD/SEK/CHF). No es el dólar amplio de la Fed.
- FRED DTWEXBGS = dólar amplio nominal (desde 2006) como contraste.
- yfinance ajustado: SPY, EFA, EEM, GLD, DBC, TLT, UUP.
Régimen mensual por variación interanual del DXY rezagada un mes
(sin look-ahead): dólar débil (<-5%), estable (-5..+5%), fuerte
(>+5%). Retornos mensuales por activo en el bloque común desde
2007 (lo limita UUP/DBC) y forward 12m por régimen (solapado).
Betas mensuales activo~ΔDXY para el escenario: impacto aprox. =
beta × shock del dólar (aritmética etiquetada, no predicción).
Uso: .venv/bin/python macro/dollar_regimes.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.finance_stats import equity_stats, weekly
from common.fred_wave10 import load_fred10, SOURCE as FRED_SOURCE

TICKERS = ["DX-Y.NYB", "SPY", "EFA", "EEM", "GLD", "DBC", "TLT", "UUP"]
ASSETS = ["SPY", "EFA", "EEM", "GLD", "DBC", "TLT"]
LABELS = {"SPY": "SPY · acciones EE. UU.", "EFA": "EFA · desarrollados ex-EE. UU.",
          "EEM": "EEM · emergentes", "GLD": "GLD · oro",
          "DBC": "DBC · commodities", "TLT": "TLT · Tesoro 20a+"}
REGIMES = [("Dólar débil (<−5% i.a.)", -np.inf, -5.0),
           ("Estable (−5% a +5%)", -5.0, 5.0),
           ("Dólar fuerte (>+5% i.a.)", 5.0, np.inf)]


def regime_of(dxy_yoy_pct: float) -> str:
    for name, lo, hi in REGIMES:
        if lo <= dxy_yoy_pct < hi:
            return name
    return REGIMES[-1][0]


def beta_impact_pct(beta: float, shock_pct: float) -> float:
    """Impacto aprox. (%) = beta × shock del DXY (%). Aritmética."""
    return beta * shock_pct


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    dxy = prices["DX-Y.NYB"].dropna()
    broad = fred["DTWEXBGS"].dropna()
    cur = float(dxy.iloc[-1])
    dxy_m = dxy.resample("ME").last()
    # excluir el mes en curso incompleto (corte a mitad de mes)
    if dxy.index[-1].day < 25:
        dxy_m = dxy_m.iloc[:-1]
    yoy = (dxy_m.pct_change(12) * 100).dropna()
    current = {"asof": str(dxy.index[-1].date()), "dxy": round(cur, 2),
               "percentile_since_1971": round(float((dxy <= cur).mean()) * 100, 1),
               "max": round(float(dxy.max()), 2),
               "max_date": str(dxy.idxmax().date()),
               "min": round(float(dxy.min()), 2),
               "min_date": str(dxy.idxmin().date()),
               "dd_from_max_pct": round(float(cur / dxy.max() - 1) * 100, 1),
               "yoy_pct": round(float(yoy.iloc[-1]), 2),
               "regime": regime_of(float(yoy.iloc[-1])),
               "broad_asof": str(broad.index[-1].date()),
               "broad": round(float(broad.iloc[-1]), 2),
               "broad_percentile": round(float((broad <= broad.iloc[-1]).mean()) * 100, 1)}
    # episodios extremos de 12 meses (mensual)
    episodes = {
        "strongest_12m": {"end": str(yoy.idxmax().date()),
                          "yoy_pct": round(float(yoy.max()), 1)},
        "weakest_12m": {"end": str(yoy.idxmin().date()),
                        "yoy_pct": round(float(yoy.min()), 1)},
        "pct_months_strong_since_1971": round(float((yoy > 5).mean()) * 100, 1),
        "pct_months_weak_since_1971": round(float((yoy < -5).mean()) * 100, 1)}
    px_m = prices[ASSETS + ["UUP"]].resample("ME").last()
    px_m = px_m.loc[:dxy_m.index[-1]]  # sin mes parcial
    rets = px_m.pct_change() * 100
    dxy_ret_m = dxy_m.pct_change() * 100
    df = rets.join(yoy.rename("dxy_yoy")).join(dxy_ret_m.rename("dxy_m"))
    df["yoy_lag"] = df["dxy_yoy"].shift(1)
    df["regime"] = df["yoy_lag"].apply(
        lambda v: regime_of(v) if pd.notna(v) else None)
    df = df.dropna(subset=ASSETS + ["UUP", "yoy_lag"])
    rows = []
    for name, _, _ in REGIMES:
        g = df[df["regime"] == name]
        row = {"regime": name, "months": int(len(g)),
               "share_pct": round(len(g) / len(df) * 100, 1)}
        for t in ASSETS:
            row[t] = {"mean_m_pct": round(float(g[t].mean()), 2),
                      "ann_mean_pct": round(float(g[t].mean()) * 12, 1),
                      "median_m_pct": round(float(g[t].median()), 2),
                      "pct_positive": round(float((g[t] > 0).mean()) * 100, 1)}
        rows.append(row)
    fwd = (px_m.shift(-12) / px_m - 1) * 100
    fdf = fwd.join(df["regime"]).dropna(subset=["regime"])
    forward = []
    for name, _, _ in REGIMES:
        g = fdf[fdf["regime"] == name]
        forward.append({"regime": name, "months": int(g["SPY"].notna().sum()),
                        **{t: round(float(g[t].median()), 1) for t in ASSETS}})
    betas = {}
    for t in ASSETS + ["UUP"]:
        x, y = df["dxy_m"], df[t]
        beta = float(np.cov(y, x, ddof=1)[0, 1] / np.var(x, ddof=1))
        betas[t] = {"beta_vs_dxy_monthly": round(beta, 3),
                    "corr_vs_dxy_monthly": round(float(y.corr(x)), 3)}
    scenario = [{"shock_pct": s,
                 **{t: round(beta_impact_pct(betas[t]["beta_vs_dxy_monthly"], s), 2)
                    for t in ASSETS}}
                for s in range(-10, 11, 2)]
    # UUP vs DXY: ¿el ETF sigue al índice?
    common = prices[["DX-Y.NYB", "UUP"]].dropna()
    uup_stats = equity_stats(common["UUP"] / common["UUP"].iloc[0])
    dxy_stats = equity_stats(common["DX-Y.NYB"] / common["DX-Y.NYB"].iloc[0])
    corr_daily = round(float(common.pct_change().dropna().corr().iloc[0, 1]), 3)
    # series web: DXY mensual desde 1971 + activos normalizados (común)
    dxy_w_dates, dxy_w = weekly(dxy)
    eq = {t: (1 + df[t] / 100).cumprod() for t in ("SPY", "EEM", "GLD")}
    series = {"dxy_dates": dxy_w_dates, "dxy": dxy_w,
              "dates": [str(d.date()) for d in df.index],
              "dxy_yoy": [round(float(v), 2) for v in df["dxy_yoy"]],
              **{t.lower(): [round(float(v), 4) for v in eq[t]] for t in eq}}
    return {
        "meta": {"source": SOURCE + " (DX-Y.NYB = DXY ICE) + " + FRED_SOURCE
                 + " (DTWEXBGS dólar amplio)",
                 "dxy_start": str(dxy.index[0].date()),
                 "common_start": str(df.index[0].date()),
                 "cutoff": str(df.index[-1].date()),
                 "note": "Régimen por DXY i.a. rezagado un mes. DXY es "
                         "cesta de 6 divisas (57.6% euro), no el dólar "
                         "amplio de la Fed. Bloque de activos desde 2007."},
        "labels": LABELS, "current": current, "episodes": episodes,
        "regimes": rows, "forward_12m_median": forward, "betas": betas,
        "scenario_grid": scenario,
        "uup_vs_dxy": {"start": str(common.index[0].date()),
                       "corr_daily": corr_daily,
                       "uup": uup_stats, "dxy": dxy_stats},
        "series": series,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred10(["DTWEXBGS"], refresh=args.refresh)
    prices = load(TICKERS, refresh=args.refresh, cache_name="cache_wave10.csv")
    payload = build(fred, prices)
    write_js(ROOT / "docs/dollar-data.js", "DOLLAR_DATA", payload)
    write_json(ROOT / "outputs/dollar_summary.json",
               {k: v for k, v in payload.items() if k != "series"})
    print(payload["current"], payload["episodes"])


if __name__ == "__main__":
    main()
