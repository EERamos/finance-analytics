#!/usr/bin/env python3
"""CXXII. Small cap calidad/dividendo DGRS vs XSHD (IWM contraste).

yfinance ajustado DGRS/XSHD/IWM/SPY, bloque común desde XSHD
(2016-12), mensual sin mes parcial. Small/value IWM/IWD/IWF ya
mandó en la XLVII y dividendo/calidad SCHD en la LXXXII (large
cap); aquí la pregunta es si filtrar el small cap por calidad/
dividendo creciente (DGRS) o por alto dividendo y baja vol
(XSHD) bate al mercado small amplio (IWM) con menos beta, o es
el mismo beta small con otro nombre y yield que se paga en
precio. Beta/captura contra IWM y SPY, exceso rodante 36 meses
DGRS/XSHD, eras, yield de distribución TTM y crecimiento de la
distribución por acción 2018->2025 (años completos). Mezcla
DGRS/XSHD rebalanceada mensual sin costes como escenario.
Yield TTM, no SEC.
Uso: strategies/smallcap_quality_dividend.py [--refresh]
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

TICKERS = ["DGRS", "XSHD", "IWM", "SPY"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_dgrs_pct: float) -> dict:
    """Mezcla DGRS/XSHD rebalanceada mensual, sin costes."""
    w = weight_dgrs_pct / 100
    mix = w * rets_pct["DGRS"] + (1 - w) * rets_pct["XSHD"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_dgrs_pct": weight_dgrs_pct,
            "multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(mix.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1)}


def dist_growth(dist: pd.DataFrame, ticker: str,
                y0: int = 2018, y1: int = 2025) -> float:
    """CAGR de la distribución anual por acción, años completos."""
    annual = dist[f"{ticker}_dist"].groupby(dist.index.year).sum()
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


def build(prices: pd.DataFrame, dist: pd.DataFrame,
          meta: pd.DataFrame) -> dict:
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100

    excess36 = ((monthly["DGRS"] / monthly["DGRS"].shift(36))
                / (monthly["XSHD"] / monthly["XSHD"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["DGRS"] / monthly["XSHD"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["DGRS"].rolling(36).cov(rets["IWM"])
                 / rets["IWM"].rolling(36).var()).dropna()

    eras = []
    for lo, hi, label in [("2017-01-01", "2019-12-31", "2017–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "dgrs_pct": round(float(seg["DGRS"].iloc[-1]
                                    / seg["DGRS"].iloc[0] - 1) * 100, 1),
            "xshd_pct": round(float(seg["XSHD"].iloc[-1]
                                    / seg["XSHD"].iloc[0] - 1) * 100, 1),
            "iwm_pct": round(float(seg["IWM"].iloc[-1]
                                   / seg["IWM"].iloc[0] - 1) * 100, 1),
            "beta_dgrs_iwm": beta_to(seg_r["DGRS"], seg_r["IWM"]),
            "beta_xshd_iwm": beta_to(seg_r["XSHD"], seg_r["IWM"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_iwm": beta_to(rets[t], rets["IWM"]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_iwm": round(float(rets[t].corr(rets["IWM"])), 3),
            **capture(rets[t], rets["IWM"]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "dist_growth_pct": dist_growth(dist, t)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "dgrs": asset_stats(monthly["DGRS"], rets["DGRS"]),
        "xshd": asset_stats(monthly["XSHD"], rets["XSHD"]),
        "iwm": asset_stats(monthly["IWM"], rets["IWM"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "beta_dgrs_iwm": beta_to(rets["DGRS"], rets["IWM"]),
        "beta_xshd_iwm": beta_to(rets["XSHD"], rets["IWM"]),
        "beta_dgrs_spy": beta_to(rets["DGRS"], rets["SPY"]),
        "beta_xshd_spy": beta_to(rets["XSHD"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_dgrs_xshd": round(float(rets["DGRS"].corr(
            rets["XSHD"])), 3),
        "corr_dgrs_iwm": round(float(rets["DGRS"].corr(rets["IWM"])), 3),
        "corr_xshd_iwm": round(float(rets["XSHD"].corr(rets["IWM"])), 3),
        "dgrs_capture_iwm": capture(rets["DGRS"], rets["IWM"]),
        "xshd_capture_iwm": capture(rets["XSHD"], rets["IWM"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "dgrs_dist_yield_pct": float(meta.loc["DGRS",
                                              "dist_ttm_yield_pct"]),
        "xshd_dist_yield_pct": float(meta.loc["XSHD",
                                              "dist_ttm_yield_pct"]),
        "iwm_dist_yield_pct": float(meta.loc["IWM",
                                             "dist_ttm_yield_pct"]),
        "dgrs_dist_growth_pct": dist_growth(dist, "DGRS"),
        "xshd_dist_growth_pct": dist_growth(dist, "XSHD"),
        "iwm_dist_growth_pct": dist_growth(dist, "IWM"),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "DGRS, XSHD, IWM, SPY ajustado mensual",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde XSHD (2016-12), sin "
                         "GFC; small/value ya en XLVII y SCHD "
                         "large en LXXXII, aquí filtro calidad/"
                         "dividendo dentro del small; mezcla sin "
                         "costes ni impuestos; crecimiento de "
                         "distribución 2018->2025 años completos; "
                         "yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "dgrs": [round(float(v), 4) for v in idx["DGRS"]],
                   "xshd": [round(float(v), 4) for v in idx["XSHD"]],
                   "iwm": [round(float(v), 4) for v in idx["IWM"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave27.csv")
    dist, meta = load_dist27(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "smallquality_summary.json", out)
    write_js(ROOT / "docs" / "smallquality-data.js",
             "SMALLQUALITY_DATA", out)
    c = out["current"]
    print(f"DGRS {c['dgrs']['multiple']}x CAGR {c['dgrs']['cagr_pct']}% "
          f"vol {c['dgrs']['vol_pct']}% vs XSHD {c['xshd']['multiple']}x "
          f"{c['xshd']['cagr_pct']}% vs IWM {c['iwm']['multiple']}x "
          f"{c['iwm']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a IWM "
          f"{c['beta_dgrs_iwm']}/{c['beta_xshd_iwm']}, corr. "
          f"{c['corr_dgrs_xshd']}; yield dist DGRS "
          f"{c['dgrs_dist_yield_pct']}% XSHD "
          f"{c['xshd_dist_yield_pct']}%, crecimiento dist "
          f"{c['dgrs_dist_growth_pct']}%/{c['xshd_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
