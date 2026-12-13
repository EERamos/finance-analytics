#!/usr/bin/env python3
"""
CLXVI. Dividend aristocrats SDY vs DVY: calidad o yield.

yfinance ajustado SDY/DVY/SPY, bloque común desde SDY
(2005-11), mensual sin mes parcial, con GFC. SDY (SPDR S&P
Dividend, aristócratas de alto yield, desde 2005-11-15)
contra DVY (iShares Select Dividend, desde 2003-11-07),
vivos verificados 2026-12-13. Duplicado comprobado:
VIG/DGRO ya en CVII y SCHD ya usado en el repo, pivote
declarado a SDY contra DVY; ninguno era titular antes.
SPY contraste; DVY/SPY propios sin truncar el común.
Comisiones declaradas (netExpenseRatio Yahoo 2026-12-13):
SDY 0,35%, DVY 0,38%. Beta/captura contra SPY, exceso
rodante 36 meses, diferencia mensual, eras, yield TTM y
crecimiento de distribución 2010->2025. Mezcla SDY/DVY
rebalanceada mensual sin costes. Yield TTM, no SEC.
Uso: strategies/dividend_aristocrats_sdy_dvy.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave37 import load_dist37

TICKERS = ["SDY", "DVY", "SPY"]
FEES_PCT = {"SDY": 0.35, "DVY": 0.38}
OWN_TICKERS = ["DVY"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_sdy_pct: float) -> dict:
    """Mezcla SDY/DVY rebalanceada mensual, sin costes."""
    w = weight_sdy_pct / 100
    mix = w * rets_pct["SDY"] + (1 - w) * rets_pct["DVY"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_sdy_pct": weight_sdy_pct,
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

    excess36 = ((monthly["SDY"] / monthly["SDY"].shift(36))
                / (monthly["DVY"] / monthly["DVY"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["SDY"] / monthly["DVY"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["SDY"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    dvy_own, dvy_own_start = own_block(prices, "DVY")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2005-01-01", "2009-12-31", "2005–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "sdy_pct": round(float(seg["SDY"].iloc[-1]
                                    / seg["SDY"].iloc[0] - 1) * 100, 1),
            "dvy_pct": round(float(seg["DVY"].iloc[-1]
                                    / seg["DVY"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_sdy_spy": beta_to(seg_r["SDY"], seg_r["SPY"]),
            "beta_dvy_spy": beta_to(seg_r["DVY"], seg_r["SPY"])})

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
        "sdy": asset_stats(monthly["SDY"], rets["SDY"]),
        "dvy": asset_stats(monthly["DVY"], rets["DVY"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        
        "beta_sdy_spy": beta_to(rets["SDY"], rets["SPY"]),
        "beta_dvy_spy": beta_to(rets["DVY"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_sdy_dvy": round(float(rets["SDY"].corr(rets["DVY"])), 3),
        "corr_sdy_spy": round(float(rets["SDY"].corr(rets["SPY"])), 3),
        "corr_dvy_spy": round(float(rets["DVY"].corr(rets["SPY"])), 3),
        "sdy_capture_spy": capture(rets["SDY"], rets["SPY"]),
        "dvy_capture_spy": capture(rets["DVY"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "sdy_dist_yield_pct": float(meta.loc["SDY",
                                              "dist_ttm_yield_pct"]),
        "dvy_dist_yield_pct": float(meta.loc["DVY",
                                              "dist_ttm_yield_pct"]),
        "sdy_dist_growth_pct": dist_growth(dist, "SDY", 2010, 2025),
        "dvy_dist_growth_pct": dist_growth(dist, "DVY", 2010, 2025),
        "dvy_own": dvy_own, "dvy_own_start": dvy_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["SDY"] - rets["DVY"]).median()), 3),
        "tracking_te_pct": round(float((rets["SDY"] - rets["DVY"]).std() * np.sqrt(12)), 3),
        "sdy_win_months_pct": round(float((rets["SDY"] > rets["DVY"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "SDY, DVY, SPY ajustado mensual; "
                           "DVY/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde SDY (2005-11) con "
                         "GFC; comisiones SDY 0,35% y DVY 0,38% "
                         "declaradas; SPY contraste; VIG/DGRO "
                         "en CVII y SCHD ya usado, pivote a "
                         "SDY/DVY; mezcla sin costes ni "
                         "impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "sdy": [round(float(v), 4) for v in idx["SDY"]],
                   "dvy": [round(float(v), 4) for v in idx["DVY"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave37.csv")
    dist, meta = load_dist37(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "divaristocrats_summary.json", out)
    write_js(ROOT / "docs" / "divaristocrats-data.js",
             "DIVARISTOCRATS_DATA", out)
    c = out["current"]
    print(f"SDY {c['sdy']['multiple']}x CAGR {c['sdy']['cagr_pct']}% "
          f"vol {c['sdy']['vol_pct']}% vs DVY {c['dvy']['multiple']}x "
          f"{c['dvy']['cagr_pct']}% vs SPY contraste {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_sdy_spy']}/{c['beta_dvy_spy']}, corr. "
          f"{c['corr_sdy_dvy']}; yield dist SDY "
          f"{c['sdy_dist_yield_pct']}% DVY {c['dvy_dist_yield_pct']}%, "
          f"crecimiento dist {c['sdy_dist_growth_pct']}%/"
          f"{c['dvy_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
