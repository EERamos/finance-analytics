#!/usr/bin/env python3
"""CCXXV. EWW vs FLMX: México, la comisión manda.

yfinance ajustado EWW/FLMX/SPY, bloque común desde
FLMX (2017-11), mensual sin mes parcial, corte
2026-12-11, sin GFC en el común (declarado); EWM
contraste declarado desde 1996-03 sin truncar el
común. Pivote verificado 2026-12-13: EWM es
iShares MSCI Malaysia (Malasia), no México, así que
el par EWM/FLMX mezclaría dos países; el par de
México es EWW (iShares MSCI Mexico, sin cobertura
de divisa, desde 1996-03-18) contra FLMX (Franklin
FTSE Mexico, sin cobertura, desde 2017-11-06),
vivos verificados 2026-12-13; EWW/FLMX/EWM nuevos
en el repo, mismo país sin cubrir MSCI contra FTSE.
Comisiones declaradas EWW 0,50% y FLMX 0,19%
(netExpenseRatio Yahoo 2026-12-13). SPY contraste;
EWW/SPY bloques propios (EWW propio sí incluye la
GFC). Beta/captura contra SPY, exceso rodante 36
meses, diferencia mensual, eras, yield TTM y
crecimiento de distribución 2019->2025 (años
completos). Mezcla EWW/FLMX rebalanceada mensual
sin costes. Yield TTM, no SEC.
Uso: strategies/mexico_eww_flmx.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave52 import load_dist52

TICKERS = ["EWW", "FLMX", "SPY", "EWM"]
FEES_PCT = {"EWW": 0.50, "FLMX": 0.19}
OWN_TICKERS = ["EWW"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_eww_pct: float) -> dict:
    """Mezcla EWW/FLMX rebalanceada mensual, sin costes."""
    w = weight_eww_pct / 100
    mix = w * rets_pct["EWW"] + (1 - w) * rets_pct["FLMX"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_eww_pct": weight_eww_pct,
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
    # Común EWW/FLMX/SPY desde FLMX (2017-11, sin GFC); EWM
    # contraste Malasia desde 1996-03 sin truncar el común
    # (pivote verificado: EWM no es México).
    px = prices[["EWW", "FLMX", "SPY"]].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100
    ewm_monthly = (prices[["EWM"]].dropna().resample("ME")
                    .last().dropna()["EWM"])
    ewm_monthly = ewm_monthly[ewm_monthly.index <= "2026-11-30"]
    ewm_rets = ewm_monthly.pct_change().dropna() * 100
    spy_for_ewm = rets["SPY"].reindex(ewm_rets.index)

    excess36 = ((monthly["EWW"] / monthly["EWW"].shift(36))
                / (monthly["FLMX"] / monthly["FLMX"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["EWW"] / monthly["FLMX"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["EWW"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    eww_own, eww_own_start = own_block(prices, "EWW")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2017-01-01", "2019-12-31", "2017–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "eww_pct": round(float(seg["EWW"].iloc[-1]
                                    / seg["EWW"].iloc[0] - 1) * 100, 1),
            "flmx_pct": round(float(seg["FLMX"].iloc[-1]
                                    / seg["FLMX"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "ewm_pct": (round(float(
                ewm_monthly[lo:hi].iloc[-1]
                / ewm_monthly[lo:hi].iloc[0] - 1) * 100, 1)
                if len(ewm_monthly[lo:hi]) else None),
            "beta_eww_spy": beta_to(seg_r["EWW"], seg_r["SPY"]),
            "beta_flmx_spy": beta_to(seg_r["FLMX"], seg_r["SPY"])})

    assets = []
    for t in TICKERS:
        if t == "EWM":
            px_t, rets_t, spy_t = ewm_monthly, ewm_rets, spy_for_ewm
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
            "dist_growth_pct": dist_growth(dist, t, 2019, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "eww": asset_stats(monthly["EWW"], rets["EWW"]),
        "flmx": asset_stats(monthly["FLMX"], rets["FLMX"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "ewm": asset_stats(ewm_monthly, ewm_rets),
        "ewm_start": str(prices["EWM"].dropna().index[0].date()),
        
        "beta_eww_spy": beta_to(rets["EWW"], rets["SPY"]),
        "beta_flmx_spy": beta_to(rets["FLMX"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_eww_flmx": round(float(rets["EWW"].corr(rets["FLMX"])), 3),
        "corr_eww_spy": round(float(rets["EWW"].corr(rets["SPY"])), 3),
        "corr_flmx_spy": round(float(rets["FLMX"].corr(rets["SPY"])), 3),
        "eww_capture_spy": capture(rets["EWW"], rets["SPY"]),
        "flmx_capture_spy": capture(rets["FLMX"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "eww_dist_yield_pct": float(meta.loc["EWW",
                                              "dist_ttm_yield_pct"]),
        "flmx_dist_yield_pct": float(meta.loc["FLMX",
                                              "dist_ttm_yield_pct"]),
        "eww_dist_growth_pct": dist_growth(dist, "EWW", 2019, 2025),
        "flmx_dist_growth_pct": dist_growth(dist, "FLMX", 2019, 2025),
        "eww_own": eww_own, "eww_own_start": eww_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["EWW"] - rets["FLMX"]).median()), 3),
        "tracking_te_pct": round(float((rets["EWW"] - rets["FLMX"]).std() * np.sqrt(12)), 3),
        "eww_win_months_pct": round(float((rets["EWW"] > rets["FLMX"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "EWW, FLMX, SPY, EWM ajustado mensual; EWW/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde FLMX (2017-11), sin GFC en el común; pivote verificado: EWM es Malasia (iShares MSCI Malaysia), no México, así que el par es EWW/FLMX mismo país sin cubrir MSCI contra FTSE, nuevos en el repo, con EWM contraste declarado desde 1996 sin truncar; comisiones EWW 0,50% y FLMX 0,19% declaradas; SPY contraste; mezcla sin costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "eww": [round(float(v), 4) for v in idx["EWW"]],
                   "flmx": [round(float(v), 4) for v in idx["FLMX"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave52.csv")
    dist, meta = load_dist52(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "mexico_summary.json", out)
    write_js(ROOT / "docs" / "mexico-data.js",
             "MEXICO_DATA", out)
    c = out["current"]
    print(f"EWW {c['eww']['multiple']}x CAGR {c['eww']['cagr_pct']}% "
          f"vol {c['eww']['vol_pct']}% vs FLMX {c['flmx']['multiple']}x "
          f"{c['flmx']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% y EWM "
          f"{c['ewm']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_eww_spy']}/{c['beta_flmx_spy']}, corr. "
          f"{c['corr_eww_flmx']}; yield dist EWW "
          f"{c['eww_dist_yield_pct']}% FLMX {c['flmx_dist_yield_pct']}%, "
          f"crecimiento dist {c['eww_dist_growth_pct']}%/"
          f"{c['flmx_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
