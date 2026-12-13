#!/usr/bin/env python3
"""CXXXI. Espacio UFO vs ARKX (ROKT contraste indexado).

yfinance ajustado UFO/ARKX/ROKT/QQQ/SPY, bloque común desde
ARKX (2021-03), mensual sin mes parcial. Sin sección previa
de espacio en el sitio (defensa ITA/XAR ya en CI, robótica
CXXI y genómica CXXVI son otros nichos); aquí la pregunta es
si el espacio indexado (UFO) o el activo (ARKX) bate al
espacio indexado alternativo (ROKT) o es el mismo beta
temático con más volatilidad y drawdown. Beta/captura contra
ROKT y SPY, exceso rodante 36 meses UFO/ARKX, eras, yield de
distribución TTM y crecimiento 2022->2025 (ARKX no distribuye:
crecimiento null declarado, no fingido). UFO en bloque
propio desde 2019-04 sin truncar el común. Mezcla UFO/ARKX
rebalanceada mensual sin costes como escenario. Yield TTM,
no SEC.
Uso: strategies/space_ufo_arkx.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave29 import load_dist29

TICKERS = ["UFO", "ARKX", "ROKT", "QQQ", "SPY"]


def beta_to(asset_pct: pd.Series, bench_pct: pd.Series) -> float:
    """Beta OLS mensual contra el benchmark."""
    return round(float(asset_pct.cov(bench_pct) / bench_pct.var()), 3)


def capture(asset_pct: pd.Series, bench_pct: pd.Series) -> dict:
    """Captura = media del activo / media del benchmark en meses
    del benchmark positivos (subida) y negativos (bajada)."""
    up, dn = bench_pct > 0, bench_pct < 0
    return {"up_capture": round(float(asset_pct[up].mean()
                                      / bench_pct[up].mean()), 3),
            "down_capture": round(float(asset_pct[dn].mean()
                                        / bench_pct[dn].mean()), 3)}


def mix_stats(rets_pct: pd.DataFrame, weight_ufo_pct: float) -> dict:
    """Mezcla UFO/ARKX rebalanceada mensual, sin costes."""
    w = weight_ufo_pct / 100
    mix = w * rets_pct["UFO"] + (1 - w) * rets_pct["ARKX"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_ufo_pct": weight_ufo_pct,
            "multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(mix.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1)}


def dist_growth(dist: pd.DataFrame, ticker: str,
                y0: int = 2022, y1: int = 2025):
    """CAGR de la distribución anual por acción, años completos.
    None declarado si no hubo distribución en el año base."""
    col = f"{ticker}_dist"
    if col not in dist.columns:
        return None
    annual = dist[col].groupby(pd.to_datetime(dist.index).year).sum()
    if y0 not in annual.index or y1 not in annual.index \
            or not annual[y0] or pd.isna(annual[y0]):
        return None
    return round(float((annual[y1] / annual[y0])
                       ** (1 / (y1 - y0)) - 1) * 100, 2)


def asset_stats(monthly_px: pd.Series, monthly_rets: pd.Series) -> dict:
    years = (monthly_px.index[-1] - monthly_px.index[0]).days / 365.25
    mult = float(monthly_px.iloc[-1] / monthly_px.iloc[0])
    dd = monthly_px / monthly_px.cummax() - 1
    return {"multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(monthly_rets.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1),
            "worst_month_pct": round(float(monthly_rets.min()), 2)}


def build(prices: pd.DataFrame, dist: pd.DataFrame,
          meta: pd.DataFrame) -> dict:
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100

    excess36 = ((monthly["UFO"] / monthly["UFO"].shift(36))
                / (monthly["ARKX"] / monthly["ARKX"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["UFO"] / monthly["ARKX"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["UFO"].rolling(36).cov(rets["ROKT"])
                 / rets["ROKT"].rolling(36).var()).dropna()

    own = prices[["UFO"]].dropna().resample("ME").last().dropna()
    own = own[own.index <= "2026-11-30"]
    own_rets = own["UFO"].pct_change().dropna() * 100
    ufo_own = asset_stats(own["UFO"], own_rets)
    ufo_own_start = str(prices["UFO"].dropna().index[0].date())

    eras = []
    for lo, hi, label in [("2021-01-01", "2022-12-31", "2021–2022"),
                          ("2023-01-01", "2024-12-31", "2023–2024"),
                          ("2025-01-01", None, "2025–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "ufo_pct": round(float(seg["UFO"].iloc[-1]
                                   / seg["UFO"].iloc[0] - 1) * 100, 1),
            "arkx_pct": round(float(seg["ARKX"].iloc[-1]
                                    / seg["ARKX"].iloc[0] - 1) * 100, 1),
            "rokt_pct": round(float(seg["ROKT"].iloc[-1]
                                    / seg["ROKT"].iloc[0] - 1) * 100, 1),
            "beta_ufo_rokt": beta_to(seg_r["UFO"], seg_r["ROKT"]),
            "beta_arkx_rokt": beta_to(seg_r["ARKX"], seg_r["ROKT"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_rokt": beta_to(rets[t], rets["ROKT"]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_rokt": round(float(rets[t].corr(rets["ROKT"])), 3),
            **capture(rets[t], rets["ROKT"]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "dist_growth_pct": dist_growth(dist, t)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "ufo": asset_stats(monthly["UFO"], rets["UFO"]),
        "arkx": asset_stats(monthly["ARKX"], rets["ARKX"]),
        "rokt": asset_stats(monthly["ROKT"], rets["ROKT"]),
        "qqq": asset_stats(monthly["QQQ"], rets["QQQ"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "beta_ufo_rokt": beta_to(rets["UFO"], rets["ROKT"]),
        "beta_arkx_rokt": beta_to(rets["ARKX"], rets["ROKT"]),
        "beta_ufo_spy": beta_to(rets["UFO"], rets["SPY"]),
        "beta_arkx_spy": beta_to(rets["ARKX"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_ufo_arkx": round(float(rets["UFO"].corr(rets["ARKX"])), 3),
        "corr_ufo_rokt": round(float(rets["UFO"].corr(rets["ROKT"])), 3),
        "corr_arkx_rokt": round(float(rets["ARKX"].corr(rets["ROKT"])), 3),
        "ufo_capture_rokt": capture(rets["UFO"], rets["ROKT"]),
        "arkx_capture_rokt": capture(rets["ARKX"], rets["ROKT"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ufo_dist_yield_pct": float(meta.loc["UFO",
                                             "dist_ttm_yield_pct"]),
        "arkx_dist_yield_pct": float(meta.loc["ARKX",
                                              "dist_ttm_yield_pct"]),
        "rokt_dist_yield_pct": float(meta.loc["ROKT",
                                              "dist_ttm_yield_pct"]),
        "ufo_dist_growth_pct": dist_growth(dist, "UFO"),
        "arkx_dist_growth_pct": dist_growth(dist, "ARKX"),
        "rokt_dist_growth_pct": dist_growth(dist, "ROKT"),
        "ufo_own": ufo_own, "ufo_own_start": ufo_own_start,
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "UFO, ARKX, ROKT, QQQ, SPY ajustado mensual",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde ARKX (2021-03), sin GFC "
                         "ni dot-com; sin sección previa de espacio "
                         "(defensa CI), ROKT contraste indexado y UFO "
                         "propio desde 2019-04 no comparable; ARKX "
                         "sin distribuciones, crecimiento null "
                         "declarado; mezcla sin costes ni impuestos; "
                         "yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "ufo": [round(float(v), 4) for v in idx["UFO"]],
                   "arkx": [round(float(v), 4) for v in idx["ARKX"]],
                   "rokt": [round(float(v), 4) for v in idx["ROKT"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave29.csv")
    dist, meta = load_dist29(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "space_summary.json", out)
    write_js(ROOT / "docs" / "space-data.js", "SPACE_DATA", out)
    c = out["current"]
    print(f"UFO {c['ufo']['multiple']}x CAGR {c['ufo']['cagr_pct']}% "
          f"vol {c['ufo']['vol_pct']}% vs ARKX {c['arkx']['multiple']}x "
          f"{c['arkx']['cagr_pct']}% vs ROKT {c['rokt']['multiple']}x "
          f"{c['rokt']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a ROKT "
          f"{c['beta_ufo_rokt']}/{c['beta_arkx_rokt']}, corr. "
          f"{c['corr_ufo_arkx']}; yield dist UFO "
          f"{c['ufo_dist_yield_pct']}% ARKX {c['arkx_dist_yield_pct']}%, "
          f"crecimiento dist {c['ufo_dist_growth_pct']}%/"
          f"{c['arkx_dist_growth_pct']}")


if __name__ == "__main__":
    main()
