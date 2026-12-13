#!/usr/bin/env python3
"""
CCV. EWG vs HEZU: Alemania sin cubrir, eurozona cubierta.

yfinance ajustado EWG/HEZU/SPY/EZU, bloque común desde
HEZU (2014-09), mensual sin mes parcial, corte
2026-12-11, sin GFC en el común (declarado). EWG
(iShares MSCI Germany, sin cobertura de divisa, desde
1996-03-18) contra HEZU (iShares Currency Hedged MSCI
Eurozone, euro cubierto, desde 2014-09-23), vivos
verificados 2026-12-13; EWG/HEZU nuevos en el repo.
Pivote declarado: HEWG (Alemania con euro cubierto)
está muerto en Yahoo y el fondo se liquidó en agosto
de 2024 (dejó de cotizar el 2024-08-12); DBGR y DXGE
también están muertos en Yahoo. HEZU es eurozona, no
solo Alemania: el par mezcla país contra región y
divisa sin cubrir contra cubierta, declarado. SPY
contraste y EZU (eurozona sin cobertura) contraste en
el común, sin truncar, para aislar la cobertura dentro
de la eurozona; EWG/SPY bloques propios. Comisiones
declaradas (netExpenseRatio Yahoo 2026-12-13): EWG
0,49%, HEZU 0,53%. Beta/captura contra SPY, exceso
rodante 36 meses, diferencia mensual, eras, yield TTM
y crecimiento de distribución 2016->2025 (años
completos). Mezcla EWG/HEZU rebalanceada mensual sin
costes. Yield TTM, no SEC.
Uso: strategies/germany_ewg_hezu.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave47 import load_dist47

TICKERS = ["EWG", "HEZU", "SPY", "EZU"]
FEES_PCT = {"EWG": 0.49, "HEZU": 0.53}
OWN_TICKERS = ["EWG"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_ewg_pct: float) -> dict:
    """Mezcla EWG/HEZU rebalanceada mensual, sin costes."""
    w = weight_ewg_pct / 100
    mix = w * rets_pct["EWG"] + (1 - w) * rets_pct["HEZU"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_ewg_pct": weight_ewg_pct,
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

    excess36 = ((monthly["EWG"] / monthly["EWG"].shift(36))
                / (monthly["HEZU"] / monthly["HEZU"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["EWG"] / monthly["HEZU"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["EWG"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    ewg_own, ewg_own_start = own_block(prices, "EWG")
    spyown_own, spyown_own_start = own_block(prices, "SPY")

    eras = []
    for lo, hi, label in [("2014-01-01", "2019-12-31", "2014–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "ewg_pct": round(float(seg["EWG"].iloc[-1]
                                    / seg["EWG"].iloc[0] - 1) * 100, 1),
            "hezu_pct": round(float(seg["HEZU"].iloc[-1]
                                    / seg["HEZU"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "ezu_pct": round(float(seg["EZU"].iloc[-1]
                                   / seg["EZU"].iloc[0] - 1) * 100, 1),
            "beta_ewg_spy": beta_to(seg_r["EWG"], seg_r["SPY"]),
            "beta_hezu_spy": beta_to(seg_r["HEZU"], seg_r["SPY"])})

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
        "ewg": asset_stats(monthly["EWG"], rets["EWG"]),
        "hezu": asset_stats(monthly["HEZU"], rets["HEZU"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "ezu": asset_stats(monthly["EZU"], rets["EZU"]),
        
        "beta_ewg_spy": beta_to(rets["EWG"], rets["SPY"]),
        "beta_hezu_spy": beta_to(rets["HEZU"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_ewg_hezu": round(float(rets["EWG"].corr(rets["HEZU"])), 3),
        "corr_ewg_spy": round(float(rets["EWG"].corr(rets["SPY"])), 3),
        "corr_hezu_spy": round(float(rets["HEZU"].corr(rets["SPY"])), 3),
        "ewg_capture_spy": capture(rets["EWG"], rets["SPY"]),
        "hezu_capture_spy": capture(rets["HEZU"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ewg_dist_yield_pct": float(meta.loc["EWG",
                                              "dist_ttm_yield_pct"]),
        "hezu_dist_yield_pct": float(meta.loc["HEZU",
                                              "dist_ttm_yield_pct"]),
        "ewg_dist_growth_pct": dist_growth(dist, "EWG", 2016, 2025),
        "hezu_dist_growth_pct": dist_growth(dist, "HEZU", 2016, 2025),
        "ewg_own": ewg_own, "ewg_own_start": ewg_own_start,
        "spyown_own": spyown_own, "spyown_own_start": spyown_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["EWG"] - rets["HEZU"]).median()), 3),
        "tracking_te_pct": round(float((rets["EWG"] - rets["HEZU"]).std() * np.sqrt(12)), 3),
        "ewg_win_months_pct": round(float((rets["EWG"] > rets["HEZU"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "EWG, HEZU, SPY, EZU ajustado mensual; EWG/SPY bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde HEZU (2014-09), sin GFC en el común; pivote declarado: HEWG muerto en Yahoo y liquidado en 2024-08, DBGR/DXGE también muertos, HEZU es eurozona cubierta no solo Alemania; comisiones EWG 0,49% y HEZU 0,53% declaradas; SPY/EZU contraste en el común, EWG/HEZU nuevos en el repo; mezcla sin costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "ewg": [round(float(v), 4) for v in idx["EWG"]],
                   "hezu": [round(float(v), 4) for v in idx["HEZU"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave47.csv")
    dist, meta = load_dist47(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "germany_summary.json", out)
    write_js(ROOT / "docs" / "germany-data.js",
             "GERMANY_DATA", out)
    c = out["current"]
    print(f"EWG {c['ewg']['multiple']}x CAGR {c['ewg']['cagr_pct']}% "
          f"vol {c['ewg']['vol_pct']}% vs HEZU {c['hezu']['multiple']}x "
          f"{c['hezu']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% y EZU "
          f"{c['ezu']['cagr_pct']}% desde {c['start']}; betas a SPY "
          f"{c['beta_ewg_spy']}/{c['beta_hezu_spy']}, corr. "
          f"{c['corr_ewg_hezu']}; yield dist EWG "
          f"{c['ewg_dist_yield_pct']}% HEZU {c['hezu_dist_yield_pct']}%, "
          f"crecimiento dist {c['ewg_dist_growth_pct']}%/"
          f"{c['hezu_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
