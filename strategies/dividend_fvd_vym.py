#!/usr/bin/env python3
"""CCXVIII. FVD vs VYM: dividendo Value Line contra alto dividendo.

yfinance ajustado FVD/VYM/SPY, bloque común desde
VYM (2006-11), mensual sin mes parcial, corte
2026-12-11, con GFC en el común (declarado); SCHD
contraste desde 2011-10 sin truncar el común. FVD
(First Trust Value Line Dividend Index, desde
2003-08-27) contra VYM (Vanguard High Dividend
Yield, desde 2006-11-16), vivos verificados
2026-12-13. Duplicado declarado: FVD nuevo en el
repo; VYM ya titular en CLXXXXVIII/CCII/CCVI/CCX/
CCXIV, el par FVD/VYM es nuevo. SCHD ya en LXXXII y
contraste en CVII/CLXXXXIV/CLXXXXVIII/CCII/CCVI/
CCX/CCXIV. Comisiones declaradas (netExpenseRatio
Yahoo 2026-12-13): FVD 0,62%, VYM 0,04%. SPY
contraste; FVD/VYM/SPY bloques propios. Beta/captura
contra SPY, exceso rodante 36 meses, diferencia
mensual, eras con GFC, yield TTM y crecimiento de
distribución 2016->2025 (años completos). Mezcla
FVD/VYM rebalanceada mensual sin costes. Yield TTM,
no SEC.
Uso: strategies/dividend_fvd_vym.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave50 import load_dist50

TICKERS = ["FVD", "VYM", "SPY", "SCHD"]
FEES_PCT = {"FVD": 0.62, "VYM": 0.04}
OWN_TICKERS = ["FVD", "VYM"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_fvd_pct: float) -> dict:
    """Mezcla FVD/VYM rebalanceada mensual, sin costes."""
    w = weight_fvd_pct / 100
    mix = w * rets_pct["FVD"] + (1 - w) * rets_pct["VYM"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_fvd_pct": weight_fvd_pct,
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
            or not annual[y0] or pd.isna(annual[y0]) \
            or not annual[y1] or pd.isna(annual[y1]):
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
    # Común FVD/VYM/SPY desde VYM (2006-11, con GFC); SCHD
    # contraste desde 2011-10 sin truncar el común (declarado).
    px = prices[["FVD", "VYM", "SPY"]].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100
    schd_monthly = (prices[["SCHD"]].dropna().resample("ME")
                    .last().dropna()["SCHD"])
    schd_monthly = schd_monthly[schd_monthly.index <= "2026-11-30"]
    schd_rets = schd_monthly.pct_change().dropna() * 100
    spy_for_schd = rets["SPY"].reindex(schd_rets.index)

    excess36 = ((monthly["FVD"] / monthly["FVD"].shift(36))
                / (monthly["VYM"] / monthly["VYM"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["FVD"] / monthly["VYM"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["FVD"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    fvd_own, fvd_own_start = own_block(prices, "FVD")
    vym_own, vym_own_start = own_block(prices, "VYM")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2006-01-01", "2009-12-31", "2006–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "fvd_pct": round(float(seg["FVD"].iloc[-1]
                                    / seg["FVD"].iloc[0] - 1) * 100, 1),
            "vym_pct": round(float(seg["VYM"].iloc[-1]
                                    / seg["VYM"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "schd_pct": (round(float(
                schd_monthly[lo:hi].iloc[-1]
                / schd_monthly[lo:hi].iloc[0] - 1) * 100, 1)
                if len(schd_monthly[lo:hi]) else None),
            "beta_fvd_spy": beta_to(seg_r["FVD"], seg_r["SPY"]),
            "beta_vym_spy": beta_to(seg_r["VYM"], seg_r["SPY"])})

    assets = []
    for t in TICKERS:
        if t == "SCHD":
            px_t, rets_t, spy_t = schd_monthly, schd_rets, spy_for_schd
        else:
            px_t, rets_t, spy_t = monthly[t], rets[t], rets["SPY"]
        assets.append({
            "ticker": t, **asset_stats(px_t, rets_t),
            "beta_spy": beta_to(rets_t, spy_t),
            "corr_spy": round(float(rets_t.corr(spy_t)), 3),
            **capture(rets_t, spy_t),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "fee_pct": FEES_PCT.get(t),
            "dist_growth_pct": dist_growth(dist, t, 2016, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "fvd": asset_stats(monthly["FVD"], rets["FVD"]),
        "vym": asset_stats(monthly["VYM"], rets["VYM"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "schd": asset_stats(schd_monthly, schd_rets),
        "schd_start": str(prices["SCHD"].dropna().index[0].date()),
        
        "beta_fvd_spy": beta_to(rets["FVD"], rets["SPY"]),
        "beta_vym_spy": beta_to(rets["VYM"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_fvd_vym": round(float(rets["FVD"].corr(rets["VYM"])), 3),
        "corr_fvd_spy": round(float(rets["FVD"].corr(rets["SPY"])), 3),
        "corr_vym_spy": round(float(rets["VYM"].corr(rets["SPY"])), 3),
        "fvd_capture_spy": capture(rets["FVD"], rets["SPY"]),
        "vym_capture_spy": capture(rets["VYM"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "fvd_dist_yield_pct": float(meta.loc["FVD",
                                              "dist_ttm_yield_pct"]),
        "vym_dist_yield_pct": float(meta.loc["VYM",
                                              "dist_ttm_yield_pct"]),
        "fvd_dist_growth_pct": dist_growth(dist, "FVD", 2016, 2025),
        "vym_dist_growth_pct": dist_growth(dist, "VYM", 2016, 2025),
        "fvd_own": fvd_own, "fvd_own_start": fvd_own_start,
        "vym_own": vym_own, "vym_own_start": vym_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["FVD"] - rets["VYM"]).median()), 3),
        "tracking_te_pct": round(float((rets["FVD"] - rets["VYM"]).std() * np.sqrt(12)), 3),
        "fvd_win_months_pct": round(float((rets["FVD"] > rets["VYM"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "FVD, VYM, SPY, SCHD ajustado mensual; FVD/VYM/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde VYM (2006-11), con GFC en el común; comisiones FVD 0,62% y VYM 0,04% declaradas; SPY/SCHD contraste (SCHD ya en LXXXII y contraste en CVII/CLXXXXIV/CLXXXXVIII/CCII/CCVI/CCX/CCXIV), FVD nuevo en el repo y VYM titular en CLXXXXVIII/CCII/CCVI/CCX/CCXIV, par nuevo; mezcla sin costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "fvd": [round(float(v), 4) for v in idx["FVD"]],
                   "vym": [round(float(v), 4) for v in idx["VYM"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave50.csv")
    dist, meta = load_dist50(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "fvdvym_summary.json", out)
    write_js(ROOT / "docs" / "fvdvym-data.js",
             "FVDVYM_DATA", out)
    c = out["current"]
    print(f"FVD {c['fvd']['multiple']}x CAGR {c['fvd']['cagr_pct']}% "
          f"vol {c['fvd']['vol_pct']}% vs VYM {c['vym']['multiple']}x "
          f"{c['vym']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% y SCHD "
          f"{c['schd']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_fvd_spy']}/{c['beta_vym_spy']}, corr. "
          f"{c['corr_fvd_vym']}; yield dist FVD "
          f"{c['fvd_dist_yield_pct']}% VYM {c['vym_dist_yield_pct']}%, "
          f"crecimiento dist {c['fvd_dist_growth_pct']}%/"
          f"{c['vym_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
