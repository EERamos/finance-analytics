#!/usr/bin/env python3
"""
CLXXXI. Agua PHO vs FIW: utilities con beta.

yfinance ajustado PHO/FIW/SPY/XLU, bloque común
desde FIW (2007-05), mensual sin mes parcial, con
la GFC dentro (declarado). PHO (Invesco Water
Resources, desde 2005-12-06) contra FIW (First Trust
Water, desde 2007-05-11), vivos verificados
2026-12-13. Duplicado comprobado: ninguno aparecía
en el repo; XLU utilities ya en la rotación sectorial
XVI y aquí solo contraste, SPY contraste. Comisiones
declaradas (netExpenseRatio Yahoo 2026-12-13): PHO
0,59%, FIW 0,50%. Beta/captura contra SPY, exceso
rodante 36 meses, diferencia mensual, eras, yield TTM
y crecimiento de distribución 2015->2025. Mezcla
PHO/FIW rebalanceada mensual sin costes. Yield TTM,
no SEC.
Uso: strategies/water_pho_fiw.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave41 import load_dist41

TICKERS = ["PHO", "FIW", "SPY", "XLU"]
FEES_PCT = {"PHO": 0.59, "FIW": 0.50}
OWN_TICKERS = ["PHO"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_pho_pct: float) -> dict:
    """Mezcla PHO/FIW rebalanceada mensual, sin costes."""
    w = weight_pho_pct / 100
    mix = w * rets_pct["PHO"] + (1 - w) * rets_pct["FIW"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_pho_pct": weight_pho_pct,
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

    excess36 = ((monthly["PHO"] / monthly["PHO"].shift(36))
                / (monthly["FIW"] / monthly["FIW"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["PHO"] / monthly["FIW"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["PHO"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    pho_own, pho_own_start = own_block(prices, "PHO")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2007-01-01", "2012-12-31", "2007–2012"),
                          ("2013-01-01", "2019-12-31", "2013–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "pho_pct": round(float(seg["PHO"].iloc[-1]
                                    / seg["PHO"].iloc[0] - 1) * 100, 1),
            "fiw_pct": round(float(seg["FIW"].iloc[-1]
                                    / seg["FIW"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "xlu_pct": round(float(seg["XLU"].iloc[-1]
                                   / seg["XLU"].iloc[0] - 1) * 100, 1),
            "beta_pho_spy": beta_to(seg_r["PHO"], seg_r["SPY"]),
            "beta_fiw_spy": beta_to(seg_r["FIW"], seg_r["SPY"])})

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
            "dist_growth_pct": dist_growth(dist, t, 2015, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "pho": asset_stats(monthly["PHO"], rets["PHO"]),
        "fiw": asset_stats(monthly["FIW"], rets["FIW"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "xlu": asset_stats(monthly["XLU"], rets["XLU"]),
        
        "beta_pho_spy": beta_to(rets["PHO"], rets["SPY"]),
        "beta_fiw_spy": beta_to(rets["FIW"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_pho_fiw": round(float(rets["PHO"].corr(rets["FIW"])), 3),
        "corr_pho_spy": round(float(rets["PHO"].corr(rets["SPY"])), 3),
        "corr_fiw_spy": round(float(rets["FIW"].corr(rets["SPY"])), 3),
        "pho_capture_spy": capture(rets["PHO"], rets["SPY"]),
        "fiw_capture_spy": capture(rets["FIW"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "pho_dist_yield_pct": float(meta.loc["PHO",
                                              "dist_ttm_yield_pct"]),
        "fiw_dist_yield_pct": float(meta.loc["FIW",
                                              "dist_ttm_yield_pct"]),
        "pho_dist_growth_pct": dist_growth(dist, "PHO", 2015, 2025),
        "fiw_dist_growth_pct": dist_growth(dist, "FIW", 2015, 2025),
        "pho_own": pho_own, "pho_own_start": pho_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["PHO"] - rets["FIW"]).median()), 3),
        "tracking_te_pct": round(float((rets["PHO"] - rets["FIW"]).std() * np.sqrt(12)), 3),
        "pho_win_months_pct": round(float((rets["PHO"] > rets["FIW"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "PHO, FIW, SPY, XLU ajustado mensual; "
                           "PHO/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde FIW (2007-05) con "
                         "GFC dentro; comisiones PHO 0,59% y FIW "
                         "0,50% declaradas; SPY/XLU contraste "
                         "(XLU ya en XVI); ninguno titular "
                         "antes; mezcla sin costes ni "
                         "impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "pho": [round(float(v), 4) for v in idx["PHO"]],
                   "fiw": [round(float(v), 4) for v in idx["FIW"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave41.csv")
    dist, meta = load_dist41(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "water_summary.json", out)
    write_js(ROOT / "docs" / "water-data.js",
             "WATER_DATA", out)
    c = out["current"]
    print(f"PHO {c['pho']['multiple']}x CAGR {c['pho']['cagr_pct']}% "
          f"vol {c['pho']['vol_pct']}% vs FIW {c['fiw']['multiple']}x "
          f"{c['fiw']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% e XLU "
          f"{c['xlu']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_pho_spy']}/{c['beta_fiw_spy']}, corr. "
          f"{c['corr_pho_fiw']}; yield dist PHO "
          f"{c['pho_dist_yield_pct']}% FIW {c['fiw_dist_yield_pct']}%, "
          f"crecimiento dist {c['pho_dist_growth_pct']}%/"
          f"{c['fiw_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
