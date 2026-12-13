#!/usr/bin/env python3
"""
CLXXXII. Momentum QMOM vs SPMO: factor con beta.

yfinance ajustado QMOM/SPMO/SPY/MTUM, bloque común
desde QMOM (2015-12), mensual sin mes parcial, sin
GFC (declarado). QMOM (Alpha Architect U.S.
Quantitative Momentum, desde 2015-12-02) contra SPMO
(Invesco S&P 500 Momentum, desde 2015-10-12), vivos
verificados 2026-12-13. Duplicado/pivote declarado:
MTUM ya es titular en la sección XCVII y VMOT no
existe en Yahoo (404, sin historia, verificado
2026-12-13), así que el par es momentum cuantitativo
contra S&P 500 momentum, ninguno titular antes;
MTUM contraste, SPY contraste. Comisiones declaradas
(netExpenseRatio Yahoo 2026-12-13): QMOM 0,28%, SPMO
0,13%. Beta/captura contra SPY, exceso rodante 36
meses, diferencia mensual, eras, yield TTM y
crecimiento de distribución 2022->2025 (QMOM irregular: casi cero en 2019). Mezcla
QMOM/SPMO rebalanceada mensual sin costes. Yield
TTM, no SEC.
Uso: strategies/momentum_qmom_spmo.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave41 import load_dist41

TICKERS = ["QMOM", "SPMO", "SPY", "MTUM"]
FEES_PCT = {"QMOM": 0.28, "SPMO": 0.13}
OWN_TICKERS = ["SPMO"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_qmom_pct: float) -> dict:
    """Mezcla QMOM/SPMO rebalanceada mensual, sin costes."""
    w = weight_qmom_pct / 100
    mix = w * rets_pct["QMOM"] + (1 - w) * rets_pct["SPMO"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_qmom_pct": weight_qmom_pct,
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

    excess36 = ((monthly["QMOM"] / monthly["QMOM"].shift(36))
                / (monthly["SPMO"] / monthly["SPMO"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["QMOM"] / monthly["SPMO"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["QMOM"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    spmo_own, spmo_own_start = own_block(prices, "SPMO")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2015-01-01", "2019-12-31", "2015–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "qmom_pct": round(float(seg["QMOM"].iloc[-1]
                                    / seg["QMOM"].iloc[0] - 1) * 100, 1),
            "spmo_pct": round(float(seg["SPMO"].iloc[-1]
                                    / seg["SPMO"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "mtum_pct": round(float(seg["MTUM"].iloc[-1]
                                   / seg["MTUM"].iloc[0] - 1) * 100, 1),
            "beta_qmom_spy": beta_to(seg_r["QMOM"], seg_r["SPY"]),
            "beta_spmo_spy": beta_to(seg_r["SPMO"], seg_r["SPY"])})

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
            "dist_growth_pct": dist_growth(dist, t, 2022, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "qmom": asset_stats(monthly["QMOM"], rets["QMOM"]),
        "spmo": asset_stats(monthly["SPMO"], rets["SPMO"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "mtum": asset_stats(monthly["MTUM"], rets["MTUM"]),
        
        "beta_qmom_spy": beta_to(rets["QMOM"], rets["SPY"]),
        "beta_spmo_spy": beta_to(rets["SPMO"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_qmom_spmo": round(float(rets["QMOM"].corr(rets["SPMO"])), 3),
        "corr_qmom_spy": round(float(rets["QMOM"].corr(rets["SPY"])), 3),
        "corr_spmo_spy": round(float(rets["SPMO"].corr(rets["SPY"])), 3),
        "qmom_capture_spy": capture(rets["QMOM"], rets["SPY"]),
        "spmo_capture_spy": capture(rets["SPMO"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "qmom_dist_yield_pct": float(meta.loc["QMOM",
                                              "dist_ttm_yield_pct"]),
        "spmo_dist_yield_pct": float(meta.loc["SPMO",
                                              "dist_ttm_yield_pct"]),
        "qmom_dist_growth_pct": dist_growth(dist, "QMOM", 2022, 2025),
        "spmo_dist_growth_pct": dist_growth(dist, "SPMO", 2022, 2025),
        "spmo_own": spmo_own, "spmo_own_start": spmo_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["QMOM"] - rets["SPMO"]).median()), 3),
        "tracking_te_pct": round(float((rets["QMOM"] - rets["SPMO"]).std() * np.sqrt(12)), 3),
        "qmom_win_months_pct": round(float((rets["QMOM"] > rets["SPMO"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "QMOM, SPMO, SPY, MTUM ajustado mensual; "
                           "SPMO/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde QMOM (2015-12) sin "
                         "GFC; comisiones QMOM 0,28% y SPMO "
                         "0,13% declaradas; SPY/MTUM contraste; MTUM "
                         "ya titular en XCVII y VMOT muerto en "
                         "Yahoo: pivote declarado a QMOM/SPMO; "
                         "mezcla sin costes ni impuestos; "
                         "yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "qmom": [round(float(v), 4) for v in idx["QMOM"]],
                   "spmo": [round(float(v), 4) for v in idx["SPMO"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave41.csv")
    dist, meta = load_dist41(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "momentumq_summary.json", out)
    write_js(ROOT / "docs" / "momentumq-data.js",
             "MOMENTUMQ_DATA", out)
    c = out["current"]
    print(f"QMOM {c['qmom']['multiple']}x CAGR {c['qmom']['cagr_pct']}% "
          f"vol {c['qmom']['vol_pct']}% vs SPMO {c['spmo']['multiple']}x "
          f"{c['spmo']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% e MTUM "
          f"{c['mtum']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_qmom_spy']}/{c['beta_spmo_spy']}, corr. "
          f"{c['corr_qmom_spmo']}; yield dist QMOM "
          f"{c['qmom_dist_yield_pct']}% SPMO {c['spmo_dist_yield_pct']}%, "
          f"crecimiento dist {c['qmom_dist_growth_pct']}%/"
          f"{c['spmo_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
