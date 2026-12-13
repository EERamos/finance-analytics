#!/usr/bin/env python3
"""CCXXIX. EWS vs ASEA: Singapur puro contra Sudeste Asiático.

yfinance ajustado EWS/ASEA/SPY, bloque común desde
ASEA (2011-02), mensual sin mes parcial, corte
2026-12-11, sin GFC en el común (declarado).
Pivote verificado 2026-12-13: FLSG no existe en
Yahoo (404, sin historia; no hay Franklin FTSE
Singapore cotizado en EE. UU.), así que el par
EWS/FLSG es imposible y no se inventa. EWS
(iShares MSCI Singapore, sin cobertura de divisa,
desde 1996-03-18) es el único ETF USA puro de
Singapur; ASEA (Global X FTSE Southeast Asia,
desde 2011-02-17) queda de contraste regional
declarado: Singapur es su mayor peso, no el único
país. EWS/ASEA nuevos en el repo. Comisiones
declaradas EWS 0,50% y ASEA 0,65%
(netExpenseRatio Yahoo 2026-12-13). SPY contraste;
EWS/SPY bloques propios (EWS propio sí incluye la
GFC). Beta/captura contra SPY, exceso rodante 36
meses, diferencia mensual, eras, yield TTM y
crecimiento de distribución 2019->2025 (años
completos). Mezcla EWS/ASEA rebalanceada mensual
sin costes. Yield TTM, no SEC.
Uso: strategies/singapore_ews_asea.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave53 import load_dist53

TICKERS = ["EWS", "ASEA", "SPY"]
FEES_PCT = {"EWS": 0.50, "ASEA": 0.65}
OWN_TICKERS = ["EWS"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_ews_pct: float) -> dict:
    """Mezcla EWS/ASEA rebalanceada mensual, sin costes."""
    w = weight_ews_pct / 100
    mix = w * rets_pct["EWS"] + (1 - w) * rets_pct["ASEA"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_ews_pct": weight_ews_pct,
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
    # Común EWS/ASEA/SPY desde ASEA (2011-02, sin GFC);
    # pivote verificado: FLSG no existe, ASEA es contraste
    # regional declarado, no Singapur puro.
    px = prices[["EWS", "ASEA", "SPY"]].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100

    excess36 = ((monthly["EWS"] / monthly["EWS"].shift(36))
                / (monthly["ASEA"] / monthly["ASEA"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["EWS"] / monthly["ASEA"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["EWS"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    ews_own, ews_own_start = own_block(prices, "EWS")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2011-01-01", "2019-12-31", "2011–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "ews_pct": round(float(seg["EWS"].iloc[-1]
                                    / seg["EWS"].iloc[0] - 1) * 100, 1),
            "asea_pct": round(float(seg["ASEA"].iloc[-1]
                                    / seg["ASEA"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_ews_spy": beta_to(seg_r["EWS"], seg_r["SPY"]),
            "beta_asea_spy": beta_to(seg_r["ASEA"], seg_r["SPY"])})

    assets = []
    for t in TICKERS:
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
        "ews": asset_stats(monthly["EWS"], rets["EWS"]),
        "asea": asset_stats(monthly["ASEA"], rets["ASEA"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        
        "beta_ews_spy": beta_to(rets["EWS"], rets["SPY"]),
        "beta_asea_spy": beta_to(rets["ASEA"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_ews_asea": round(float(rets["EWS"].corr(rets["ASEA"])), 3),
        "corr_ews_spy": round(float(rets["EWS"].corr(rets["SPY"])), 3),
        "corr_asea_spy": round(float(rets["ASEA"].corr(rets["SPY"])), 3),
        "ews_capture_spy": capture(rets["EWS"], rets["SPY"]),
        "asea_capture_spy": capture(rets["ASEA"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ews_dist_yield_pct": float(meta.loc["EWS",
                                              "dist_ttm_yield_pct"]),
        "asea_dist_yield_pct": float(meta.loc["ASEA",
                                              "dist_ttm_yield_pct"]),
        "ews_dist_growth_pct": dist_growth(dist, "EWS", 2019, 2025),
        "asea_dist_growth_pct": dist_growth(dist, "ASEA", 2019, 2025),
        "ews_own": ews_own, "ews_own_start": ews_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["EWS"] - rets["ASEA"]).median()), 3),
        "tracking_te_pct": round(float((rets["EWS"] - rets["ASEA"]).std() * np.sqrt(12)), 3),
        "ews_win_months_pct": round(float((rets["EWS"] > rets["ASEA"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "EWS, ASEA, SPY ajustado mensual; EWS/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde ASEA (2011-02), sin GFC en el común; pivote verificado: FLSG no existe en Yahoo (404, sin historia), no hay Franklin FTSE Singapore en EE. UU., así que EWS es el único ETF USA puro de Singapur y ASEA es contraste regional declarado (Singapur mayor peso, no único país), nuevos en el repo; comisiones EWS 0,50% y ASEA 0,65% declaradas; SPY contraste; mezcla sin costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "ews": [round(float(v), 4) for v in idx["EWS"]],
                   "asea": [round(float(v), 4) for v in idx["ASEA"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave53.csv")
    dist, meta = load_dist53(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "singapore_summary.json", out)
    write_js(ROOT / "docs" / "singapore-data.js",
             "SINGAPORE_DATA", out)
    c = out["current"]
    print(f"EWS {c['ews']['multiple']}x CAGR {c['ews']['cagr_pct']}% "
          f"vol {c['ews']['vol_pct']}% vs ASEA {c['asea']['multiple']}x "
          f"{c['asea']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_ews_spy']}/{c['beta_asea_spy']}, corr. "
          f"{c['corr_ews_asea']}; yield dist EWS "
          f"{c['ews_dist_yield_pct']}% ASEA {c['asea_dist_yield_pct']}%, "
          f"crecimiento dist {c['ews_dist_growth_pct']}%/"
          f"{c['asea_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
