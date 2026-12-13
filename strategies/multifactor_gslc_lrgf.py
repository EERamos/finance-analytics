#!/usr/bin/env python3
"""
CLXXXVI. Multifactor GSLC vs LRGF: ActiveBeta contra Edge.

yfinance ajustado GSLC/LRGF/SPY/QUAL, bloque común
desde GSLC (2015-09), mensual sin mes parcial, sin
GFC (declarado). GSLC (Goldman Sachs ActiveBeta U.S.
Large Cap Equity, desde 2015-09-21) contra LRGF
(iShares Edge MSCI Multifactor USA, hoy U.S. Equity
Factor, desde 2015-04-30), vivos verificados
2026-12-13. Pivote declarado: QUAL calidad ya
titular en XCVII y CXXXII, así que el par es
multifactor GSLC contra LRGF, ninguno titular
antes; QUAL aquí solo contraste, SPY contraste.
Comisiones declaradas (netExpenseRatio Yahoo
2026-12-13): GSLC 0,09%, LRGF 0,08%. Beta/captura
contra SPY, exceso rodante 36 meses, diferencia
mensual, eras, yield TTM y crecimiento de
distribución 2016->2025 (2015 parcial declarado).
Mezcla GSLC/LRGF rebalanceada mensual sin costes.
Yield TTM, no SEC.
Uso: strategies/multifactor_gslc_lrgf.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave42 import load_dist42

TICKERS = ["GSLC", "LRGF", "SPY", "QUAL"]
FEES_PCT = {"GSLC": 0.09, "LRGF": 0.08}
OWN_TICKERS = ["LRGF"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_gslc_pct: float) -> dict:
    """Mezcla GSLC/LRGF rebalanceada mensual, sin costes."""
    w = weight_gslc_pct / 100
    mix = w * rets_pct["GSLC"] + (1 - w) * rets_pct["LRGF"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_gslc_pct": weight_gslc_pct,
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

    excess36 = ((monthly["GSLC"] / monthly["GSLC"].shift(36))
                / (monthly["LRGF"] / monthly["LRGF"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["GSLC"] / monthly["LRGF"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["GSLC"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    lrgf_own, lrgf_own_start = own_block(prices, "LRGF")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2015-01-01", "2019-12-31", "2015–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "gslc_pct": round(float(seg["GSLC"].iloc[-1]
                                    / seg["GSLC"].iloc[0] - 1) * 100, 1),
            "lrgf_pct": round(float(seg["LRGF"].iloc[-1]
                                    / seg["LRGF"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "qual_pct": round(float(seg["QUAL"].iloc[-1]
                                   / seg["QUAL"].iloc[0] - 1) * 100, 1),
            "beta_gslc_spy": beta_to(seg_r["GSLC"], seg_r["SPY"]),
            "beta_lrgf_spy": beta_to(seg_r["LRGF"], seg_r["SPY"])})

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
            "dist_growth_pct": dist_growth(dist, t, 2016, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "gslc": asset_stats(monthly["GSLC"], rets["GSLC"]),
        "lrgf": asset_stats(monthly["LRGF"], rets["LRGF"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "qual": asset_stats(monthly["QUAL"], rets["QUAL"]),
        
        "beta_gslc_spy": beta_to(rets["GSLC"], rets["SPY"]),
        "beta_lrgf_spy": beta_to(rets["LRGF"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_gslc_lrgf": round(float(rets["GSLC"].corr(rets["LRGF"])), 3),
        "corr_gslc_spy": round(float(rets["GSLC"].corr(rets["SPY"])), 3),
        "corr_lrgf_spy": round(float(rets["LRGF"].corr(rets["SPY"])), 3),
        "gslc_capture_spy": capture(rets["GSLC"], rets["SPY"]),
        "lrgf_capture_spy": capture(rets["LRGF"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "gslc_dist_yield_pct": float(meta.loc["GSLC",
                                              "dist_ttm_yield_pct"]),
        "lrgf_dist_yield_pct": float(meta.loc["LRGF",
                                              "dist_ttm_yield_pct"]),
        "gslc_dist_growth_pct": dist_growth(dist, "GSLC", 2016, 2025),
        "lrgf_dist_growth_pct": dist_growth(dist, "LRGF", 2016, 2025),
        "lrgf_own": lrgf_own, "lrgf_own_start": lrgf_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["GSLC"] - rets["LRGF"]).median()), 3),
        "tracking_te_pct": round(float((rets["GSLC"] - rets["LRGF"]).std() * np.sqrt(12)), 3),
        "gslc_win_months_pct": round(float((rets["GSLC"] > rets["LRGF"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "GSLC, LRGF, SPY, QUAL ajustado mensual; "
                           "LRGF/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde GSLC (2015-09), sin "
                         "GFC; comisiones GSLC 0,09% y LRGF "
                         "0,08% declaradas; SPY/QUAL contraste "
                         "(QUAL ya en XCVII/CXXXII: pivote "
                         "declarado); ninguno titular "
                         "antes; mezcla sin costes ni "
                         "impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "gslc": [round(float(v), 4) for v in idx["GSLC"]],
                   "lrgf": [round(float(v), 4) for v in idx["LRGF"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave42.csv")
    dist, meta = load_dist42(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "multifactor_summary.json", out)
    write_js(ROOT / "docs" / "multifactor-data.js",
             "MULTIFACTOR_DATA", out)
    c = out["current"]
    print(f"GSLC {c['gslc']['multiple']}x CAGR {c['gslc']['cagr_pct']}% "
          f"vol {c['gslc']['vol_pct']}% vs LRGF {c['lrgf']['multiple']}x "
          f"{c['lrgf']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% e QUAL "
          f"{c['qual']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_gslc_spy']}/{c['beta_lrgf_spy']}, corr. "
          f"{c['corr_gslc_lrgf']}; yield dist GSLC "
          f"{c['gslc_dist_yield_pct']}% LRGF {c['lrgf_dist_yield_pct']}%, "
          f"crecimiento dist {c['gslc_dist_growth_pct']}%/"
          f"{c['lrgf_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
