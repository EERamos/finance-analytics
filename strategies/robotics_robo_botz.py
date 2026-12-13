#!/usr/bin/env python3
"""CXXI. Robótica ROBO vs BOTZ (IGV/QQQ contraste).

yfinance ajustado ROBO/BOTZ/IGV/QQQ/SPY, bloque común desde BOTZ
(2016-09), mensual sin mes parcial; ROBO (desde 2013-10) y ROBT
(desde 2018-03) en su propio bloque, sin truncar el común. Nube
SKYY/WCLD ya fue la CXVI y ciberseguridad CIBR/HACK la CXI con
software IGV de contraste; aquí la pregunta es si «robótica» es
un factor propio o software/Nasdaq (IGV/QQQ) con beta y otro
envoltorio, y si el veterano global (ROBO) bate al índice de
automatización (BOTZ): corr. ROBO-BOTZ, contra IGV/QQQ, beta y
captura contra SPY, exceso rodante 36 meses y yield de
distribución TTM. IRBO no existe en Yahoo (404, verificado
2026-12-13): no se finge, ROBT hace de tercer envoltorio.
Mezcla ROBO/BOTZ rebalanceada mensual sin costes como escenario.
Yield TTM, no SEC.
Uso: strategies/robotics_robo_botz.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave27 import load_dist27

TICKERS = ["ROBO", "BOTZ", "ROBT", "IGV", "QQQ", "SPY"]
COMMON = ["ROBO", "BOTZ", "IGV", "QQQ", "SPY"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_robo_pct: float) -> dict:
    """Mezcla ROBO/BOTZ rebalanceada mensual, sin costes."""
    w = weight_robo_pct / 100
    mix = w * rets_pct["ROBO"] + (1 - w) * rets_pct["BOTZ"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_robo_pct": weight_robo_pct,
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


def own_block(prices: pd.DataFrame, ticker: str):
    m = prices[ticker].dropna().resample("ME").last().dropna()
    m = m[m.index <= "2026-11-30"]
    return m, m.pct_change().dropna() * 100


def build(prices: pd.DataFrame, dist: pd.DataFrame,
          meta: pd.DataFrame) -> dict:
    px = prices[COMMON].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100
    robo_m, robo_r = own_block(prices, "ROBO")
    robt_m, robt_r = own_block(prices, "ROBT")

    excess36 = ((monthly["ROBO"] / monthly["ROBO"].shift(36))
                / (monthly["BOTZ"] / monthly["BOTZ"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["ROBO"] / monthly["BOTZ"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["ROBO"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    eras = []
    for lo, hi, label in [("2016-10-01", "2019-12-31", "2016–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "robo_pct": round(float(seg["ROBO"].iloc[-1]
                                    / seg["ROBO"].iloc[0] - 1) * 100, 1),
            "botz_pct": round(float(seg["BOTZ"].iloc[-1]
                                    / seg["BOTZ"].iloc[0] - 1) * 100, 1),
            "qqq_pct": round(float(seg["QQQ"].iloc[-1]
                                   / seg["QQQ"].iloc[0] - 1) * 100, 1),
            "beta_robo_spy": beta_to(seg_r["ROBO"], seg_r["SPY"]),
            "beta_botz_spy": beta_to(seg_r["BOTZ"], seg_r["SPY"])})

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
        "robo": asset_stats(monthly["ROBO"], rets["ROBO"]),
        "botz": asset_stats(monthly["BOTZ"], rets["BOTZ"]),
        "igv": asset_stats(monthly["IGV"], rets["IGV"]),
        "qqq": asset_stats(monthly["QQQ"], rets["QQQ"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "robo_own": asset_stats(robo_m, robo_r),
        "robo_own_start": str(prices["ROBO"].dropna().index[0].date()),
        "robt": asset_stats(robt_m, robt_r),
        "robt_start": str(prices["ROBT"].dropna().index[0].date()),
        "beta_robo_spy": beta_to(rets["ROBO"], rets["SPY"]),
        "beta_botz_spy": beta_to(rets["BOTZ"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_robo_botz": round(float(rets["ROBO"].corr(
            rets["BOTZ"])), 3),
        "corr_robo_igv": round(float(rets["ROBO"].corr(rets["IGV"])), 3),
        "corr_robo_qqq": round(float(rets["ROBO"].corr(rets["QQQ"])), 3),
        "corr_botz_igv": round(float(rets["BOTZ"].corr(rets["IGV"])), 3),
        "corr_botz_qqq": round(float(rets["BOTZ"].corr(rets["QQQ"])), 3),
        "robo_capture": capture(rets["ROBO"], rets["SPY"]),
        "botz_capture": capture(rets["BOTZ"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "robo_dist_yield_pct": float(meta.loc["ROBO",
                                              "dist_ttm_yield_pct"]),
        "botz_dist_yield_pct": float(meta.loc["BOTZ",
                                              "dist_ttm_yield_pct"]),
        "robt_dist_yield_pct": float(meta.loc["ROBT",
                                              "dist_ttm_yield_pct"]),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "ROBO, BOTZ, IGV, QQQ, SPY ajustado "
                           "mensual; ROBO propio desde 2013-10 y "
                           "ROBT desde 2018-03",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde BOTZ (2016-09), sin "
                         "GFC ni dot-com; nube ya en CXVI y "
                         "ciberseguridad en CXI, software IGV "
                         "contraste; IRBO no existe en Yahoo "
                         "(404), ROBT tercer envoltorio; mezcla "
                         "sin costes ni impuestos; yield TTM, "
                         "no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "robo": [round(float(v), 4) for v in idx["ROBO"]],
                   "botz": [round(float(v), 4) for v in idx["BOTZ"]],
                   "qqq": [round(float(v), 4) for v in idx["QQQ"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave27.csv")
    dist, meta = load_dist27(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "robotics_summary.json", out)
    write_js(ROOT / "docs" / "robotics-data.js", "ROBOTICS_DATA", out)
    c = out["current"]
    print(f"ROBO {c['robo']['multiple']}x CAGR {c['robo']['cagr_pct']}% "
          f"vol {c['robo']['vol_pct']}% vs BOTZ {c['botz']['multiple']}x "
          f"{c['botz']['cagr_pct']}% vs QQQ {c['qqq']['multiple']}x "
          f"{c['qqq']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; corr. ROBO-BOTZ {c['corr_robo_botz']}, "
          f"con IGV {c['corr_robo_igv']}, betas "
          f"{c['beta_robo_spy']}/{c['beta_botz_spy']}; ROBO propio "
          f"{c['robo_own']['cagr_pct']}% CAGR desde "
          f"{c['robo_own_start']}, ROBT {c['robt']['cagr_pct']}%")


if __name__ == "__main__":
    main()
