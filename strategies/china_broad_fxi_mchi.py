#!/usr/bin/env python3
"""
CLXXXXIII. China amplia FXI vs MCHI: large-cap contra MSCI.

yfinance ajustado FXI/MCHI/SPY/EEM, bloque común desde
MCHI (2011-03), mensual sin mes parcial, corte
2026-12-11, sin GFC en el común (declarado). FXI
(iShares China Large-Cap, desde 2004-10-08) contra MCHI
(iShares MSCI China, desde 2011-03-31), vivos
verificados 2026-12-13; FXI solo contraste antes en
CLXXXIX y MCHI nuevo: duplicado declarado. SPY contraste
y EEM (emergentes, ya contraste en CXVII) contraste en el
común, sin truncar; FXI/SPY bloques propios (FXI propio
sí incluye la GFC). Comisiones declaradas
(netExpenseRatio Yahoo 2026-12-13): FXI 0,74%, MCHI
0,59%. Beta/captura contra SPY, exceso rodante 36
meses, diferencia mensual, eras, yield TTM y crecimiento
de distribución 2016->2025 (años completos;
distribuciones irregulares, None declarado si falta el
año base). Mezcla FXI/MCHI rebalanceada mensual sin
costes. Yield TTM, no SEC.
Uso: strategies/china_broad_fxi_mchi.py [--refresh]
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

TICKERS = ["FXI", "MCHI", "SPY", "EEM"]
FEES_PCT = {"FXI": 0.74, "MCHI": 0.59}
OWN_TICKERS = ["FXI"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_fxi_pct: float) -> dict:
    """Mezcla FXI/MCHI rebalanceada mensual, sin costes."""
    w = weight_fxi_pct / 100
    mix = w * rets_pct["FXI"] + (1 - w) * rets_pct["MCHI"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_fxi_pct": weight_fxi_pct,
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

    excess36 = ((monthly["FXI"] / monthly["FXI"].shift(36))
                / (monthly["MCHI"] / monthly["MCHI"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["FXI"] / monthly["MCHI"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["FXI"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    fxi_own, fxi_own_start = own_block(prices, "FXI")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2011-01-01", "2019-12-31", "2011–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "fxi_pct": round(float(seg["FXI"].iloc[-1]
                                    / seg["FXI"].iloc[0] - 1) * 100, 1),
            "mchi_pct": round(float(seg["MCHI"].iloc[-1]
                                    / seg["MCHI"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "eem_pct": round(float(seg["EEM"].iloc[-1]
                                   / seg["EEM"].iloc[0] - 1) * 100, 1),
            "beta_fxi_spy": beta_to(seg_r["FXI"], seg_r["SPY"]),
            "beta_mchi_spy": beta_to(seg_r["MCHI"], seg_r["SPY"])})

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
        "fxi": asset_stats(monthly["FXI"], rets["FXI"]),
        "mchi": asset_stats(monthly["MCHI"], rets["MCHI"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "eem": asset_stats(monthly["EEM"], rets["EEM"]),
        
        "beta_fxi_spy": beta_to(rets["FXI"], rets["SPY"]),
        "beta_mchi_spy": beta_to(rets["MCHI"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_fxi_mchi": round(float(rets["FXI"].corr(rets["MCHI"])), 3),
        "corr_fxi_spy": round(float(rets["FXI"].corr(rets["SPY"])), 3),
        "corr_mchi_spy": round(float(rets["MCHI"].corr(rets["SPY"])), 3),
        "fxi_capture_spy": capture(rets["FXI"], rets["SPY"]),
        "mchi_capture_spy": capture(rets["MCHI"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "fxi_dist_yield_pct": float(meta.loc["FXI",
                                              "dist_ttm_yield_pct"]),
        "mchi_dist_yield_pct": float(meta.loc["MCHI",
                                              "dist_ttm_yield_pct"]),
        "fxi_dist_growth_pct": dist_growth(dist, "FXI", 2016, 2025),
        "mchi_dist_growth_pct": dist_growth(dist, "MCHI", 2016, 2025),
        "fxi_own": fxi_own, "fxi_own_start": fxi_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["FXI"] - rets["MCHI"]).median()), 3),
        "tracking_te_pct": round(float((rets["FXI"] - rets["MCHI"]).std() * np.sqrt(12)), 3),
        "fxi_win_months_pct": round(float((rets["FXI"] > rets["MCHI"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "FXI, MCHI, SPY, EEM ajustado mensual; "
                           "FXI/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde MCHI (2011-03), sin "
                         "GFC en el común; comisiones FXI 0,74% y MCHI "
                         "0,59% declaradas; SPY/EEM contraste "
                         "(EEM ya en CXVII), FXI solo contraste "
                         "en CLXXXIX y MCHI nuevo; mezcla sin "
                         "costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "fxi": [round(float(v), 4) for v in idx["FXI"]],
                   "mchi": [round(float(v), 4) for v in idx["MCHI"]],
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
    write_json(ROOT / "outputs" / "chinabroad_summary.json", out)
    write_js(ROOT / "docs" / "chinabroad-data.js",
             "CHINABROAD_DATA", out)
    c = out["current"]
    print(f"FXI {c['fxi']['multiple']}x CAGR {c['fxi']['cagr_pct']}% "
          f"vol {c['fxi']['vol_pct']}% vs MCHI {c['mchi']['multiple']}x "
          f"{c['mchi']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% y EEM "
          f"{c['eem']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_fxi_spy']}/{c['beta_mchi_spy']}, corr. "
          f"{c['corr_fxi_mchi']}; yield dist FXI "
          f"{c['fxi_dist_yield_pct']}% MCHI {c['mchi_dist_yield_pct']}%, "
          f"crecimiento dist {c['fxi_dist_growth_pct']}%/"
          f"{c['mchi_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
