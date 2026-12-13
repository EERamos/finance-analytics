#!/usr/bin/env python3
"""
CLXXXXIV. Dividendo calidad DGRW vs DGRO: pagar más por crecer.

yfinance ajustado DGRW/DGRO/SPY/VIG/SCHD, bloque común
desde DGRO (2014-06), mensual sin mes parcial, corte
2026-12-11, sin GFC (declarado). DGRW (WisdomTree U.S.
Quality Dividend Growth, desde 2013-05-22) contra DGRO
(iShares Core Dividend Growth, desde 2014-06-12), vivos
verificados 2026-12-13; DGRO ya titular en CVII contra
VIG (SCHD/NOBL contraste) y DGRW nuevo: duplicado
declarado, aquí el contraste es DGRW contra DGRO con
SPY/VIG/SCHD contraste en el común, sin truncar;
DGRW/SPY bloques propios. Comisiones declaradas
(netExpenseRatio Yahoo 2026-12-13): DGRW 0,28%, DGRO
0,08%. Beta/captura contra SPY, exceso rodante 36
meses, diferencia mensual, eras, yield TTM y crecimiento
de distribución 2016->2025 (años completos; DGRW paga
mensual, DGRO trimestral). Mezcla DGRW/DGRO
rebalanceada mensual sin costes. Yield TTM, no SEC.
Uso: strategies/dividend_quality_dgrw_dgro.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave44 import load_dist44

TICKERS = ["DGRW", "DGRO", "SPY", "VIG", "SCHD"]
FEES_PCT = {"DGRW": 0.28, "DGRO": 0.08}
OWN_TICKERS = ["DGRW"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_dgrw_pct: float) -> dict:
    """Mezcla DGRW/DGRO rebalanceada mensual, sin costes."""
    w = weight_dgrw_pct / 100
    mix = w * rets_pct["DGRW"] + (1 - w) * rets_pct["DGRO"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_dgrw_pct": weight_dgrw_pct,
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

    excess36 = ((monthly["DGRW"] / monthly["DGRW"].shift(36))
                / (monthly["DGRO"] / monthly["DGRO"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["DGRW"] / monthly["DGRO"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["DGRW"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    dgrw_own, dgrw_own_start = own_block(prices, "DGRW")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2014-01-01", "2019-12-31", "2014–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "dgrw_pct": round(float(seg["DGRW"].iloc[-1]
                                    / seg["DGRW"].iloc[0] - 1) * 100, 1),
            "dgro_pct": round(float(seg["DGRO"].iloc[-1]
                                    / seg["DGRO"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "vig_pct": round(float(seg["VIG"].iloc[-1]
                                   / seg["VIG"].iloc[0] - 1) * 100, 1),
            "schd_pct": round(float(seg["SCHD"].iloc[-1]
                                    / seg["SCHD"].iloc[0] - 1) * 100, 1),
            "beta_dgrw_spy": beta_to(seg_r["DGRW"], seg_r["SPY"]),
            "beta_dgro_spy": beta_to(seg_r["DGRO"], seg_r["SPY"])})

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
        "dgrw": asset_stats(monthly["DGRW"], rets["DGRW"]),
        "dgro": asset_stats(monthly["DGRO"], rets["DGRO"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "vig": asset_stats(monthly["VIG"], rets["VIG"]),
        "schd": asset_stats(monthly["SCHD"], rets["SCHD"]),
        
        "beta_dgrw_spy": beta_to(rets["DGRW"], rets["SPY"]),
        "beta_dgro_spy": beta_to(rets["DGRO"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_dgrw_dgro": round(float(rets["DGRW"].corr(rets["DGRO"])), 3),
        "corr_dgrw_spy": round(float(rets["DGRW"].corr(rets["SPY"])), 3),
        "corr_dgro_spy": round(float(rets["DGRO"].corr(rets["SPY"])), 3),
        "dgrw_capture_spy": capture(rets["DGRW"], rets["SPY"]),
        "dgro_capture_spy": capture(rets["DGRO"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "dgrw_dist_yield_pct": float(meta.loc["DGRW",
                                              "dist_ttm_yield_pct"]),
        "dgro_dist_yield_pct": float(meta.loc["DGRO",
                                              "dist_ttm_yield_pct"]),
        "dgrw_dist_growth_pct": dist_growth(dist, "DGRW", 2016, 2025),
        "dgro_dist_growth_pct": dist_growth(dist, "DGRO", 2016, 2025),
        "dgrw_own": dgrw_own, "dgrw_own_start": dgrw_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["DGRW"] - rets["DGRO"]).median()), 3),
        "tracking_te_pct": round(float((rets["DGRW"] - rets["DGRO"]).std() * np.sqrt(12)), 3),
        "dgrw_win_months_pct": round(float((rets["DGRW"] > rets["DGRO"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "DGRW, DGRO, SPY, VIG, SCHD ajustado mensual; "
                           "DGRW/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde DGRO (2014-06), sin "
                         "GFC; comisiones DGRW 0,28% y DGRO "
                         "0,08% declaradas; SPY/VIG/SCHD contraste, "
                         "DGRO ya titular en CVII y DGRW nuevo; mezcla sin "
                         "costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "dgrw": [round(float(v), 4) for v in idx["DGRW"]],
                   "dgro": [round(float(v), 4) for v in idx["DGRO"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave44.csv")
    dist, meta = load_dist44(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "divquality_summary.json", out)
    write_js(ROOT / "docs" / "divquality-data.js",
             "DIVQUALITY_DATA", out)
    c = out["current"]
    print(f"DGRW {c['dgrw']['multiple']}x CAGR {c['dgrw']['cagr_pct']}% "
          f"vol {c['dgrw']['vol_pct']}% vs DGRO {c['dgro']['multiple']}x "
          f"{c['dgro']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% y VIG "
          f"{c['vig']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_dgrw_spy']}/{c['beta_dgro_spy']}, corr. "
          f"{c['corr_dgrw_dgro']}; yield dist DGRW "
          f"{c['dgrw_dist_yield_pct']}% DGRO {c['dgro_dist_yield_pct']}%, "
          f"crecimiento dist {c['dgrw_dist_growth_pct']}%/"
          f"{c['dgro_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
