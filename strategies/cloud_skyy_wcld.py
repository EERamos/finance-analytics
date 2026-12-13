#!/usr/bin/env python3
"""CXVI. Nube SKYY vs WCLD (IGV/QQQ/CIBR contraste).

yfinance ajustado SKYY/WCLD/IGV/QQQ/CIBR/SPY, bloque común desde
WCLD (2019-09), mensual sin mes parcial; SKYY (desde 2011-07) y
CLOU (desde 2019-04) en su propio bloque, sin truncar el común.
Ciberseguridad CIBR/HACK ya fue la sección CXI y software IGV su
contraste; aquí la pregunta es si «nube» es un factor propio o
software (IGV) con beta de QQQ y otro envoltorio, y si el índice
nuevo (WCLD, sin distribuciones) bate al veterano (SKYY): corr.
SKYY-WCLD, contra IGV/QQQ/CIBR, beta y captura contra SPY, exceso
rodante 36 meses SKYY/WCLD, eras y yield de distribución TTM
(WCLD reparte 0 en Yahoo: declarado). Mezcla SKYY/WCLD
rebalanceada mensual sin costes como escenario. Yield TTM, no SEC.
Uso: strategies/cloud_skyy_wcld.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave26 import load_dist26

TICKERS = ["SKYY", "WCLD", "CLOU", "IGV", "QQQ", "CIBR", "SPY"]
COMMON = ["SKYY", "WCLD", "IGV", "QQQ", "CIBR", "SPY"]


def beta_to(asset_pct: pd.Series, bench_pct: pd.Series) -> float:
    """Beta OLS mensual contra el benchmark."""
    return round(float(asset_pct.cov(bench_pct) / bench_pct.var()), 3)


def capture(asset_pct: pd.Series, bench_pct: pd.Series) -> dict:
    """Captura = media del activo / media de SPY en meses SPY
    positivos (subida) y negativos (bajada)."""
    up, dn = bench_pct > 0, bench_pct < 0
    return {"up_capture": round(float(asset_pct[up].mean()
                                      / bench_pct[up].mean()), 3),
            "down_capture": round(float(asset_pct[dn].mean()
                                        / bench_pct[dn].mean()), 3)}


def mix_stats(rets_pct: pd.DataFrame, weight_skyy_pct: float) -> dict:
    """Mezcla SKYY/WCLD rebalanceada mensual, sin costes."""
    w = weight_skyy_pct / 100
    mix = w * rets_pct["SKYY"] + (1 - w) * rets_pct["WCLD"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_skyy_pct": weight_skyy_pct,
            "multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(mix.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1)}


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
    m = prices[ticker].dropna().resample("ME").last().dropna()
    m = m[m.index <= "2026-11-30"]
    return m, m.pct_change().dropna() * 100


def build(prices: pd.DataFrame, dist: pd.DataFrame,
          meta: pd.DataFrame) -> dict:
    px = prices[COMMON].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100
    skyy_m, skyy_r = own_block(prices, "SKYY")
    clou_m, clou_r = own_block(prices, "CLOU")

    excess36 = ((monthly["SKYY"] / monthly["SKYY"].shift(36))
                / (monthly["WCLD"] / monthly["WCLD"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["SKYY"] / monthly["WCLD"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["SKYY"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    eras = []
    for lo, hi, label in [("2019-10-01", "2021-12-31", "2019–2021"),
                          ("2022-01-01", "2022-12-31", "2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "skyy_pct": round(float(seg["SKYY"].iloc[-1]
                                    / seg["SKYY"].iloc[0] - 1) * 100, 1),
            "wcld_pct": round(float(seg["WCLD"].iloc[-1]
                                    / seg["WCLD"].iloc[0] - 1) * 100, 1),
            "qqq_pct": round(float(seg["QQQ"].iloc[-1]
                                   / seg["QQQ"].iloc[0] - 1) * 100, 1),
            "beta_skyy_spy": beta_to(seg_r["SKYY"], seg_r["SPY"]),
            "beta_wcld_spy": beta_to(seg_r["WCLD"], seg_r["SPY"])})

    assets = []
    for t in COMMON:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
            **capture(rets[t], rets["SPY"]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"])})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "skyy": asset_stats(monthly["SKYY"], rets["SKYY"]),
        "wcld": asset_stats(monthly["WCLD"], rets["WCLD"]),
        "igv": asset_stats(monthly["IGV"], rets["IGV"]),
        "qqq": asset_stats(monthly["QQQ"], rets["QQQ"]),
        "cibr": asset_stats(monthly["CIBR"], rets["CIBR"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "skyy_own": asset_stats(skyy_m, skyy_r),
        "skyy_own_start": str(prices["SKYY"].dropna().index[0].date()),
        "clou": asset_stats(clou_m, clou_r),
        "clou_start": str(prices["CLOU"].dropna().index[0].date()),
        "beta_skyy_spy": beta_to(rets["SKYY"], rets["SPY"]),
        "beta_wcld_spy": beta_to(rets["WCLD"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_skyy_wcld": round(float(rets["SKYY"].corr(
            rets["WCLD"])), 3),
        "corr_skyy_igv": round(float(rets["SKYY"].corr(rets["IGV"])), 3),
        "corr_skyy_qqq": round(float(rets["SKYY"].corr(rets["QQQ"])), 3),
        "corr_wcld_igv": round(float(rets["WCLD"].corr(rets["IGV"])), 3),
        "corr_skyy_cibr": round(float(rets["SKYY"].corr(
            rets["CIBR"])), 3),
        "skyy_capture": capture(rets["SKYY"], rets["SPY"]),
        "wcld_capture": capture(rets["WCLD"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "skyy_dist_yield_pct": float(meta.loc["SKYY",
                                              "dist_ttm_yield_pct"]),
        "wcld_dist_yield_pct": float(meta.loc["WCLD",
                                              "dist_ttm_yield_pct"]),
        "clou_dist_yield_pct": float(meta.loc["CLOU",
                                              "dist_ttm_yield_pct"]),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "SKYY, WCLD, IGV, QQQ, CIBR, SPY "
                           "ajustado mensual; SKYY propio desde "
                           "2011-07 y CLOU desde 2019-04",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde WCLD (2019-09), sin "
                         "GFC ni dot-com; ciberseguridad ya en CXI "
                         "y software IGV contraste; mezcla sin "
                         "costes ni impuestos; yield TTM, no SEC; "
                         "WCLD reparte 0 en Yahoo"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "skyy": [round(float(v), 4) for v in idx["SKYY"]],
                   "wcld": [round(float(v), 4) for v in idx["WCLD"]],
                   "qqq": [round(float(v), 4) for v in idx["QQQ"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave26.csv")
    dist, meta = load_dist26(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "cloud_summary.json", out)
    write_js(ROOT / "docs" / "cloud-data.js", "CLOUD_DATA", out)
    c = out["current"]
    print(f"SKYY {c['skyy']['multiple']}x CAGR {c['skyy']['cagr_pct']}% "
          f"vol {c['skyy']['vol_pct']}% vs WCLD {c['wcld']['multiple']}x "
          f"{c['wcld']['cagr_pct']}% vs QQQ {c['qqq']['multiple']}x "
          f"{c['qqq']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; corr. SKYY-WCLD {c['corr_skyy_wcld']}, "
          f"con IGV {c['corr_skyy_igv']}, con CIBR "
          f"{c['corr_skyy_cibr']}, betas "
          f"{c['beta_skyy_spy']}/{c['beta_wcld_spy']}; SKYY propio "
          f"{c['skyy_own']['cagr_pct']}% CAGR desde "
          f"{c['skyy_own_start']}, CLOU {c['clou']['cagr_pct']}%")


if __name__ == "__main__":
    main()
