#!/usr/bin/env python3
"""CXLV. Esports/videojuegos NERD vs HERO (ESPO contraste).

yfinance ajustado NERD/HERO/ESPO/QQQ/SPY, bloque común desde
HERO (2019-10), mensual sin mes parcial. Sin sección previa
de esports: NERD (Roundhill Video Games, desde 2019-06, 7
distribuciones) y HERO (Global X Video Games & Esports,
desde 2019-10, 14) vivos en Yahoo al 2026-12-13, ESPO
(VanEck, desde 2018-10) contraste del mismo nicho y QQQ/SPY
amplio. Comisiones declaradas (netExpenseRatio Yahoo
2026-12-13): NERD 0,50%, HERO 0,50%, ESPO 0,55%. Beta/
captura contra SPY, exceso rodante 36 meses NERD/HERO, eras,
yield TTM y crecimiento de distribución 2022->2025 (null
declarado si no hay base). ESPO propio desde 2018-10 sin
truncar el común. Mezcla NERD/HERO rebalanceada mensual sin
costes. Yield TTM, no SEC.
Uso: strategies/esports_gaming_nerd_hero.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave32 import load_dist32

TICKERS = ["NERD", "HERO", "ESPO", "QQQ", "SPY"]
FEES_PCT = {"NERD": 0.50, "HERO": 0.50, "ESPO": 0.55}
OWN_TICKERS = ["ESPO"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_nerd_pct: float) -> dict:
    """Mezcla NERD/HERO rebalanceada mensual, sin costes."""
    w = weight_nerd_pct / 100
    mix = w * rets_pct["NERD"] + (1 - w) * rets_pct["HERO"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_nerd_pct": weight_nerd_pct,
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


def own_block(prices: pd.DataFrame, ticker: str):
    own = prices[[ticker]].dropna().resample("ME").last().dropna()
    own = own[own.index <= "2026-11-30"]
    rets = own[ticker].pct_change().dropna() * 100
    return (asset_stats(own[ticker], rets),
            str(prices[ticker].dropna().index[0].date()))


def build(prices: pd.DataFrame, dist: pd.DataFrame,
          meta: pd.DataFrame) -> dict:
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100

    excess36 = ((monthly["NERD"] / monthly["NERD"].shift(36))
                / (monthly["HERO"] / monthly["HERO"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["NERD"] / monthly["HERO"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["NERD"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    espo_own, espo_own_start = own_block(prices, "ESPO")

    eras = []
    for lo, hi, label in [("2019-01-01", "2021-12-31", "2019–2021"),
                          ("2022-01-01", "2023-12-31", "2022–2023"),
                          ("2024-01-01", None, "2024–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "nerd_pct": round(float(seg["NERD"].iloc[-1]
                                    / seg["NERD"].iloc[0] - 1) * 100, 1),
            "hero_pct": round(float(seg["HERO"].iloc[-1]
                                    / seg["HERO"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_nerd_spy": beta_to(seg_r["NERD"], seg_r["SPY"]),
            "beta_hero_spy": beta_to(seg_r["HERO"], seg_r["SPY"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
            **capture(rets[t], rets["SPY"]),
            "fee_pct": FEES_PCT.get(t),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "dist_growth_pct": dist_growth(dist, t)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "nerd": asset_stats(monthly["NERD"], rets["NERD"]),
        "hero": asset_stats(monthly["HERO"], rets["HERO"]),
        "espo": asset_stats(monthly["ESPO"], rets["ESPO"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "qqq": asset_stats(monthly["QQQ"], rets["QQQ"]),
        "beta_nerd_spy": beta_to(rets["NERD"], rets["SPY"]),
        "beta_hero_spy": beta_to(rets["HERO"], rets["SPY"]),
        "beta_espo_spy": beta_to(rets["ESPO"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_nerd_hero": round(float(rets["NERD"].corr(rets["HERO"])), 3),
        "corr_nerd_espo": round(float(rets["NERD"].corr(rets["ESPO"])), 3),
        "corr_nerd_spy": round(float(rets["NERD"].corr(rets["SPY"])), 3),
        "corr_hero_spy": round(float(rets["HERO"].corr(rets["SPY"])), 3),
        "nerd_capture_spy": capture(rets["NERD"], rets["SPY"]),
        "hero_capture_spy": capture(rets["HERO"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "nerd_dist_yield_pct": float(meta.loc["NERD",
                                              "dist_ttm_yield_pct"]),
        "hero_dist_yield_pct": float(meta.loc["HERO",
                                              "dist_ttm_yield_pct"]),
        "espo_dist_yield_pct": float(meta.loc["ESPO",
                                              "dist_ttm_yield_pct"]),
        "nerd_dist_growth_pct": dist_growth(dist, "NERD"),
        "hero_dist_growth_pct": dist_growth(dist, "HERO"),
        "espo_dist_growth_pct": dist_growth(dist, "ESPO"),
        "espo_own": espo_own, "espo_own_start": espo_own_start,
        "fees_pct": FEES_PCT,
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "NERD, HERO, ESPO, QQQ, SPY ajustado "
                           "mensual; ESPO bloque propio desde 2018",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde HERO (2019-10), sin GFC; "
                         "ESPO contraste del nicho, QQQ/SPY amplio; "
                         "comisiones NERD/HERO 0,50% y ESPO 0,55% "
                         "declaradas; mezcla sin costes ni impuestos; "
                         "yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "nerd": [round(float(v), 4) for v in idx["NERD"]],
                   "hero": [round(float(v), 4) for v in idx["HERO"]],
                   "espo": [round(float(v), 4) for v in idx["ESPO"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave32.csv")
    dist, meta = load_dist32(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "gaming_summary.json", out)
    write_js(ROOT / "docs" / "gaming-data.js",
             "GAMING_DATA", out)
    c = out["current"]
    print(f"NERD {c['nerd']['multiple']}x CAGR {c['nerd']['cagr_pct']}% "
          f"vol {c['nerd']['vol_pct']}% vs HERO {c['hero']['multiple']}x "
          f"{c['hero']['cagr_pct']}% vs ESPO contraste "
          f"{c['espo']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_nerd_spy']}/{c['beta_hero_spy']}, corr. "
          f"{c['corr_nerd_hero']}; yield dist NERD "
          f"{c['nerd_dist_yield_pct']}% HERO {c['hero_dist_yield_pct']}%, "
          f"crecimiento dist {c['nerd_dist_growth_pct']}%/"
          f"{c['hero_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
