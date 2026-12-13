#!/usr/bin/env python3
"""CXLVI. Mercado total VTI vs ITOT: mismo mercado, dos envoltorios.

yfinance ajustado VTI/ITOT/SPY/QQQ, bloque común desde ITOT
(2004-01), mensual sin mes parcial, con GFC. VTI (Vanguard
Total Stock Market, desde 2001-06) contra ITOT (iShares Core
S&P Total U.S. Stock Market, desde 2004-01): distinto de las
piezas SPY/large de olas previas, aquí manda el mercado
total con small/mid dentro. Comisiones declaradas
(netExpenseRatio Yahoo 2026-12-13): VTI 0,03% e ITOT 0,03%.
Beta/captura contra SPY, exceso rodante 36 meses VTI/ITOT,
diferencia mensual (tracking), eras, yield TTM y crecimiento
de distribución 2010->2025. VTI y SCHB propios sin truncar el
común (SCHB desde 2009-11, solo bloque propio). Mezcla
VTI/ITOT rebalanceada mensual sin costes. Yield TTM, no SEC.
Uso: strategies/total_market_vti_itot.py [--refresh]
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

TICKERS = ["VTI", "ITOT", "SPY", "QQQ"]
FEES_PCT = {"VTI": 0.03, "ITOT": 0.03}
OWN_TICKERS = ["VTI", "SCHB"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_vti_pct: float) -> dict:
    """Mezcla VTI/ITOT rebalanceada mensual, sin costes."""
    w = weight_vti_pct / 100
    mix = w * rets_pct["VTI"] + (1 - w) * rets_pct["ITOT"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_vti_pct": weight_vti_pct,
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

    excess36 = ((monthly["VTI"] / monthly["VTI"].shift(36))
                / (monthly["ITOT"] / monthly["ITOT"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["VTI"] / monthly["ITOT"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["VTI"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    vti_own, vti_own_start = own_block(prices, "VTI")
    schb_own, schb_own_start = own_block(prices, "SCHB")

    eras = []
    for lo, hi, label in [("2004-01-01", "2009-12-31", "2004–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "vti_pct": round(float(seg["VTI"].iloc[-1]
                                    / seg["VTI"].iloc[0] - 1) * 100, 1),
            "itot_pct": round(float(seg["ITOT"].iloc[-1]
                                    / seg["ITOT"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_vti_spy": beta_to(seg_r["VTI"], seg_r["SPY"]),
            "beta_itot_spy": beta_to(seg_r["ITOT"], seg_r["SPY"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
            **capture(rets[t], rets["SPY"]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "fee_pct": FEES_PCT.get(t),
            "dist_growth_pct": dist_growth(dist, t, 2010, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "vti": asset_stats(monthly["VTI"], rets["VTI"]),
        "itot": asset_stats(monthly["ITOT"], rets["ITOT"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "qqq": asset_stats(monthly["QQQ"], rets["QQQ"]),
        "beta_vti_spy": beta_to(rets["VTI"], rets["SPY"]),
        "beta_itot_spy": beta_to(rets["ITOT"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_vti_itot": round(float(rets["VTI"].corr(rets["ITOT"])), 3),
        "corr_vti_spy": round(float(rets["VTI"].corr(rets["SPY"])), 3),
        "corr_itot_spy": round(float(rets["ITOT"].corr(rets["SPY"])), 3),
        "vti_capture_spy": capture(rets["VTI"], rets["SPY"]),
        "itot_capture_spy": capture(rets["ITOT"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "vti_dist_yield_pct": float(meta.loc["VTI",
                                              "dist_ttm_yield_pct"]),
        "itot_dist_yield_pct": float(meta.loc["ITOT",
                                              "dist_ttm_yield_pct"]),
        "vti_dist_growth_pct": dist_growth(dist, "VTI", 2010, 2025),
        "itot_dist_growth_pct": dist_growth(dist, "ITOT", 2010, 2025),
        "vti_own": vti_own, "vti_own_start": vti_own_start,
        "schb_own": schb_own, "schb_own_start": schb_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["VTI"] - rets["ITOT"]).median()), 3),
        "tracking_te_pct": round(float((rets["VTI"] - rets["ITOT"]).std() * np.sqrt(12)), 3),
        "vti_win_months_pct": round(float((rets["VTI"] > rets["ITOT"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "VTI, ITOT, SPY, QQQ ajustado mensual; "
                           "VTI/SCHB bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde ITOT (2004-01) con GFC; "
                         "comisiones VTI/ITOT 0,03% declaradas; "
                         "SPY contraste large, SCHB propio no "
                         "comparable; mezcla sin costes ni "
                         "impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "vti": [round(float(v), 4) for v in idx["VTI"]],
                   "itot": [round(float(v), 4) for v in idx["ITOT"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS + ["SCHB"], refresh=args.refresh,
                  cache_name="cache_wave32.csv")
    dist, meta = load_dist32(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "totalmarket_summary.json", out)
    write_js(ROOT / "docs" / "totalmarket-data.js",
             "TOTALMARKET_DATA", out)
    c = out["current"]
    print(f"VTI {c['vti']['multiple']}x CAGR {c['vti']['cagr_pct']}% "
          f"vol {c['vti']['vol_pct']}% vs ITOT {c['itot']['multiple']}x "
          f"{c['itot']['cagr_pct']}% vs SPY contraste "
          f"{c['spy']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_vti_spy']}/{c['beta_itot_spy']}, corr. "
          f"{c['corr_vti_itot']}; yield dist VTI "
          f"{c['vti_dist_yield_pct']}% ITOT {c['itot_dist_yield_pct']}%, "
          f"crecimiento dist {c['vti_dist_growth_pct']}%/"
          f"{c['itot_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
