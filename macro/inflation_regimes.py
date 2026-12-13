#!/usr/bin/env python3
"""XXXVI. Regímenes de inflación y retorno por activo.

Fuentes reales:
- FRED CPIAUCSL (IPC, mensual): inflación interanual. El régimen de
  un mes se clasifica con la inflación interanual del mes ANTERIOR
  (rezago de publicación: sin look-ahead; el IPC de un mes se conoce
  a mitad del siguiente, así que ni así es operable en tiempo real
  exacto — es descriptivo, declarado).
- yfinance ajustado (retorno total): SPY, IEF, TLT, GLD, DBC, BIL,
  TIP. Bloque común desde 2007-06 (lo limita BIL): incluye GFC,
  COVID y el episodio inflacionario 2021-2023, pero NO los setenta:
  el régimen >6% en esta muestra es casi solo 2022. Declarado.
Retornos mensuales nominales y reales (deflactados por el IPC del
mes), media/mediana/% meses positivos por régimen, y forward 12m
por régimen inicial (solapado, descriptivo). Escenario: retorno
real Fisher según inflación supuesta para un nominal dado.
Uso: .venv/bin/python macro/inflation_regimes.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.fred_wave10 import load_fred10, SOURCE as FRED_SOURCE

TICKERS = ["SPY", "IEF", "TLT", "GLD", "DBC", "BIL", "TIP"]
LABELS = {"SPY": "SPY · acciones EE. UU.", "IEF": "IEF · Tesoro 7–10a",
          "TLT": "TLT · Tesoro 20a+", "GLD": "GLD · oro",
          "DBC": "DBC · commodities (futuros)",
          "BIL": "BIL · letras 1–3m", "TIP": "TIP · TIPS"}
REGIMES = [("Baja <2%", -np.inf, 2.0), ("Moderada 2–4%", 2.0, 4.0),
           ("Alta 4–6%", 4.0, 6.0), ("Muy alta >6%", 6.0, np.inf)]


def regime_of(infl_yoy_pct: float) -> str:
    for name, lo, hi in REGIMES:
        if lo <= infl_yoy_pct < hi:
            return name
    return REGIMES[-1][0]


def fisher_real(nominal_pct: float, inflation_pct: float) -> float:
    return ((1 + nominal_pct / 100) / (1 + inflation_pct / 100) - 1) * 100


def scenario_grid(nominal_pct: float) -> list:
    return [{"inflation_pct": round(float(x), 1),
             "real_fisher_pct": round(fisher_real(nominal_pct, float(x)), 3)}
            for x in np.arange(0, 10.01, 1.0)]


def monthly_frame(cpi: pd.Series, prices: pd.DataFrame) -> pd.DataFrame:
    """Retornos mensuales + inflación rezagada (régimen sin look-ahead)."""
    cpi_m = cpi.dropna().copy()
    cpi_m.index = cpi_m.index.to_period("M").to_timestamp("M")
    infl_yoy = cpi_m.pct_change(12) * 100
    infl_m = cpi_m.pct_change() * 100
    px_m = prices[TICKERS].resample("ME").last()
    rets = px_m.pct_change() * 100
    df = rets.join(infl_yoy.rename("infl_yoy")).join(
        infl_m.rename("infl_m"))
    df["infl_lag"] = df["infl_yoy"].shift(1)
    df["regime"] = df["infl_lag"].apply(
        lambda v: regime_of(v) if pd.notna(v) else None)
    return df.dropna(subset=TICKERS + ["infl_lag", "infl_m"])


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    cpi = fred["CPIAUCSL"]
    df = monthly_frame(cpi, prices)
    cpi_m = cpi.dropna().copy()
    cpi_m.index = cpi_m.index.to_period("M").to_timestamp("M")
    infl_yoy_full = (cpi_m.pct_change(12) * 100).dropna()
    current = {"asof_month": str(infl_yoy_full.index[-1].date()),
               "inflation_yoy_pct": round(float(infl_yoy_full.iloc[-1]), 2),
               "regime": regime_of(float(infl_yoy_full.iloc[-1])),
               "cpi_level": round(float(cpi_m.iloc[-1]), 3),
               "max_yoy_pct": round(float(infl_yoy_full.max()), 2),
               "max_yoy_date": str(infl_yoy_full.idxmax().date()),
               "pct_months_above_6_since_1948": round(
                   float((infl_yoy_full > 6).mean()) * 100, 1)}
    rows = []
    for name, _, _ in REGIMES:
        g = df[df["regime"] == name]
        row = {"regime": name, "months": int(len(g)),
               "share_pct": round(len(g) / len(df) * 100, 1),
               "infl_lag_mean_pct": round(float(g["infl_lag"].mean()), 2)
               if len(g) else None,
               "first_month": str(g.index[0].date()) if len(g) else None,
               "last_month": str(g.index[-1].date()) if len(g) else None}
        for t in TICKERS:
            if len(g):
                real = ((1 + g[t] / 100) / (1 + g["infl_m"] / 100) - 1) * 100
                row[t] = {"mean_m_pct": round(float(g[t].mean()), 2),
                          "median_m_pct": round(float(g[t].median()), 2),
                          "ann_mean_pct": round(float(g[t].mean()) * 12, 1),
                          "real_ann_mean_pct": round(float(real.mean()) * 12, 1),
                          "pct_positive": round(float((g[t] > 0).mean()) * 100, 1),
                          "vol_ann_pct": round(float(g[t].std() * np.sqrt(12)), 1)}
            else:
                row[t] = None
        rows.append(row)
    # forward 12m por régimen inicial (solapado)
    px_m = prices[TICKERS].resample("ME").last()
    fwd = (px_m.shift(-12) / px_m - 1) * 100
    fdf = fwd.join(df["regime"]).dropna(subset=["regime"])
    forward = []
    for name, _, _ in REGIMES:
        g = fdf[fdf["regime"] == name]
        forward.append({"regime": name, "months": int(g["SPY"].notna().sum()),
                        **{t: (round(float(g[t].median()), 1)
                               if len(g) and g[t].notna().any() else None)
                           for t in TICKERS}})
    # correlación mensual activo-inflación (contemporánea y rezagada)
    corr = {t: {"vs_infl_yoy": round(float(df[t].corr(df["infl_yoy"])), 3),
                "vs_infl_lag": round(float(df[t].corr(df["infl_lag"])), 3)}
            for t in TICKERS}
    # serie para la web: inflación i.a. mensual + SPY/IEF/GLD normalizados
    ser = df.copy()
    eq = {t: (1 + ser[t] / 100).cumprod() for t in ("SPY", "IEF", "GLD", "DBC")}
    series = {"dates": [str(d.date()) for d in ser.index],
              "inflation": [round(float(v), 2) for v in ser["infl_yoy"]],
              **{t.lower(): [round(float(v), 4) for v in eq[t]]
                 for t in eq}}
    bil_nominal = rows[1]["BIL"]["ann_mean_pct"] if rows[1]["BIL"] else 0.0
    return {
        "meta": {"source": FRED_SOURCE + " (CPIAUCSL) + " + SOURCE,
                 "common_start": str(df.index[0].date()),
                 "cutoff": str(df.index[-1].date()),
                 "months": int(len(df)),
                 "note": "Régimen con inflación del mes anterior (rezago "
                         "de publicación). Bloque común desde 2007: el "
                         "régimen >6% es casi solo 2021-2023; no incluye "
                         "los setenta porque los ETF no existían."},
        "labels": LABELS, "current": current, "regimes": rows,
        "forward_12m_median": forward, "corr_vs_inflation": corr,
        "scenario_nominal_pct": bil_nominal,
        "scenario_grid": scenario_grid(bil_nominal),
        "series": series,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred10(["CPIAUCSL"], refresh=args.refresh)
    prices = load(TICKERS, refresh=args.refresh, cache_name="cache_wave10.csv")
    payload = build(fred, prices)
    write_js(ROOT / "docs/inflation-data.js", "INFLATION_DATA", payload)
    write_json(ROOT / "outputs/inflation_summary.json",
               {k: v for k, v in payload.items() if k != "series"})
    print(payload["meta"]["common_start"], "→", payload["meta"]["cutoff"],
          payload["current"],
          [(r["regime"], r["months"]) for r in payload["regimes"]])


if __name__ == "__main__":
    main()
