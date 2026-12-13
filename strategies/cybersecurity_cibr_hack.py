#!/usr/bin/env python3
"""CXI. Ciberseguridad CIBR vs HACK (IGV/QQQ contraste).

yfinance ajustado CIBR/HACK/IGV/QQQ/SPY, bloque común desde
CIBR (2015-07), mensual sin mes parcial; BUG (desde 2019-11)
solo como contraste en su propio bloque, sin truncar el común.
SMH/SOXX ya fueron semiconductores en la sección CVI y el
momentum sectorial en la XVI; aquí la pregunta es si el nicho
«ciberseguridad» es un factor propio o software (IGV) con beta
de QQQ y otro nombre: corr. CIBR-HACK, contra IGV/QQQ, beta y
captura contra SPY, exceso rodante 36 meses CIBR/HACK, eras y
yield de distribución TTM. Mezcla CIBR/HACK rebalanceada
mensual sin costes como escenario. Yield TTM, no SEC.
Uso: strategies/cybersecurity_cibr_hack.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave25 import load_dist25

TICKERS = ["CIBR", "HACK", "BUG", "IGV", "QQQ", "SPY"]
COMMON = ["CIBR", "HACK", "IGV", "QQQ", "SPY"]


def beta_to(asset_pct: pd.Series, bench_pct: pd.Series) -> float:
    """Beta OLS mensual contra el benchmark."""
    return round(float(asset_pct.cov(bench_pct) / bench_pct.var()), 3)


def capture(asset_pct: pd.Series, bench_pct: pd.Series) -> dict:
    """Captura = media del activo / media de SPY en meses SPY
    positivos (subida) y negativos (bajada)."""
    up, dn = bench_pct > 0, bench_pct < 0
    return {"up_capture": round(float(asset_pct[up].mean()
                                      / bench_pct[up].mean()), 3),
            "down_capture": round(float(asset_pct[dn].mean()
                                        / bench_pct[dn].mean()), 3)}


def mix_stats(rets_pct: pd.DataFrame, weight_cibr_pct: float) -> dict:
    """Mezcla CIBR/HACK rebalanceada mensual, sin costes."""
    w = weight_cibr_pct / 100
    mix = w * rets_pct["CIBR"] + (1 - w) * rets_pct["HACK"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_cibr_pct": weight_cibr_pct,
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


def build(prices: pd.DataFrame, dist: pd.DataFrame,
          meta: pd.DataFrame) -> dict:
    px = prices[COMMON].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100
    # BUG en su propio bloque (desde 2019-11), sin truncar el común
    bug_m = prices["BUG"].dropna().resample("ME").last().dropna()
    bug_m = bug_m[bug_m.index <= "2026-11-30"]
    bug_r = bug_m.pct_change().dropna() * 100

    excess36 = ((monthly["CIBR"] / monthly["CIBR"].shift(36))
                / (monthly["HACK"] / monthly["HACK"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["CIBR"] / monthly["HACK"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["CIBR"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    eras = []
    for lo, hi, label in [("2015-08-01", "2019-12-31", "2015–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "cibr_pct": round(float(seg["CIBR"].iloc[-1]
                                    / seg["CIBR"].iloc[0] - 1) * 100, 1),
            "hack_pct": round(float(seg["HACK"].iloc[-1]
                                    / seg["HACK"].iloc[0] - 1) * 100, 1),
            "qqq_pct": round(float(seg["QQQ"].iloc[-1]
                                   / seg["QQQ"].iloc[0] - 1) * 100, 1),
            "beta_cibr_spy": beta_to(seg_r["CIBR"], seg_r["SPY"]),
            "beta_hack_spy": beta_to(seg_r["HACK"], seg_r["SPY"])})

    assets = []
    for t in COMMON:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
            **capture(rets[t], rets["SPY"]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"])})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "cibr": asset_stats(monthly["CIBR"], rets["CIBR"]),
        "hack": asset_stats(monthly["HACK"], rets["HACK"]),
        "igv": asset_stats(monthly["IGV"], rets["IGV"]),
        "qqq": asset_stats(monthly["QQQ"], rets["QQQ"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "bug": asset_stats(bug_m, bug_r),
        "bug_start": str(prices["BUG"].dropna().index[0].date()),
        "beta_cibr_spy": beta_to(rets["CIBR"], rets["SPY"]),
        "beta_hack_spy": beta_to(rets["HACK"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_cibr_hack": round(float(rets["CIBR"].corr(
            rets["HACK"])), 3),
        "corr_cibr_igv": round(float(rets["CIBR"].corr(rets["IGV"])), 3),
        "corr_cibr_qqq": round(float(rets["CIBR"].corr(rets["QQQ"])), 3),
        "corr_hack_igv": round(float(rets["HACK"].corr(rets["IGV"])), 3),
        "cibr_capture": capture(rets["CIBR"], rets["SPY"]),
        "hack_capture": capture(rets["HACK"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "cibr_dist_yield_pct": float(meta.loc["CIBR",
                                              "dist_ttm_yield_pct"]),
        "hack_dist_yield_pct": float(meta.loc["HACK",
                                              "dist_ttm_yield_pct"]),
        "bug_dist_yield_pct": float(meta.loc["BUG",
                                             "dist_ttm_yield_pct"]),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "CIBR, HACK, IGV, QQQ, SPY ajustado "
                           "mensual; BUG bloque propio desde 2019-11",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde CIBR (2015-07), sin "
                         "GFC ni dot-com; mezcla sin costes ni "
                         "impuestos; yield TTM, no SEC; BUG no "
                         "trunca el bloque común"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "cibr": [round(float(v), 4) for v in idx["CIBR"]],
                   "hack": [round(float(v), 4) for v in idx["HACK"]],
                   "qqq": [round(float(v), 4) for v in idx["QQQ"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave25.csv")
    dist, meta = load_dist25(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "cybersecurity_summary.json", out)
    write_js(ROOT / "docs" / "cybersecurity-data.js",
             "CYBERSECURITY_DATA", out)
    c = out["current"]
    print(f"CIBR {c['cibr']['multiple']}x CAGR {c['cibr']['cagr_pct']}% "
          f"vol {c['cibr']['vol_pct']}% vs HACK {c['hack']['multiple']}x "
          f"{c['hack']['cagr_pct']}% vs QQQ {c['qqq']['multiple']}x "
          f"{c['qqq']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; corr. CIBR-HACK {c['corr_cibr_hack']}, "
          f"con IGV {c['corr_cibr_igv']}, betas "
          f"{c['beta_cibr_spy']}/{c['beta_hack_spy']}, captura CIBR "
          f"{c['cibr_capture']['up_capture']}/"
          f"{c['cibr_capture']['down_capture']}; BUG propio "
          f"{c['bug']['cagr_pct']}% CAGR")


if __name__ == "__main__":
    main()
