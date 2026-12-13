#!/usr/bin/env python3
"""
CCIX. EWU vs FLGB: Reino Unido, la comisión manda.

yfinance ajustado EWU/FLGB/SPY/EWUS, bloque común
desde FLGB (2017-11), mensual sin mes parcial, corte
2026-12-11, sin GFC en el común (declarado). EWU
(iShares MSCI United Kingdom, sin cobertura de
divisa, desde 1996-03-18) contra FLGB (Franklin FTSE
United Kingdom, sin cobertura, desde 2017-11-06),
vivos verificados 2026-12-13; EWU/FLGB nuevos en el
repo. Pivote declarado: HEWU (Reino Unido con libra
cubierta) está muerto en Yahoo y el fondo se liquidó
en 2023 (último día de cotización 2023-10-30);
DBGB también está muerto en Yahoo y se liquidó en
2019. Sin fondo cubierto vivo, el par pasa a mismo
país sin cubrir con comisión distinta: EWU 0,50%
contra FLGB 0,09% (netExpenseRatio Yahoo
2026-12-13, declaradas), MSCI contra FTSE. SPY
contraste y EWUS (small-cap Reino Unido) contraste
en el común, sin truncar; EWU/SPY bloques propios
(EWU propio sí incluye la GFC). Beta/captura contra
SPY, exceso rodante 36 meses, diferencia mensual,
eras, yield TTM y crecimiento de distribución
2019->2025 (años completos; FLGB no existía en
2016). Mezcla EWU/FLGB rebalanceada mensual sin
costes. Yield TTM, no SEC.
Uso: strategies/uk_ewu_flgb.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave48 import load_dist48

TICKERS = ["EWU", "FLGB", "SPY", "EWUS"]
FEES_PCT = {"EWU": 0.50, "FLGB": 0.09}
OWN_TICKERS = ["EWU"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_ewu_pct: float) -> dict:
    """Mezcla EWU/FLGB rebalanceada mensual, sin costes."""
    w = weight_ewu_pct / 100
    mix = w * rets_pct["EWU"] + (1 - w) * rets_pct["FLGB"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_ewu_pct": weight_ewu_pct,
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
            or not annual[y0] or pd.isna(annual[y0]) \
            or not annual[y1] or pd.isna(annual[y1]):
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

    excess36 = ((monthly["EWU"] / monthly["EWU"].shift(36))
                / (monthly["FLGB"] / monthly["FLGB"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["EWU"] / monthly["FLGB"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["EWU"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    ewu_own, ewu_own_start = own_block(prices, "EWU")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2017-01-01", "2019-12-31", "2017–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "ewu_pct": round(float(seg["EWU"].iloc[-1]
                                    / seg["EWU"].iloc[0] - 1) * 100, 1),
            "flgb_pct": round(float(seg["FLGB"].iloc[-1]
                                    / seg["FLGB"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "ewus_pct": round(float(seg["EWUS"].iloc[-1]
                                   / seg["EWUS"].iloc[0] - 1) * 100, 1),
            "beta_ewu_spy": beta_to(seg_r["EWU"], seg_r["SPY"]),
            "beta_flgb_spy": beta_to(seg_r["FLGB"], seg_r["SPY"])})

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
        "ewu": asset_stats(monthly["EWU"], rets["EWU"]),
        "flgb": asset_stats(monthly["FLGB"], rets["FLGB"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "ewus": asset_stats(monthly["EWUS"], rets["EWUS"]),
        
        "beta_ewu_spy": beta_to(rets["EWU"], rets["SPY"]),
        "beta_flgb_spy": beta_to(rets["FLGB"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_ewu_flgb": round(float(rets["EWU"].corr(rets["FLGB"])), 3),
        "corr_ewu_spy": round(float(rets["EWU"].corr(rets["SPY"])), 3),
        "corr_flgb_spy": round(float(rets["FLGB"].corr(rets["SPY"])), 3),
        "ewu_capture_spy": capture(rets["EWU"], rets["SPY"]),
        "flgb_capture_spy": capture(rets["FLGB"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ewu_dist_yield_pct": float(meta.loc["EWU",
                                              "dist_ttm_yield_pct"]),
        "flgb_dist_yield_pct": float(meta.loc["FLGB",
                                              "dist_ttm_yield_pct"]),
        "ewu_dist_growth_pct": dist_growth(dist, "EWU", 2019, 2025),
        "flgb_dist_growth_pct": dist_growth(dist, "FLGB", 2019, 2025),
        "ewu_own": ewu_own, "ewu_own_start": ewu_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["EWU"] - rets["FLGB"]).median()), 3),
        "tracking_te_pct": round(float((rets["EWU"] - rets["FLGB"]).std() * np.sqrt(12)), 3),
        "ewu_win_months_pct": round(float((rets["EWU"] > rets["FLGB"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "EWU, FLGB, SPY, EWUS ajustado mensual; EWU/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde FLGB (2017-11), sin GFC en el común; pivote declarado: HEWU muerto en Yahoo y liquidado en 2023-10, DBGB también muerto y liquidado en 2019, sin fondo cubierto vivo el par es EWU/FLGB mismo país sin cubrir MSCI contra FTSE; comisiones EWU 0,50% y FLGB 0,09% declaradas; SPY/EWUS contraste en el común, EWU/FLGB nuevos en el repo; mezcla sin costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "ewu": [round(float(v), 4) for v in idx["EWU"]],
                   "flgb": [round(float(v), 4) for v in idx["FLGB"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave48.csv")
    dist, meta = load_dist48(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "uk_summary.json", out)
    write_js(ROOT / "docs" / "uk-data.js",
             "UK_DATA", out)
    c = out["current"]
    print(f"EWU {c['ewu']['multiple']}x CAGR {c['ewu']['cagr_pct']}% "
          f"vol {c['ewu']['vol_pct']}% vs FLGB {c['flgb']['multiple']}x "
          f"{c['flgb']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% y EWUS "
          f"{c['ewus']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_ewu_spy']}/{c['beta_flgb_spy']}, corr. "
          f"{c['corr_ewu_flgb']}; yield dist EWU "
          f"{c['ewu_dist_yield_pct']}% FLGB {c['flgb_dist_yield_pct']}%, "
          f"crecimiento dist {c['ewu_dist_growth_pct']}%/"
          f"{c['flgb_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
