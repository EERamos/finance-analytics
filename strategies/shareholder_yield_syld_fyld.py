#!/usr/bin/env python3
"""
CLXXVIII. Shareholder yield SYLD vs FYLD: dividendo+recompra.

yfinance ajustado SYLD/FYLD/SPY/EFA, bloque común
desde FYLD (2013-12), mensual sin mes parcial, sin
GFC (declarado). SYLD (Cambria Shareholder Yield,
desde 2013-05-14) contra FYLD (Cambria Foreign
Shareholder Yield, desde 2013-12-03), vivos
verificados 2026-12-13. Duplicado/pivote declarado:
PKW recompra ya es titular en la sección XX y TTAC
no existe en Yahoo (404, sin historia, verificado
2026-12-13), así que el par es shareholder yield
EE. UU. contra extranjero, ninguno titular antes;
EFA contraste internacional, SPY contraste.
Comisiones declaradas (netExpenseRatio Yahoo
2026-12-13): SYLD 0,59%, FYLD 0,59%. Beta/captura
contra SPY, exceso rodante 36 meses, diferencia
mensual, eras, yield TTM y crecimiento de
distribución 2019->2025 (SYLD sin distribuciones en Yahoo hasta 2018). Mezcla SYLD/FYLD
rebalanceada mensual sin costes. Yield TTM, no SEC.
Uso: strategies/shareholder_yield_syld_fyld.py [--refresh]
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

TICKERS = ["SYLD", "FYLD", "SPY", "EFA"]
FEES_PCT = {"SYLD": 0.59, "FYLD": 0.59}
OWN_TICKERS = ["SYLD"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_syld_pct: float) -> dict:
    """Mezcla SYLD/FYLD rebalanceada mensual, sin costes."""
    w = weight_syld_pct / 100
    mix = w * rets_pct["SYLD"] + (1 - w) * rets_pct["FYLD"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_syld_pct": weight_syld_pct,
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

    excess36 = ((monthly["SYLD"] / monthly["SYLD"].shift(36))
                / (monthly["FYLD"] / monthly["FYLD"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["SYLD"] / monthly["FYLD"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["SYLD"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    syld_own, syld_own_start = own_block(prices, "SYLD")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2013-01-01", "2019-12-31", "2013–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "syld_pct": round(float(seg["SYLD"].iloc[-1]
                                    / seg["SYLD"].iloc[0] - 1) * 100, 1),
            "fyld_pct": round(float(seg["FYLD"].iloc[-1]
                                    / seg["FYLD"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "efa_pct": round(float(seg["EFA"].iloc[-1]
                                   / seg["EFA"].iloc[0] - 1) * 100, 1),
            "beta_syld_spy": beta_to(seg_r["SYLD"], seg_r["SPY"]),
            "beta_fyld_spy": beta_to(seg_r["FYLD"], seg_r["SPY"])})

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
            "dist_growth_pct": dist_growth(dist, t, 2019, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "syld": asset_stats(monthly["SYLD"], rets["SYLD"]),
        "fyld": asset_stats(monthly["FYLD"], rets["FYLD"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "efa": asset_stats(monthly["EFA"], rets["EFA"]),
        
        "beta_syld_spy": beta_to(rets["SYLD"], rets["SPY"]),
        "beta_fyld_spy": beta_to(rets["FYLD"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_syld_fyld": round(float(rets["SYLD"].corr(rets["FYLD"])), 3),
        "corr_syld_spy": round(float(rets["SYLD"].corr(rets["SPY"])), 3),
        "corr_fyld_spy": round(float(rets["FYLD"].corr(rets["SPY"])), 3),
        "syld_capture_spy": capture(rets["SYLD"], rets["SPY"]),
        "fyld_capture_spy": capture(rets["FYLD"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "syld_dist_yield_pct": float(meta.loc["SYLD",
                                              "dist_ttm_yield_pct"]),
        "fyld_dist_yield_pct": float(meta.loc["FYLD",
                                              "dist_ttm_yield_pct"]),
        "syld_dist_growth_pct": dist_growth(dist, "SYLD", 2019, 2025),
        "fyld_dist_growth_pct": dist_growth(dist, "FYLD", 2019, 2025),
        "syld_own": syld_own, "syld_own_start": syld_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["SYLD"] - rets["FYLD"]).median()), 3),
        "tracking_te_pct": round(float((rets["SYLD"] - rets["FYLD"]).std() * np.sqrt(12)), 3),
        "syld_win_months_pct": round(float((rets["SYLD"] > rets["FYLD"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "SYLD, FYLD, SPY, EFA ajustado mensual; "
                           "SYLD/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde FYLD (2013-12) sin "
                         "GFC; comisiones SYLD/FYLD 0,59% "
                         "declaradas; SPY/EFA contraste; PKW "
                         "ya titular en XX y TTAC muerto en "
                         "Yahoo: pivote declarado a SYLD/FYLD; "
                         "mezcla sin costes ni impuestos; "
                         "yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "syld": [round(float(v), 4) for v in idx["SYLD"]],
                   "fyld": [round(float(v), 4) for v in idx["FYLD"]],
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
    write_json(ROOT / "outputs" / "shareholderyield_summary.json", out)
    write_js(ROOT / "docs" / "shareholderyield-data.js",
             "SHAREHOLDERYIELD_DATA", out)
    c = out["current"]
    print(f"SYLD {c['syld']['multiple']}x CAGR {c['syld']['cagr_pct']}% "
          f"vol {c['syld']['vol_pct']}% vs FYLD {c['fyld']['multiple']}x "
          f"{c['fyld']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% e EFA "
          f"{c['efa']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_syld_spy']}/{c['beta_fyld_spy']}, corr. "
          f"{c['corr_syld_fyld']}; yield dist SYLD "
          f"{c['syld_dist_yield_pct']}% FYLD {c['fyld_dist_yield_pct']}%, "
          f"crecimiento dist {c['syld_dist_growth_pct']}%/"
          f"{c['fyld_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
