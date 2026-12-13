#!/usr/bin/env python3
"""CXLII. Crecimiento large cap VTV vs IVW (IWF solo contraste).

yfinance ajustado VTV/IVW/IWF/SPY/VUG, bloque común desde
VTV (2004-01, con GFC), mensual sin mes parcial. Crecimiento
Russell IWF ya mandó en XXIV: aquí IWF es solo contraste y la
pregunta nueva es si dos definiciones de crecimiento large
cap — CRSP US Large Cap Growth (VTV) contra S&P 500 Growth
(IVW) — se distinguen entre sí o del mercado amplio (SPY),
con VUG valor de contraste. Distinto de valor large CXXXVII
y calidad large CXXXII. Beta/captura contra SPY, exceso
rodante 36 meses VTV/IVW, eras, yield TTM y crecimiento de
distribución 2010->2025. IVW/IWF propios desde 2000-05 sin
truncar el común. Mezcla VTV/IVW rebalanceada mensual sin
costes. Yield TTM, no SEC.
Uso: strategies/growth_large_vug_ivw.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave31 import load_dist31

TICKERS = ["VUG", "IVW", "IWF", "SPY", "VTV"]
OWN_TICKERS = ["IVW", "IWF"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_vug_pct: float) -> dict:
    """Mezcla VUG/IVW rebalanceada mensual, sin costes."""
    w = weight_vug_pct / 100
    mix = w * rets_pct["VUG"] + (1 - w) * rets_pct["IVW"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_vug_pct": weight_vug_pct,
            "multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(mix.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1)}


def dist_growth(dist: pd.DataFrame, ticker: str,
                y0: int = 2010, y1: int = 2025):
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

    excess36 = ((monthly["VUG"] / monthly["VUG"].shift(36))
                / (monthly["IVW"] / monthly["IVW"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["VUG"] / monthly["IVW"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["VUG"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    ivw_own, ivw_own_start = own_block(prices, "IVW")
    iwf_own, iwf_own_start = own_block(prices, "IWF")

    eras = []
    for lo, hi, label in [("2004-01-01", "2009-12-31", "2004–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "vug_pct": round(float(seg["VUG"].iloc[-1]
                                    / seg["VUG"].iloc[0] - 1) * 100, 1),
            "ivw_pct": round(float(seg["IVW"].iloc[-1]
                                    / seg["IVW"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_vug_spy": beta_to(seg_r["VUG"], seg_r["SPY"]),
            "beta_ivw_spy": beta_to(seg_r["IVW"], seg_r["SPY"])})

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
        "vug": asset_stats(monthly["VUG"], rets["VUG"]),
        "ivw": asset_stats(monthly["IVW"], rets["IVW"]),
        "iwf": asset_stats(monthly["IWF"], rets["IWF"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "vtv": asset_stats(monthly["VTV"], rets["VTV"]),
        "beta_vug_spy": beta_to(rets["VUG"], rets["SPY"]),
        "beta_ivw_spy": beta_to(rets["IVW"], rets["SPY"]),
        "beta_iwf_spy": beta_to(rets["IWF"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_vug_ivw": round(float(rets["VUG"].corr(rets["IVW"])), 3),
        "corr_vug_iwf": round(float(rets["VUG"].corr(rets["IWF"])), 3),
        "corr_vug_spy": round(float(rets["VUG"].corr(rets["SPY"])), 3),
        "corr_ivw_spy": round(float(rets["IVW"].corr(rets["SPY"])), 3),
        "vug_capture_spy": capture(rets["VUG"], rets["SPY"]),
        "ivw_capture_spy": capture(rets["IVW"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "vug_dist_yield_pct": float(meta.loc["VUG",
                                              "dist_ttm_yield_pct"]),
        "ivw_dist_yield_pct": float(meta.loc["IVW",
                                              "dist_ttm_yield_pct"]),
        "iwf_dist_yield_pct": float(meta.loc["IWF",
                                              "dist_ttm_yield_pct"]),
        "vug_dist_growth_pct": dist_growth(dist, "VUG"),
        "ivw_dist_growth_pct": dist_growth(dist, "IVW"),
        "iwf_dist_growth_pct": dist_growth(dist, "IWF"),
        "ivw_own": ivw_own, "ivw_own_start": ivw_own_start,
        "iwf_own": iwf_own, "iwf_own_start": iwf_own_start,
        "iwf_own_dist_yield_pct": float(meta.loc["IWF",
                                              "dist_ttm_yield_pct"]),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "VUG, IVW, IWF, SPY, VTV ajustado "
                           "mensual; IVW/IWF propios desde 2000",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde VUG (2004-01, con GFC); "
                         "IWF solo contraste, crecimiento Russell "
                         "ya en XXIV; distinto de valor CXXXVII; "
                         "mezcla sin costes ni impuestos; yield "
                         "TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "vug": [round(float(v), 4) for v in idx["VUG"]],
                   "ivw": [round(float(v), 4) for v in idx["IVW"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave31.csv")
    dist, meta = load_dist31(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "growthlarge_summary.json", out)
    write_js(ROOT / "docs" / "growth-data.js",
             "GROWTHLARGE_DATA", out)
    c = out["current"]
    print(f"VUG {c['vug']['multiple']}x CAGR {c['vug']['cagr_pct']}% "
          f"vol {c['vug']['vol_pct']}% vs IVW {c['ivw']['multiple']}x "
          f"{c['ivw']['cagr_pct']}% vs IWF contraste "
          f"{c['iwf']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_vug_spy']}/{c['beta_ivw_spy']}, corr. "
          f"{c['corr_vug_ivw']}; yield dist VUG "
          f"{c['vug_dist_yield_pct']}% IVW {c['ivw_dist_yield_pct']}%, "
          f"crecimiento dist {c['vug_dist_growth_pct']}%/"
          f"{c['ivw_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
