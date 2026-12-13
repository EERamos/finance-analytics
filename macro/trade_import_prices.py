#!/usr/bin/env python3
"""LX. Comercio exterior y pass-through de precios de importación.

FRED mensual: BOPGSTB (balanza bienes+servicios, millones USD),
BOPTEXP/BOPTIMP (exportaciones/importaciones), IR (índice de
precios de importación, BLS vía FRED), CPIAUCSL (IPC) y GDP
trimestral para escalar la balanza. Pregunta: ¿cuánto y con qué
rezago se traslada la inflación importada (interanual) al IPC
interanual? Correlaciones por rezago −12..+12 meses y regresión
descriptiva IPC ~ importación a rezagos 0/3/6 (el interanual suaviza
e infla correlaciones: también cambios 3m anualizados). Buckets de
inflación importada -> IPC contemporáneo y +6m (solapado). El dólar
ya se trató en la sección XXXVII: aquí no se repite. Correlación no
es causalidad: energía y demanda común mueven ambas series.
Uso: macro/trade_import_prices.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import write_js, write_json
from common.fred_wave11 import monthly, pctile
from common.fred_wave15 import load_fred15, SOURCE as FRED_SOURCE

BUCKETS = [("Importación <0%", -np.inf, 0), ("0–3%", 0, 3),
           ("3–6%", 3, 6), ("Importación >6%", 6, np.inf)]


def bucket_of(import_yoy_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= import_yoy_pct < hi or (hi == np.inf
                                         and import_yoy_pct >= lo):
            return name
    return BUCKETS[0][0]


def ols(x: pd.Series, y: pd.Series) -> dict:
    """Regresión descriptiva y = a + b·x (sin errores estándar)."""
    df = pd.DataFrame({"x": x, "y": y}).dropna()
    b = float(df["x"].cov(df["y"]) / df["x"].var())
    a = float(df["y"].mean() - b * df["x"].mean())
    return {"intercept": round(a, 3), "slope": round(b, 3),
            "corr": round(float(df["x"].corr(df["y"])), 3),
            "n": int(len(df))}


def lag_corrs(x: pd.Series, y: pd.Series, lags=range(-12, 13)) -> list:
    """corr(x en t, y en t+rezago): rezago + = x adelanta a y."""
    return [{"lag_months": int(l),
             "corr": round(float(x.corr(y.shift(-l))), 3)}
            for l in lags]


def build(fred: pd.DataFrame) -> dict:
    balance = monthly(fred["BOPGSTB"]) / 1000.0       # miles M USD/mes
    exports = monthly(fred["BOPTEXP"]) / 1000.0
    imports = monthly(fred["BOPTIMP"]) / 1000.0
    imp_px = monthly(fred["IR"])
    cpi = monthly(fred["CPIAUCSL"])
    # huecos tempranos en IR: reindexar a calendario mensual para que
    # pct_change(12) sea interanual de verdad, no de 12 filas
    full_idx = pd.date_range(imp_px.index[0], imp_px.index[-1], freq="ME")
    imp_px = imp_px.reindex(full_idx)
    cpi = cpi.reindex(pd.date_range(cpi.index[0], cpi.index[-1],
                                    freq="ME"))
    gdp_q = fred["GDP"].dropna().copy()
    gdp_q.index = gdp_q.index.to_period("Q").to_timestamp()
    # balanza trimestral anualizada / PIB SAAR (% PIB)
    bal_q = balance.resample("QE").sum()
    bal_q.index = bal_q.index.to_period("Q").to_timestamp()
    bal_gdp = (bal_q * 4 / gdp_q * 100).dropna()

    imp_yoy = (imp_px.pct_change(12) * 100).dropna()
    cpi_yoy = (cpi.pct_change(12) * 100).dropna()
    common = pd.DataFrame({"imp": imp_yoy, "cpi": cpi_yoy}).dropna()
    lags = lag_corrs(common["imp"], common["cpi"])
    best = max(lags, key=lambda r: r["corr"])
    regs = {f"lag{lag}": ols(common["imp"], common["cpi"].shift(-lag))
            for lag in (0, 3, 6)}
    # cambios 3m anualizados (menos suavizado que el interanual)
    imp_3m = ((imp_px / imp_px.shift(3)) ** 4 - 1) * 100
    cpi_3m = ((cpi / cpi.shift(3)) ** 4 - 1) * 100
    common3 = pd.DataFrame({"imp": imp_3m, "cpi": cpi_3m}).dropna()
    lags3 = lag_corrs(common3["imp"], common3["cpi"], range(0, 13))
    best3 = max(lags3, key=lambda r: r["corr"])

    df = common.copy()
    df["cpi_fwd6"] = df["cpi"].shift(-6)
    buckets = []
    for name, lo, hi in BUCKETS:
        g = df[(df["imp"] >= lo) & (df["imp"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(g)),
            "cpi_same_median_pct": round(float(g["cpi"].median()), 2)
            if len(g) else None,
            "cpi_fwd6_median_pct": round(float(g["cpi_fwd6"].median()), 2)
            if g["cpi_fwd6"].notna().any() else None,
            "cpi_change_fwd6_median_pp": round(float(
                (g["cpi_fwd6"] - g["cpi"]).median()), 2)
            if g["cpi_fwd6"].notna().any() else None})
    reg6 = regs["lag6"]
    grid = []
    for v in (-5, 0, 2, 4, 6, 10, 15):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"import_yoy_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "cpi_fwd6_median_pct": b["cpi_fwd6_median_pct"],
                     "cpi_implied_regression_pct": round(
                         reg6["intercept"] + reg6["slope"] * v, 2)})
    exp_yoy = exports.rolling(3).mean().pct_change(12) * 100
    imp_yoy_lvl = imports.rolling(3).mean().pct_change(12) * 100
    cur = {
        "balance_monthly_busd": round(float(balance.iloc[-1]), 1),
        "balance_asof": str(balance.index[-1].date()),
        "balance_12m_busd": round(float(balance.tail(12).sum()), 1),
        "balance_gdp_pct": round(float(bal_gdp.iloc[-1]), 2),
        "balance_gdp_asof": str(bal_gdp.index[-1].date()),
        "balance_gdp_percentile": pctile(bal_gdp, float(bal_gdp.iloc[-1])),
        "balance_gdp_min_pct": round(float(bal_gdp.min()), 2),
        "balance_gdp_min_date": str(bal_gdp.idxmin().date()),
        "balance_gdp_median_pct": round(float(bal_gdp.median()), 2),
        "exports_yoy_3m_pct": round(float(exp_yoy.dropna().iloc[-1]), 1),
        "imports_yoy_3m_pct": round(float(imp_yoy_lvl.dropna().iloc[-1]), 1),
        "import_price_yoy_pct": round(float(imp_yoy.iloc[-1]), 2),
        "import_price_asof": str(imp_yoy.index[-1].date()),
        "import_price_percentile": pctile(imp_yoy, float(imp_yoy.iloc[-1])),
        "cpi_yoy_pct": round(float(cpi_yoy.iloc[-1]), 2),
        "cpi_asof": str(cpi_yoy.index[-1].date()),
        "common_start": str(common.index[0].date()),
        "common_months": int(len(common)),
        "corr_same": regs["lag0"]["corr"],
        "best_lag_months": best["lag_months"], "best_lag_corr": best["corr"],
        "best_lag_3m_months": best3["lag_months"],
        "best_lag_3m_corr": best3["corr"],
        "pct_months_deficit": round(float((balance < 0).mean()) * 100, 1),
        "balance_start": str(balance.index[0].date()),
    }
    chart = common[common.index >= "1990-01-31"]
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "BOPGSTB, BOPTEXP, BOPTIMP, IR (precios "
                           "importación), CPIAUCSL, GDP",
                 "cutoff": cur["balance_asof"],
                 "note": "balanza bienes+servicios (no solo bienes); "
                         "interanual suaviza e infla correlaciones; "
                         "regresión descriptiva, no causal; energía/"
                         "demanda común mueven importación e IPC"},
        "current": cur, "lag_corrs": lags, "lag_corrs_3m": lags3,
        "regressions": regs, "buckets": buckets, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "import_yoy": [round(float(v), 2) for v in chart["imp"]],
                   "cpi_yoy": [round(float(v), 2) for v in chart["cpi"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred15(["BOPGSTB", "BOPTEXP", "BOPTIMP", "IR",
                        "CPIAUCSL", "GDP"], refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "trade_summary.json", out)
    write_js(ROOT / "docs" / "trade-data.js", "TRADE_DATA", out)
    c = out["current"]
    print(f"balanza {c['balance_monthly_busd']} mil M USD/mes "
          f"({c['balance_asof']}), {c['balance_gdp_pct']}% PIB; "
          f"precios importación {c['import_price_yoy_pct']}% i.a. vs IPC "
          f"{c['cpi_yoy_pct']}%; corr misma {c['corr_same']}, mejor "
          f"rezago {c['best_lag_months']}m ({c['best_lag_corr']})")


if __name__ == "__main__":
    main()
