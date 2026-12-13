#!/usr/bin/env python3
"""LXXXII. Dividend growth/calidad: SCHD vs SPY (VIG de contraste).

yfinance ajustado, bloque común desde SCHD (2011-10-20), mensual sin
mes parcial. SCHD ya apareció como proxy en dividendos vs recompra
(sección XX); aquí el sesgo a calidad/dividendo por régimen: beta y
captura contra SPY, exceso rodante 36 meses, eras, yield de
distribución TTM y crecimiento de la distribución por acción en
años naturales completos (2015→2025, sin el año parcial). Mezcla
SCHD/SPY rebalanceada mensualmente sin costes como escenario
(aritmética sobre retornos mensuales históricos). El índice de
SCHD selecciona por dividendo/calidad con reglas que han cambiado:
no es «la calidad» en abstracto.
Uso: strategies/dividend_growth.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave19 import load_dist19

TICKERS = ["SCHD", "SPY", "VIG"]


def beta_to(asset: pd.Series, bench: pd.Series) -> float:
    return round(float(asset.cov(bench) / bench.var()), 3)


def mix_stats(rets: pd.DataFrame, weight_schd_pct: float) -> dict:
    """Mezcla SCHD/SPY rebalanceada cada mes, sin costes."""
    w = weight_schd_pct / 100
    port = w * rets["SCHD"] + (1 - w) * rets["SPY"]
    equity = (1 + port / 100).cumprod()
    years = len(port) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_schd_pct": weight_schd_pct,
            "multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(port.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1)}


def asset_stats(monthly_px: pd.Series, monthly_rets: pd.Series) -> dict:
    years = (monthly_px.index[-1] - monthly_px.index[0]).days / 365.25
    mult = float(monthly_px.iloc[-1] / monthly_px.iloc[0])
    dd = monthly_px / monthly_px.cummax() - 1
    return {"multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(monthly_rets.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1),
            "worst_month_pct": round(float(monthly_rets.min()), 2)}


def dist_growth(dist: pd.DataFrame, ticker: str,
                y0: int = 2015, y1: int = 2025) -> float:
    """CAGR de la distribución anual por acción, años completos."""
    annual = dist[f"{ticker}_dist"].groupby(dist.index.year).sum()
    return round(float((annual[y1] / annual[y0])
                       ** (1 / (y1 - y0)) - 1) * 100, 2)


def build(prices: pd.DataFrame, dist: pd.DataFrame,
          meta: pd.DataFrame) -> dict:
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100
    beta = beta_to(rets["SCHD"], rets["SPY"])
    roll_beta = (rets["SCHD"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()
    excess36 = ((monthly["SCHD"] / monthly["SCHD"].shift(36))
                / (monthly["SPY"] / monthly["SPY"].shift(36)) - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["SCHD"] / monthly["SPY"]
    ratio = ratio / ratio.iloc[0]
    up, dn = rets["SPY"] > 0, rets["SPY"] < 0

    eras = []
    for lo, hi, label in [("2011-10-01", "2019-12-31", "2011–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "schd_pct": round(float(seg["SCHD"].iloc[-1]
                                    / seg["SCHD"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "vig_pct": round(float(seg["VIG"].iloc[-1]
                                   / seg["VIG"].iloc[0] - 1) * 100, 1),
            "beta_spy": beta_to(seg_r["SCHD"], seg_r["SPY"])})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "schd": asset_stats(monthly["SCHD"], rets["SCHD"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "vig": asset_stats(monthly["VIG"], rets["VIG"]),
        "beta_spy": beta,
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "beta_roll36_min": round(float(roll_beta.min()), 3),
        "beta_roll36_max": round(float(roll_beta.max()), 3),
        "corr_spy": round(float(rets["SCHD"].corr(rets["SPY"])), 3),
        "corr_vig": round(float(rets["SCHD"].corr(rets["VIG"])), 3),
        "capture_up_median_pct": round(
            float(rets.loc[up, "SCHD"].median()), 2),
        "spy_up_median_pct": round(float(rets.loc[up, "SPY"].median()), 2),
        "capture_down_median_pct": round(
            float(rets.loc[dn, "SCHD"].median()), 2),
        "spy_down_median_pct": round(
            float(rets.loc[dn, "SPY"].median()), 2),
        "win_months_pct": round(
            float((rets["SCHD"] > rets["SPY"]).mean()) * 100, 1),
        "excess36_current_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_win_pct": round(float((excess36 > 0).mean()) * 100, 1),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "schd_dist_yield_pct": float(meta.loc["SCHD",
                                              "dist_ttm_yield_pct"]),
        "spy_dist_yield_pct": float(meta.loc["SPY", "dist_ttm_yield_pct"]),
        "vig_dist_yield_pct": float(meta.loc["VIG", "dist_ttm_yield_pct"]),
        "schd_dist_growth_pct": dist_growth(dist, "SCHD"),
        "spy_dist_growth_pct": dist_growth(dist, "SPY"),
        "vig_dist_growth_pct": dist_growth(dist, "VIG"),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 50, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE + "; distribuciones y precio sin "
                                   "ajustar yfinance (yield de "
                                   "distribución TTM, no SEC)",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde SCHD; mezcla rebalanceada "
                         "mensual sin costes ni impuestos; crecimiento "
                         "de distribución 2015→2025 años completos"},
        "current": cur, "eras": eras, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "schd": [round(float(v), 4) for v in idx["SCHD"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]],
                   "vig": [round(float(v), 4) for v in idx["VIG"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave19.csv")
    dist, meta = load_dist19(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "divgrowth_summary.json", out)
    write_js(ROOT / "docs" / "divgrowth-data.js", "DIVGROWTH_DATA", out)
    c = out["current"]
    print(f"SCHD {c['schd']['multiple']}x CAGR {c['schd']['cagr_pct']}% "
          f"vs SPY {c['spy']['multiple']}x {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; beta {c['beta_spy']} rodante "
          f"{c['beta_roll36']}; yield dist {c['schd_dist_yield_pct']}% "
          f"vs {c['spy_dist_yield_pct']}%; exceso 36m "
          f"{c['excess36_current_pct']}%")


if __name__ == "__main__":
    main()
