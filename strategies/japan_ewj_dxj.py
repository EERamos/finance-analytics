#!/usr/bin/env python3
"""
CCI. EWJ vs DXJ: Japón con yen o sin yen.

yfinance ajustado EWJ/DXJ/SPY/EFA, bloque común desde
DXJ (2006-06), mensual sin mes parcial, corte
2026-12-11, con GFC en el común (declarado). EWJ
(iShares MSCI Japan, sin cobertura de divisa, desde
1996-03-18) contra DXJ (WisdomTree Japan Hedged
Equity, yen cubierto, desde 2006-06-16), vivos
verificados 2026-12-13; EWJ/DXJ nuevos en el repo:
duplicado verificado. SPY contraste y EFA
(desarrollados ex-EE. UU., ya en XXXII) contraste en
el común, sin truncar; EWJ/SPY bloques propios.
Comisiones declaradas (netExpenseRatio Yahoo
2026-12-13): EWJ 0,49%, DXJ 0,48%. Beta/captura
contra SPY, exceso rodante 36 meses, diferencia
mensual, eras, yield TTM y crecimiento de
distribución 2016->2025 (años completos). Mezcla
EWJ/DXJ rebalanceada mensual sin costes. Yield TTM,
no SEC.
Uso: strategies/japan_ewj_dxj.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave46 import load_dist46

TICKERS = ["EWJ", "DXJ", "SPY", "EFA"]
FEES_PCT = {"EWJ": 0.49, "DXJ": 0.48}
OWN_TICKERS = ["EWJ"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_ewj_pct: float) -> dict:
    """Mezcla EWJ/DXJ rebalanceada mensual, sin costes."""
    w = weight_ewj_pct / 100
    mix = w * rets_pct["EWJ"] + (1 - w) * rets_pct["DXJ"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_ewj_pct": weight_ewj_pct,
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

    excess36 = ((monthly["EWJ"] / monthly["EWJ"].shift(36))
                / (monthly["DXJ"] / monthly["DXJ"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["EWJ"] / monthly["DXJ"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["EWJ"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    ewj_own, ewj_own_start = own_block(prices, "EWJ")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2006-01-01", "2012-12-31", "2006–2012"),
                          ("2013-01-01", "2019-12-31", "2013–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "ewj_pct": round(float(seg["EWJ"].iloc[-1]
                                    / seg["EWJ"].iloc[0] - 1) * 100, 1),
            "dxj_pct": round(float(seg["DXJ"].iloc[-1]
                                    / seg["DXJ"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "efa_pct": round(float(seg["EFA"].iloc[-1]
                                   / seg["EFA"].iloc[0] - 1) * 100, 1),
            "beta_ewj_spy": beta_to(seg_r["EWJ"], seg_r["SPY"]),
            "beta_dxj_spy": beta_to(seg_r["DXJ"], seg_r["SPY"])})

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
        "ewj": asset_stats(monthly["EWJ"], rets["EWJ"]),
        "dxj": asset_stats(monthly["DXJ"], rets["DXJ"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "efa": asset_stats(monthly["EFA"], rets["EFA"]),
        
        "beta_ewj_spy": beta_to(rets["EWJ"], rets["SPY"]),
        "beta_dxj_spy": beta_to(rets["DXJ"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_ewj_dxj": round(float(rets["EWJ"].corr(rets["DXJ"])), 3),
        "corr_ewj_spy": round(float(rets["EWJ"].corr(rets["SPY"])), 3),
        "corr_dxj_spy": round(float(rets["DXJ"].corr(rets["SPY"])), 3),
        "ewj_capture_spy": capture(rets["EWJ"], rets["SPY"]),
        "dxj_capture_spy": capture(rets["DXJ"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ewj_dist_yield_pct": float(meta.loc["EWJ",
                                              "dist_ttm_yield_pct"]),
        "dxj_dist_yield_pct": float(meta.loc["DXJ",
                                              "dist_ttm_yield_pct"]),
        "ewj_dist_growth_pct": dist_growth(dist, "EWJ", 2016, 2025),
        "dxj_dist_growth_pct": dist_growth(dist, "DXJ", 2016, 2025),
        "ewj_own": ewj_own, "ewj_own_start": ewj_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["EWJ"] - rets["DXJ"]).median()), 3),
        "tracking_te_pct": round(float((rets["EWJ"] - rets["DXJ"]).std() * np.sqrt(12)), 3),
        "ewj_win_months_pct": round(float((rets["EWJ"] > rets["DXJ"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "EWJ, DXJ, SPY, EFA ajustado mensual; EWJ/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde DXJ (2006-06), con GFC en el común; comisiones EWJ 0,49% y DXJ 0,48% declaradas; SPY/EFA contraste (EFA ya en XXXII), EWJ/DXJ nuevos en el repo; mezcla sin costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "ewj": [round(float(v), 4) for v in idx["EWJ"]],
                   "dxj": [round(float(v), 4) for v in idx["DXJ"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave46.csv")
    dist, meta = load_dist46(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "japan_summary.json", out)
    write_js(ROOT / "docs" / "japan-data.js",
             "JAPAN_DATA", out)
    c = out["current"]
    print(f"EWJ {c['ewj']['multiple']}x CAGR {c['ewj']['cagr_pct']}% "
          f"vol {c['ewj']['vol_pct']}% vs DXJ {c['dxj']['multiple']}x "
          f"{c['dxj']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% y EFA "
          f"{c['efa']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_ewj_spy']}/{c['beta_dxj_spy']}, corr. "
          f"{c['corr_ewj_dxj']}; yield dist EWJ "
          f"{c['ewj_dist_yield_pct']}% DXJ {c['dxj_dist_yield_pct']}%, "
          f"crecimiento dist {c['ewj_dist_growth_pct']}%/"
          f"{c['dxj_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
