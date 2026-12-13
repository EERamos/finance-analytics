#!/usr/bin/env python3
"""CXXXVII. Valor large cap VTV vs IVE (IWD solo contraste).

yfinance ajustado VTV/IVE/IWD/SPY/VUG, bloque común desde
VTV (2004-01, con GFC), mensual sin mes parcial. Valor
Russell IWD ya mandó en XXIV/XLVII: aquí IWD es solo contraste
y la pregunta nueva es si dos definiciones de valor large cap
— CRSP US Large Cap Value (VTV) contra S&P 500 Value (IVE) —
se distinguen entre sí o del mercado amplio (SPY), con VUG
crecimiento de contraste. Distinto de calidad large CXXXII y
small/value XLVII. Beta/captura contra SPY, exceso rodante 36
meses VTV/IVE, eras, yield TTM y crecimiento de distribución
2010->2025. IVE/IWD propios desde 2000-05 sin truncar el común.
Mezcla VTV/IVE rebalanceada mensual sin costes. Yield TTM,
no SEC.
Uso: strategies/value_large_vtv_ive.py [--refresh]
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

TICKERS = ["VTV", "IVE", "IWD", "SPY", "VUG"]
OWN_TICKERS = ["IVE", "IWD"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_vtv_pct: float) -> dict:
    """Mezcla VTV/IVE rebalanceada mensual, sin costes."""
    w = weight_vtv_pct / 100
    mix = w * rets_pct["VTV"] + (1 - w) * rets_pct["IVE"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_vtv_pct": weight_vtv_pct,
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

    excess36 = ((monthly["VTV"] / monthly["VTV"].shift(36))
                / (monthly["IVE"] / monthly["IVE"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["VTV"] / monthly["IVE"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["VTV"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    ive_own, ive_own_start = own_block(prices, "IVE")
    iwd_own, iwd_own_start = own_block(prices, "IWD")

    eras = []
    for lo, hi, label in [("2004-01-01", "2009-12-31", "2004–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "vtv_pct": round(float(seg["VTV"].iloc[-1]
                                    / seg["VTV"].iloc[0] - 1) * 100, 1),
            "ive_pct": round(float(seg["IVE"].iloc[-1]
                                    / seg["IVE"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_vtv_spy": beta_to(seg_r["VTV"], seg_r["SPY"]),
            "beta_ive_spy": beta_to(seg_r["IVE"], seg_r["SPY"])})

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
        "vtv": asset_stats(monthly["VTV"], rets["VTV"]),
        "ive": asset_stats(monthly["IVE"], rets["IVE"]),
        "iwd": asset_stats(monthly["IWD"], rets["IWD"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "vug": asset_stats(monthly["VUG"], rets["VUG"]),
        "beta_vtv_spy": beta_to(rets["VTV"], rets["SPY"]),
        "beta_ive_spy": beta_to(rets["IVE"], rets["SPY"]),
        "beta_iwd_spy": beta_to(rets["IWD"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_vtv_ive": round(float(rets["VTV"].corr(rets["IVE"])), 3),
        "corr_vtv_iwd": round(float(rets["VTV"].corr(rets["IWD"])), 3),
        "corr_vtv_spy": round(float(rets["VTV"].corr(rets["SPY"])), 3),
        "corr_ive_spy": round(float(rets["IVE"].corr(rets["SPY"])), 3),
        "vtv_capture_spy": capture(rets["VTV"], rets["SPY"]),
        "ive_capture_spy": capture(rets["IVE"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "vtv_dist_yield_pct": float(meta.loc["VTV",
                                              "dist_ttm_yield_pct"]),
        "ive_dist_yield_pct": float(meta.loc["IVE",
                                              "dist_ttm_yield_pct"]),
        "iwd_dist_yield_pct": float(meta.loc["IWD",
                                              "dist_ttm_yield_pct"]),
        "vtv_dist_growth_pct": dist_growth(dist, "VTV"),
        "ive_dist_growth_pct": dist_growth(dist, "IVE"),
        "iwd_dist_growth_pct": dist_growth(dist, "IWD"),
        "ive_own": ive_own, "ive_own_start": ive_own_start,
        "iwd_own": iwd_own, "iwd_own_start": iwd_own_start,
        "iwd_own_dist_yield_pct": float(meta.loc["IWD",
                                              "dist_ttm_yield_pct"]),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "VTV, IVE, IWD, SPY, VUG ajustado "
                           "mensual; IVE/IWD propios desde 2000",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde VTV (2004-01, con GFC); "
                         "IWD solo contraste, valor Russell ya en "
                         "XXIV/XLVII; distinto de calidad CXXXII; "
                         "mezcla sin costes ni impuestos; yield "
                         "TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "vtv": [round(float(v), 4) for v in idx["VTV"]],
                   "ive": [round(float(v), 4) for v in idx["IVE"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave30.csv")
    dist, meta = load_dist30(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "valuelarge_summary.json", out)
    write_js(ROOT / "docs" / "value-data.js",
             "VALUELARGE_DATA", out)
    c = out["current"]
    print(f"VTV {c['vtv']['multiple']}x CAGR {c['vtv']['cagr_pct']}% "
          f"vol {c['vtv']['vol_pct']}% vs IVE {c['ive']['multiple']}x "
          f"{c['ive']['cagr_pct']}% vs IWD contraste "
          f"{c['iwd']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_vtv_spy']}/{c['beta_ive_spy']}, corr. "
          f"{c['corr_vtv_ive']}; yield dist VTV "
          f"{c['vtv_dist_yield_pct']}% IVE {c['ive_dist_yield_pct']}%, "
          f"crecimiento dist {c['vtv_dist_growth_pct']}%/"
          f"{c['ive_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
