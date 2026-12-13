#!/usr/bin/env python3
"""CCXXI. EWT vs FLTW: Taiwán, la comisión manda.

yfinance ajustado EWT/FLTW/SPY, bloque común desde
FLTW (2017-12), mensual sin mes parcial, corte
2026-12-11, sin GFC en el común (declarado); EWJ
contraste regional desde 1996-03 sin truncar el
común (EWJ ya titular en CCI contra DXJ: declarado).
EWT (iShares MSCI Taiwan, sin cobertura de divisa,
desde 2000-06-23) contra FLTW (Franklin FTSE Taiwan,
sin cobertura, desde 2017-12-18), vivos verificados
2026-12-13; EWT/FLTW nuevos en el repo, mismo país
sin cubrir MSCI contra FTSE. Comisiones declaradas
EWT 0,59% y FLTW 0,19% (netExpenseRatio Yahoo
2026-12-13). SPY contraste; EWT/SPY bloques propios
(EWT propio sí incluye la GFC). Beta/captura contra
SPY, exceso rodante 36 meses, diferencia mensual,
eras, yield TTM y crecimiento de distribución
2019->2025 (años completos). Mezcla EWT/FLTW
rebalanceada mensual sin costes. Yield TTM, no SEC.
Uso: strategies/taiwan_ewt_fltw.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave51 import load_dist51

TICKERS = ["EWT", "FLTW", "SPY", "EWJ"]
FEES_PCT = {"EWT": 0.59, "FLTW": 0.19}
OWN_TICKERS = ["EWT"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_ewt_pct: float) -> dict:
    """Mezcla EWT/FLTW rebalanceada mensual, sin costes."""
    w = weight_ewt_pct / 100
    mix = w * rets_pct["EWT"] + (1 - w) * rets_pct["FLTW"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_ewt_pct": weight_ewt_pct,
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
    # Común EWT/FLTW/SPY desde FLTW (2017-12, sin GFC); EWJ
    # contraste regional desde 1996-03 sin truncar el común
    # (EWJ ya titular en CCI: declarado).
    px = prices[["EWT", "FLTW", "SPY"]].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100
    ewj_monthly = (prices[["EWJ"]].dropna().resample("ME")
                    .last().dropna()["EWJ"])
    ewj_monthly = ewj_monthly[ewj_monthly.index <= "2026-11-30"]
    ewj_rets = ewj_monthly.pct_change().dropna() * 100
    spy_for_ewj = rets["SPY"].reindex(ewj_rets.index)

    excess36 = ((monthly["EWT"] / monthly["EWT"].shift(36))
                / (monthly["FLTW"] / monthly["FLTW"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["EWT"] / monthly["FLTW"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["EWT"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    ewt_own, ewt_own_start = own_block(prices, "EWT")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2017-01-01", "2019-12-31", "2017–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "ewt_pct": round(float(seg["EWT"].iloc[-1]
                                    / seg["EWT"].iloc[0] - 1) * 100, 1),
            "fltw_pct": round(float(seg["FLTW"].iloc[-1]
                                    / seg["FLTW"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "ewj_pct": (round(float(
                ewj_monthly[lo:hi].iloc[-1]
                / ewj_monthly[lo:hi].iloc[0] - 1) * 100, 1)
                if len(ewj_monthly[lo:hi]) else None),
            "beta_ewt_spy": beta_to(seg_r["EWT"], seg_r["SPY"]),
            "beta_fltw_spy": beta_to(seg_r["FLTW"], seg_r["SPY"])})

    assets = []
    for t in TICKERS:
        if t == "EWJ":
            px_t, rets_t, spy_t = ewj_monthly, ewj_rets, spy_for_ewj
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
        "ewt": asset_stats(monthly["EWT"], rets["EWT"]),
        "fltw": asset_stats(monthly["FLTW"], rets["FLTW"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "ewj": asset_stats(ewj_monthly, ewj_rets),
        "ewj_start": str(prices["EWJ"].dropna().index[0].date()),
        
        "beta_ewt_spy": beta_to(rets["EWT"], rets["SPY"]),
        "beta_fltw_spy": beta_to(rets["FLTW"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_ewt_fltw": round(float(rets["EWT"].corr(rets["FLTW"])), 3),
        "corr_ewt_spy": round(float(rets["EWT"].corr(rets["SPY"])), 3),
        "corr_fltw_spy": round(float(rets["FLTW"].corr(rets["SPY"])), 3),
        "ewt_capture_spy": capture(rets["EWT"], rets["SPY"]),
        "fltw_capture_spy": capture(rets["FLTW"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ewt_dist_yield_pct": float(meta.loc["EWT",
                                              "dist_ttm_yield_pct"]),
        "fltw_dist_yield_pct": float(meta.loc["FLTW",
                                              "dist_ttm_yield_pct"]),
        "ewt_dist_growth_pct": dist_growth(dist, "EWT", 2019, 2025),
        "fltw_dist_growth_pct": dist_growth(dist, "FLTW", 2019, 2025),
        "ewt_own": ewt_own, "ewt_own_start": ewt_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["EWT"] - rets["FLTW"]).median()), 3),
        "tracking_te_pct": round(float((rets["EWT"] - rets["FLTW"]).std() * np.sqrt(12)), 3),
        "ewt_win_months_pct": round(float((rets["EWT"] > rets["FLTW"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "EWT, FLTW, SPY, EWJ ajustado mensual; EWT/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde FLTW (2017-12), sin GFC en el común; EWT/FLTW mismo país sin cubrir MSCI contra FTSE, nuevos en el repo, con EWJ contraste regional desde 1996 sin truncar (EWJ titular en CCI, declarado); comisiones EWT 0,59% y FLTW 0,19% declaradas; SPY contraste; mezcla sin costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "ewt": [round(float(v), 4) for v in idx["EWT"]],
                   "fltw": [round(float(v), 4) for v in idx["FLTW"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave51.csv")
    dist, meta = load_dist51(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "taiwan_summary.json", out)
    write_js(ROOT / "docs" / "taiwan-data.js",
             "TAIWAN_DATA", out)
    c = out["current"]
    print(f"EWT {c['ewt']['multiple']}x CAGR {c['ewt']['cagr_pct']}% "
          f"vol {c['ewt']['vol_pct']}% vs FLTW {c['fltw']['multiple']}x "
          f"{c['fltw']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% y EWJ "
          f"{c['ewj']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_ewt_spy']}/{c['beta_fltw_spy']}, corr. "
          f"{c['corr_ewt_fltw']}; yield dist EWT "
          f"{c['ewt_dist_yield_pct']}% FLTW {c['fltw_dist_yield_pct']}%, "
          f"crecimiento dist {c['ewt_dist_growth_pct']}%/"
          f"{c['fltw_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
