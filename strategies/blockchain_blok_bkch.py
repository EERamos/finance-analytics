#!/usr/bin/env python3
"""CLIII. Blockchain BLOK contra BKCH: envoltorio cotizado, beta cripto.

yfinance ajustado BLOK/BKCH/QQQ/SPY, bloque común desde BKCH
(2021-07), mensual sin mes parcial, sin GFC ni ciclo completo.
BLOK (Amplify Blockchain Technology, desde 2018-01-25) contra
BKCH (Global X Blockchain, desde 2021-07-14), ambos vivos
verificados 2026-12-13; bitcoin vol/corr. ya en LXXII, aquí
las acciones del sector, no la moneda. QQQ contraste
tecnológico, SPY amplio; BLOK propio y BITQ (Bitwise Crypto
Industry, vivo desde 2021-05-12, comisión 0,85%) en bloques
propios sin truncar el común. Comisiones declaradas
(netExpenseRatio Yahoo 2026-12-13): BLOK 0,70%, BKCH 0,50%.
Beta/captura contra SPY, exceso rodante 36 meses BLOK/BKCH,
diferencia mensual, eras, yield TTM y crecimiento de
distribución 2022->2025 (irregular). Mezcla BLOK/BKCH
rebalanceada mensual sin costes. Yield TTM, no SEC.
Uso: strategies/blockchain_blok_bkch.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave34 import load_dist34

TICKERS = ["BLOK", "BKCH", "QQQ", "SPY"]
FEES_PCT = {"BLOK": 0.70, "BKCH": 0.50}
OWN_TICKERS = ["BLOK"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_blok_pct: float) -> dict:
    """Mezcla BLOK/BKCH rebalanceada mensual, sin costes."""
    w = weight_blok_pct / 100
    mix = w * rets_pct["BLOK"] + (1 - w) * rets_pct["BKCH"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_blok_pct": weight_blok_pct,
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

    excess36 = ((monthly["BLOK"] / monthly["BLOK"].shift(36))
                / (monthly["BKCH"] / monthly["BKCH"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["BLOK"] / monthly["BKCH"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["BLOK"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    blok_own, blok_own_start = own_block(prices, "BLOK")
    bitq_own, bitq_own_start = own_block(prices, "BITQ")

    eras = []
    for lo, hi, label in [("2021-01-01", "2022-12-31", "2021–2022"),
                          ("2023-01-01", "2024-12-31", "2023–2024"),
                          ("2025-01-01", None, "2025–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "blok_pct": round(float(seg["BLOK"].iloc[-1]
                                    / seg["BLOK"].iloc[0] - 1) * 100, 1),
            "bkch_pct": round(float(seg["BKCH"].iloc[-1]
                                    / seg["BKCH"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_blok_spy": beta_to(seg_r["BLOK"], seg_r["SPY"]),
            "beta_bkch_spy": beta_to(seg_r["BKCH"], seg_r["SPY"])})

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
            "dist_growth_pct": dist_growth(dist, t, 2022, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "blok": asset_stats(monthly["BLOK"], rets["BLOK"]),
        "bkch": asset_stats(monthly["BKCH"], rets["BKCH"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "qqq": asset_stats(monthly["QQQ"], rets["QQQ"]),
        "beta_blok_spy": beta_to(rets["BLOK"], rets["SPY"]),
        "beta_bkch_spy": beta_to(rets["BKCH"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_blok_bkch": round(float(rets["BLOK"].corr(rets["BKCH"])), 3),
        "corr_blok_spy": round(float(rets["BLOK"].corr(rets["SPY"])), 3),
        "corr_bkch_spy": round(float(rets["BKCH"].corr(rets["SPY"])), 3),
        "blok_capture_spy": capture(rets["BLOK"], rets["SPY"]),
        "bkch_capture_spy": capture(rets["BKCH"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "blok_dist_yield_pct": float(meta.loc["BLOK",
                                              "dist_ttm_yield_pct"]),
        "bkch_dist_yield_pct": float(meta.loc["BKCH",
                                              "dist_ttm_yield_pct"]),
        "blok_dist_growth_pct": dist_growth(dist, "BLOK", 2022, 2025),
        "bkch_dist_growth_pct": dist_growth(dist, "BKCH", 2022, 2025),
        "blok_own": blok_own, "blok_own_start": blok_own_start,
        "bitq_own": bitq_own, "bitq_own_start": bitq_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["BLOK"] - rets["BKCH"]).median()), 3),
        "tracking_te_pct": round(float((rets["BLOK"] - rets["BKCH"]).std() * np.sqrt(12)), 3),
        "blok_win_months_pct": round(float((rets["BLOK"] > rets["BKCH"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "BLOK, BKCH, QQQ, SPY ajustado mensual; "
                           "BLOK/BITQ bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde BKCH (2021-07) sin GFC; "
                         "comisiones BLOK 0,70% y BKCH 0,50% "
                         "declaradas; QQQ contraste, BITQ propio "
                         "0,85%; bitcoin ya en LXXII; mezcla sin costes ni "
                         "impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "blok": [round(float(v), 4) for v in idx["BLOK"]],
                   "bkch": [round(float(v), 4) for v in idx["BKCH"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS + ["BITQ"], refresh=args.refresh,
                  cache_name="cache_wave34.csv")
    dist, meta = load_dist34(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "blockchain_summary.json", out)
    write_js(ROOT / "docs" / "blockchain-data.js",
             "BLOCKCHAIN_DATA", out)
    c = out["current"]
    print(f"BLOK {c['blok']['multiple']}x CAGR {c['blok']['cagr_pct']}% "
          f"vol {c['blok']['vol_pct']}% vs BKCH {c['bkch']['multiple']}x "
          f"{c['bkch']['cagr_pct']}% vs QQQ contraste {c['qqq']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_blok_spy']}/{c['beta_bkch_spy']}, corr. "
          f"{c['corr_blok_bkch']}; yield dist BLOK "
          f"{c['blok_dist_yield_pct']}% BKCH {c['bkch_dist_yield_pct']}%, "
          f"crecimiento dist {c['blok_dist_growth_pct']}%/"
          f"{c['bkch_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
