#!/usr/bin/env python3
"""LXXXI. Mineras de oro (GDX) vs oro (GLD): apalancamiento que decae.

yfinance ajustado, bloque común desde GDX (2006-05-22), mensual sin
mes parcial. Beta/captura mensual contra GLD (ETF de oro físico con
comisión; GC=F continuo como robustez de beta), beta rodante 36
meses, ratio GDX/GLD indexado y su drawdown relativo: la «beta al
oro» amplifica el mes, pero costes de extracción, dilución, deuda y
beta bursátil se comen el múltiplo en dos décadas. SPY de contraste.
Escenario: movimiento supuesto del oro -> retorno implícito por
beta completa y rodante (aritmética, sin alfa ni costes).
Uso: risk/gold_miners.py [--refresh]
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

TICKERS = ["GDX", "GLD", "SPY"]


def beta_to(asset: pd.Series, bench: pd.Series) -> float:
    """Beta OLS mensual del activo contra el benchmark."""
    return round(float(asset.cov(bench) / bench.var()), 3)


def implied_return(beta: float, bench_move_pct: float) -> float:
    """Aritmética: beta × movimiento supuesto del benchmark."""
    return round(beta * bench_move_pct, 2)


def asset_stats(monthly_px: pd.Series, monthly_rets: pd.Series) -> dict:
    years = (monthly_px.index[-1] - monthly_px.index[0]).days / 365.25
    mult = float(monthly_px.iloc[-1] / monthly_px.iloc[0])
    dd = monthly_px / monthly_px.cummax() - 1
    return {"multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(monthly_rets.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1),
            "worst_month_pct": round(float(monthly_rets.min()), 2),
            "best_month_pct": round(float(monthly_rets.max()), 2)}


def build(prices: pd.DataFrame, meta: pd.DataFrame) -> dict:
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100
    beta = beta_to(rets["GDX"], rets["GLD"])
    roll = (rets["GDX"].rolling(36).cov(rets["GLD"])
            / rets["GLD"].rolling(36).var()).dropna()
    # robustez: beta contra futuro continuo GC=F en su bloque común
    gc = prices[["GDX", "GC=F"]].dropna().resample("ME").last().dropna()
    gc = gc[gc.index <= "2026-11-30"]
    gc_rets = gc.pct_change().dropna() * 100
    beta_gc = beta_to(gc_rets["GDX"], gc_rets["GC=F"])
    ratio = (monthly["GDX"] / monthly["GLD"])
    ratio = ratio / ratio.iloc[0]
    rel_dd = ratio / ratio.cummax() - 1
    up, dn = rets["GLD"] > 0, rets["GLD"] < 0

    eras = []
    for lo, hi, label in [("2006-05-01", "2009-12-31", "2006–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "gdx_pct": round(float(seg["GDX"].iloc[-1]
                                   / seg["GDX"].iloc[0] - 1) * 100, 1),
            "gld_pct": round(float(seg["GLD"].iloc[-1]
                                   / seg["GLD"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_gld": beta_to(seg_r["GDX"], seg_r["GLD"])})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "gdx": asset_stats(monthly["GDX"], rets["GDX"]),
        "gld": asset_stats(monthly["GLD"], rets["GLD"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "beta_gld": beta, "beta_gc": beta_gc,
        "beta_roll36": round(float(roll.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll.median()), 3),
        "beta_roll36_min": round(float(roll.min()), 3),
        "beta_roll36_max": round(float(roll.max()), 3),
        "corr_gld": round(float(rets["GDX"].corr(rets["GLD"])), 3),
        "corr_spy": round(float(rets["GDX"].corr(rets["SPY"])), 3),
        "capture_up_median_pct": round(float(rets.loc[up, "GDX"].median()), 2),
        "gld_up_median_pct": round(float(rets.loc[up, "GLD"].median()), 2),
        "capture_down_median_pct": round(
            float(rets.loc[dn, "GDX"].median()), 2),
        "gld_down_median_pct": round(float(rets.loc[dn, "GLD"].median()), 2),
        "win_months_pct": round(
            float((rets["GDX"] > rets["GLD"]).mean()) * 100, 1),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ratio_rel_dd_pct": round(float(rel_dd.min()) * 100, 1),
        "gdx_dist_yield_pct": float(meta.loc["GDX", "dist_ttm_yield_pct"]),
    }
    grid = [{"gold_move_pct": mv,
             "gdx_implied_beta_pct": implied_return(beta, mv),
             "gdx_implied_roll_pct": implied_return(
                 cur["beta_roll36"], mv)}
            for mv in range(-20, 25, 5)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE + "; distribuciones GDX yfinance",
                 "cutoff": cur["asof"],
                 "note": "GLD es oro físico con comisión, no spot; "
                         "GC=F continuo con roll; beta mensual OLS; "
                         "escenario sin alfa, costes ni impuestos"},
        "current": cur, "eras": eras, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "gdx": [round(float(v), 4) for v in idx["GDX"]],
                   "gld": [round(float(v), 4) for v in idx["GLD"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS + ["GC=F"], refresh=args.refresh,
                  cache_name="cache_wave19.csv")
    _, meta = load_dist19(["GDX"], refresh=args.refresh)
    out = build(prices, meta)
    write_json(ROOT / "outputs" / "goldminers_summary.json", out)
    write_js(ROOT / "docs" / "goldminers-data.js", "GOLDMINERS_DATA", out)
    c = out["current"]
    print(f"GDX {c['gdx']['multiple']}x CAGR {c['gdx']['cagr_pct']}% vs "
          f"GLD {c['gld']['multiple']}x {c['gld']['cagr_pct']}% desde "
          f"{c['start']}; beta {c['beta_gld']} (rodante "
          f"{c['beta_roll36']}); ratio {c['ratio_end']} relDD "
          f"{c['ratio_rel_dd_pct']}%")


if __name__ == "__main__":
    main()
