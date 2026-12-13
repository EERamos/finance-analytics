#!/usr/bin/env python3
"""CXLI. Apuestas deportivas BETZ vs PEJ (LCA/BJK muertos).

yfinance ajustado BETZ/PEJ/XLY/SPY/QQQ, bloque común desde
BETZ (2020-06), mensual sin mes parcial. Sin sección previa de
apuestas: LCA no existe en Yahoo (SPAC Landcadia que pasó a
GNOG, verificado 2026-12-13) y BJK devuelve vacío, no se
fingen; el pivote es PEJ (ocio y entretenimiento amplio, desde
2005) contra BETZ (apuestas deportivas e iGaming), con XLY
consumo discrecional de contraste. Beta/captura contra SPY,
exceso rodante 36 meses BETZ/PEJ, eras, yield TTM y
crecimiento de distribución 2022->2025 (null declarado si no
hay base). PEJ propio desde 2005-06 sin truncar el común.
Mezcla BETZ/PEJ rebalanceada mensual sin costes. Yield TTM,
no SEC.
Uso: strategies/sports_betting_betz_pej.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave31 import load_dist31

TICKERS = ["BETZ", "PEJ", "XLY", "SPY", "QQQ"]
OWN_TICKERS = ["PEJ"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_betz_pct: float) -> dict:
    """Mezcla BETZ/PEJ rebalanceada mensual, sin costes."""
    w = weight_betz_pct / 100
    mix = w * rets_pct["BETZ"] + (1 - w) * rets_pct["PEJ"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_betz_pct": weight_betz_pct,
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

    excess36 = ((monthly["BETZ"] / monthly["BETZ"].shift(36))
                / (monthly["PEJ"] / monthly["PEJ"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["BETZ"] / monthly["PEJ"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["BETZ"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    pej_own, pej_own_start = own_block(prices, "PEJ")

    eras = []
    for lo, hi, label in [("2020-01-01", "2021-12-31", "2020–2021"),
                          ("2022-01-01", "2023-12-31", "2022–2023"),
                          ("2024-01-01", None, "2024–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "betz_pct": round(float(seg["BETZ"].iloc[-1]
                                    / seg["BETZ"].iloc[0] - 1) * 100, 1),
            "pej_pct": round(float(seg["PEJ"].iloc[-1]
                                    / seg["PEJ"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_betz_spy": beta_to(seg_r["BETZ"], seg_r["SPY"]),
            "beta_pej_spy": beta_to(seg_r["PEJ"], seg_r["SPY"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
            **capture(rets[t], rets["SPY"]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "dist_growth_pct": dist_growth(dist, t)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "betz": asset_stats(monthly["BETZ"], rets["BETZ"]),
        "pej": asset_stats(monthly["PEJ"], rets["PEJ"]),
        "xly": asset_stats(monthly["XLY"], rets["XLY"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "qqq": asset_stats(monthly["QQQ"], rets["QQQ"]),
        "beta_betz_spy": beta_to(rets["BETZ"], rets["SPY"]),
        "beta_pej_spy": beta_to(rets["PEJ"], rets["SPY"]),
        "beta_xly_spy": beta_to(rets["XLY"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_betz_pej": round(float(rets["BETZ"].corr(rets["PEJ"])), 3),
        "corr_betz_xly": round(float(rets["BETZ"].corr(rets["XLY"])), 3),
        "corr_betz_spy": round(float(rets["BETZ"].corr(rets["SPY"])), 3),
        "corr_pej_spy": round(float(rets["PEJ"].corr(rets["SPY"])), 3),
        "betz_capture_spy": capture(rets["BETZ"], rets["SPY"]),
        "pej_capture_spy": capture(rets["PEJ"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "betz_dist_yield_pct": float(meta.loc["BETZ",
                                              "dist_ttm_yield_pct"]),
        "pej_dist_yield_pct": float(meta.loc["PEJ",
                                              "dist_ttm_yield_pct"]),
        "xly_dist_yield_pct": float(meta.loc["XLY",
                                              "dist_ttm_yield_pct"]),
        "betz_dist_growth_pct": dist_growth(dist, "BETZ"),
        "pej_dist_growth_pct": dist_growth(dist, "PEJ"),
        "xly_dist_growth_pct": dist_growth(dist, "XLY"),
        "pej_own": pej_own, "pej_own_start": pej_own_start,
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "BETZ, PEJ, XLY, SPY, QQQ ajustado "
                           "mensual; PEJ bloque propio desde 2005",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde BETZ (2020-06), sin GFC; "
                         "LCA/BJK muertos en Yahoo, pivote a PEJ; "
                         "XLY contraste, PEJ propio no comparable; "
                         "mezcla sin costes ni impuestos; yield "
                         "TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "betz": [round(float(v), 4) for v in idx["BETZ"]],
                   "pej": [round(float(v), 4) for v in idx["PEJ"]],
                   "xly": [round(float(v), 4) for v in idx["XLY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave31.csv")
    dist, meta = load_dist31(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "betting_summary.json", out)
    write_js(ROOT / "docs" / "betting-data.js",
             "BETTING_DATA", out)
    c = out["current"]
    print(f"BETZ {c['betz']['multiple']}x CAGR {c['betz']['cagr_pct']}% "
          f"vol {c['betz']['vol_pct']}% vs PEJ {c['pej']['multiple']}x "
          f"{c['pej']['cagr_pct']}% vs XLY contraste "
          f"{c['xly']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_betz_spy']}/{c['beta_pej_spy']}, corr. "
          f"{c['corr_betz_pej']}; yield dist BETZ "
          f"{c['betz_dist_yield_pct']}% PEJ {c['pej_dist_yield_pct']}%, "
          f"crecimiento dist {c['betz_dist_growth_pct']}%/"
          f"{c['pej_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
