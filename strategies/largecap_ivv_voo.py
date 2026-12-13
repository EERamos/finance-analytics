#!/usr/bin/env python3
"""
CLXII. Large cap IVV contra VOO: el mismo S&P 500.

yfinance ajustado IVV/VOO/SPY, bloque común desde VOO
(2010-09), mensual sin mes parcial, sin GFC en el común.
IVV (iShares Core S&P 500, desde 2000-05-19) contra VOO
(Vanguard S&P 500, desde 2010-09-09), vivos verificados
2026-12-13. Duplicado comprobado: ninguno aparecía como
titular en el repo (SPY es contraste habitual; mercado
total VTI/ITOT ya en CXLVI, mid en CLVIII, small en
CLIV): aquí el envoltorio large puro y su diferencia de
seguimiento. SPY contraste; IVV/SPY propios sin truncar
el común (con GFC en el propio). Comisiones declaradas
(netExpenseRatio Yahoo 2026-12-13): IVV 0,03%, VOO 0,03%.
Beta/captura contra SPY, exceso rodante 36 meses IVV/VOO,
diferencia mensual, eras, yield TTM y crecimiento de
distribución 2012->2025 (2010 parcial de VOO excluido).
Mezcla IVV/VOO rebalanceada mensual sin costes. Yield
TTM, no SEC.
Uso: strategies/largecap_ivv_voo.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave36 import load_dist36

TICKERS = ["IVV", "VOO", "SPY"]
FEES_PCT = {"IVV": 0.03, "VOO": 0.03}
OWN_TICKERS = ["IVV"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_ivv_pct: float) -> dict:
    """Mezcla IVV/VOO rebalanceada mensual, sin costes."""
    w = weight_ivv_pct / 100
    mix = w * rets_pct["IVV"] + (1 - w) * rets_pct["VOO"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_ivv_pct": weight_ivv_pct,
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

    excess36 = ((monthly["IVV"] / monthly["IVV"].shift(36))
                / (monthly["VOO"] / monthly["VOO"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["IVV"] / monthly["VOO"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["IVV"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    ivv_own, ivv_own_start = own_block(prices, "IVV")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2010-01-01", "2014-12-31", "2010–2014"),
                          ("2015-01-01", "2019-12-31", "2015–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "ivv_pct": round(float(seg["IVV"].iloc[-1]
                                    / seg["IVV"].iloc[0] - 1) * 100, 1),
            "voo_pct": round(float(seg["VOO"].iloc[-1]
                                    / seg["VOO"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_ivv_spy": beta_to(seg_r["IVV"], seg_r["SPY"]),
            "beta_voo_spy": beta_to(seg_r["VOO"], seg_r["SPY"])})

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
            "dist_growth_pct": dist_growth(dist, t, 2012, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "ivv": asset_stats(monthly["IVV"], rets["IVV"]),
        "voo": asset_stats(monthly["VOO"], rets["VOO"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        
        "beta_ivv_spy": beta_to(rets["IVV"], rets["SPY"]),
        "beta_voo_spy": beta_to(rets["VOO"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_ivv_voo": round(float(rets["IVV"].corr(rets["VOO"])), 3),
        "corr_ivv_spy": round(float(rets["IVV"].corr(rets["SPY"])), 3),
        "corr_voo_spy": round(float(rets["VOO"].corr(rets["SPY"])), 3),
        "ivv_capture_spy": capture(rets["IVV"], rets["SPY"]),
        "voo_capture_spy": capture(rets["VOO"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ivv_dist_yield_pct": float(meta.loc["IVV",
                                              "dist_ttm_yield_pct"]),
        "voo_dist_yield_pct": float(meta.loc["VOO",
                                              "dist_ttm_yield_pct"]),
        "ivv_dist_growth_pct": dist_growth(dist, "IVV", 2012, 2025),
        "voo_dist_growth_pct": dist_growth(dist, "VOO", 2012, 2025),
        "ivv_own": ivv_own, "ivv_own_start": ivv_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["IVV"] - rets["VOO"]).median()), 3),
        "tracking_te_pct": round(float((rets["IVV"] - rets["VOO"]).std() * np.sqrt(12)), 3),
        "ivv_win_months_pct": round(float((rets["IVV"] > rets["VOO"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "IVV, VOO, SPY ajustado mensual; "
                           "IVV/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde VOO (2010-09) sin GFC; "
                         "comisiones IVV 0,03% y VOO 0,03% "
                         "declaradas; SPY contraste; mercado total "
                         "en CXLVI; mezcla sin costes ni impuestos; "
                         "yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "ivv": [round(float(v), 4) for v in idx["IVV"]],
                   "voo": [round(float(v), 4) for v in idx["VOO"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave36.csv")
    dist, meta = load_dist36(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "largecap_summary.json", out)
    write_js(ROOT / "docs" / "largecap-data.js",
             "LARGECAP_DATA", out)
    c = out["current"]
    print(f"IVV {c['ivv']['multiple']}x CAGR {c['ivv']['cagr_pct']}% "
          f"vol {c['ivv']['vol_pct']}% vs VOO {c['voo']['multiple']}x "
          f"{c['voo']['cagr_pct']}% vs SPY contraste {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_ivv_spy']}/{c['beta_voo_spy']}, corr. "
          f"{c['corr_ivv_voo']}; yield dist IVV "
          f"{c['ivv_dist_yield_pct']}% VOO {c['voo_dist_yield_pct']}%, "
          f"crecimiento dist {c['ivv_dist_growth_pct']}%/"
          f"{c['voo_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
