#!/usr/bin/env python3
"""CXXVI. Genómica ARKG vs IDNA (XBI/IBB biotecnología contraste).

yfinance ajustado ARKG/IDNA/XBI/IBB/QQQ/SPY, bloque común
desde IDNA (2019-06), mensual sin mes parcial. No hay sección
previa de biotecnología en el sitio (robótica CXXI y nube CXVI
son otros nichos); aquí la pregunta es si la genómica activa
(ARKG) o la genómica/proteómica indexada (IDNA) bate a la
biotecnología amplia (XBI equal-weight, IBB cap-weight) o es
el mismo beta biotech con más volatilidad y drawdown.
Beta/captura contra XBI y SPY, exceso rodante 36 meses
ARKG/IDNA, eras, yield de distribución TTM y crecimiento de
la distribución por acción 2020->2025 (años completos; ARKG
apenas distribuye). ARKG en bloque propio desde 2014-10 sin
truncar el común. Mezcla ARKG/IDNA rebalanceada mensual sin
costes como escenario. Yield TTM, no SEC.
Uso: strategies/genomics_arkg_idna.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave28 import load_dist28

TICKERS = ["ARKG", "IDNA", "XBI", "IBB", "QQQ", "SPY"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_arkg_pct: float) -> dict:
    """Mezcla ARKG/IDNA rebalanceada mensual, sin costes."""
    w = weight_arkg_pct / 100
    mix = w * rets_pct["ARKG"] + (1 - w) * rets_pct["IDNA"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_arkg_pct": weight_arkg_pct,
            "multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(mix.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1)}


def dist_growth(dist: pd.DataFrame, ticker: str,
                y0: int = 2020, y1: int = 2025) -> float:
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

    excess36 = ((monthly["ARKG"] / monthly["ARKG"].shift(36))
                / (monthly["IDNA"] / monthly["IDNA"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["ARKG"] / monthly["IDNA"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["ARKG"].rolling(36).cov(rets["XBI"])
                 / rets["XBI"].rolling(36).var()).dropna()

    own = prices[["ARKG"]].dropna().resample("ME").last().dropna()
    own = own[own.index <= "2026-11-30"]
    own_rets = own["ARKG"].pct_change().dropna() * 100
    arkg_own = asset_stats(own["ARKG"], own_rets)
    arkg_own_start = str(prices["ARKG"].dropna().index[0].date())

    eras = []
    for lo, hi, label in [("2019-01-01", "2021-12-31", "2019–2021"),
                          ("2022-01-01", "2023-12-31", "2022–2023"),
                          ("2024-01-01", None, "2024–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "arkg_pct": round(float(seg["ARKG"].iloc[-1]
                                    / seg["ARKG"].iloc[0] - 1) * 100, 1),
            "idna_pct": round(float(seg["IDNA"].iloc[-1]
                                    / seg["IDNA"].iloc[0] - 1) * 100, 1),
            "xbi_pct": round(float(seg["XBI"].iloc[-1]
                                   / seg["XBI"].iloc[0] - 1) * 100, 1),
            "beta_arkg_xbi": beta_to(seg_r["ARKG"], seg_r["XBI"]),
            "beta_idna_xbi": beta_to(seg_r["IDNA"], seg_r["XBI"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_xbi": beta_to(rets[t], rets["XBI"]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_xbi": round(float(rets[t].corr(rets["XBI"])), 3),
            **capture(rets[t], rets["XBI"]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "dist_growth_pct": dist_growth(dist, t)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "arkg": asset_stats(monthly["ARKG"], rets["ARKG"]),
        "idna": asset_stats(monthly["IDNA"], rets["IDNA"]),
        "xbi": asset_stats(monthly["XBI"], rets["XBI"]),
        "ibb": asset_stats(monthly["IBB"], rets["IBB"]),
        "qqq": asset_stats(monthly["QQQ"], rets["QQQ"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "beta_arkg_xbi": beta_to(rets["ARKG"], rets["XBI"]),
        "beta_idna_xbi": beta_to(rets["IDNA"], rets["XBI"]),
        "beta_arkg_spy": beta_to(rets["ARKG"], rets["SPY"]),
        "beta_idna_spy": beta_to(rets["IDNA"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_arkg_idna": round(float(rets["ARKG"].corr(
            rets["IDNA"])), 3),
        "corr_arkg_xbi": round(float(rets["ARKG"].corr(rets["XBI"])), 3),
        "corr_idna_xbi": round(float(rets["IDNA"].corr(rets["XBI"])), 3),
        "arkg_capture_xbi": capture(rets["ARKG"], rets["XBI"]),
        "idna_capture_xbi": capture(rets["IDNA"], rets["XBI"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "arkg_dist_yield_pct": float(meta.loc["ARKG",
                                              "dist_ttm_yield_pct"]),
        "idna_dist_yield_pct": float(meta.loc["IDNA",
                                              "dist_ttm_yield_pct"]),
        "xbi_dist_yield_pct": float(meta.loc["XBI",
                                             "dist_ttm_yield_pct"]),
        "arkg_dist_growth_pct": dist_growth(dist, "ARKG"),
        "idna_dist_growth_pct": dist_growth(dist, "IDNA"),
        "arkg_own": arkg_own, "arkg_own_start": arkg_own_start,
        "corr_arkg_xbi": round(float(rets["ARKG"].corr(rets["XBI"])), 3),
        "corr_idna_xbi": round(float(rets["IDNA"].corr(rets["XBI"])), 3),
        "xbi_dist_growth_pct": dist_growth(dist, "XBI"),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "ARKG, IDNA, XBI, IBB, QQQ, SPY ajustado mensual",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde IDNA (2019-06), sin GFC ni dot-com; sin sección previa de biotech, XBI/IBB contraste amplio y ARKG propio desde 2014-10 no comparable; mezcla sin costes ni impuestos; crecimiento de distribución 2020->2025 años completos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "arkg": [round(float(v), 4) for v in idx["ARKG"]],
                   "idna": [round(float(v), 4) for v in idx["IDNA"]],
                   "xbi": [round(float(v), 4) for v in idx["XBI"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave28.csv")
    dist, meta = load_dist28(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "genomics_summary.json", out)
    write_js(ROOT / "docs" / "genomics-data.js",
             "GENOMICS_DATA", out)
    c = out["current"]
    print(f"ARKG {c['arkg']['multiple']}x CAGR {c['arkg']['cagr_pct']}% "
          f"vol {c['arkg']['vol_pct']}% vs IDNA {c['idna']['multiple']}x "
          f"{c['idna']['cagr_pct']}% vs XBI {c['xbi']['multiple']}x "
          f"{c['xbi']['cagr_pct']}% vs SPY {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a XBI "
          f"{c['beta_arkg_xbi']}/{c['beta_idna_xbi']}, corr. "
          f"{c['corr_arkg_idna']}; yield dist ARKG "
          f"{c['arkg_dist_yield_pct']}% IDNA "
          f"{c['idna_dist_yield_pct']}%, crecimiento dist "
          f"{c['arkg_dist_growth_pct']}%/{c['idna_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
