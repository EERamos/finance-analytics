#!/usr/bin/env python3
"""
CLXXXXVII. India INDA vs INDY: MSCI contra India 50.

yfinance ajustado INDA/INDY/SPY/EEM, bloque común desde
INDA (2012-02), mensual sin mes parcial, corte
2026-12-11, sin GFC en el común (declarado). INDA
(iShares MSCI India, desde 2012-02-03) contra INDY
(iShares India 50, desde 2009-11-20), vivos verificados
2026-12-13; ninguno estaba en el repo: duplicado
verificado. SPY contraste y EEM (emergentes, ya contraste
en CXVII) contraste en el común, sin truncar; INDY/SPY
bloques propios. Comisiones declaradas
(netExpenseRatio Yahoo 2026-12-13): INDA 0,61%, INDY
0,65%. Beta/captura contra SPY, exceso rodante 36 meses,
diferencia mensual, eras, yield TTM y crecimiento de
distribución 2016->2025 (años completos; distribuciones
irregulares, None declarado si falta el año base).
Mezcla INDA/INDY rebalanceada mensual sin costes.
Yield TTM, no SEC.
Uso: strategies/india_inda_indy.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave45 import load_dist45

TICKERS = ["INDA", "INDY", "SPY", "EEM"]
FEES_PCT = {"INDA": 0.61, "INDY": 0.65}
OWN_TICKERS = ["INDY"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_inda_pct: float) -> dict:
    """Mezcla INDA/INDY rebalanceada mensual, sin costes."""
    w = weight_inda_pct / 100
    mix = w * rets_pct["INDA"] + (1 - w) * rets_pct["INDY"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_inda_pct": weight_inda_pct,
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
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100

    excess36 = ((monthly["INDA"] / monthly["INDA"].shift(36))
                / (monthly["INDY"] / monthly["INDY"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["INDA"] / monthly["INDY"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["INDA"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    indy_own, indy_own_start = own_block(prices, "INDY")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2012-01-01", "2019-12-31", "2012–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "inda_pct": round(float(seg["INDA"].iloc[-1]
                                    / seg["INDA"].iloc[0] - 1) * 100, 1),
            "indy_pct": round(float(seg["INDY"].iloc[-1]
                                    / seg["INDY"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "eem_pct": round(float(seg["EEM"].iloc[-1]
                                   / seg["EEM"].iloc[0] - 1) * 100, 1),
            "beta_inda_spy": beta_to(seg_r["INDA"], seg_r["SPY"]),
            "beta_indy_spy": beta_to(seg_r["INDY"], seg_r["SPY"])})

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
        "inda": asset_stats(monthly["INDA"], rets["INDA"]),
        "indy": asset_stats(monthly["INDY"], rets["INDY"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "eem": asset_stats(monthly["EEM"], rets["EEM"]),
        
        "beta_inda_spy": beta_to(rets["INDA"], rets["SPY"]),
        "beta_indy_spy": beta_to(rets["INDY"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_inda_indy": round(float(rets["INDA"].corr(rets["INDY"])), 3),
        "corr_inda_spy": round(float(rets["INDA"].corr(rets["SPY"])), 3),
        "corr_indy_spy": round(float(rets["INDY"].corr(rets["SPY"])), 3),
        "inda_capture_spy": capture(rets["INDA"], rets["SPY"]),
        "indy_capture_spy": capture(rets["INDY"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "inda_dist_yield_pct": float(meta.loc["INDA",
                                              "dist_ttm_yield_pct"]),
        "indy_dist_yield_pct": float(meta.loc["INDY",
                                              "dist_ttm_yield_pct"]),
        "inda_dist_growth_pct": dist_growth(dist, "INDA", 2016, 2025),
        "indy_dist_growth_pct": dist_growth(dist, "INDY", 2016, 2025),
        "indy_own": indy_own, "indy_own_start": indy_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["INDA"] - rets["INDY"]).median()), 3),
        "tracking_te_pct": round(float((rets["INDA"] - rets["INDY"]).std() * np.sqrt(12)), 3),
        "inda_win_months_pct": round(float((rets["INDA"] > rets["INDY"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "INDA, INDY, SPY, EEM ajustado mensual; INDY/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde INDA (2012-02), sin GFC en el común; comisiones INDA 0,61% y INDY 0,65% declaradas; SPY/EEM contraste (EEM ya en CXVII), INDA/INDY nuevos en el repo; mezcla sin costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "inda": [round(float(v), 4) for v in idx["INDA"]],
                   "indy": [round(float(v), 4) for v in idx["INDY"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave45.csv")
    dist, meta = load_dist45(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "india_summary.json", out)
    write_js(ROOT / "docs" / "india-data.js",
             "INDIA_DATA", out)
    c = out["current"]
    print(f"INDA {c['inda']['multiple']}x CAGR {c['inda']['cagr_pct']}% "
          f"vol {c['inda']['vol_pct']}% vs INDY {c['indy']['multiple']}x "
          f"{c['indy']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% y EEM "
          f"{c['eem']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_inda_spy']}/{c['beta_indy_spy']}, corr. "
          f"{c['corr_inda_indy']}; yield dist INDA "
          f"{c['inda_dist_yield_pct']}% INDY {c['indy_dist_yield_pct']}%, "
          f"crecimiento dist {c['inda_dist_growth_pct']}%/"
          f"{c['indy_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
