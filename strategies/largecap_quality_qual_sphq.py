#!/usr/bin/env python3
"""CXXXII. Calidad large cap QUAL vs SPHQ (MTUM solo contraste).

yfinance ajustado QUAL/SPHQ/MTUM/SPY/QQQ, bloque común desde
QUAL (2013-07), mensual sin mes parcial. MTUM vs QUAL ya
mandó en la XCVII (ola 22): aquí MTUM es solo contraste en la
misma tabla y la pregunta nueva es si dos definiciones de
calidad large cap — MSCI USA Quality (QUAL) contra S&P 500
Quality (SPHQ) — se distinguen entre sí o del mercado amplio
(SPY), o es el mismo beta large con otra etiqueta. Distinto
del small calidad CXXII, mid calidad CXXVII y SCHD LXXXII.
Beta/captura contra SPY, exceso rodante 36 meses QUAL/SPHQ,
eras, yield TTM y crecimiento de distribución 2016->2025.
SPHQ propio desde 2005-12 (con GFC) y JQUA propio desde
2017-11 sin truncar el común. Mezcla QUAL/SPHQ rebalanceada
mensual sin costes como escenario. Yield TTM, no SEC.
Uso: strategies/largecap_quality_qual_sphq.py [--refresh]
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

TICKERS = ["QUAL", "SPHQ", "MTUM", "SPY", "QQQ"]
OWN_TICKERS = ["SPHQ", "JQUA"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_qual_pct: float) -> dict:
    """Mezcla QUAL/SPHQ rebalanceada mensual, sin costes."""
    w = weight_qual_pct / 100
    mix = w * rets_pct["QUAL"] + (1 - w) * rets_pct["SPHQ"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_qual_pct": weight_qual_pct,
            "multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(mix.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1)}


def dist_growth(dist: pd.DataFrame, ticker: str,
                y0: int = 2016, y1: int = 2025):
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

    excess36 = ((monthly["QUAL"] / monthly["QUAL"].shift(36))
                / (monthly["SPHQ"] / monthly["SPHQ"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["QUAL"] / monthly["SPHQ"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["QUAL"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    sphq_own, sphq_own_start = own_block(prices, "SPHQ")
    jqua_own, jqua_own_start = own_block(prices, "JQUA")

    eras = []
    for lo, hi, label in [("2013-01-01", "2019-12-31", "2013–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "qual_pct": round(float(seg["QUAL"].iloc[-1]
                                    / seg["QUAL"].iloc[0] - 1) * 100, 1),
            "sphq_pct": round(float(seg["SPHQ"].iloc[-1]
                                    / seg["SPHQ"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_qual_spy": beta_to(seg_r["QUAL"], seg_r["SPY"]),
            "beta_sphq_spy": beta_to(seg_r["SPHQ"], seg_r["SPY"])})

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
        "qual": asset_stats(monthly["QUAL"], rets["QUAL"]),
        "sphq": asset_stats(monthly["SPHQ"], rets["SPHQ"]),
        "mtum": asset_stats(monthly["MTUM"], rets["MTUM"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "qqq": asset_stats(monthly["QQQ"], rets["QQQ"]),
        "beta_qual_spy": beta_to(rets["QUAL"], rets["SPY"]),
        "beta_sphq_spy": beta_to(rets["SPHQ"], rets["SPY"]),
        "beta_mtum_spy": beta_to(rets["MTUM"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_qual_sphq": round(float(rets["QUAL"].corr(rets["SPHQ"])), 3),
        "corr_qual_mtum": round(float(rets["QUAL"].corr(rets["MTUM"])), 3),
        "corr_qual_spy": round(float(rets["QUAL"].corr(rets["SPY"])), 3),
        "corr_sphq_spy": round(float(rets["SPHQ"].corr(rets["SPY"])), 3),
        "qual_capture_spy": capture(rets["QUAL"], rets["SPY"]),
        "sphq_capture_spy": capture(rets["SPHQ"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "qual_dist_yield_pct": float(meta.loc["QUAL",
                                              "dist_ttm_yield_pct"]),
        "sphq_dist_yield_pct": float(meta.loc["SPHQ",
                                              "dist_ttm_yield_pct"]),
        "mtum_dist_yield_pct": float(meta.loc["MTUM",
                                              "dist_ttm_yield_pct"]),
        "qual_dist_growth_pct": dist_growth(dist, "QUAL"),
        "sphq_dist_growth_pct": dist_growth(dist, "SPHQ"),
        "mtum_dist_growth_pct": dist_growth(dist, "MTUM"),
        "sphq_own": sphq_own, "sphq_own_start": sphq_own_start,
        "jqua_own": jqua_own, "jqua_own_start": jqua_own_start,
        "jqua_dist_yield_pct": float(meta.loc["JQUA",
                                              "dist_ttm_yield_pct"]),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "QUAL, SPHQ, MTUM, SPY, QQQ ajustado "
                           "mensual; JQUA bloque propio",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde QUAL (2013-07), sin GFC "
                         "en el común (SPHQ propio desde 2005-12 sí); "
                         "MTUM solo contraste, MTUM vs QUAL ya en "
                         "XCVII; distinto de small CXXII, mid CXXVII "
                         "y SCHD LXXXII; mezcla sin costes ni "
                         "impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "qual": [round(float(v), 4) for v in idx["QUAL"]],
                   "sphq": [round(float(v), 4) for v in idx["SPHQ"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS + ["JQUA"], refresh=args.refresh,
                  cache_name="cache_wave29.csv")
    dist, meta = load_dist29(TICKERS + ["JQUA"], refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "largecapquality_summary.json", out)
    write_js(ROOT / "docs" / "largecapquality-data.js",
             "LARGECAPQUALITY_DATA", out)
    c = out["current"]
    print(f"QUAL {c['qual']['multiple']}x CAGR {c['qual']['cagr_pct']}% "
          f"vol {c['qual']['vol_pct']}% vs SPHQ {c['sphq']['multiple']}x "
          f"{c['sphq']['cagr_pct']}% vs MTUM contraste "
          f"{c['mtum']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_qual_spy']}/{c['beta_sphq_spy']}, corr. "
          f"{c['corr_qual_sphq']}; yield dist QUAL "
          f"{c['qual_dist_yield_pct']}% SPHQ {c['sphq_dist_yield_pct']}%, "
          f"crecimiento dist {c['qual_dist_growth_pct']}%/"
          f"{c['sphq_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
