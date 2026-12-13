#!/usr/bin/env python3
"""
CLXXXIX. China internet KWEB vs CQQQ: mismo riesgo, otro envoltorio.

yfinance ajustado KWEB/CQQQ/SPY/FXI, bloque común
desde KWEB (2013-08), mensual sin mes parcial, sin
GFC (declarado). KWEB (KraneShares CSI China Internet,
desde 2013-08-01) contra CQQQ (Invesco China
Technology, desde 2010-01-22), vivos verificados
2026-12-13; ninguno titular antes en el repo. SPY
contraste y FXI (China large-cap) contraste en el
común, sin truncar; CQQQ/SPY bloques propios.
Comisiones declaradas (netExpenseRatio Yahoo
2026-12-13): KWEB 0,69%, CQQQ 0,65%. Beta/captura
contra SPY, exceso rodante 36 meses, diferencia
mensual, eras, yield TTM y crecimiento de
distribución 2016->2025 (2013 parcial declarado;
distribuciones irregulares, None declarado si falta
el año base). Mezcla KWEB/CQQQ rebalanceada mensual
sin costes. Yield TTM, no SEC.
Uso: strategies/china_internet_kweb_cqqq.py [--refresh]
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

TICKERS = ["KWEB", "CQQQ", "SPY", "FXI"]
FEES_PCT = {"KWEB": 0.69, "CQQQ": 0.65}
OWN_TICKERS = ["CQQQ"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_kweb_pct: float) -> dict:
    """Mezcla KWEB/CQQQ rebalanceada mensual, sin costes."""
    w = weight_kweb_pct / 100
    mix = w * rets_pct["KWEB"] + (1 - w) * rets_pct["CQQQ"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_kweb_pct": weight_kweb_pct,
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

    excess36 = ((monthly["KWEB"] / monthly["KWEB"].shift(36))
                / (monthly["CQQQ"] / monthly["CQQQ"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["KWEB"] / monthly["CQQQ"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["KWEB"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    cqqq_own, cqqq_own_start = own_block(prices, "CQQQ")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2013-01-01", "2019-12-31", "2013–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "kweb_pct": round(float(seg["KWEB"].iloc[-1]
                                    / seg["KWEB"].iloc[0] - 1) * 100, 1),
            "cqqq_pct": round(float(seg["CQQQ"].iloc[-1]
                                    / seg["CQQQ"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "fxi_pct": round(float(seg["FXI"].iloc[-1]
                                   / seg["FXI"].iloc[0] - 1) * 100, 1),
            "beta_kweb_spy": beta_to(seg_r["KWEB"], seg_r["SPY"]),
            "beta_cqqq_spy": beta_to(seg_r["CQQQ"], seg_r["SPY"])})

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
            "dist_growth_pct": dist_growth(dist, t, 2016, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "kweb": asset_stats(monthly["KWEB"], rets["KWEB"]),
        "cqqq": asset_stats(monthly["CQQQ"], rets["CQQQ"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "fxi": asset_stats(monthly["FXI"], rets["FXI"]),
        
        "beta_kweb_spy": beta_to(rets["KWEB"], rets["SPY"]),
        "beta_cqqq_spy": beta_to(rets["CQQQ"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_kweb_cqqq": round(float(rets["KWEB"].corr(rets["CQQQ"])), 3),
        "corr_kweb_spy": round(float(rets["KWEB"].corr(rets["SPY"])), 3),
        "corr_cqqq_spy": round(float(rets["CQQQ"].corr(rets["SPY"])), 3),
        "kweb_capture_spy": capture(rets["KWEB"], rets["SPY"]),
        "cqqq_capture_spy": capture(rets["CQQQ"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "kweb_dist_yield_pct": float(meta.loc["KWEB",
                                              "dist_ttm_yield_pct"]),
        "cqqq_dist_yield_pct": float(meta.loc["CQQQ",
                                              "dist_ttm_yield_pct"]),
        "kweb_dist_growth_pct": dist_growth(dist, "KWEB", 2016, 2025),
        "cqqq_dist_growth_pct": dist_growth(dist, "CQQQ", 2016, 2025),
        "cqqq_own": cqqq_own, "cqqq_own_start": cqqq_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["KWEB"] - rets["CQQQ"]).median()), 3),
        "tracking_te_pct": round(float((rets["KWEB"] - rets["CQQQ"]).std() * np.sqrt(12)), 3),
        "kweb_win_months_pct": round(float((rets["KWEB"] > rets["CQQQ"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "KWEB, CQQQ, SPY, FXI ajustado mensual; "
                           "CQQQ/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde KWEB (2013-08), sin "
                         "GFC; comisiones KWEB 0,69% y CQQQ "
                         "0,65% declaradas; SPY/FXI contraste, "
                         "ninguno titular antes; mezcla sin "
                         "costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "kweb": [round(float(v), 4) for v in idx["KWEB"]],
                   "cqqq": [round(float(v), 4) for v in idx["CQQQ"]],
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
    write_json(ROOT / "outputs" / "chinainternet_summary.json", out)
    write_js(ROOT / "docs" / "chinainternet-data.js",
             "CHINAINTERNET_DATA", out)
    c = out["current"]
    print(f"KWEB {c['kweb']['multiple']}x CAGR {c['kweb']['cagr_pct']}% "
          f"vol {c['kweb']['vol_pct']}% vs CQQQ {c['cqqq']['multiple']}x "
          f"{c['cqqq']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% y FXI "
          f"{c['fxi']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_kweb_spy']}/{c['beta_cqqq_spy']}, corr. "
          f"{c['corr_kweb_cqqq']}; yield dist KWEB "
          f"{c['kweb_dist_yield_pct']}% CQQQ {c['cqqq_dist_yield_pct']}%, "
          f"crecimiento dist {c['kweb_dist_growth_pct']}%/"
          f"{c['cqqq_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
