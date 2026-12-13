#!/usr/bin/env python3
"""CXLIX. Cuántica QTUM contra QQQ (WQTM vivo, bloque corto propio).

yfinance ajustado QTUM/QQQ/SPY/SOXX, bloque común desde QTUM
(2018-09), mensual sin mes parcial, sin GFC. Sin sección
previa de cuántica: QTUM (Defiance Quantum, desde 2018-09-05,
32 distribuciones) vivo en Yahoo al 2026-12-13 contra QQQ
(contraste tecnológico amplio); WQTM (WisdomTree Quantum
Computing, desde 2025-10-09, 0 distribuciones) también vivo
pero con solo ~13 meses: bloque corto propio declarado, no
trunca el común ni se compara su CAGR. SOXX solo contraste
(semiconductores ya en CVI) y SPY amplio. Comisiones
declaradas (netExpenseRatio Yahoo 2026-12-13): QTUM 0,40%,
WQTM 0,45%. Beta/captura contra SPY, exceso rodante 36 meses
QTUM/QQQ, eras, yield TTM y crecimiento de distribución
2022->2025 (null declarado si no hay base). Mezcla QTUM/QQQ
rebalanceada mensual sin costes. Yield TTM, no SEC.
Uso: strategies/quantum_qtum_qqq.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave33 import load_dist33

TICKERS = ["QTUM", "QQQ", "SPY", "SOXX"]
FEES_PCT = {"QTUM": 0.40, "WQTM": 0.45}
OWN_TICKERS = ["WQTM"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_qtum_pct: float) -> dict:
    """Mezcla QTUM/QQQ rebalanceada mensual, sin costes."""
    w = weight_qtum_pct / 100
    mix = w * rets_pct["QTUM"] + (1 - w) * rets_pct["QQQ"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_qtum_pct": weight_qtum_pct,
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

    excess36 = ((monthly["QTUM"] / monthly["QTUM"].shift(36))
                / (monthly["QQQ"] / monthly["QQQ"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["QTUM"] / monthly["QQQ"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["QTUM"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    wqtm_own, wqtm_own_start = own_block(prices, "WQTM")

    eras = []
    for lo, hi, label in [("2018-01-01", "2019-12-31", "2018–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "qtum_pct": round(float(seg["QTUM"].iloc[-1]
                                    / seg["QTUM"].iloc[0] - 1) * 100, 1),
            "qqq_pct": round(float(seg["QQQ"].iloc[-1]
                                    / seg["QQQ"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_qtum_spy": beta_to(seg_r["QTUM"], seg_r["SPY"]),
            "beta_qqq_spy": beta_to(seg_r["QQQ"], seg_r["SPY"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
            **capture(rets[t], rets["SPY"]),
            "fee_pct": FEES_PCT.get(t),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "dist_growth_pct": dist_growth(dist, t)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "qtum": asset_stats(monthly["QTUM"], rets["QTUM"]),
        "qqq": asset_stats(monthly["QQQ"], rets["QQQ"]),
        "soxx": asset_stats(monthly["SOXX"], rets["SOXX"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "beta_qtum_spy": beta_to(rets["QTUM"], rets["SPY"]),
        "beta_qqq_spy": beta_to(rets["QQQ"], rets["SPY"]),
        "beta_soxx_spy": beta_to(rets["SOXX"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_qtum_qqq": round(float(rets["QTUM"].corr(rets["QQQ"])), 3),
        "corr_qtum_soxx": round(float(rets["QTUM"].corr(rets["SOXX"])), 3),
        "corr_qtum_spy": round(float(rets["QTUM"].corr(rets["SPY"])), 3),
        "corr_qqq_spy": round(float(rets["QQQ"].corr(rets["SPY"])), 3),
        "qtum_capture_spy": capture(rets["QTUM"], rets["SPY"]),
        "qqq_capture_spy": capture(rets["QQQ"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "qtum_dist_yield_pct": float(meta.loc["QTUM",
                                              "dist_ttm_yield_pct"]),
        "qqq_dist_yield_pct": float(meta.loc["QQQ",
                                              "dist_ttm_yield_pct"]),
        "soxx_dist_yield_pct": float(meta.loc["SOXX",
                                              "dist_ttm_yield_pct"]),
        "qtum_dist_growth_pct": dist_growth(dist, "QTUM"),
        "qqq_dist_growth_pct": dist_growth(dist, "QQQ"),
        "soxx_dist_growth_pct": dist_growth(dist, "SOXX"),
        "wqtm_own": wqtm_own, "wqtm_own_start": wqtm_own_start,
        "wqtm_dist_yield_pct": float(meta.loc["WQTM", "dist_ttm_yield_pct"]),
        "fees_pct": FEES_PCT,
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "QTUM, QQQ, SPY, SOXX ajustado mensual; "
                           "WQTM bloque corto propio desde 2025-10",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde QTUM (2018-09), sin GFC; "
                         "QQQ contraste tecnológico, SOXX solo "
                         "contraste (CVI), WQTM vivo desde 2025-10 "
                         "en bloque corto propio no comparable; "
                         "comisiones QTUM 0,40% y WQTM 0,45% "
                         "declaradas; mezcla sin costes ni impuestos; "
                         "yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "qtum": [round(float(v), 4) for v in idx["QTUM"]],
                   "qqq": [round(float(v), 4) for v in idx["QQQ"]],
                   "soxx": [round(float(v), 4) for v in idx["SOXX"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS + OWN_TICKERS, refresh=args.refresh,
                  cache_name="cache_wave33.csv")
    dist, meta = load_dist33(TICKERS + OWN_TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "quantum_summary.json", out)
    write_js(ROOT / "docs" / "quantum-data.js",
             "QUANTUM_DATA", out)
    c = out["current"]
    print(f"QTUM {c['qtum']['multiple']}x CAGR {c['qtum']['cagr_pct']}% "
          f"vol {c['qtum']['vol_pct']}% vs QQQ contraste {c['qqq']['multiple']}x "
          f"{c['qqq']['cagr_pct']}% vs SOXX contraste "
          f"{c['soxx']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_qtum_spy']}/{c['beta_qqq_spy']}, corr. "
          f"{c['corr_qtum_qqq']}; yield dist QTUM "
          f"{c['qtum_dist_yield_pct']}% QQQ {c['qqq_dist_yield_pct']}%, "
          f"crecimiento dist {c['qtum_dist_growth_pct']}%/"
          f"{c['qqq_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
