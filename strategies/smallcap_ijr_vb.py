#!/usr/bin/env python3
"""CLIV. Small cap IJR contra VB: S&P SmallCap 600 o Morningstar.

yfinance ajustado IJR/VB/SPY/IWM, bloque común desde VB
(2004-01), mensual sin mes parcial, con GFC. IJR (iShares
Core S&P Small-Cap, desde 2000-05-26) contra VB (Vanguard
Morningstar Small-Cap, desde 2004-01-30), vivos verificados
2026-12-13; small/value ya en XLVII, calidad/dividendo small
en CXXII y mercado extendido en CL: aquí el envoltorio small
puro y su índice. SPY contraste large, IWM (Russell 2000)
contraste; IJR/IWM propios sin truncar el común. Comisiones
declaradas (netExpenseRatio Yahoo 2026-12-13): IJR 0,06%,
VB 0,03%. Beta/captura contra SPY, exceso rodante 36 meses
IJR/VB, diferencia mensual, eras, yield TTM y crecimiento de
distribución 2010->2025. Mezcla IJR/VB rebalanceada mensual
sin costes. Yield TTM, no SEC.
Uso: strategies/smallcap_ijr_vb.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave34 import load_dist34

TICKERS = ["IJR", "VB", "SPY", "IWM"]
FEES_PCT = {"IJR": 0.06, "VB": 0.03}
OWN_TICKERS = ["IJR"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_ijr_pct: float) -> dict:
    """Mezcla IJR/VB rebalanceada mensual, sin costes."""
    w = weight_ijr_pct / 100
    mix = w * rets_pct["IJR"] + (1 - w) * rets_pct["VB"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_ijr_pct": weight_ijr_pct,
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

    excess36 = ((monthly["IJR"] / monthly["IJR"].shift(36))
                / (monthly["VB"] / monthly["VB"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["IJR"] / monthly["VB"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["IJR"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    ijr_own, ijr_own_start = own_block(prices, "IJR")
    iwm_own, iwm_own_start = own_block(prices, "IWM")

    eras = []
    for lo, hi, label in [("2004-01-01", "2009-12-31", "2004–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "ijr_pct": round(float(seg["IJR"].iloc[-1]
                                    / seg["IJR"].iloc[0] - 1) * 100, 1),
            "vb_pct": round(float(seg["VB"].iloc[-1]
                                    / seg["VB"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_ijr_spy": beta_to(seg_r["IJR"], seg_r["SPY"]),
            "beta_vb_spy": beta_to(seg_r["VB"], seg_r["SPY"])})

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
        "ijr": asset_stats(monthly["IJR"], rets["IJR"]),
        "vb": asset_stats(monthly["VB"], rets["VB"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "iwm": asset_stats(monthly["IWM"], rets["IWM"]),
        "beta_ijr_spy": beta_to(rets["IJR"], rets["SPY"]),
        "beta_vb_spy": beta_to(rets["VB"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_ijr_vb": round(float(rets["IJR"].corr(rets["VB"])), 3),
        "corr_ijr_spy": round(float(rets["IJR"].corr(rets["SPY"])), 3),
        "corr_vb_spy": round(float(rets["VB"].corr(rets["SPY"])), 3),
        "ijr_capture_spy": capture(rets["IJR"], rets["SPY"]),
        "vb_capture_spy": capture(rets["VB"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ijr_dist_yield_pct": float(meta.loc["IJR",
                                              "dist_ttm_yield_pct"]),
        "vb_dist_yield_pct": float(meta.loc["VB",
                                              "dist_ttm_yield_pct"]),
        "ijr_dist_growth_pct": dist_growth(dist, "IJR", 2010, 2025),
        "vb_dist_growth_pct": dist_growth(dist, "VB", 2010, 2025),
        "ijr_own": ijr_own, "ijr_own_start": ijr_own_start,
        "iwm_own": iwm_own, "iwm_own_start": iwm_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["IJR"] - rets["VB"]).median()), 3),
        "tracking_te_pct": round(float((rets["IJR"] - rets["VB"]).std() * np.sqrt(12)), 3),
        "ijr_win_months_pct": round(float((rets["IJR"] > rets["VB"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "IJR, VB, SPY, IWM ajustado mensual; "
                           "IJR/IWM bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde VB (2004-01) con GFC; "
                         "comisiones IJR 0,06% y VB 0,03% "
                         "declaradas; SPY contraste large, IWM "
                         "contraste; small/value XLVII; mezcla sin costes ni "
                         "impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "ijr": [round(float(v), 4) for v in idx["IJR"]],
                   "vb": [round(float(v), 4) for v in idx["VB"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave34.csv")
    dist, meta = load_dist34(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "smallcap_summary.json", out)
    write_js(ROOT / "docs" / "smallcap-data.js",
             "SMALLCAP_DATA", out)
    c = out["current"]
    print(f"IJR {c['ijr']['multiple']}x CAGR {c['ijr']['cagr_pct']}% "
          f"vol {c['ijr']['vol_pct']}% vs VB {c['vb']['multiple']}x "
          f"{c['vb']['cagr_pct']}% vs SPY contraste {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_ijr_spy']}/{c['beta_vb_spy']}, corr. "
          f"{c['corr_ijr_vb']}; yield dist IJR "
          f"{c['ijr_dist_yield_pct']}% VB {c['vb_dist_yield_pct']}%, "
          f"crecimiento dist {c['ijr_dist_growth_pct']}%/"
          f"{c['vb_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
