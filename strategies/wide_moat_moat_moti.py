#!/usr/bin/env python3
"""
CLXXXX. Foso ancho MOAT vs MOTI: EE. UU. contra internacional.

yfinance ajustado MOAT/MOTI/SPY/QUAL, bloque común
desde MOTI (2015-07), mensual sin mes parcial, sin
GFC (declarado). MOAT (VanEck Morningstar Wide Moat,
desde 2012-04-25) contra MOTI (VanEck Morningstar
International Moat, alternativa wide-moat, desde
2015-07-14), vivos verificados 2026-12-13; ninguno
titular antes en el repo (verificado: sin MOAT/MOTI
previos). SPY/QUAL contraste en el común (QUAL ya
titular en XCVII/CXXXII: declarado) y COWZ contraste
en bloque propio desde 2016-12-22 sin truncar el
común (COWZ ya titular en CLXXIV: declarado); MOAT
bloque propio. Comisiones declaradas
(netExpenseRatio Yahoo 2026-12-13): MOAT 0,46%,
MOTI 0,58%. Beta/captura contra SPY, exceso rodante
36 meses, diferencia mensual, eras, yield TTM y
crecimiento de distribución 2016->2025 (2015 parcial
declarado). Mezcla MOAT/MOTI rebalanceada mensual
sin costes. Yield TTM, no SEC.
Uso: strategies/wide_moat_moat_moti.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave43 import load_dist43

TICKERS = ["MOAT", "MOTI", "SPY", "QUAL", "COWZ"]
COMMON_TICKERS = ["MOAT", "MOTI", "SPY", "QUAL"]
FEES_PCT = {"MOAT": 0.46, "MOTI": 0.58}
OWN_TICKERS = ["MOAT", "COWZ"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_moat_pct: float) -> dict:
    """Mezcla MOAT/MOTI rebalanceada mensual, sin costes."""
    w = weight_moat_pct / 100
    mix = w * rets_pct["MOAT"] + (1 - w) * rets_pct["MOTI"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_moat_pct": weight_moat_pct,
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
    px = prices[COMMON_TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100

    excess36 = ((monthly["MOAT"] / monthly["MOAT"].shift(36))
                / (monthly["MOTI"] / monthly["MOTI"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["MOAT"] / monthly["MOTI"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["MOAT"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    moat_own, moat_own_start = own_block(prices, "MOAT")
    cowz_own, cowz_own_start = own_block(prices, "COWZ")

    eras = []
    for lo, hi, label in [("2015-01-01", "2019-12-31", "2015–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "moat_pct": round(float(seg["MOAT"].iloc[-1]
                                    / seg["MOAT"].iloc[0] - 1) * 100, 1),
            "moti_pct": round(float(seg["MOTI"].iloc[-1]
                                    / seg["MOTI"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "qual_pct": round(float(seg["QUAL"].iloc[-1]
                                   / seg["QUAL"].iloc[0] - 1) * 100, 1),
            "beta_moat_spy": beta_to(seg_r["MOAT"], seg_r["SPY"]),
            "beta_moti_spy": beta_to(seg_r["MOTI"], seg_r["SPY"])})

    assets = []
    for t in COMMON_TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
            **capture(rets[t], rets["SPY"]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "fee_pct": FEES_PCT.get(t),
            "dist_growth_pct": dist_growth(dist, t, 2016, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "moat": asset_stats(monthly["MOAT"], rets["MOAT"]),
        "moti": asset_stats(monthly["MOTI"], rets["MOTI"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "qual": asset_stats(monthly["QUAL"], rets["QUAL"]),
        
        "beta_moat_spy": beta_to(rets["MOAT"], rets["SPY"]),
        "beta_moti_spy": beta_to(rets["MOTI"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_moat_moti": round(float(rets["MOAT"].corr(rets["MOTI"])), 3),
        "corr_moat_spy": round(float(rets["MOAT"].corr(rets["SPY"])), 3),
        "corr_moti_spy": round(float(rets["MOTI"].corr(rets["SPY"])), 3),
        "moat_capture_spy": capture(rets["MOAT"], rets["SPY"]),
        "moti_capture_spy": capture(rets["MOTI"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "moat_dist_yield_pct": float(meta.loc["MOAT",
                                              "dist_ttm_yield_pct"]),
        "moti_dist_yield_pct": float(meta.loc["MOTI",
                                              "dist_ttm_yield_pct"]),
        "moat_dist_growth_pct": dist_growth(dist, "MOAT", 2016, 2025),
        "moti_dist_growth_pct": dist_growth(dist, "MOTI", 2016, 2025),
        "moat_own": moat_own, "moat_own_start": moat_own_start,
        "cowz_own": cowz_own, "cowz_own_start": cowz_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["MOAT"] - rets["MOTI"]).median()), 3),
        "tracking_te_pct": round(float((rets["MOAT"] - rets["MOTI"]).std() * np.sqrt(12)), 3),
        "moat_win_months_pct": round(float((rets["MOAT"] > rets["MOTI"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "MOAT, MOTI, SPY, QUAL ajustado mensual; "
                           "MOAT/COWZ bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde MOTI (2015-07), sin "
                         "GFC; comisiones MOAT 0,46% y MOTI "
                         "0,58% declaradas; SPY/QUAL contraste "
                         "en el común (QUAL ya en XCVII/CXXXII) "
                         "y COWZ contraste en bloque propio "
                         "(ya en CLXXIV), ninguno MOAT/MOTI "
                         "titular antes; mezcla sin costes ni "
                         "impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "moat": [round(float(v), 4) for v in idx["MOAT"]],
                   "moti": [round(float(v), 4) for v in idx["MOTI"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave43.csv")
    dist, meta = load_dist43(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "widemoat_summary.json", out)
    write_js(ROOT / "docs" / "widemoat-data.js",
             "WIDEMOAT_DATA", out)
    c = out["current"]
    print(f"MOAT {c['moat']['multiple']}x CAGR {c['moat']['cagr_pct']}% "
          f"vol {c['moat']['vol_pct']}% vs MOTI {c['moti']['multiple']}x "
          f"{c['moti']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% e QUAL "
          f"{c['qual']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_moat_spy']}/{c['beta_moti_spy']}, corr. "
          f"{c['corr_moat_moti']}; yield dist MOAT "
          f"{c['moat_dist_yield_pct']}% MOTI {c['moti_dist_yield_pct']}%, "
          f"crecimiento dist {c['moat_dist_growth_pct']}%/"
          f"{c['moti_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
