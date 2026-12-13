#!/usr/bin/env python3
"""XCII. Dividendo internacional VYMI vs VXUS: ¿trampa de yield?

yfinance ajustado VYMI/VXUS/VEA/SPY, bloque común desde VYMI
(2016-03-02), mensual sin mes parcial: una década escasa, sin GFC
ni euro 2011 (declarado; internacional amplio ya era la XXXII y
SCHD la LXXXII). Trampa de yield = cobrar distribución alta
mientras el precio no acompaña: se descompone retorno total
(ajustado) contra precio sin ajustar y yield de distribución TTM
(no SEC), crecimiento de la distribución por acción en años
completos 2017→2025, beta/captura contra VXUS, exceso rodante
36 meses y eras. Mezcla VYMI/VXUS rebalanceada mensual sin costes
como escenario. Sin impuestos de retención por país: el yield
bruto no es el neto del inversor.
Uso: strategies/intl_dividend_yield_trap.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave21 import load_dist21

TICKERS = ["VYMI", "VXUS", "VEA", "SPY"]


def beta_to(asset: pd.Series, bench: pd.Series) -> float:
    return round(float(asset.cov(bench) / bench.var()), 3)


def mix_stats(rets: pd.DataFrame, weight_vymi_pct: float) -> dict:
    """Mezcla VYMI/VXUS rebalanceada cada mes, sin costes."""
    w = weight_vymi_pct / 100
    port = w * rets["VYMI"] + (1 - w) * rets["VXUS"]
    equity = (1 + port / 100).cumprod()
    years = len(port) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_vymi_pct": weight_vymi_pct,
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
                y0: int = 2017, y1: int = 2025) -> float:
    """CAGR de la distribución anual por acción, años completos."""
    annual = dist[f"{ticker}_dist"].groupby(dist.index.year).sum()
    return round(float((annual[y1] / annual[y0])
                       ** (1 / (y1 - y0)) - 1) * 100, 2)


def price_multiple(dist: pd.DataFrame, ticker: str,
                   start: pd.Timestamp) -> float:
    """Múltiplo solo precio (sin ajustar) en el bloque común."""
    s = dist[f"{ticker}_close_unadj"].dropna()
    s = s[(s.index >= start) & (s.index <= "2026-11-30")]
    return round(float(s.iloc[-1] / s.iloc[0]), 3)


def build(prices: pd.DataFrame, dist: pd.DataFrame,
          meta: pd.DataFrame) -> dict:
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100
    beta = beta_to(rets["VYMI"], rets["VXUS"])
    roll_beta = (rets["VYMI"].rolling(36).cov(rets["VXUS"])
                 / rets["VXUS"].rolling(36).var()).dropna()
    excess36 = ((monthly["VYMI"] / monthly["VYMI"].shift(36))
                / (monthly["VXUS"] / monthly["VXUS"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["VYMI"] / monthly["VXUS"]
    ratio = ratio / ratio.iloc[0]
    up, dn = rets["VXUS"] > 0, rets["VXUS"] < 0

    eras = []
    for lo, hi, label in [("2016-03-01", "2019-12-31", "2016–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "vymi_pct": round(float(seg["VYMI"].iloc[-1]
                                    / seg["VYMI"].iloc[0] - 1) * 100, 1),
            "vxus_pct": round(float(seg["VXUS"].iloc[-1]
                                    / seg["VXUS"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_vxus": beta_to(seg_r["VYMI"], seg_r["VXUS"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "price_multiple": price_multiple(dist, t, monthly.index[0]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "dist_growth_pct": dist_growth(dist, t),
            "beta_vxus": beta_to(rets[t], rets["VXUS"])})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "vymi": asset_stats(monthly["VYMI"], rets["VYMI"]),
        "vxus": asset_stats(monthly["VXUS"], rets["VXUS"]),
        "vea": asset_stats(monthly["VEA"], rets["VEA"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "beta_vxus": beta,
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_vxus": round(float(rets["VYMI"].corr(rets["VXUS"])), 3),
        "corr_spy": round(float(rets["VYMI"].corr(rets["SPY"])), 3),
        "capture_up_median_pct": round(
            float(rets.loc[up, "VYMI"].median()), 2),
        "vxus_up_median_pct": round(float(rets.loc[up, "VXUS"].median()), 2),
        "capture_down_median_pct": round(
            float(rets.loc[dn, "VYMI"].median()), 2),
        "vxus_down_median_pct": round(
            float(rets.loc[dn, "VXUS"].median()), 2),
        "win_months_pct": round(
            float((rets["VYMI"] > rets["VXUS"]).mean()) * 100, 1),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_median_pct": round(float(excess36.median()), 2),
        "excess36_win_pct": round(float((excess36 > 0).mean()) * 100, 1),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "vymi_dist_yield_pct": float(meta.loc["VYMI",
                                              "dist_ttm_yield_pct"]),
        "vxus_dist_yield_pct": float(meta.loc["VXUS",
                                              "dist_ttm_yield_pct"]),
        "yield_gap_pp": round(float(meta.loc["VYMI",
                                             "dist_ttm_yield_pct"])
                              - float(meta.loc["VXUS",
                                               "dist_ttm_yield_pct"]), 2),
        "vymi_dist_growth_pct": dist_growth(dist, "VYMI"),
        "vxus_dist_growth_pct": dist_growth(dist, "VXUS"),
        "vymi_price_multiple": price_multiple(dist, "VYMI",
                                              monthly.index[0]),
        "vxus_price_multiple": price_multiple(dist, "VXUS",
                                              monthly.index[0]),
    }
    grid = [mix_stats(rets, w) for w in range(0, 101, 10)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "VYMI, VXUS, VEA, SPY ajustados + "
                           "distribuciones/precio sin ajustar",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde VYMI (2016-03), sin GFC; "
                         "yield de distribución TTM, no SEC; sin "
                         "retenciones por país ni costes en la mezcla"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "vymi": [round(float(v), 4) for v in idx["VYMI"]],
                   "vxus": [round(float(v), 4) for v in idx["VXUS"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave21.csv")
    dist, meta = load_dist21(["VYMI", "VXUS"], refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "intlyield_summary.json", out)
    write_js(ROOT / "docs" / "intlyield-data.js", "INTLYIELD_DATA", out)
    c = out["current"]
    print(f"VYMI {c['vymi']['multiple']}x CAGR {c['vymi']['cagr_pct']}% "
          f"(precio {c['vymi_price_multiple']}x, yield dist. "
          f"{c['vymi_dist_yield_pct']}%) vs VXUS {c['vxus']['multiple']}x "
          f"{c['vxus']['cagr_pct']}% (precio {c['vxus_price_multiple']}x, "
          f"yield {c['vxus_dist_yield_pct']}%) desde {c['start']}; "
          f"beta {c['beta_vxus']}, exceso 36m {c['excess36_pct']}%")


if __name__ == "__main__":
    main()
