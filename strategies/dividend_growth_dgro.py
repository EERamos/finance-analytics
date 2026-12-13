#!/usr/bin/env python3
"""CVII. Crecimiento de dividendo DGRO vs VIG (SCHD/NOBL contraste).

yfinance ajustado DGRO/VIG/SCHD/NOBL/SPY, bloque común desde DGRO
(2014-06), mensual sin mes parcial. SCHD ya mandó en la sección
LXXXII (con VIG de contraste) y NOBL en la XX (dividendos vs
recompra); aquí DGRO (crecimiento de dividendo 5 años + payout,
reglas iShares) contra VIG (10 años de aumento, S&P Dividend
Aristocrats recortado por calidad): ¿la etiqueta «crecimiento»
entrega crecimiento de distribución, beta menor y captura
defensiva, o es beta de mercado con yield bajo? Beta/captura
contra SPY, exceso rodante 36 meses DGRO/VIG, eras, yield de
distribución TTM y crecimiento de la distribución por acción
2015->2025 (años completos). Mezcla DGRO/VIG rebalanceada mensual
sin costes como escenario. Yield TTM, no SEC.
Uso: strategies/dividend_growth_dgro.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave24 import load_dist24

TICKERS = ["DGRO", "VIG", "SCHD", "NOBL", "SPY"]


def beta_to(asset_pct: pd.Series, bench_pct: pd.Series) -> float:
    """Beta OLS mensual contra el benchmark."""
    return round(float(asset_pct.cov(bench_pct) / bench_pct.var()), 3)


def capture(asset_pct: pd.Series, bench_pct: pd.Series) -> dict:
    """Captura = media del activo / media de SPY en meses SPY
    positivos (subida) y negativos (bajada)."""
    up, dn = bench_pct > 0, bench_pct < 0
    return {"up_capture": round(float(asset_pct[up].mean()
                                      / bench_pct[up].mean()), 3),
            "down_capture": round(float(asset_pct[dn].mean()
                                        / bench_pct[dn].mean()), 3)}


def mix_stats(rets_pct: pd.DataFrame, weight_dgro_pct: float) -> dict:
    """Mezcla DGRO/VIG rebalanceada mensual, sin costes."""
    w = weight_dgro_pct / 100
    mix = w * rets_pct["DGRO"] + (1 - w) * rets_pct["VIG"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_dgro_pct": weight_dgro_pct,
            "multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(mix.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1)}


def dist_growth(dist: pd.DataFrame, ticker: str,
                y0: int = 2015, y1: int = 2025) -> float:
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

    excess36 = ((monthly["DGRO"] / monthly["DGRO"].shift(36))
                / (monthly["VIG"] / monthly["VIG"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["DGRO"] / monthly["VIG"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["DGRO"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    eras = []
    for lo, hi, label in [("2014-07-01", "2019-12-31", "2014–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "dgro_pct": round(float(seg["DGRO"].iloc[-1]
                                    / seg["DGRO"].iloc[0] - 1) * 100, 1),
            "vig_pct": round(float(seg["VIG"].iloc[-1]
                                   / seg["VIG"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_dgro_spy": beta_to(seg_r["DGRO"], seg_r["SPY"]),
            "beta_vig_spy": beta_to(seg_r["VIG"], seg_r["SPY"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
            **capture(rets[t], rets["SPY"]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "dist_growth_pct": dist_growth(dist, t)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "dgro": asset_stats(monthly["DGRO"], rets["DGRO"]),
        "vig": asset_stats(monthly["VIG"], rets["VIG"]),
        "schd": asset_stats(monthly["SCHD"], rets["SCHD"]),
        "nobl": asset_stats(monthly["NOBL"], rets["NOBL"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "beta_dgro_spy": beta_to(rets["DGRO"], rets["SPY"]),
        "beta_vig_spy": beta_to(rets["VIG"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_dgro_vig": round(float(rets["DGRO"].corr(rets["VIG"])), 3),
        "corr_dgro_spy": round(float(rets["DGRO"].corr(rets["SPY"])), 3),
        "dgro_capture": capture(rets["DGRO"], rets["SPY"]),
        "vig_capture": capture(rets["VIG"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "dgro_dist_yield_pct": float(meta.loc["DGRO",
                                              "dist_ttm_yield_pct"]),
        "vig_dist_yield_pct": float(meta.loc["VIG",
                                             "dist_ttm_yield_pct"]),
        "schd_dist_yield_pct": float(meta.loc["SCHD",
                                              "dist_ttm_yield_pct"]),
        "dgro_dist_growth_pct": dist_growth(dist, "DGRO"),
        "vig_dist_growth_pct": dist_growth(dist, "VIG"),
        "schd_dist_growth_pct": dist_growth(dist, "SCHD"),
        "spy_dist_growth_pct": dist_growth(dist, "SPY"),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "DGRO, VIG, SCHD, NOBL, SPY ajustado mensual",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde DGRO (2014-06), sin GFC; "
                         "SCHD ya en LXXXII y NOBL en XX, aquí "
                         "contraste; mezcla sin costes ni impuestos; "
                         "crecimiento de distribución 2015->2025 "
                         "años completos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "dgro": [round(float(v), 4) for v in idx["DGRO"]],
                   "vig": [round(float(v), 4) for v in idx["VIG"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave24.csv")
    dist, meta = load_dist24(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "dgro_summary.json", out)
    write_js(ROOT / "docs" / "dgro-data.js", "DGRO_DATA", out)
    c = out["current"]
    print(f"DGRO {c['dgro']['multiple']}x CAGR {c['dgro']['cagr_pct']}% "
          f"vol {c['dgro']['vol_pct']}% vs VIG {c['vig']['multiple']}x "
          f"{c['vig']['cagr_pct']}% vs SPY {c['spy']['multiple']}x "
          f"{c['spy']['cagr_pct']}% desde {c['start']}; betas "
          f"{c['beta_dgro_spy']}/{c['beta_vig_spy']}, captura DGRO "
          f"{c['dgro_capture']['up_capture']}/"
          f"{c['dgro_capture']['down_capture']}; yield dist DGRO "
          f"{c['dgro_dist_yield_pct']}% VIG {c['vig_dist_yield_pct']}%, "
          f"crecimiento dist {c['dgro_dist_growth_pct']}%/"
          f"{c['vig_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
