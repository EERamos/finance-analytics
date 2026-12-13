#!/usr/bin/env python3
"""LXXI. Deuda emergente en dólares (EMB) vs moneda local (EMLC).

yfinance ajustado (retorno total con distribuciones reinvertidas
por Yahoo; sin yield publicado aquí porque Yahoo no lo da de forma
fiable en esta descarga: no se inventa). Bloque común desde EMLC
(2010-07-23), mensual sin mes parcial. La pregunta: ¿cuánto del
EMLC es «bono» y cuánto es divisa? Beta/correlación mensual contra
UUP (dólar), buckets contemporáneos por movimiento mensual del
dólar y contraste con AGG/HYG. Escenario: movimiento del dólar ->
retorno implícito por beta (aritmética etiquetada, no previsión).
Uso: macro/em_debt_currency.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE

TICKERS = ["EMB", "EMLC", "UUP", "AGG", "HYG"]
BUCKETS = [("Dólar <−2% en el mes", -np.inf, -2), ("−2–0%", -2, 0),
           ("0–2%", 0, 2), ("Dólar >2% en el mes", 2, np.inf)]


def bucket_of(uup_month_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= uup_month_pct < hi or (hi == np.inf
                                        and uup_month_pct >= lo):
            return name
    return BUCKETS[0][0]


def beta_to(asset_rets: pd.Series, factor_rets: pd.Series) -> float:
    """Beta OLS univariante (cov/var), retornos en %."""
    both = pd.DataFrame({"a": asset_rets, "f": factor_rets}).dropna()
    return round(float(np.cov(both["a"], both["f"])[0, 1]
                       / np.var(both["f"], ddof=1)), 3)


def implied_return(beta: float, dollar_move_pct: float) -> float:
    """Aritmética: beta × movimiento del dólar (sin alfa ni cupón)."""
    return round(beta * dollar_move_pct, 2)


def asset_stats(monthly_px: pd.Series, monthly_rets: pd.Series) -> dict:
    years = (monthly_px.index[-1] - monthly_px.index[0]).days / 365.25
    mult = float(monthly_px.iloc[-1] / monthly_px.iloc[0])
    dd = monthly_px / monthly_px.cummax() - 1
    return {"multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(monthly_rets.std()
                                   * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1),
            "worst_month_pct": round(float(monthly_rets.min()), 2),
            "best_month_pct": round(float(monthly_rets.max()), 2)}


def build(prices: pd.DataFrame) -> dict:
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]  # sin mes parcial
    rets = monthly.pct_change().dropna() * 100

    assets = {}
    for t in TICKERS:
        assets[t] = asset_stats(monthly[t], rets[t])
        assets[t]["corr_uup"] = (None if t == "UUP" else round(
            float(rets[t].corr(rets["UUP"])), 3))
        assets[t]["beta_uup"] = (None if t == "UUP"
                                 else beta_to(rets[t], rets["UUP"]))

    buckets = []
    for name, lo, hi in BUCKETS:
        m = (rets["UUP"] >= lo) & (rets["UUP"] < hi)
        buckets.append({
            "bucket": name, "months": int(m.sum()),
            "emb_median_pct": round(float(rets.loc[m, "EMB"].median()), 2),
            "emlc_median_pct": round(
                float(rets.loc[m, "EMLC"].median()), 2),
            "agg_median_pct": round(float(rets.loc[m, "AGG"].median()), 2),
            "emlc_pct_positive": round(
                float((rets.loc[m, "EMLC"] > 0).mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("2010-08-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg = monthly[lo:hi] if hi else monthly[lo:]
        eras.append({"era": label, **{
            t.lower() + "_pct": round(
                float(seg[t].iloc[-1] / seg[t].iloc[0] - 1) * 100, 1)
            for t in ("EMB", "EMLC", "UUP", "AGG")}})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "emb": assets["EMB"], "emlc": assets["EMLC"],
        "uup": assets["UUP"], "agg": assets["AGG"],
        "hyg": assets["HYG"],
        "corr_emb_emlc": round(float(rets["EMB"].corr(rets["EMLC"])), 3),
        "corr_emb_agg": round(float(rets["EMB"].corr(rets["AGG"])), 3),
        "corr_emlc_hyg": round(float(rets["EMLC"].corr(rets["HYG"])), 3),
        "emlc_minus_emb_cagr_pp": round(
            assets["EMLC"]["cagr_pct"] - assets["EMB"]["cagr_pct"], 2),
    }
    grid = []
    for v in (-10, -5, -2, 0, 2, 5, 10):
        grid.append({
            "dollar_move_pct": v,
            "emb_implied_pct": implied_return(
                assets["EMB"]["beta_uup"], v),
            "emlc_implied_pct": implied_return(
                assets["EMLC"]["beta_uup"], v),
            "agg_implied_pct": implied_return(
                assets["AGG"]["beta_uup"], v)})
    norm = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE, "series": ", ".join(TICKERS),
                 "cutoff": cur["asof"],
                 "note": "bloque común desde EMLC; mensual sin mes "
                         "parcial; retorno total Yahoo; sin yield "
                         "(no fiable en la descarga); buckets "
                         "contemporáneos, no forward"},
        "current": cur, "eras": eras, "buckets": buckets,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in norm.index],
                   "emb": [round(float(v), 4) for v in norm["EMB"]],
                   "emlc": [round(float(v), 4) for v in norm["EMLC"]],
                   "agg": [round(float(v), 4) for v in norm["AGG"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave17.csv")
    out = build(prices)
    write_json(ROOT / "outputs" / "emdebt_summary.json", out)
    write_js(ROOT / "docs" / "emdebt-data.js", "EMDEBT_DATA", out)
    c = out["current"]
    print(f"EMB CAGR {c['emb']['cagr_pct']}% vol {c['emb']['vol_pct']}% "
          f"beta dólar {c['emb']['beta_uup']}; EMLC CAGR "
          f"{c['emlc']['cagr_pct']}% vol {c['emlc']['vol_pct']}% "
          f"beta {c['emlc']['beta_uup']} ({c['start']}→{c['asof']})")


if __name__ == "__main__":
    main()
