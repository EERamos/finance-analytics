#!/usr/bin/env python3
"""CCXVII. EWC vs FLCA: Canadá, la comisión manda.

yfinance ajustado EWC/FLCA/SPY, bloque común desde
FLCA (2017-11), mensual sin mes parcial, corte
2026-12-11, sin GFC en el común (declarado); BBCA
contraste desde 2018-08 sin truncar el común. EWC
(iShares MSCI Canada, sin cobertura de divisa, desde
1996-03-18) contra FLCA (Franklin FTSE Canada, sin
cobertura, desde 2017-11-06), vivos verificados
2026-12-13; EWC/FLCA/BBCA nuevos en el repo. Pivote
verificado 2026-12-13: FLCN no es el ETF de Canadá
de Franklin (muerto en Yahoo, sin historia); el
Franklin FTSE Canada es FLCA (comisión 0,09%), así
que el par pasa a EWC contra FLCA, mismo país sin
cubrir MSCI contra FTSE, declarado, con BBCA
(JPMorgan BetaBuilders Canada, 0,19%) de contraste.
HEWC cubierto también muerto en Yahoo. Comisiones
declaradas EWC 0,50% y FLCA 0,09% (netExpenseRatio
Yahoo 2026-12-13). SPY contraste; EWC/SPY bloques
propios (EWC propio sí incluye la GFC). Beta/captura
contra SPY, exceso rodante 36 meses, diferencia
mensual, eras, yield TTM y crecimiento de
distribución 2019->2025 (años completos). Mezcla
EWC/FLCA rebalanceada mensual sin costes. Yield TTM,
no SEC.
Uso: strategies/canada_ewc_flca.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave50 import load_dist50

TICKERS = ["EWC", "FLCA", "SPY", "BBCA"]
FEES_PCT = {"EWC": 0.50, "FLCA": 0.09}
OWN_TICKERS = ["EWC"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_ewc_pct: float) -> dict:
    """Mezcla EWC/FLCA rebalanceada mensual, sin costes."""
    w = weight_ewc_pct / 100
    mix = w * rets_pct["EWC"] + (1 - w) * rets_pct["FLCA"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_ewc_pct": weight_ewc_pct,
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
    # Común EWC/FLCA/SPY desde FLCA (2017-11, sin GFC); BBCA
    # contraste desde 2018-08 sin truncar el común
    # (pivote declarado: FLCN no es Canadá, es FLCA).
    px = prices[["EWC", "FLCA", "SPY"]].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100
    bbca_monthly = (prices[["BBCA"]].dropna().resample("ME")
                    .last().dropna()["BBCA"])
    bbca_monthly = bbca_monthly[bbca_monthly.index <= "2026-11-30"]
    bbca_rets = bbca_monthly.pct_change().dropna() * 100
    spy_for_bbca = rets["SPY"].reindex(bbca_rets.index)

    excess36 = ((monthly["EWC"] / monthly["EWC"].shift(36))
                / (monthly["FLCA"] / monthly["FLCA"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["EWC"] / monthly["FLCA"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["EWC"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    ewc_own, ewc_own_start = own_block(prices, "EWC")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2017-01-01", "2019-12-31", "2017–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "ewc_pct": round(float(seg["EWC"].iloc[-1]
                                    / seg["EWC"].iloc[0] - 1) * 100, 1),
            "flca_pct": round(float(seg["FLCA"].iloc[-1]
                                    / seg["FLCA"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "bbca_pct": (round(float(
                bbca_monthly[lo:hi].iloc[-1]
                / bbca_monthly[lo:hi].iloc[0] - 1) * 100, 1)
                if len(bbca_monthly[lo:hi]) else None),
            "beta_ewc_spy": beta_to(seg_r["EWC"], seg_r["SPY"]),
            "beta_flca_spy": beta_to(seg_r["FLCA"], seg_r["SPY"])})

    assets = []
    for t in TICKERS:
        if t == "BBCA":
            px_t, rets_t, spy_t = bbca_monthly, bbca_rets, spy_for_bbca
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
        "ewc": asset_stats(monthly["EWC"], rets["EWC"]),
        "flca": asset_stats(monthly["FLCA"], rets["FLCA"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "bbca": asset_stats(bbca_monthly, bbca_rets),
        "bbca_start": str(prices["BBCA"].dropna().index[0].date()),
        
        "beta_ewc_spy": beta_to(rets["EWC"], rets["SPY"]),
        "beta_flca_spy": beta_to(rets["FLCA"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_ewc_flca": round(float(rets["EWC"].corr(rets["FLCA"])), 3),
        "corr_ewc_spy": round(float(rets["EWC"].corr(rets["SPY"])), 3),
        "corr_flca_spy": round(float(rets["FLCA"].corr(rets["SPY"])), 3),
        "ewc_capture_spy": capture(rets["EWC"], rets["SPY"]),
        "flca_capture_spy": capture(rets["FLCA"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ewc_dist_yield_pct": float(meta.loc["EWC",
                                              "dist_ttm_yield_pct"]),
        "flca_dist_yield_pct": float(meta.loc["FLCA",
                                              "dist_ttm_yield_pct"]),
        "ewc_dist_growth_pct": dist_growth(dist, "EWC", 2019, 2025),
        "flca_dist_growth_pct": dist_growth(dist, "FLCA", 2019, 2025),
        "ewc_own": ewc_own, "ewc_own_start": ewc_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["EWC"] - rets["FLCA"]).median()), 3),
        "tracking_te_pct": round(float((rets["EWC"] - rets["FLCA"]).std() * np.sqrt(12)), 3),
        "ewc_win_months_pct": round(float((rets["EWC"] > rets["FLCA"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "EWC, FLCA, SPY, BBCA ajustado mensual; EWC/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde FLCA (2017-11), sin GFC en el común; pivote declarado: FLCN no es el ETF de Canadá de Franklin (muerto en Yahoo), el Franklin FTSE Canada es FLCA (0,09%), el par es EWC/FLCA mismo país sin cubrir MSCI contra FTSE con BBCA contraste desde 2018 sin truncar; HEWC cubierto muerto en Yahoo; comisiones EWC 0,50% y FLCA 0,09% declaradas; SPY contraste, EWC/FLCA/BBCA nuevos en el repo; mezcla sin costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "ewc": [round(float(v), 4) for v in idx["EWC"]],
                   "flca": [round(float(v), 4) for v in idx["FLCA"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave50.csv")
    dist, meta = load_dist50(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "canada_summary.json", out)
    write_js(ROOT / "docs" / "canada-data.js",
             "CANADA_DATA", out)
    c = out["current"]
    print(f"EWC {c['ewc']['multiple']}x CAGR {c['ewc']['cagr_pct']}% "
          f"vol {c['ewc']['vol_pct']}% vs FLCA {c['flca']['multiple']}x "
          f"{c['flca']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% y BBCA "
          f"{c['bbca']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_ewc_spy']}/{c['beta_flca_spy']}, corr. "
          f"{c['corr_ewc_flca']}; yield dist EWC "
          f"{c['ewc_dist_yield_pct']}% FLCA {c['flca_dist_yield_pct']}%, "
          f"crecimiento dist {c['ewc_dist_growth_pct']}%/"
          f"{c['flca_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
