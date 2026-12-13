#!/usr/bin/env python3
"""
CLXXXV. Energía limpia PBW vs QCLN: WilderHill contra Clean Edge.

yfinance ajustado PBW/QCLN/SPY/ICLN, bloque común
desde QCLN (2007-02), mensual sin mes parcial, con
la GFC dentro (declarado). PBW (Invesco WilderHill
Clean Energy, desde 2005-03-03) contra QCLN (First
Trust NASDAQ Clean Edge Green Energy, desde
2007-02-14), vivos verificados 2026-12-13. Pivote
declarado: TAN solar e ICLN limpia global ya
titulares en LXI (y viento FAN/ICLN ya hecho), así
que el par es PBW contra QCLN, ninguno titular
antes; ICLN aquí solo contraste en bloque propio desde 2008-06 (no trunca el común), SPY contraste.
Comisiones declaradas (netExpenseRatio Yahoo
2026-12-13): PBW 0,63%, QCLN 0,59%. Beta/captura
contra SPY, exceso rodante 36 meses, diferencia
mensual, eras, yield TTM y crecimiento de
distribución 2015->2025. Mezcla PBW/QCLN
rebalanceada mensual sin costes. Yield TTM, no SEC.
Uso: strategies/clean_energy_pbw_qcln.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave42 import load_dist42

TICKERS = ["PBW", "QCLN", "SPY"]
FEES_PCT = {"PBW": 0.63, "QCLN": 0.59}
OWN_TICKERS = ["ICLN"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_pbw_pct: float) -> dict:
    """Mezcla PBW/QCLN rebalanceada mensual, sin costes."""
    w = weight_pbw_pct / 100
    mix = w * rets_pct["PBW"] + (1 - w) * rets_pct["QCLN"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_pbw_pct": weight_pbw_pct,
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

    excess36 = ((monthly["PBW"] / monthly["PBW"].shift(36))
                / (monthly["QCLN"] / monthly["QCLN"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["PBW"] / monthly["QCLN"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["PBW"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    pbw_own, pbw_own_start = own_block(prices, "PBW")
    icln_own, icln_own_start = own_block(prices, "ICLN")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2007-01-01", "2012-12-31", "2007–2012"),
                          ("2013-01-01", "2019-12-31", "2013–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "pbw_pct": round(float(seg["PBW"].iloc[-1]
                                    / seg["PBW"].iloc[0] - 1) * 100, 1),
            "qcln_pct": round(float(seg["QCLN"].iloc[-1]
                                    / seg["QCLN"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_pbw_spy": beta_to(seg_r["PBW"], seg_r["SPY"]),
            "beta_qcln_spy": beta_to(seg_r["QCLN"], seg_r["SPY"])})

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
            "dist_growth_pct": dist_growth(dist, t, 2015, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "pbw": asset_stats(monthly["PBW"], rets["PBW"]),
        "qcln": asset_stats(monthly["QCLN"], rets["QCLN"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        
        "beta_pbw_spy": beta_to(rets["PBW"], rets["SPY"]),
        "beta_qcln_spy": beta_to(rets["QCLN"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_pbw_qcln": round(float(rets["PBW"].corr(rets["QCLN"])), 3),
        "corr_pbw_spy": round(float(rets["PBW"].corr(rets["SPY"])), 3),
        "corr_qcln_spy": round(float(rets["QCLN"].corr(rets["SPY"])), 3),
        "pbw_capture_spy": capture(rets["PBW"], rets["SPY"]),
        "qcln_capture_spy": capture(rets["QCLN"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "pbw_dist_yield_pct": float(meta.loc["PBW",
                                              "dist_ttm_yield_pct"]),
        "qcln_dist_yield_pct": float(meta.loc["QCLN",
                                              "dist_ttm_yield_pct"]),
        "pbw_dist_growth_pct": dist_growth(dist, "PBW", 2015, 2025),
        "qcln_dist_growth_pct": dist_growth(dist, "QCLN", 2015, 2025),
        "pbw_own": pbw_own, "pbw_own_start": pbw_own_start,
        "icln_own": icln_own, "icln_own_start": icln_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["PBW"] - rets["QCLN"]).median()), 3),
        "tracking_te_pct": round(float((rets["PBW"] - rets["QCLN"]).std() * np.sqrt(12)), 3),
        "pbw_win_months_pct": round(float((rets["PBW"] > rets["QCLN"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "PBW, QCLN, SPY ajustado mensual; ICLN bloque propio; "
                           "PBW/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde QCLN (2007-02) con "
                         "GFC dentro; ICLN contraste en bloque propio "
                         "desde 2008-06 (no trunca el común); "
                         "comisiones PBW 0,63% y QCLN "
                         "0,59% declaradas; SPY/ICLN contraste "
                         "(TAN/ICLN ya en LXI: pivote "
                         "declarado); ninguno titular "
                         "antes; mezcla sin costes ni "
                         "impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "pbw": [round(float(v), 4) for v in idx["PBW"]],
                   "qcln": [round(float(v), 4) for v in idx["QCLN"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS + OWN_TICKERS, refresh=args.refresh,
                  cache_name="cache_wave42.csv")
    dist, meta = load_dist42(TICKERS + OWN_TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "cleanpbw_summary.json", out)
    write_js(ROOT / "docs" / "cleanpbw-data.js",
             "CLEANPBW_DATA", out)
    c = out["current"]
    print(f"PBW {c['pbw']['multiple']}x CAGR {c['pbw']['cagr_pct']}% "
          f"vol {c['pbw']['vol_pct']}% vs QCLN {c['qcln']['multiple']}x "
          f"{c['qcln']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% e ICLN propio "
          f"{c['icln_own']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_pbw_spy']}/{c['beta_qcln_spy']}, corr. "
          f"{c['corr_pbw_qcln']}; yield dist PBW "
          f"{c['pbw_dist_yield_pct']}% QCLN {c['qcln_dist_yield_pct']}%, "
          f"crecimiento dist {c['pbw_dist_growth_pct']}%/"
          f"{c['qcln_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
