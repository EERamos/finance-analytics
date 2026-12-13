#!/usr/bin/env python3
"""CL. Mercado extendido VXF contra SPTM: completar el S&P 500 o todo el 1500.

yfinance ajustado VXF/SPTM/SPY/QQQ, bloque común desde VXF
(2002-01), mensual sin mes parcial, con GFC. VXF (Vanguard
Extended Market, S&P Completion: todo menos el S&P 500,
desde 2002-01-04) contra SPTM (SPDR S&P 1500 Composite,
desde 2000-10-10): distinto del mercado total VXF/SPTM de
CXLVI, aquí manda el complemento mid/small contra el
compuesto completo. Comisiones declaradas (netExpenseRatio
Yahoo 2026-12-13): VXF 0,05%, SPTM 0,03%. Beta/captura
contra SPY, exceso rodante 36 meses VXF/SPTM, diferencia
mensual (tracking), eras, yield TTM y crecimiento de
distribución 2010->2025. VXF propio sin truncar el común
(ya en CXLVI, solo referencia). Mezcla VXF/SPTM
rebalanceada mensual sin costes. Yield TTM, no SEC.
Uso: strategies/extended_market_vxf_sptm.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave33 import load_dist33

TICKERS = ["VXF", "SPTM", "SPY", "QQQ"]
FEES_PCT = {"VXF": 0.05, "SPTM": 0.03}
OWN_TICKERS = ["VXF"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_vxf_pct: float) -> dict:
    """Mezcla VXF/SPTM rebalanceada mensual, sin costes."""
    w = weight_vxf_pct / 100
    mix = w * rets_pct["VXF"] + (1 - w) * rets_pct["SPTM"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_vxf_pct": weight_vxf_pct,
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

    excess36 = ((monthly["VXF"] / monthly["VXF"].shift(36))
                / (monthly["SPTM"] / monthly["SPTM"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["VXF"] / monthly["SPTM"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["VXF"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    sptm_own, sptm_own_start = own_block(prices, "SPTM")
    vti_own, vti_own_start = own_block(prices, "VTI")

    eras = []
    for lo, hi, label in [("2002-01-01", "2009-12-31", "2002–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "vxf_pct": round(float(seg["VXF"].iloc[-1]
                                    / seg["VXF"].iloc[0] - 1) * 100, 1),
            "sptm_pct": round(float(seg["SPTM"].iloc[-1]
                                    / seg["SPTM"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_vxf_spy": beta_to(seg_r["VXF"], seg_r["SPY"]),
            "beta_sptm_spy": beta_to(seg_r["SPTM"], seg_r["SPY"])})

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
            "dist_growth_pct": dist_growth(dist, t, 2010, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "vxf": asset_stats(monthly["VXF"], rets["VXF"]),
        "sptm": asset_stats(monthly["SPTM"], rets["SPTM"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "qqq": asset_stats(monthly["QQQ"], rets["QQQ"]),
        "beta_vxf_spy": beta_to(rets["VXF"], rets["SPY"]),
        "beta_sptm_spy": beta_to(rets["SPTM"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_vxf_sptm": round(float(rets["VXF"].corr(rets["SPTM"])), 3),
        "corr_vxf_spy": round(float(rets["VXF"].corr(rets["SPY"])), 3),
        "corr_sptm_spy": round(float(rets["SPTM"].corr(rets["SPY"])), 3),
        "vxf_capture_spy": capture(rets["VXF"], rets["SPY"]),
        "sptm_capture_spy": capture(rets["SPTM"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "vxf_dist_yield_pct": float(meta.loc["VXF",
                                              "dist_ttm_yield_pct"]),
        "sptm_dist_yield_pct": float(meta.loc["SPTM",
                                              "dist_ttm_yield_pct"]),
        "vxf_dist_growth_pct": dist_growth(dist, "VXF", 2010, 2025),
        "sptm_dist_growth_pct": dist_growth(dist, "SPTM", 2010, 2025),
        "sptm_own": sptm_own, "sptm_own_start": sptm_own_start,
        "vti_own": vti_own, "vti_own_start": vti_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["VXF"] - rets["SPTM"]).median()), 3),
        "tracking_te_pct": round(float((rets["VXF"] - rets["SPTM"]).std() * np.sqrt(12)), 3),
        "vxf_win_months_pct": round(float((rets["VXF"] > rets["SPTM"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "VXF, SPTM, SPY, QQQ ajustado mensual; "
                           "SPTM/VTI bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde VXF (2002-01) con GFC; "
                         "comisiones VXF 0,05% y SPTM 0,03% "
                         "declaradas; SPY contraste large, VTI "
                         "propio ya en CXLVI; mezcla sin costes ni "
                         "impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "vxf": [round(float(v), 4) for v in idx["VXF"]],
                   "sptm": [round(float(v), 4) for v in idx["SPTM"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS + ["VTI"], refresh=args.refresh,
                  cache_name="cache_wave33.csv")
    dist, meta = load_dist33(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "extendedmarket_summary.json", out)
    write_js(ROOT / "docs" / "extendedmarket-data.js",
             "EXTENDEDMARKET_DATA", out)
    c = out["current"]
    print(f"VXF {c['vxf']['multiple']}x CAGR {c['vxf']['cagr_pct']}% "
          f"vol {c['vxf']['vol_pct']}% vs SPTM {c['sptm']['multiple']}x "
          f"{c['sptm']['cagr_pct']}% vs SPY contraste "
          f"{c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_vxf_spy']}/{c['beta_sptm_spy']}, corr. "
          f"{c['corr_vxf_sptm']}; yield dist VXF "
          f"{c['vxf_dist_yield_pct']}% SPTM {c['sptm_dist_yield_pct']}%, "
          f"crecimiento dist {c['vxf_dist_growth_pct']}%/"
          f"{c['sptm_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
