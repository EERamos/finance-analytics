#!/usr/bin/env python3
"""
CLXIX. Mercados de capitales KCE vs IAI: beta de Wall Street.

yfinance ajustado KCE/IAI/SPY/XLF, bloque común desde IAI
(2006-05), mensual sin mes parcial, con GFC. KCE (SPDR
S&P Capital Markets, desde 2005-11-15) contra IAI
(iShares U.S. Broker-Dealers & Securities Exchanges,
desde 2006-05-05), vivos verificados 2026-12-13.
Duplicado comprobado: ninguno aparecía en el repo;
bancos regionales en CLXV, seguros en CLXI, fintech en
CLVII: esto es brókeres/bolsas/gestoras. SPY contraste,
XLF contraste; KCE/XLF propios sin truncar el común
(own_block IAI en el código heredado se renombra abajo).
Comisiones declaradas (netExpenseRatio Yahoo
2026-12-13): KCE 0,35%, IAI 0,37%. Beta/captura contra
SPY, exceso rodante 36 meses, diferencia mensual, eras,
yield TTM y crecimiento de distribución 2010->2025.
Mezcla KCE/IAI rebalanceada mensual sin costes. Yield
TTM, no SEC.
Uso: strategies/capital_markets_kce_iai.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave38 import load_dist38

TICKERS = ["KCE", "IAI", "SPY", "XLF"]
FEES_PCT = {"KCE": 0.35, "IAI": 0.37}
OWN_TICKERS = ["IAI"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_kce_pct: float) -> dict:
    """Mezcla KCE/IAI rebalanceada mensual, sin costes."""
    w = weight_kce_pct / 100
    mix = w * rets_pct["KCE"] + (1 - w) * rets_pct["IAI"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_kce_pct": weight_kce_pct,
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

    excess36 = ((monthly["KCE"] / monthly["KCE"].shift(36))
                / (monthly["IAI"] / monthly["IAI"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["KCE"] / monthly["IAI"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["KCE"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    kce_own, kce_own_start = own_block(prices, "KCE")
    xlf_own, xlf_own_start = own_block(prices, "XLF")

    eras = []
    for lo, hi, label in [("2005-01-01", "2009-12-31", "2005–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "kce_pct": round(float(seg["KCE"].iloc[-1]
                                    / seg["KCE"].iloc[0] - 1) * 100, 1),
            "iai_pct": round(float(seg["IAI"].iloc[-1]
                                    / seg["IAI"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_kce_spy": beta_to(seg_r["KCE"], seg_r["SPY"]),
            "beta_iai_spy": beta_to(seg_r["IAI"], seg_r["SPY"])})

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
            "dist_growth_pct": dist_growth(dist, t, 2010, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "kce": asset_stats(monthly["KCE"], rets["KCE"]),
        "iai": asset_stats(monthly["IAI"], rets["IAI"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "xlf": asset_stats(monthly["XLF"], rets["XLF"]),
        "beta_kce_spy": beta_to(rets["KCE"], rets["SPY"]),
        "beta_iai_spy": beta_to(rets["IAI"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_kce_iai": round(float(rets["KCE"].corr(rets["IAI"])), 3),
        "corr_kce_spy": round(float(rets["KCE"].corr(rets["SPY"])), 3),
        "corr_iai_spy": round(float(rets["IAI"].corr(rets["SPY"])), 3),
        "kce_capture_spy": capture(rets["KCE"], rets["SPY"]),
        "iai_capture_spy": capture(rets["IAI"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "kce_dist_yield_pct": float(meta.loc["KCE",
                                              "dist_ttm_yield_pct"]),
        "iai_dist_yield_pct": float(meta.loc["IAI",
                                              "dist_ttm_yield_pct"]),
        "kce_dist_growth_pct": dist_growth(dist, "KCE", 2010, 2025),
        "iai_dist_growth_pct": dist_growth(dist, "IAI", 2010, 2025),
        "kce_own": kce_own, "kce_own_start": kce_own_start,
        "xlf_own": xlf_own, "xlf_own_start": xlf_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["KCE"] - rets["IAI"]).median()), 3),
        "tracking_te_pct": round(float((rets["KCE"] - rets["IAI"]).std() * np.sqrt(12)), 3),
        "kce_win_months_pct": round(float((rets["KCE"] > rets["IAI"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "KCE, IAI, SPY, XLF ajustado mensual; "
                           "KCE/XLF bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde IAI (2006-05) con "
                         "GFC; comisiones KCE 0,35% e IAI "
                         "0,37% declaradas; SPY contraste, XLF "
                         "contraste financiero; ninguno en el "
                         "repo, bancos regionales en CLXV; mezcla sin "
                         "costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "kce": [round(float(v), 4) for v in idx["KCE"]],
                   "iai": [round(float(v), 4) for v in idx["IAI"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave38.csv")
    dist, meta = load_dist38(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "capmarkets_summary.json", out)
    write_js(ROOT / "docs" / "capmarkets-data.js",
             "CAPMARKETS_DATA", out)
    c = out["current"]
    print(f"KCE {c['kce']['multiple']}x CAGR {c['kce']['cagr_pct']}% "
          f"vol {c['kce']['vol_pct']}% vs IAI {c['iai']['multiple']}x "
          f"{c['iai']['cagr_pct']}% vs SPY contraste {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_kce_spy']}/{c['beta_iai_spy']}, corr. "
          f"{c['corr_kce_iai']}; yield dist KCE "
          f"{c['kce_dist_yield_pct']}% IAI {c['iai_dist_yield_pct']}%, "
          f"crecimiento dist {c['kce_dist_growth_pct']}%/"
          f"{c['iai_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
