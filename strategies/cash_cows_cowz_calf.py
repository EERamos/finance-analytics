#!/usr/bin/env python3
"""
CLXXIV. Cash cows COWZ vs CALF: flujo libre large contra small.

yfinance ajustado COWZ/CALF/SPY/IJR, bloque común
desde CALF (2017-06), mensual sin mes parcial, sin GFC
(declarado). COWZ (Pacer US Cash Cows 100, desde
2016-12-22) contra CALF (Pacer US Small Cap Cash Cows
100, desde 2017-06-19), vivos verificados 2026-12-13.
Duplicado comprobado: ninguno aparecía en el repo;
baja volatilidad SPLV/USMV ya en CII y calidad SPHQ ya
en CXXXII (QUAL vs SPHQ), pivote declarado a flujo
libre (free cash flow yield) large contra small; IJR
ya en CLIV y aquí solo contraste, SPY contraste.
Comisiones declaradas (netExpenseRatio Yahoo
2026-12-13): COWZ 0,49%, CALF 0,59%. Beta/captura
contra SPY, exceso rodante 36 meses, diferencia
mensual, eras, yield TTM y crecimiento de
distribución 2018->2025 (CALF nace en 2017). Mezcla
COWZ/CALF rebalanceada mensual sin costes. Yield TTM,
no SEC.
Uso: strategies/cash_cows_cowz_calf.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave39 import load_dist39

TICKERS = ["COWZ", "CALF", "SPY", "IJR"]
FEES_PCT = {"COWZ": 0.49, "CALF": 0.59}
OWN_TICKERS = ["COWZ"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_cowz_pct: float) -> dict:
    """Mezcla COWZ/CALF rebalanceada mensual, sin costes."""
    w = weight_cowz_pct / 100
    mix = w * rets_pct["COWZ"] + (1 - w) * rets_pct["CALF"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_cowz_pct": weight_cowz_pct,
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

    excess36 = ((monthly["COWZ"] / monthly["COWZ"].shift(36))
                / (monthly["CALF"] / monthly["CALF"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["COWZ"] / monthly["CALF"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["COWZ"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    cowz_own, cowz_own_start = own_block(prices, "COWZ")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2017-01-01", "2019-12-31", "2017–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "cowz_pct": round(float(seg["COWZ"].iloc[-1]
                                    / seg["COWZ"].iloc[0] - 1) * 100, 1),
            "calf_pct": round(float(seg["CALF"].iloc[-1]
                                    / seg["CALF"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "ijr_pct": round(float(seg["IJR"].iloc[-1]
                                   / seg["IJR"].iloc[0] - 1) * 100, 1),
            "beta_cowz_spy": beta_to(seg_r["COWZ"], seg_r["SPY"]),
            "beta_calf_spy": beta_to(seg_r["CALF"], seg_r["SPY"])})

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
            "dist_growth_pct": dist_growth(dist, t, 2018, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "cowz": asset_stats(monthly["COWZ"], rets["COWZ"]),
        "calf": asset_stats(monthly["CALF"], rets["CALF"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "ijr": asset_stats(monthly["IJR"], rets["IJR"]),
        
        "beta_cowz_spy": beta_to(rets["COWZ"], rets["SPY"]),
        "beta_calf_spy": beta_to(rets["CALF"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_cowz_calf": round(float(rets["COWZ"].corr(rets["CALF"])), 3),
        "corr_cowz_spy": round(float(rets["COWZ"].corr(rets["SPY"])), 3),
        "corr_calf_spy": round(float(rets["CALF"].corr(rets["SPY"])), 3),
        "cowz_capture_spy": capture(rets["COWZ"], rets["SPY"]),
        "calf_capture_spy": capture(rets["CALF"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "cowz_dist_yield_pct": float(meta.loc["COWZ",
                                              "dist_ttm_yield_pct"]),
        "calf_dist_yield_pct": float(meta.loc["CALF",
                                              "dist_ttm_yield_pct"]),
        "cowz_dist_growth_pct": dist_growth(dist, "COWZ", 2018, 2025),
        "calf_dist_growth_pct": dist_growth(dist, "CALF", 2018, 2025),
        "cowz_own": cowz_own, "cowz_own_start": cowz_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["COWZ"] - rets["CALF"]).median()), 3),
        "tracking_te_pct": round(float((rets["COWZ"] - rets["CALF"]).std() * np.sqrt(12)), 3),
        "cowz_win_months_pct": round(float((rets["COWZ"] > rets["CALF"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "COWZ, CALF, SPY, IJR ajustado mensual; "
                           "COWZ/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde CALF (2017-06) sin "
                         "GFC; comisiones COWZ 0,49% y CALF "
                         "0,59% declaradas; SPY/IJR contraste "
                         "(IJR ya en CLIV); SPLV/USMV en CII y "
                         "SPHQ en CXXXII, pivote a cash cows; "
                         "mezcla sin costes ni impuestos; "
                         "yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "cowz": [round(float(v), 4) for v in idx["COWZ"]],
                   "calf": [round(float(v), 4) for v in idx["CALF"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave39.csv")
    dist, meta = load_dist39(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "cashcows_summary.json", out)
    write_js(ROOT / "docs" / "cashcows-data.js",
             "CASHCOWS_DATA", out)
    c = out["current"]
    print(f"COWZ {c['cowz']['multiple']}x CAGR {c['cowz']['cagr_pct']}% "
          f"vol {c['cowz']['vol_pct']}% vs CALF {c['calf']['multiple']}x "
          f"{c['calf']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% e IJR "
          f"{c['ijr']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_cowz_spy']}/{c['beta_calf_spy']}, corr. "
          f"{c['corr_cowz_calf']}; yield dist COWZ "
          f"{c['cowz_dist_yield_pct']}% CALF {c['calf_dist_yield_pct']}%, "
          f"crecimiento dist {c['cowz_dist_growth_pct']}%/"
          f"{c['calf_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
