#!/usr/bin/env python3
"""CXXXVI. Cannabis MSOS vs YOLO (MJ contraste, CNBS propio).

yfinance ajustado MSOS/YOLO/MJ/SPY/QQQ, bloque común desde
MSOS (2020-09), mensual sin mes parcial. Sin sección previa
de cannabis; la pregunta es si el cannabis de EE. UU. (MSOS,
ETF AdvisorShares de operadores estadounidenses vía swaps) o
del cannabis global activo (YOLO) bate al cannabis amplio
antiguo (MJ) o es el mismo beta de nicho regulatorio con
drawdown extremo. Beta/captura contra SPY en tabla, exceso
rodante 36 meses MSOS/YOLO, eras, yield TTM y crecimiento de
distribución 2022->2025 (MSOS casi no distribuye: null
declarado si no hay base). YOLO propio desde 2019-04 y CNBS
propio desde 2019-07 sin truncar el común. Mezcla MSOS/YOLO
rebalanceada mensual sin costes. Yield TTM, no SEC.
Uso: strategies/cannabis_msos_yolo.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave30 import load_dist30

TICKERS = ["MSOS", "YOLO", "MJ", "SPY", "QQQ"]
OWN_TICKERS = ["YOLO", "CNBS"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_msos_pct: float) -> dict:
    """Mezcla MSOS/YOLO rebalanceada mensual, sin costes."""
    w = weight_msos_pct / 100
    mix = w * rets_pct["MSOS"] + (1 - w) * rets_pct["YOLO"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_msos_pct": weight_msos_pct,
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

    excess36 = ((monthly["MSOS"] / monthly["MSOS"].shift(36))
                / (monthly["YOLO"] / monthly["YOLO"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["MSOS"] / monthly["YOLO"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["MSOS"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    yolo_own, yolo_own_start = own_block(prices, "YOLO")
    cnbs_own, cnbs_own_start = own_block(prices, "CNBS")

    eras = []
    for lo, hi, label in [("2020-01-01", "2021-12-31", "2020–2021"),
                          ("2022-01-01", "2023-12-31", "2022–2023"),
                          ("2024-01-01", None, "2024–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "msos_pct": round(float(seg["MSOS"].iloc[-1]
                                    / seg["MSOS"].iloc[0] - 1) * 100, 1),
            "yolo_pct": round(float(seg["YOLO"].iloc[-1]
                                    / seg["YOLO"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_msos_spy": beta_to(seg_r["MSOS"], seg_r["SPY"]),
            "beta_yolo_spy": beta_to(seg_r["YOLO"], seg_r["SPY"])})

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
        "msos": asset_stats(monthly["MSOS"], rets["MSOS"]),
        "yolo": asset_stats(monthly["YOLO"], rets["YOLO"]),
        "mj": asset_stats(monthly["MJ"], rets["MJ"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "qqq": asset_stats(monthly["QQQ"], rets["QQQ"]),
        "beta_msos_spy": beta_to(rets["MSOS"], rets["SPY"]),
        "beta_yolo_spy": beta_to(rets["YOLO"], rets["SPY"]),
        "beta_mj_spy": beta_to(rets["MJ"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_msos_yolo": round(float(rets["MSOS"].corr(rets["YOLO"])), 3),
        "corr_msos_mj": round(float(rets["MSOS"].corr(rets["MJ"])), 3),
        "corr_msos_spy": round(float(rets["MSOS"].corr(rets["SPY"])), 3),
        "corr_yolo_spy": round(float(rets["YOLO"].corr(rets["SPY"])), 3),
        "msos_capture_spy": capture(rets["MSOS"], rets["SPY"]),
        "yolo_capture_spy": capture(rets["YOLO"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "msos_dist_yield_pct": float(meta.loc["MSOS",
                                              "dist_ttm_yield_pct"]),
        "yolo_dist_yield_pct": float(meta.loc["YOLO",
                                              "dist_ttm_yield_pct"]),
        "mj_dist_yield_pct": float(meta.loc["MJ",
                                              "dist_ttm_yield_pct"]),
        "msos_dist_growth_pct": dist_growth(dist, "MSOS"),
        "yolo_dist_growth_pct": dist_growth(dist, "YOLO"),
        "mj_dist_growth_pct": dist_growth(dist, "MJ"),
        "yolo_own": yolo_own, "yolo_own_start": yolo_own_start,
        "cnbs_own": cnbs_own, "cnbs_own_start": cnbs_own_start,
        "cnbs_dist_yield_pct": float(meta.loc["CNBS",
                                              "dist_ttm_yield_pct"]),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "MSOS, YOLO, MJ, SPY, QQQ ajustado "
                           "mensual; CNBS bloque propio",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde MSOS (2020-09), sin GFC; "
                         "MJ contraste antiguo, YOLO/CNBS propios "
                         "no comparables; mezcla sin costes ni "
                         "impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "msos": [round(float(v), 4) for v in idx["MSOS"]],
                   "yolo": [round(float(v), 4) for v in idx["YOLO"]],
                   "mj": [round(float(v), 4) for v in idx["MJ"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS + ["CNBS"], refresh=args.refresh,
                  cache_name="cache_wave30.csv")
    dist, meta = load_dist30(TICKERS + ["CNBS"], refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "cannabis_summary.json", out)
    write_js(ROOT / "docs" / "cannabis-data.js",
             "CANNABIS_DATA", out)
    c = out["current"]
    print(f"MSOS {c['msos']['multiple']}x CAGR {c['msos']['cagr_pct']}% "
          f"vol {c['msos']['vol_pct']}% vs YOLO {c['yolo']['multiple']}x "
          f"{c['yolo']['cagr_pct']}% vs MJ contraste "
          f"{c['mj']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_msos_spy']}/{c['beta_yolo_spy']}, corr. "
          f"{c['corr_msos_yolo']}; yield dist MSOS "
          f"{c['msos_dist_yield_pct']}% YOLO {c['yolo_dist_yield_pct']}%, "
          f"crecimiento dist {c['msos_dist_growth_pct']}%/"
          f"{c['yolo_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
