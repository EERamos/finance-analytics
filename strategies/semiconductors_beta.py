#!/usr/bin/env python3
"""CVI. Semiconductores SMH vs SOXX y las piezas de SOXL.

yfinance ajustado SMH/SOXX/SOXL/SPY. SMH ya fue proxy de señal y
de decay hipotético 3x (secciones I-V) y SOXL se estudió como
estrategia/Kelly/vol targeting; aquí la pregunta es otra: ¿SMH y
SOXX son el mismo activo con distinto nombre (beta, captura,
correlación, exceso rodante) y cuánto de SOXL explica 3x el índice
que sigue? SOXX sigue el ICE Semiconductor Index y SOXL busca 3x
diario de ese mismo índice; SMH sigue otro índice (MVIS US Listed
Semiconductor 25). Bloque mensual común SMH/SOXX/SPY desde SOXX
(2001-07, con cola dotcom y GFC), sin mes parcial. Regresión
diaria descriptiva SOXL ~ SOXX y SOXL ~ SMH desde 2010-03: beta
(¿3?), alfa diaria en pb, R2 y error de seguimiento diario.
Escenario: movimiento diario supuesto de SOXX -> SOXL implícito
por la regresión (alfa + beta x movimiento; aritmética, sin
costes). Yield de distribución TTM, no SEC.
Uso: strategies/semiconductors_beta.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave24 import load_dist24

TICKERS = ["SMH", "SOXX", "SOXL", "SPY"]


def beta_to(asset_pct: pd.Series, bench_pct: pd.Series) -> float:
    """Beta OLS contra el benchmark (misma frecuencia)."""
    return round(float(asset_pct.cov(bench_pct) / bench_pct.var()), 3)


def capture(asset_pct: pd.Series, bench_pct: pd.Series) -> dict:
    """Captura = media del activo / media del benchmark en meses
    del benchmark positivos (subida) y negativos (bajada)."""
    up, dn = bench_pct > 0, bench_pct < 0
    return {"up_capture": round(float(asset_pct[up].mean()
                                      / bench_pct[up].mean()), 3),
            "down_capture": round(float(asset_pct[dn].mean()
                                        / bench_pct[dn].mean()), 3)}


def ols_daily(y_pct: pd.Series, x_pct: pd.Series) -> dict:
    """y = alfa + beta*x diario (%); alfa en pb/día, R2 y residuo."""
    df = pd.DataFrame({"y": y_pct, "x": x_pct}).dropna()
    beta = float(df["y"].cov(df["x"]) / df["x"].var())
    alpha = float(df["y"].mean() - beta * df["x"].mean())
    resid = df["y"] - (alpha + beta * df["x"])
    return {"days": int(len(df)), "beta": round(beta, 3),
            "alpha_bp_day": round(alpha * 100, 2),
            "r2": round(float(df["y"].corr(df["x"]) ** 2), 3),
            "resid_std_pct": round(float(resid.std()), 3),
            "corr": round(float(df["y"].corr(df["x"])), 3)}


def implied_soxl(alpha_bp_day: float, beta: float,
                 soxx_move_pct: float) -> float:
    """Aritmética: alfa diaria (pb->%) + beta x movimiento SOXX."""
    return round(alpha_bp_day / 100 + beta * soxx_move_pct, 2)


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
    px = prices[TICKERS].dropna(subset=["SMH", "SOXX", "SPY"])
    monthly = px[["SMH", "SOXX", "SPY"]].resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100

    daily = prices[TICKERS].dropna()
    daily = daily[daily.index <= "2026-12-11"]
    drets = daily.pct_change().dropna() * 100
    reg_soxx = ols_daily(drets["SOXL"], drets["SOXX"])
    reg_smh = ols_daily(drets["SOXL"], drets["SMH"])
    # beta rodante 252 sesiones SOXL~SOXX
    roll_beta = (drets["SOXL"].rolling(252).cov(drets["SOXX"])
                 / drets["SOXX"].rolling(252).var()).dropna()
    # SOXL bloque largo mensual (desde 2010) para múltiplo/DD
    soxl_m = prices["SOXL"].dropna().resample("ME").last()
    soxl_m = soxl_m[soxl_m.index <= "2026-11-30"]
    soxl_r = soxl_m.pct_change().dropna() * 100

    excess36 = ((monthly["SMH"] / monthly["SMH"].shift(36))
                / (monthly["SOXX"] / monthly["SOXX"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["SMH"] / monthly["SOXX"]
    ratio = ratio / ratio.iloc[0]

    eras = []
    for lo, hi, label in [("2001-08-01", "2007-12-31", "2001–2007"),
                          ("2008-01-01", "2019-12-31", "2008–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "smh_pct": round(float(seg["SMH"].iloc[-1]
                                   / seg["SMH"].iloc[0] - 1) * 100, 1),
            "soxx_pct": round(float(seg["SOXX"].iloc[-1]
                                    / seg["SOXX"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_smh_spy": beta_to(seg_r["SMH"], seg_r["SPY"]),
            "beta_soxx_spy": beta_to(seg_r["SOXX"], seg_r["SPY"]),
            "corr_smh_soxx": round(float(
                seg_r["SMH"].corr(seg_r["SOXX"])), 3)})

    assets = []
    for t in ["SMH", "SOXX", "SPY"]:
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
        "daily_asof": str(daily.index[-1].date()),
        "months": int(len(rets)),
        "smh": asset_stats(monthly["SMH"], rets["SMH"]),
        "soxx": asset_stats(monthly["SOXX"], rets["SOXX"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "soxl_start": str(prices["SOXL"].dropna().index[0].date()),
        "soxl": asset_stats(soxl_m, soxl_r),
        "beta_smh_spy": beta_to(rets["SMH"], rets["SPY"]),
        "beta_soxx_spy": beta_to(rets["SOXX"], rets["SPY"]),
        "beta_smh_soxx": beta_to(rets["SMH"], rets["SOXX"]),
        "corr_smh_soxx": round(float(rets["SMH"].corr(rets["SOXX"])), 3),
        "corr_smh_spy": round(float(rets["SMH"].corr(rets["SPY"])), 3),
        "smh_capture": capture(rets["SMH"], rets["SPY"]),
        "soxx_capture": capture(rets["SOXX"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "excess36_min_pct": round(float(excess36.min()), 2),
        "excess36_min_date": str(excess36.idxmin().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "reg_soxx": reg_soxx, "reg_smh": reg_smh,
        "beta_roll252": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll252_median": round(float(roll_beta.median()), 3),
        "beta_roll252_min": round(float(roll_beta.min()), 3),
        "beta_roll252_max": round(float(roll_beta.max()), 3),
        "smh_dist_yield_pct": float(meta.loc["SMH",
                                             "dist_ttm_yield_pct"]),
        "soxx_dist_yield_pct": float(meta.loc["SOXX",
                                              "dist_ttm_yield_pct"]),
        "soxl_dist_yield_pct": float(meta.loc["SOXL",
                                              "dist_ttm_yield_pct"]),
    }
    grid = [{"soxx_move_pct": v,
             "soxl_implied_pct": implied_soxl(
                 reg_soxx["alpha_bp_day"], reg_soxx["beta"], v),
             "soxl_3x_naive_pct": round(3 * v, 2)}
            for v in (-5, -3, -2, -1, -0.5, 0, 0.5, 1, 2, 3, 5)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "SMH, SOXX, SOXL, SPY ajustado; mensual "
                           "SMH/SOXX/SPY, diario SOXL desde 2010",
                 "cutoff": cur["daily_asof"],
                 "note": "SMH ya fue proxy en I-V; SOXX y SOXL siguen "
                         "el ICE Semiconductor (SOXL 3x diario), SMH "
                         "otro índice; regresión diaria descriptiva; "
                         "escenario sin costes ni impuestos; yield "
                         "de distribución TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "smh": [round(float(v), 4) for v in idx["SMH"]],
                   "soxx": [round(float(v), 4) for v in idx["SOXX"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave24.csv")
    _, meta = load_dist24(TICKERS, refresh=args.refresh)
    out = build(prices, meta)
    write_json(ROOT / "outputs" / "semiconductors_summary.json", out)
    write_js(ROOT / "docs" / "semiconductors-data.js",
             "SEMICONDUCTORS_DATA", out)
    c = out["current"]
    print(f"SMH {c['smh']['multiple']}x CAGR {c['smh']['cagr_pct']}% "
          f"vs SOXX {c['soxx']['multiple']}x {c['soxx']['cagr_pct']}% "
          f"vs SPY {c['spy']['multiple']}x {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas SPY {c['beta_smh_spy']}/"
          f"{c['beta_soxx_spy']}, corr SMH-SOXX {c['corr_smh_soxx']}; "
          f"SOXL diario beta {c['reg_soxx']['beta']} vs SOXX "
          f"(alfa {c['reg_soxx']['alpha_bp_day']} pb/día, R2 "
          f"{c['reg_soxx']['r2']}) y {c['reg_smh']['beta']} vs SMH")


if __name__ == "__main__":
    main()
