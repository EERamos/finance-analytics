#!/usr/bin/env python3
"""CLVIII. Mid cap IJH contra VO: S&P MidCap o Morningstar.

yfinance ajustado IJH/VO/SPY/MDY, bloque común desde VO
(2004-01), mensual sin mes parcial, con GFC. IJH (iShares
Core S&P Mid-Cap, desde 2000-05-26) contra VO (Vanguard
Morningstar Mid-Cap, desde 2004-01-30), vivos verificados
2026-12-13. Duplicado comprobado: IJH solo fue contraste en
CXXVII (XMHQ/DON) y VO no aparecía; mid calidad/dividendo ya
en CXXVII y small puro en CLIV: aquí el envoltorio mid puro
y su índice. SPY contraste large, MDY (S&P MidCap 400)
contraste; IJH/MDY propios sin truncar el común. Comisiones
declaradas (netExpenseRatio Yahoo 2026-12-13): IJH 0,05%,
VO 0,03%. Beta/captura contra SPY, exceso rodante 36 meses
IJH/VO, diferencia mensual, eras, yield TTM y crecimiento
de distribución 2010->2025. Mezcla IJH/VO rebalanceada
mensual sin costes. Yield TTM, no SEC.
Uso: strategies/midcap_ijh_vo.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave35 import load_dist35

TICKERS = ["IJH", "VO", "SPY", "MDY"]
FEES_PCT = {"IJH": 0.05, "VO": 0.03}
OWN_TICKERS = ["IJH"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_ijh_pct: float) -> dict:
    """Mezcla IJH/VO rebalanceada mensual, sin costes."""
    w = weight_ijh_pct / 100
    mix = w * rets_pct["IJH"] + (1 - w) * rets_pct["VO"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_ijh_pct": weight_ijh_pct,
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

    excess36 = ((monthly["IJH"] / monthly["IJH"].shift(36))
                / (monthly["VO"] / monthly["VO"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["IJH"] / monthly["VO"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["IJH"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    ijh_own, ijh_own_start = own_block(prices, "IJH")
    mdy_own, mdy_own_start = own_block(prices, "MDY")

    eras = []
    for lo, hi, label in [("2004-01-01", "2009-12-31", "2004–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "ijh_pct": round(float(seg["IJH"].iloc[-1]
                                    / seg["IJH"].iloc[0] - 1) * 100, 1),
            "vo_pct": round(float(seg["VO"].iloc[-1]
                                    / seg["VO"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_ijh_spy": beta_to(seg_r["IJH"], seg_r["SPY"]),
            "beta_vo_spy": beta_to(seg_r["VO"], seg_r["SPY"])})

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
        "ijh": asset_stats(monthly["IJH"], rets["IJH"]),
        "vo": asset_stats(monthly["VO"], rets["VO"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "mdy": asset_stats(monthly["MDY"], rets["MDY"]),
        "beta_ijh_spy": beta_to(rets["IJH"], rets["SPY"]),
        "beta_vo_spy": beta_to(rets["VO"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_ijh_vo": round(float(rets["IJH"].corr(rets["VO"])), 3),
        "corr_ijh_spy": round(float(rets["IJH"].corr(rets["SPY"])), 3),
        "corr_vo_spy": round(float(rets["VO"].corr(rets["SPY"])), 3),
        "ijh_capture_spy": capture(rets["IJH"], rets["SPY"]),
        "vo_capture_spy": capture(rets["VO"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ijh_dist_yield_pct": float(meta.loc["IJH",
                                              "dist_ttm_yield_pct"]),
        "vo_dist_yield_pct": float(meta.loc["VO",
                                              "dist_ttm_yield_pct"]),
        "ijh_dist_growth_pct": dist_growth(dist, "IJH", 2010, 2025),
        "vo_dist_growth_pct": dist_growth(dist, "VO", 2010, 2025),
        "ijh_own": ijh_own, "ijh_own_start": ijh_own_start,
        "mdy_own": mdy_own, "mdy_own_start": mdy_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["IJH"] - rets["VO"]).median()), 3),
        "tracking_te_pct": round(float((rets["IJH"] - rets["VO"]).std() * np.sqrt(12)), 3),
        "ijh_win_months_pct": round(float((rets["IJH"] > rets["VO"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "IJH, VO, SPY, MDY ajustado mensual; "
                           "IJH/MDY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde VO (2004-01) con GFC; "
                         "comisiones IJH 0,05% y VO 0,03% "
                         "declaradas; SPY contraste large, MDY "
                         "contraste; IJH contraste en CXXVII, VO nuevo; mezcla "
                         "sin costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "ijh": [round(float(v), 4) for v in idx["IJH"]],
                   "vo": [round(float(v), 4) for v in idx["VO"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave35.csv")
    dist, meta = load_dist35(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "midcap_summary.json", out)
    write_js(ROOT / "docs" / "midcap-data.js",
             "MIDCAP_DATA", out)
    c = out["current"]
    print(f"IJH {c['ijh']['multiple']}x CAGR {c['ijh']['cagr_pct']}% "
          f"vol {c['ijh']['vol_pct']}% vs VO {c['vo']['multiple']}x "
          f"{c['vo']['cagr_pct']}% vs SPY contraste {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_ijh_spy']}/{c['beta_vo_spy']}, corr. "
          f"{c['corr_ijh_vo']}; yield dist IJH "
          f"{c['ijh_dist_yield_pct']}% VO {c['vo_dist_yield_pct']}%, "
          f"crecimiento dist {c['ijh_dist_growth_pct']}%/"
          f"{c['vo_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
