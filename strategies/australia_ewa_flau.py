#!/usr/bin/env python3
"""CCXIII. EWA vs FLAU: Australia, la comisión manda.

yfinance ajustado EWA/FLAU/SPY, bloque común desde
FLAU (2017-11), mensual sin mes parcial, corte
2026-12-11, sin GFC en el común (declarado); FLAX
contraste desde 2018-02 sin truncar el común. EWA
(iShares MSCI Australia, sin cobertura de divisa,
desde 1996-03-18) contra FLAU (Franklin FTSE
Australia, sin cobertura, desde 2017-11-06), vivos
verificados 2026-12-13; EWA/FLAU/FLAX nuevos en el
repo. Pivote verificado 2026-12-13: FLAX no es
Australia, es Franklin FTSE Asia ex Japan (comisión
0,19%); el Franklin de Australia es FLAU (0,09%),
así que el par pasa a EWA contra FLAU, mismo país
sin cubrir MSCI contra FTSE, declarado, con FLAX de
contraste regional. Comisiones declaradas EWA
0,50% y FLAU 0,09% (netExpenseRatio Yahoo
2026-12-13). SPY contraste; EWA/SPY bloques propios
(EWA propio sí incluye la GFC). Beta/captura contra
SPY, exceso rodante 36 meses, diferencia mensual,
eras, yield TTM y crecimiento de distribución
2019->2025 (años completos). Mezcla EWA/FLAU
rebalanceada mensual sin costes. Yield TTM, no SEC.
Uso: strategies/australia_ewa_flau.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave49 import load_dist49

TICKERS = ["EWA", "FLAU", "SPY", "FLAX"]
FEES_PCT = {"EWA": 0.50, "FLAU": 0.09}
OWN_TICKERS = ["EWA"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_ewa_pct: float) -> dict:
    """Mezcla EWA/FLAU rebalanceada mensual, sin costes."""
    w = weight_ewa_pct / 100
    mix = w * rets_pct["EWA"] + (1 - w) * rets_pct["FLAU"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_ewa_pct": weight_ewa_pct,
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
            or not annual[y0] or pd.isna(annual[y0]) \
            or not annual[y1] or pd.isna(annual[y1]):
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
    # Común EWA/FLAU/SPY desde FLAU (2017-11, sin GFC); FLAX
    # (Asia ex Japan) contraste desde 2018-02 sin truncar
    # el común (pivote declarado: FLAX no es Australia).
    px = prices[["EWA", "FLAU", "SPY"]].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100
    flax_monthly = (prices[["FLAX"]].dropna().resample("ME")
                    .last().dropna()["FLAX"])
    flax_monthly = flax_monthly[flax_monthly.index <= "2026-11-30"]
    flax_rets = flax_monthly.pct_change().dropna() * 100
    spy_for_flax = rets["SPY"].reindex(flax_rets.index)

    excess36 = ((monthly["EWA"] / monthly["EWA"].shift(36))
                / (monthly["FLAU"] / monthly["FLAU"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["EWA"] / monthly["FLAU"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["EWA"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    ewa_own, ewa_own_start = own_block(prices, "EWA")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2017-01-01", "2019-12-31", "2017–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "ewa_pct": round(float(seg["EWA"].iloc[-1]
                                    / seg["EWA"].iloc[0] - 1) * 100, 1),
            "flau_pct": round(float(seg["FLAU"].iloc[-1]
                                    / seg["FLAU"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "flax_pct": (round(float(
                flax_monthly[lo:hi].iloc[-1]
                / flax_monthly[lo:hi].iloc[0] - 1) * 100, 1)
                if len(flax_monthly[lo:hi]) else None),
            "beta_ewa_spy": beta_to(seg_r["EWA"], seg_r["SPY"]),
            "beta_flau_spy": beta_to(seg_r["FLAU"], seg_r["SPY"])})

    assets = []
    for t in TICKERS:
        if t == "FLAX":
            px_t, rets_t, spy_t = flax_monthly, flax_rets, spy_for_flax
        else:
            px_t, rets_t, spy_t = monthly[t], rets[t], rets["SPY"]
        assets.append({
            "ticker": t, **asset_stats(px_t, rets_t),
            "beta_spy": beta_to(rets_t, spy_t),
            "corr_spy": round(float(rets_t.corr(spy_t)), 3),
            **capture(rets_t, spy_t),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "fee_pct": FEES_PCT.get(t),
            "dist_growth_pct": dist_growth(dist, t, 2019, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "ewa": asset_stats(monthly["EWA"], rets["EWA"]),
        "flau": asset_stats(monthly["FLAU"], rets["FLAU"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "flax": asset_stats(flax_monthly, flax_rets),
        "flax_start": str(prices["FLAX"].dropna().index[0].date()),
        
        "beta_ewa_spy": beta_to(rets["EWA"], rets["SPY"]),
        "beta_flau_spy": beta_to(rets["FLAU"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_ewa_flau": round(float(rets["EWA"].corr(rets["FLAU"])), 3),
        "corr_ewa_spy": round(float(rets["EWA"].corr(rets["SPY"])), 3),
        "corr_flau_spy": round(float(rets["FLAU"].corr(rets["SPY"])), 3),
        "ewa_capture_spy": capture(rets["EWA"], rets["SPY"]),
        "flau_capture_spy": capture(rets["FLAU"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ewa_dist_yield_pct": float(meta.loc["EWA",
                                              "dist_ttm_yield_pct"]),
        "flau_dist_yield_pct": float(meta.loc["FLAU",
                                              "dist_ttm_yield_pct"]),
        "ewa_dist_growth_pct": dist_growth(dist, "EWA", 2019, 2025),
        "flau_dist_growth_pct": dist_growth(dist, "FLAU", 2019, 2025),
        "ewa_own": ewa_own, "ewa_own_start": ewa_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["EWA"] - rets["FLAU"]).median()), 3),
        "tracking_te_pct": round(float((rets["EWA"] - rets["FLAU"]).std() * np.sqrt(12)), 3),
        "ewa_win_months_pct": round(float((rets["EWA"] > rets["FLAU"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "EWA, FLAU, SPY, FLAX ajustado mensual; EWA/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde FLAU (2017-11), sin GFC en el común; pivote declarado: FLAX no es Australia, es Franklin FTSE Asia ex Japan (0,19%), el Franklin de Australia es FLAU, el par es EWA/FLAU mismo país sin cubrir MSCI contra FTSE con FLAX contraste regional desde 2018 sin truncar; comisiones EWA 0,50% y FLAU 0,09% declaradas; SPY contraste, EWA/FLAU/FLAX nuevos en el repo; mezcla sin costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "ewa": [round(float(v), 4) for v in idx["EWA"]],
                   "flau": [round(float(v), 4) for v in idx["FLAU"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave49.csv")
    dist, meta = load_dist49(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "australia_summary.json", out)
    write_js(ROOT / "docs" / "australia-data.js",
             "AUSTRALIA_DATA", out)
    c = out["current"]
    print(f"EWA {c['ewa']['multiple']}x CAGR {c['ewa']['cagr_pct']}% "
          f"vol {c['ewa']['vol_pct']}% vs FLAU {c['flau']['multiple']}x "
          f"{c['flau']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% y FLAX "
          f"{c['flax']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_ewa_spy']}/{c['beta_flau_spy']}, corr. "
          f"{c['corr_ewa_flau']}; yield dist EWA "
          f"{c['ewa_dist_yield_pct']}% FLAU {c['flau_dist_yield_pct']}%, "
          f"crecimiento dist {c['ewa_dist_growth_pct']}%/"
          f"{c['flau_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
