#!/usr/bin/env python3
"""CXXVII. Mid cap calidad/dividendo XMHQ vs DON (IJH contraste).

yfinance ajustado XMHQ/DON/IJH/SPY, bloque común desde XMHQ
(2006-12), mensual sin mes parcial: incluye la GFC, a
diferencia del small calidad/dividendo CXXII (desde 2016).
Small/value ya mandó en la XLVII y dividendo/calidad SCHD en
la LXXXII (large cap); aquí la pregunta es si filtrar el mid
cap por calidad (XMHQ) o por dividendo (DON) bate al mid
amplio (IJH) con menos beta en un ciclo completo, o es el
mismo beta mid con otro nombre. Beta/captura contra IJH y
SPY, exceso rodante 36 meses XMHQ/DON, eras, yield de
distribución TTM y crecimiento de la distribución por acción
2010->2025 (años completos). Mezcla XMHQ/DON rebalanceada
mensual sin costes como escenario. Yield TTM, no SEC.
Uso: strategies/midcap_quality_dividend.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave28 import load_dist28

TICKERS = ["XMHQ", "DON", "IJH", "SPY"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_xmhq_pct: float) -> dict:
    """Mezcla XMHQ/DON rebalanceada mensual, sin costes."""
    w = weight_xmhq_pct / 100
    mix = w * rets_pct["XMHQ"] + (1 - w) * rets_pct["DON"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_xmhq_pct": weight_xmhq_pct,
            "multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(mix.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1)}


def dist_growth(dist: pd.DataFrame, ticker: str,
                y0: int = 2010, y1: int = 2025) -> float:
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

    excess36 = ((monthly["XMHQ"] / monthly["XMHQ"].shift(36))
                / (monthly["DON"] / monthly["DON"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["XMHQ"] / monthly["DON"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["XMHQ"].rolling(36).cov(rets["IJH"])
                 / rets["IJH"].rolling(36).var()).dropna()

    eras = []
    for lo, hi, label in [("2007-01-01", "2009-12-31", "2007–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "xmhq_pct": round(float(seg["XMHQ"].iloc[-1]
                                    / seg["XMHQ"].iloc[0] - 1) * 100, 1),
            "don_pct": round(float(seg["DON"].iloc[-1]
                                    / seg["DON"].iloc[0] - 1) * 100, 1),
            "ijh_pct": round(float(seg["IJH"].iloc[-1]
                                   / seg["IJH"].iloc[0] - 1) * 100, 1),
            "beta_xmhq_ijh": beta_to(seg_r["XMHQ"], seg_r["IJH"]),
            "beta_don_ijh": beta_to(seg_r["DON"], seg_r["IJH"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_ijh": beta_to(rets[t], rets["IJH"]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_ijh": round(float(rets[t].corr(rets["IJH"])), 3),
            **capture(rets[t], rets["IJH"]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "dist_growth_pct": dist_growth(dist, t)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "xmhq": asset_stats(monthly["XMHQ"], rets["XMHQ"]),
        "don": asset_stats(monthly["DON"], rets["DON"]),
        "ijh": asset_stats(monthly["IJH"], rets["IJH"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "beta_xmhq_ijh": beta_to(rets["XMHQ"], rets["IJH"]),
        "beta_don_ijh": beta_to(rets["DON"], rets["IJH"]),
        "beta_xmhq_spy": beta_to(rets["XMHQ"], rets["SPY"]),
        "beta_don_spy": beta_to(rets["DON"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_xmhq_don": round(float(rets["XMHQ"].corr(
            rets["DON"])), 3),
        "corr_xmhq_ijh": round(float(rets["XMHQ"].corr(rets["IJH"])), 3),
        "corr_don_ijh": round(float(rets["DON"].corr(rets["IJH"])), 3),
        "xmhq_capture_ijh": capture(rets["XMHQ"], rets["IJH"]),
        "don_capture_ijh": capture(rets["DON"], rets["IJH"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "xmhq_dist_yield_pct": float(meta.loc["XMHQ",
                                              "dist_ttm_yield_pct"]),
        "don_dist_yield_pct": float(meta.loc["DON",
                                              "dist_ttm_yield_pct"]),
        "ijh_dist_yield_pct": float(meta.loc["IJH",
                                             "dist_ttm_yield_pct"]),
        "xmhq_dist_growth_pct": dist_growth(dist, "XMHQ"),
        "don_dist_growth_pct": dist_growth(dist, "DON"),
        "ijh_dist_growth_pct": dist_growth(dist, "IJH"),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "XMHQ, DON, IJH, SPY ajustado mensual",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde XMHQ (2006-12), con GFC; distinto del small calidad/dividendo CXXII (desde 2016) y del SCHD large LXXXII, aquí filtro calidad/dividendo dentro del mid; mezcla sin costes ni impuestos; crecimiento de distribución 2010->2025 años completos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "xmhq": [round(float(v), 4) for v in idx["XMHQ"]],
                   "don": [round(float(v), 4) for v in idx["DON"]],
                   "ijh": [round(float(v), 4) for v in idx["IJH"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave28.csv")
    dist, meta = load_dist28(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "midcapquality_summary.json", out)
    write_js(ROOT / "docs" / "midcapquality-data.js",
             "MIDCAPQUALITY_DATA", out)
    c = out["current"]
    print(f"XMHQ {c['xmhq']['multiple']}x CAGR {c['xmhq']['cagr_pct']}% "
          f"vol {c['xmhq']['vol_pct']}% vs DON {c['don']['multiple']}x "
          f"{c['don']['cagr_pct']}% vs IJH {c['ijh']['multiple']}x "
          f"{c['ijh']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a IJH "
          f"{c['beta_xmhq_ijh']}/{c['beta_don_ijh']}, corr. "
          f"{c['corr_xmhq_don']}; yield dist XMHQ "
          f"{c['xmhq_dist_yield_pct']}% DON "
          f"{c['don_dist_yield_pct']}%, crecimiento dist "
          f"{c['xmhq_dist_growth_pct']}%/{c['don_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
