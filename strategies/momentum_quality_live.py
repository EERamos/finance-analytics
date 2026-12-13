#!/usr/bin/env python3
"""XCVII. Momentum MTUM contra calidad QUAL en vivo.

yfinance ajustado MTUM/QUAL/SPY/USMV/VLUE, bloque común desde
QUAL (2013-07), mensual sin mes parcial. Factores proxy ya se
cubrieron en la sección XXIV, momentum sectorial en la XVI y
SCHD/calidad-dividendo en la LXXXII; aquí los dos ETF factoriales
de iShares frente a frente: ¿se complementan o es la misma beta
con distinto nombre? Retorno, beta a SPY, captura alcista/bajista
mensual, exceso rodante 36 meses, eras y mezcla MTUM/QUAL
rebalanceada mensual sin costes. USMV/VLUE solo como contraste de
activos. Yield de distribución TTM, no SEC. Escenario: peso de
MTUM en la mezcla histórica etiquetada.
Uso: strategies/momentum_quality_live.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave22 import load_dist22

TICKERS = ["MTUM", "QUAL", "SPY", "USMV", "VLUE"]


def beta_to(asset_pct: pd.Series, bench_pct: pd.Series) -> float:
    """Beta OLS mensual contra el benchmark."""
    return round(float(asset_pct.cov(bench_pct) / bench_pct.var()), 3)


def mix_stats(rets_pct: pd.DataFrame, weight_mtum_pct: float) -> dict:
    """Mezcla MTUM/QUAL rebalanceada mensual, sin costes."""
    w = weight_mtum_pct / 100
    mix = w * rets_pct["MTUM"] + (1 - w) * rets_pct["QUAL"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_mtum_pct": weight_mtum_pct,
            "multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(mix.std() * np.sqrt(12)), 2),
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


def build(prices: pd.DataFrame, meta: pd.DataFrame) -> dict:
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100

    up = rets[rets["SPY"] > 0]
    down = rets[rets["SPY"] < 0]
    def capture(t):
        return {"up_capture": round(float(up[t].mean()
                                          / up["SPY"].mean()), 3),
                "down_capture": round(float(down[t].mean()
                                            / down["SPY"].mean()), 3)}
    excess36 = ((monthly["MTUM"] / monthly["MTUM"].shift(36))
                / (monthly["QUAL"] / monthly["QUAL"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["MTUM"] / monthly["QUAL"]
    ratio = ratio / ratio.iloc[0]

    eras = []
    for lo, hi, label in [("2013-08-01", "2019-12-31", "2013–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_px = rets[lo:hi], monthly[lo:hi]
        eras.append({
            "era": label,
            "mtum_pct": round(float(seg_px["MTUM"].iloc[-1]
                                    / seg_px["MTUM"].iloc[0] - 1)
                              * 100, 1),
            "qual_pct": round(float(seg_px["QUAL"].iloc[-1]
                                    / seg_px["QUAL"].iloc[0] - 1)
                              * 100, 1),
            "spy_pct": round(float(seg_px["SPY"].iloc[-1]
                                   / seg_px["SPY"].iloc[0] - 1)
                             * 100, 1),
            "corr_mtum_qual": round(float(
                seg["MTUM"].corr(seg["QUAL"])), 3)})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
            **capture(t),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"])})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "mtum": asset_stats(monthly["MTUM"], rets["MTUM"]),
        "qual": asset_stats(monthly["QUAL"], rets["QUAL"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "corr_mtum_qual": round(float(
            rets["MTUM"].corr(rets["QUAL"])), 3),
        "beta_mtum_spy": beta_to(rets["MTUM"], rets["SPY"]),
        "beta_qual_spy": beta_to(rets["QUAL"], rets["SPY"]),
        "mtum_capture": capture("MTUM"),
        "qual_capture": capture("QUAL"),
        "win_months_pct": round(float(
            (rets["MTUM"] > rets["QUAL"]).mean()) * 100, 1),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_median_pct": round(float(excess36.median()), 2),
        "excess36_win_pct": round(float((excess36 > 0).mean())
                                  * 100, 1),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "mtum_dist_yield_pct": float(meta.loc["MTUM",
                                              "dist_ttm_yield_pct"]),
        "qual_dist_yield_pct": float(meta.loc["QUAL",
                                              "dist_ttm_yield_pct"]),
        "spy_dist_yield_pct": float(meta.loc["SPY",
                                             "dist_ttm_yield_pct"]),
    }
    grid = [mix_stats(rets, w) for w in range(0, 101, 10)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "MTUM, QUAL, SPY, USMV, VLUE",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde QUAL (2013-07), sin GFC; "
                         "ETF factoriales con reglas de índice "
                         "cambiantes, no factores académicos "
                         "long-short; mezcla histórica sin costes "
                         "ni impuestos; yield de distribución TTM, "
                         "no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "mtum": [round(float(v), 4) for v in idx["MTUM"]],
                   "qual": [round(float(v), 4) for v in idx["QUAL"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave22.csv")
    _, meta = load_dist22(TICKERS, refresh=args.refresh)
    out = build(prices, meta)
    write_json(ROOT / "outputs" / "momqual_summary.json", out)
    write_js(ROOT / "docs" / "momqual-data.js", "MOMQUAL_DATA", out)
    c = out["current"]
    print(f"MTUM {c['mtum']['multiple']}x CAGR {c['mtum']['cagr_pct']}% "
          f"vs QUAL {c['qual']['multiple']}x {c['qual']['cagr_pct']}% "
          f"vs SPY {c['spy']['multiple']}x {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; corr MTUM-QUAL {c['corr_mtum_qual']}, "
          f"exceso 36m {c['excess36_pct']}%, yield dist. MTUM "
          f"{c['mtum_dist_yield_pct']}% QUAL "
          f"{c['qual_dist_yield_pct']}%")


if __name__ == "__main__":
    main()
