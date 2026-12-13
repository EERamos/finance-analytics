#!/usr/bin/env python3
"""
CLXXVII. Madera global WOOD vs CUT: bosque cotizado.

yfinance ajustado WOOD/CUT/SPY/XLB, bloque común
desde WOOD (2008-06), mensual sin mes parcial, con
cola de la GFC dentro (declarado). WOOD (iShares
Global Timber & Forestry, desde 2008-06-25) contra
CUT (Invesco MSCI Global Timber, desde 2007-11-09),
vivos verificados 2026-12-13. Duplicado comprobado:
ninguno aparecía en el repo; XLB materiales ya en la
rotación sectorial XVI y aquí solo contraste, SPY
contraste. Comisiones declaradas (netExpenseRatio
Yahoo 2026-12-13): WOOD 0,39%, CUT 0,76%. Beta/captura
contra SPY, exceso rodante 36 meses, diferencia
mensual, eras, yield TTM y crecimiento de
distribución 2015->2025. Mezcla WOOD/CUT
rebalanceada mensual sin costes. Yield TTM, no SEC.
Uso: strategies/timber_wood_cut.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave40 import load_dist40

TICKERS = ["WOOD", "CUT", "SPY", "XLB"]
FEES_PCT = {"WOOD": 0.39, "CUT": 0.76}
OWN_TICKERS = ["CUT"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_wood_pct: float) -> dict:
    """Mezcla WOOD/CUT rebalanceada mensual, sin costes."""
    w = weight_wood_pct / 100
    mix = w * rets_pct["WOOD"] + (1 - w) * rets_pct["CUT"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_wood_pct": weight_wood_pct,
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

    excess36 = ((monthly["WOOD"] / monthly["WOOD"].shift(36))
                / (monthly["CUT"] / monthly["CUT"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["WOOD"] / monthly["CUT"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["WOOD"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    cut_own, cut_own_start = own_block(prices, "CUT")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2008-01-01", "2012-12-31", "2008–2012"),
                          ("2013-01-01", "2019-12-31", "2013–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "wood_pct": round(float(seg["WOOD"].iloc[-1]
                                    / seg["WOOD"].iloc[0] - 1) * 100, 1),
            "cut_pct": round(float(seg["CUT"].iloc[-1]
                                    / seg["CUT"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "xlb_pct": round(float(seg["XLB"].iloc[-1]
                                   / seg["XLB"].iloc[0] - 1) * 100, 1),
            "beta_wood_spy": beta_to(seg_r["WOOD"], seg_r["SPY"]),
            "beta_cut_spy": beta_to(seg_r["CUT"], seg_r["SPY"])})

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
        "wood": asset_stats(monthly["WOOD"], rets["WOOD"]),
        "cut": asset_stats(monthly["CUT"], rets["CUT"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "xlb": asset_stats(monthly["XLB"], rets["XLB"]),
        
        "beta_wood_spy": beta_to(rets["WOOD"], rets["SPY"]),
        "beta_cut_spy": beta_to(rets["CUT"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_wood_cut": round(float(rets["WOOD"].corr(rets["CUT"])), 3),
        "corr_wood_spy": round(float(rets["WOOD"].corr(rets["SPY"])), 3),
        "corr_cut_spy": round(float(rets["CUT"].corr(rets["SPY"])), 3),
        "wood_capture_spy": capture(rets["WOOD"], rets["SPY"]),
        "cut_capture_spy": capture(rets["CUT"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "wood_dist_yield_pct": float(meta.loc["WOOD",
                                              "dist_ttm_yield_pct"]),
        "cut_dist_yield_pct": float(meta.loc["CUT",
                                              "dist_ttm_yield_pct"]),
        "wood_dist_growth_pct": dist_growth(dist, "WOOD", 2015, 2025),
        "cut_dist_growth_pct": dist_growth(dist, "CUT", 2015, 2025),
        "cut_own": cut_own, "cut_own_start": cut_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["WOOD"] - rets["CUT"]).median()), 3),
        "tracking_te_pct": round(float((rets["WOOD"] - rets["CUT"]).std() * np.sqrt(12)), 3),
        "wood_win_months_pct": round(float((rets["WOOD"] > rets["CUT"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "WOOD, CUT, SPY, XLB ajustado mensual; "
                           "CUT/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde WOOD (2008-06) con "
                         "cola GFC; comisiones WOOD 0,39% y CUT "
                         "0,76% declaradas; SPY/XLB contraste "
                         "(XLB ya en XVI); ninguno titular "
                         "antes; mezcla sin costes ni "
                         "impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "wood": [round(float(v), 4) for v in idx["WOOD"]],
                   "cut": [round(float(v), 4) for v in idx["CUT"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave40.csv")
    dist, meta = load_dist40(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "timber_summary.json", out)
    write_js(ROOT / "docs" / "timber-data.js",
             "TIMBER_DATA", out)
    c = out["current"]
    print(f"WOOD {c['wood']['multiple']}x CAGR {c['wood']['cagr_pct']}% "
          f"vol {c['wood']['vol_pct']}% vs CUT {c['cut']['multiple']}x "
          f"{c['cut']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% e XLB "
          f"{c['xlb']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_wood_spy']}/{c['beta_cut_spy']}, corr. "
          f"{c['corr_wood_cut']}; yield dist WOOD "
          f"{c['wood_dist_yield_pct']}% CUT {c['cut_dist_yield_pct']}%, "
          f"crecimiento dist {c['wood_dist_growth_pct']}%/"
          f"{c['cut_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
