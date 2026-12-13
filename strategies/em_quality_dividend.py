#!/usr/bin/env python3
"""CXVII. Calidad emergente QEMM vs dividendo emergente DGRE.

yfinance ajustado QEMM/DGRE/EEM/VWO/SPY, bloque común desde QEMM
(2014-06), mensual sin mes parcial. Distinto de la deuda emergente
en moneda local EMLC de la sección LXXI y del alto dividendo
internacional VYMI de la XCII: aquí QEMM (mezcla de calidad
emergente MSCI) contra DGRE (crecimiento de dividendo emergente
con calidad WisdomTree), con EEM/VWO de mercado amplio emergente
y SPY de contraste. ¿La etiqueta calidad/dividendo bate al
mercado emergente con menos beta, o es el mismo beta emergente con
otro nombre y divisa sin cubrir? Beta/captura contra EEM y SPY,
exceso rodante 36 meses QEMM/DGRE, eras, yield de distribución
TTM y crecimiento de la distribución por acción 2016->2025 (años
completos). Mezcla QEMM/DGRE rebalanceada mensual sin costes como
escenario. Yield TTM, no SEC; retenciones por país no modeladas.
Uso: strategies/em_quality_dividend.py [--refresh]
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

TICKERS = ["QEMM", "DGRE", "EEM", "VWO", "SPY"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_qemm_pct: float) -> dict:
    """Mezcla QEMM/DGRE rebalanceada mensual, sin costes."""
    w = weight_qemm_pct / 100
    mix = w * rets_pct["QEMM"] + (1 - w) * rets_pct["DGRE"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_qemm_pct": weight_qemm_pct,
            "multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(mix.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1)}


def dist_growth(dist: pd.DataFrame, ticker: str,
                y0: int = 2016, y1: int = 2025) -> float:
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

    excess36 = ((monthly["QEMM"] / monthly["QEMM"].shift(36))
                / (monthly["DGRE"] / monthly["DGRE"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["QEMM"] / monthly["DGRE"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["QEMM"].rolling(36).cov(rets["EEM"])
                 / rets["EEM"].rolling(36).var()).dropna()

    eras = []
    for lo, hi, label in [("2014-07-01", "2019-12-31", "2014–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "qemm_pct": round(float(seg["QEMM"].iloc[-1]
                                    / seg["QEMM"].iloc[0] - 1) * 100, 1),
            "dgre_pct": round(float(seg["DGRE"].iloc[-1]
                                    / seg["DGRE"].iloc[0] - 1) * 100, 1),
            "eem_pct": round(float(seg["EEM"].iloc[-1]
                                   / seg["EEM"].iloc[0] - 1) * 100, 1),
            "beta_qemm_eem": beta_to(seg_r["QEMM"], seg_r["EEM"]),
            "beta_dgre_eem": beta_to(seg_r["DGRE"], seg_r["EEM"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_eem": beta_to(rets[t], rets["EEM"]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_eem": round(float(rets[t].corr(rets["EEM"])), 3),
            **capture(rets[t], rets["EEM"]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "dist_growth_pct": dist_growth(dist, t)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "qemm": asset_stats(monthly["QEMM"], rets["QEMM"]),
        "dgre": asset_stats(monthly["DGRE"], rets["DGRE"]),
        "eem": asset_stats(monthly["EEM"], rets["EEM"]),
        "vwo": asset_stats(monthly["VWO"], rets["VWO"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "beta_qemm_eem": beta_to(rets["QEMM"], rets["EEM"]),
        "beta_dgre_eem": beta_to(rets["DGRE"], rets["EEM"]),
        "beta_qemm_spy": beta_to(rets["QEMM"], rets["SPY"]),
        "beta_dgre_spy": beta_to(rets["DGRE"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_qemm_dgre": round(float(rets["QEMM"].corr(
            rets["DGRE"])), 3),
        "corr_qemm_eem": round(float(rets["QEMM"].corr(rets["EEM"])), 3),
        "corr_dgre_eem": round(float(rets["DGRE"].corr(rets["EEM"])), 3),
        "qemm_capture_eem": capture(rets["QEMM"], rets["EEM"]),
        "dgre_capture_eem": capture(rets["DGRE"], rets["EEM"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "qemm_dist_yield_pct": float(meta.loc["QEMM",
                                              "dist_ttm_yield_pct"]),
        "dgre_dist_yield_pct": float(meta.loc["DGRE",
                                              "dist_ttm_yield_pct"]),
        "eem_dist_yield_pct": float(meta.loc["EEM",
                                             "dist_ttm_yield_pct"]),
        "qemm_dist_growth_pct": dist_growth(dist, "QEMM"),
        "dgre_dist_growth_pct": dist_growth(dist, "DGRE"),
        "eem_dist_growth_pct": dist_growth(dist, "EEM"),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "QEMM, DGRE, EEM, VWO, SPY ajustado "
                           "mensual",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde QEMM (2014-06), sin "
                         "GFC; distinto del EMLC de la LXXI (deuda "
                         "local) y del VYMI de la XCII (alto "
                         "dividendo internacional); mezcla sin "
                         "costes, impuestos ni retenciones por "
                         "país; crecimiento de distribución "
                         "2016->2025 años completos; yield TTM, "
                         "no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "qemm": [round(float(v), 4) for v in idx["QEMM"]],
                   "dgre": [round(float(v), 4) for v in idx["DGRE"]],
                   "eem": [round(float(v), 4) for v in idx["EEM"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave26.csv")
    dist, meta = load_dist26(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "emquality_summary.json", out)
    write_js(ROOT / "docs" / "emquality-data.js",
             "EMQUALITY_DATA", out)
    c = out["current"]
    print(f"QEMM {c['qemm']['multiple']}x CAGR {c['qemm']['cagr_pct']}% "
          f"vol {c['qemm']['vol_pct']}% vs DGRE {c['dgre']['multiple']}x "
          f"{c['dgre']['cagr_pct']}% vs EEM {c['eem']['multiple']}x "
          f"{c['eem']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a EEM "
          f"{c['beta_qemm_eem']}/{c['beta_dgre_eem']}, corr. "
          f"{c['corr_qemm_dgre']}; yield dist QEMM "
          f"{c['qemm_dist_yield_pct']}% DGRE "
          f"{c['dgre_dist_yield_pct']}%, crecimiento dist "
          f"{c['qemm_dist_growth_pct']}%/{c['dgre_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
