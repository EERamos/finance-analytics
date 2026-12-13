#!/usr/bin/env python3
"""CXII. Calidad internacional IQLT vs dividendo VIGI.

yfinance ajustado IQLT/VIGI/VEA/VXUS/SPY, bloque común desde
VIGI (2016-03), mensual sin mes parcial. Distinto de la sección
XCII: allí VYMI (alto dividendo internacional) contra VXUS por
la trampa de yield; aquí IQLT (calidad MSCI ex EE. UU.: ROE,
apalancamiento, estabilidad de beneficios) contra VIGI
(crecimiento de dividendo internacional, 10 años de aumento),
con VEA/VXUS de mercado amplio y SPY de contraste. ¿La calidad
o el crecimiento de dividendo baten al mercado desarrollado
ex EE. UU. con menos beta, o es el mismo beta con otro nombre?
Beta/captura contra VEA y SPY, exceso rodante 36 meses
IQLT/VIGI, eras, yield de distribución TTM y crecimiento de la
distribución por acción 2017->2025 (años completos). Mezcla
IQLT/VIGI rebalanceada mensual sin costes como escenario.
Yield TTM, no SEC; retenciones por país no modeladas.
Uso: strategies/intl_quality_dividend.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave25 import load_dist25

TICKERS = ["IQLT", "VIGI", "VEA", "VXUS", "SPY"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_iqlt_pct: float) -> dict:
    """Mezcla IQLT/VIGI rebalanceada mensual, sin costes."""
    w = weight_iqlt_pct / 100
    mix = w * rets_pct["IQLT"] + (1 - w) * rets_pct["VIGI"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_iqlt_pct": weight_iqlt_pct,
            "multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(mix.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1)}


def dist_growth(dist: pd.DataFrame, ticker: str,
                y0: int = 2017, y1: int = 2025) -> float:
    """CAGR de la distribución anual por acción, años completos."""
    annual = dist[f"{ticker}_dist"].groupby(dist.index.year).sum()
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


def build(prices: pd.DataFrame, dist: pd.DataFrame,
          meta: pd.DataFrame) -> dict:
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100

    excess36 = ((monthly["IQLT"] / monthly["IQLT"].shift(36))
                / (monthly["VIGI"] / monthly["VIGI"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["IQLT"] / monthly["VIGI"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["IQLT"].rolling(36).cov(rets["VEA"])
                 / rets["VEA"].rolling(36).var()).dropna()

    eras = []
    for lo, hi, label in [("2016-04-01", "2019-12-31", "2016–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "iqlt_pct": round(float(seg["IQLT"].iloc[-1]
                                    / seg["IQLT"].iloc[0] - 1) * 100, 1),
            "vigi_pct": round(float(seg["VIGI"].iloc[-1]
                                    / seg["VIGI"].iloc[0] - 1) * 100, 1),
            "vea_pct": round(float(seg["VEA"].iloc[-1]
                                   / seg["VEA"].iloc[0] - 1) * 100, 1),
            "beta_iqlt_vea": beta_to(seg_r["IQLT"], seg_r["VEA"]),
            "beta_vigi_vea": beta_to(seg_r["VIGI"], seg_r["VEA"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_vea": beta_to(rets[t], rets["VEA"]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_vea": round(float(rets[t].corr(rets["VEA"])), 3),
            **capture(rets[t], rets["VEA"]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "dist_growth_pct": dist_growth(dist, t)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "iqlt": asset_stats(monthly["IQLT"], rets["IQLT"]),
        "vigi": asset_stats(monthly["VIGI"], rets["VIGI"]),
        "vea": asset_stats(monthly["VEA"], rets["VEA"]),
        "vxus": asset_stats(monthly["VXUS"], rets["VXUS"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "beta_iqlt_vea": beta_to(rets["IQLT"], rets["VEA"]),
        "beta_vigi_vea": beta_to(rets["VIGI"], rets["VEA"]),
        "beta_iqlt_spy": beta_to(rets["IQLT"], rets["SPY"]),
        "beta_vigi_spy": beta_to(rets["VIGI"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_iqlt_vigi": round(float(rets["IQLT"].corr(
            rets["VIGI"])), 3),
        "corr_iqlt_vea": round(float(rets["IQLT"].corr(rets["VEA"])), 3),
        "corr_vigi_vea": round(float(rets["VIGI"].corr(rets["VEA"])), 3),
        "iqlt_capture_vea": capture(rets["IQLT"], rets["VEA"]),
        "vigi_capture_vea": capture(rets["VIGI"], rets["VEA"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "iqlt_dist_yield_pct": float(meta.loc["IQLT",
                                              "dist_ttm_yield_pct"]),
        "vigi_dist_yield_pct": float(meta.loc["VIGI",
                                              "dist_ttm_yield_pct"]),
        "vea_dist_yield_pct": float(meta.loc["VEA",
                                             "dist_ttm_yield_pct"]),
        "iqlt_dist_growth_pct": dist_growth(dist, "IQLT"),
        "vigi_dist_growth_pct": dist_growth(dist, "VIGI"),
        "vea_dist_growth_pct": dist_growth(dist, "VEA"),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "IQLT, VIGI, VEA, VXUS, SPY ajustado "
                           "mensual",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde VIGI (2016-03), sin "
                         "GFC; distinto del VYMI de la XCII (alto "
                         "dividendo); mezcla sin costes, impuestos "
                         "ni retenciones por país; crecimiento de "
                         "distribución 2017->2025 años completos; "
                         "yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "iqlt": [round(float(v), 4) for v in idx["IQLT"]],
                   "vigi": [round(float(v), 4) for v in idx["VIGI"]],
                   "vea": [round(float(v), 4) for v in idx["VEA"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave25.csv")
    dist, meta = load_dist25(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "intlquality_summary.json", out)
    write_js(ROOT / "docs" / "intlquality-data.js",
             "INTLQUALITY_DATA", out)
    c = out["current"]
    print(f"IQLT {c['iqlt']['multiple']}x CAGR {c['iqlt']['cagr_pct']}% "
          f"vol {c['iqlt']['vol_pct']}% vs VIGI {c['vigi']['multiple']}x "
          f"{c['vigi']['cagr_pct']}% vs VEA {c['vea']['multiple']}x "
          f"{c['vea']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a VEA "
          f"{c['beta_iqlt_vea']}/{c['beta_vigi_vea']}, captura IQLT "
          f"{c['iqlt_capture_vea']['up_capture']}/"
          f"{c['iqlt_capture_vea']['down_capture']}; yield dist "
          f"IQLT {c['iqlt_dist_yield_pct']}% VIGI "
          f"{c['vigi_dist_yield_pct']}%, crecimiento dist "
          f"{c['iqlt_dist_growth_pct']}%/{c['vigi_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
