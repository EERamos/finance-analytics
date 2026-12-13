#!/usr/bin/env python3
"""CII. Baja volatilidad USMV vs SPLV en vivo: ¿entrega lo prometido?

yfinance ajustado USMV/SPLV/SPY, bloque común desde USMV
(2011-10), mensual sin mes parcial. USMV apareció solo como
contraste en la sección XCVII y el vol targeting (modelo de
peso) en la XIII; aquí los dos ETF low-vol frente a frente:
USMV (optimizador de mínima varianza con restricciones) contra
SPLV (los 100 valores menos volátiles del S&P 500, equiponderado
con sesgo sectorial). ¿Menos vol y menos drawdown que SPY, y a
qué coste en CAGR y captura alcista? Beta a SPY, captura
subida/bajada, peor decil de meses de SPY, exceso rodante 36
meses, eras y mezcla USMV/SPLV rebalanceada mensual sin costes.
Yield de distribución TTM, no SEC. Escenario: peso de USMV en
la mezcla histórica etiquetada.
Uso: strategies/low_vol_live.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave23 import load_dist23

TICKERS = ["USMV", "SPLV", "SPY"]


def beta_to(asset_pct: pd.Series, bench_pct: pd.Series) -> float:
    """Beta OLS mensual contra el benchmark."""
    return round(float(asset_pct.cov(bench_pct) / bench_pct.var()), 3)


def mix_stats(rets_pct: pd.DataFrame, weight_usmv_pct: float) -> dict:
    """Mezcla USMV/SPLV rebalanceada mensual, sin costes."""
    w = weight_usmv_pct / 100
    mix = w * rets_pct["USMV"] + (1 - w) * rets_pct["SPLV"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_usmv_pct": weight_usmv_pct,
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
    worst_decile = rets[rets["SPY"] <= rets["SPY"].quantile(0.1)]
    excess36 = ((monthly["USMV"] / monthly["USMV"].shift(36))
                / (monthly["SPY"] / monthly["SPY"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["USMV"] / monthly["SPY"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["USMV"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()
    roll_vol_ratio = (rets["USMV"].rolling(36).std()
                      / rets["SPY"].rolling(36).std()).dropna()

    eras = []
    for lo, hi, label in [("2011-11-01", "2019-12-31", "2011–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_px = rets[lo:hi], monthly[lo:hi]
        eras.append({
            "era": label,
            "usmv_pct": round(float(seg_px["USMV"].iloc[-1]
                                    / seg_px["USMV"].iloc[0] - 1)
                              * 100, 1),
            "splv_pct": round(float(seg_px["SPLV"].iloc[-1]
                                    / seg_px["SPLV"].iloc[0] - 1)
                              * 100, 1),
            "spy_pct": round(float(seg_px["SPY"].iloc[-1]
                                   / seg_px["SPY"].iloc[0] - 1)
                             * 100, 1),
            "beta_usmv_spy": beta_to(seg["USMV"], seg["SPY"]),
            "beta_splv_spy": beta_to(seg["SPLV"], seg["SPY"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
            **capture(t),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"])})

    spy_stats = asset_stats(monthly["SPY"], rets["SPY"])
    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "usmv": asset_stats(monthly["USMV"], rets["USMV"]),
        "splv": asset_stats(monthly["SPLV"], rets["SPLV"]),
        "spy": spy_stats,
        "vol_ratio_usmv": round(float(
            rets["USMV"].std() / rets["SPY"].std()), 3),
        "vol_ratio_splv": round(float(
            rets["SPLV"].std() / rets["SPY"].std()), 3),
        "beta_usmv_spy": beta_to(rets["USMV"], rets["SPY"]),
        "beta_splv_spy": beta_to(rets["SPLV"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "vol_ratio_roll36": round(float(roll_vol_ratio.iloc[-1]), 3),
        "corr_usmv_splv": round(float(
            rets["USMV"].corr(rets["SPLV"])), 3),
        "corr_usmv_spy": round(float(rets["USMV"].corr(rets["SPY"])), 3),
        "usmv_capture": capture("USMV"),
        "splv_capture": capture("SPLV"),
        "worst_decile_months": int(len(worst_decile)),
        "worst_decile_spy_median_pct": round(float(
            worst_decile["SPY"].median()), 2),
        "worst_decile_usmv_median_pct": round(float(
            worst_decile["USMV"].median()), 2),
        "worst_decile_splv_median_pct": round(float(
            worst_decile["SPLV"].median()), 2),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "usmv_dist_yield_pct": float(meta.loc["USMV",
                                              "dist_ttm_yield_pct"]),
        "splv_dist_yield_pct": float(meta.loc["SPLV",
                                              "dist_ttm_yield_pct"]),
        "spy_dist_yield_pct": float(meta.loc["SPY",
                                             "dist_ttm_yield_pct"]),
    }
    grid = [mix_stats(rets, w)
            for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "USMV, SPLV, SPY ajustado mensual",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde USMV (2011-10), sin GFC; "
                         "captura = media en meses SPY >0 y <0; "
                         "mezcla histórica sin costes ni impuestos; "
                         "yield de distribución TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "usmv": [round(float(v), 4) for v in idx["USMV"]],
                   "splv": [round(float(v), 4) for v in idx["SPLV"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave23.csv")
    _, meta = load_dist23(TICKERS, refresh=args.refresh)
    out = build(prices, meta)
    write_json(ROOT / "outputs" / "lowvol_summary.json", out)
    write_js(ROOT / "docs" / "lowvol-data.js", "LOWVOL_DATA", out)
    c = out["current"]
    print(f"USMV {c['usmv']['multiple']}x CAGR {c['usmv']['cagr_pct']}% "
          f"vol {c['usmv']['vol_pct']}% DD {c['usmv']['max_dd_monthly_pct']}% "
          f"vs SPLV {c['splv']['multiple']}x {c['splv']['cagr_pct']}% "
          f"vol {c['splv']['vol_pct']}% DD {c['splv']['max_dd_monthly_pct']}% "
          f"vs SPY {c['spy']['multiple']}x {c['spy']['cagr_pct']}% "
          f"vol {c['spy']['vol_pct']}% DD {c['spy']['max_dd_monthly_pct']}% "
          f"desde {c['start']}; betas {c['beta_usmv_spy']}/"
          f"{c['beta_splv_spy']}, captura USMV "
          f"{c['usmv_capture']['up_capture']}/"
          f"{c['usmv_capture']['down_capture']}")


if __name__ == "__main__":
    main()
