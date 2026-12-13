#!/usr/bin/env python3
"""LXXVI. Municipales (MUB) vs agregado (AGG): yield equivalente.

yfinance ajustado (retorno total) bloque común desde MUB
(2007-09-10), mensual sin mes parcial, y yield de distribución TTM
(suma de distribuciones 365 días / último precio sin ajustar; NO
es SEC yield ni yield to maturity: se declara). La aritmética
fiscal es etiquetada con tramo supuesto t: equivalente =
yield_muni/(1−t); AGG tras impuestos = yield_AGG×(1−t); tramo de
equilibrio = 1 − yield_muni/yield_AGG. Ignora impuesto estatal
(AGG lleva Tesoros exentos estatales; MUB puede tributar en tu
estado), AMT, niit y diferencias de duración/crédito: no es
asesoramiento fiscal. Escenario: tramo supuesto.
Uso: strategies/municipal_bonds.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave18 import load_dist18

TICKERS = ["MUB", "AGG", "SPY"]


def tax_equivalent_yield(muni_yield_pct: float, bracket_pct: float) -> float:
    """Aritmética: yield exento / (1 − tramo supuesto)."""
    return round(muni_yield_pct / (1 - bracket_pct / 100), 2)


def after_tax_yield(taxable_yield_pct: float, bracket_pct: float) -> float:
    """Aritmética: yield gravable × (1 − tramo supuesto)."""
    return round(taxable_yield_pct * (1 - bracket_pct / 100), 2)


def breakeven_bracket(muni_yield_pct: float,
                      taxable_yield_pct: float) -> float:
    """Tramo donde ambos yields de distribución empatan tras impuesto."""
    return round((1 - muni_yield_pct / taxable_yield_pct) * 100, 1)


def asset_stats(monthly_px: pd.Series, monthly_rets: pd.Series) -> dict:
    years = (monthly_px.index[-1] - monthly_px.index[0]).days / 365.25
    mult = float(monthly_px.iloc[-1] / monthly_px.iloc[0])
    dd = monthly_px / monthly_px.cummax() - 1
    return {"multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(monthly_rets.std()
                                   * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1),
            "worst_month_pct": round(float(monthly_rets.min()), 2)}


def build(prices: pd.DataFrame, meta: pd.DataFrame) -> dict:
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]  # sin mes parcial
    rets = monthly.pct_change().dropna() * 100
    muni_y = float(meta.loc["MUB", "dist_ttm_yield_pct"])
    agg_y = float(meta.loc["AGG", "dist_ttm_yield_pct"])

    eras = []
    for lo, hi, label in [("2007-09-01", "2009-12-31", "2007–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg = monthly[lo:hi]
        eras.append({
            "era": label,
            "mub_pct": round(float(seg["MUB"].iloc[-1]
                                   / seg["MUB"].iloc[0] - 1) * 100, 1),
            "agg_pct": round(float(seg["AGG"].iloc[-1]
                                   / seg["AGG"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "mub": asset_stats(monthly["MUB"], rets["MUB"]),
        "agg": asset_stats(monthly["AGG"], rets["AGG"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "mub_dist_yield_pct": muni_y,
        "agg_dist_yield_pct": agg_y,
        "mub_price_unadj": round(float(meta.loc["MUB",
                                                "last_close_unadj"]), 2),
        "agg_price_unadj": round(float(meta.loc["AGG",
                                                "last_close_unadj"]), 2),
        "breakeven_bracket_pct": breakeven_bracket(muni_y, agg_y),
        "corr_mub_agg": round(float(rets["MUB"].corr(rets["AGG"])), 3),
        "corr_mub_spy": round(float(rets["MUB"].corr(rets["SPY"])), 3),
        "corr_agg_spy": round(float(rets["AGG"].corr(rets["SPY"])), 3),
        "mub_minus_agg_cagr_pp": round(
            asset_stats(monthly["MUB"], rets["MUB"])["cagr_pct"]
            - asset_stats(monthly["AGG"], rets["AGG"])["cagr_pct"], 2),
    }
    grid = [{"bracket_pct": t,
             "tey_pct": tax_equivalent_yield(muni_y, t),
             "agg_after_tax_pct": after_tax_yield(agg_y, t),
             "muni_after_tax_pct": round(muni_y, 2)}
            for t in range(0, 42, 2)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE + "; distribuciones y precio sin "
                                   "ajustar yfinance (yield de "
                                   "distribución TTM, no SEC/YTM)",
                 "cutoff": cur["asof"],
                 "note": "aritmética fiscal con tramo federal supuesto; "
                         "ignora impuesto estatal, AMT y NIIT; "
                         "duración/crédito de MUB y AGG difieren"},
        "current": cur, "eras": eras, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "mub": [round(float(v), 4) for v in idx["MUB"]],
                   "agg": [round(float(v), 4) for v in idx["AGG"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave18.csv")
    _, meta = load_dist18(["MUB", "AGG"], refresh=args.refresh)
    out = build(prices, meta)
    write_json(ROOT / "outputs" / "muni_summary.json", out)
    write_js(ROOT / "docs" / "muni-data.js", "MUNI_DATA", out)
    c = out["current"]
    print(f"MUB CAGR {c['mub']['cagr_pct']}% vs AGG "
          f"{c['agg']['cagr_pct']}% desde {c['start']}; yield dist. "
          f"MUB {c['mub_dist_yield_pct']}% vs AGG "
          f"{c['agg_dist_yield_pct']}%; equilibrio tramo "
          f"{c['breakeven_bracket_pct']}%")


if __name__ == "__main__":
    main()
