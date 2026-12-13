#!/usr/bin/env python3
"""LXXVII. High yield (HYG) vs investment grade (LQD), descompuesto.

yfinance ajustado bloque común desde HYG (2007-04-11), mensual sin
mes parcial. Descomposición proxy etiquetada con precio sin ajustar
+ distribuciones mensuales: retorno mensual ≈ precio + distribución
del mes / cierre previo sin ajustar (carry realizado); medias
anualizadas. No es yield to maturity ni separa defaults/roll.
Ajuste por duración como proxy empírico: beta mensual a IEF
(Tesoro 7–10a); exceso ajustado = (HYG−LQD) − (β_HYG−β_LQD)×IEF.
Beta realizada ≠ duración: se declara. Spreads OAS ICE BofA al
corte (FRED; historia descargable solo desde 2023-12, declarado).
Escenario: movimiento supuesto de IEF -> implícito por beta.
Uso: risk/high_yield_vs_ig.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave18 import load_dist18
from common.fred_wave18 import load_fred18, SOURCE as FRED_SOURCE

TICKERS = ["HYG", "LQD", "IEF", "SPY"]


def beta_to(asset_rets: pd.Series, factor_rets: pd.Series) -> float:
    both = pd.DataFrame({"a": asset_rets, "f": factor_rets}).dropna()
    return round(float(np.cov(both["a"], both["f"])[0, 1]
                       / np.var(both["f"], ddof=1)), 3)


def implied_return(beta: float, ief_move_pct: float) -> float:
    """Aritmética: beta a IEF × movimiento supuesto (sin carry)."""
    return round(beta * ief_move_pct, 2)


def asset_stats(monthly_px: pd.Series, monthly_rets: pd.Series) -> dict:
    years = (monthly_px.index[-1] - monthly_px.index[0]).days / 365.25
    mult = float(monthly_px.iloc[-1] / monthly_px.iloc[0])
    dd = monthly_px / monthly_px.cummax() - 1
    return {"multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(monthly_rets.std()
                                   * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1),
            "worst_month_pct": round(float(monthly_rets.min()), 2),
            "best_month_pct": round(float(monthly_rets.max()), 2)}


def decomposition(dist: pd.DataFrame, ticker: str,
                    index: pd.DatetimeIndex) -> dict:
    """Carry realizado vs precio, mensual -> media anualizada (proxy)."""
    close = dist[f"{ticker}_close_unadj"].reindex(index)
    div = dist[f"{ticker}_dist"].reindex(index).fillna(0)
    price_ret = close.pct_change() * 100
    carry = div / close.shift(1) * 100
    both = pd.DataFrame({"p": price_ret, "c": carry}).dropna()
    return {"carry_ann_pct": round(float(both["c"].mean()) * 12, 2),
            "price_ann_pct": round(float(both["p"].mean()) * 12, 2),
            "total_approx_ann_pct": round(
                float((both["p"] + both["c"]).mean()) * 12, 2),
            "months": int(len(both))}


def build(prices: pd.DataFrame, dist: pd.DataFrame,
          meta: pd.DataFrame, fred: pd.DataFrame) -> dict:
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]  # sin mes parcial
    rets = monthly.pct_change().dropna() * 100
    betas = {t: beta_to(rets[t], rets["IEF"]) for t in ("HYG", "LQD")}
    excess = rets["HYG"] - rets["LQD"]
    adj_excess = excess - (betas["HYG"] - betas["LQD"]) * rets["IEF"]
    hy_oas = fred["BAMLH0A0HYM2"].dropna()
    ig_oas = fred["BAMLC0A0CM"].dropna()

    eras = []
    for lo, hi, label in [("2007-04-01", "2009-12-31", "2007–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg = monthly[lo:hi]
        eras.append({
            "era": label,
            "hyg_pct": round(float(seg["HYG"].iloc[-1]
                                   / seg["HYG"].iloc[0] - 1) * 100, 1),
            "lqd_pct": round(float(seg["LQD"].iloc[-1]
                                   / seg["LQD"].iloc[0] - 1) * 100, 1),
            "ief_pct": round(float(seg["IEF"].iloc[-1]
                                   / seg["IEF"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "hyg": {**asset_stats(monthly["HYG"], rets["HYG"]),
                "beta_ief": betas["HYG"],
                "corr_spy": round(float(rets["HYG"].corr(rets["SPY"])), 3),
                "dist_yield_pct": float(
                    meta.loc["HYG", "dist_ttm_yield_pct"]),
                **decomposition(dist, "HYG", monthly.index)},
        "lqd": {**asset_stats(monthly["LQD"], rets["LQD"]),
                "beta_ief": betas["LQD"],
                "corr_spy": round(float(rets["LQD"].corr(rets["SPY"])), 3),
                "dist_yield_pct": float(
                    meta.loc["LQD", "dist_ttm_yield_pct"]),
                **decomposition(dist, "LQD", monthly.index)},
        "ief": asset_stats(monthly["IEF"], rets["IEF"]),
        "excess_ann_pct": round(float(excess.mean()) * 12, 2),
        "adj_excess_ann_pct": round(float(adj_excess.mean()) * 12, 2),
        "excess_vol_ann_pct": round(
            float(excess.std() * np.sqrt(12)), 2),
        "corr_hyg_lqd": round(float(rets["HYG"].corr(rets["LQD"])), 3),
        "hy_oas_pct": round(float(hy_oas.iloc[-1]), 2),
        "ig_oas_pct": round(float(ig_oas.iloc[-1]), 2),
        "oas_asof": str(hy_oas.index[-1].date()),
        "oas_history_start": str(hy_oas.index[0].date()),
    }
    grid = [{"ief_move_pct": v,
             "hyg_implied_pct": implied_return(betas["HYG"], v),
             "lqd_implied_pct": implied_return(betas["LQD"], v)}
            for v in (-10, -5, -2, 0, 2, 5, 10)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE + "; distribuciones/precio sin "
                                   "ajustar yfinance; OAS " + FRED_SOURCE,
                 "cutoff": cur["asof"],
                 "note": "descomposición carry/precio = proxy con "
                         "distribuciones mensuales; ajuste por "
                         "duración = beta empírica a IEF, no duración "
                         "publicada; OAS descargable solo desde "
                         "2023-12 en FRED sin clave"},
        "current": cur, "eras": eras, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "hyg": [round(float(v), 4) for v in idx["HYG"]],
                   "lqd": [round(float(v), 4) for v in idx["LQD"]],
                   "ief": [round(float(v), 4) for v in idx["IEF"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave18.csv")
    dist, meta = load_dist18(["HYG", "LQD", "IEF"],
                             refresh=args.refresh)
    fred = load_fred18(["BAMLH0A0HYM2", "BAMLC0A0CM"],
                       refresh=args.refresh)
    out = build(prices, dist, meta, fred)
    write_json(ROOT / "outputs" / "highyield_summary.json", out)
    write_js(ROOT / "docs" / "highyield-data.js", "HIGHYIELD_DATA", out)
    c = out["current"]
    print(f"HYG CAGR {c['hyg']['cagr_pct']}% (carry "
          f"{c['hyg']['carry_ann_pct']}%, precio "
          f"{c['hyg']['price_ann_pct']}%) vs LQD "
          f"{c['lqd']['cagr_pct']}% (carry {c['lqd']['carry_ann_pct']}%, "
          f"precio {c['lqd']['price_ann_pct']}%); exceso ajustado "
          f"{c['adj_excess_ann_pct']}% anual; OAS HY {c['hy_oas_pct']}% "
          f"IG {c['ig_oas_pct']}% ({c['oas_asof']})")


if __name__ == "__main__":
    main()
