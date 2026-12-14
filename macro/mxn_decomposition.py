#!/usr/bin/env python3
"""Peso/dólar: descomposición en MXN de un ETF de EE. UU. (ola 5).

Educativo y genérico (sin datos personales): SPY en USD frente a SPY
valorado en pesos, precio_MXN = precio_USD × USDMXN (MXN=X, pesos por
dólar; si sube, el peso se deprecia y suma al retorno en MXN).
Descomposición exacta en logaritmos: ln(1+R_mxn) = ln(1+R_usd) +
ln(1+R_fx); en la tabla anual se muestra la identidad multiplicativa
(1+R_mxn) = (1+R_usd)(1+R_fx). Dividendos: SPY ajustado los incluye;
el tipo de cambio es spot de cierre Yahoo, no FIX de Banxico (límite
declarado). Sin comisiones de conversión ni impuestos. Es el efecto
que ve quien compra un ETF de EE. UU. listado en México (p. ej. vía
SIC) sin cobertura cambiaria. Análisis/educación, no asesoramiento.

Uso: python macro/mxn_decomposition.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "common"))
from market_data import load, write_js, write_json, SOURCE  # noqa: E402

WINDOWS = [("GFC (2008-09 → 2009-03)", "2008-09-01", "2009-03-31"),
           ("COVID (2020-02-19 → 2020-03-23)", "2020-02-19", "2020-03-23"),
           ("2022 (tasas)", "2022-01-01", "2022-12-31")]
CALENDAR_YEAR = {"2022 (tasas)"}


def block(spy: pd.Series, fx: pd.Series, a=None, b=None,
          from_prev_close: bool = False) -> dict:
    """Rendimiento de a a b. Con from_prev_close (años calendario), la base es
    el último cierre anterior a `a`, como en cualquier rendimiento anual; si no
    lo hay (primer año de la serie), la base es el primer cierre de la ventana."""
    s = spy.loc[a:b] if a else spy
    f = fx.loc[s.index]
    s0, f0 = s.iloc[0], f.iloc[0]
    if from_prev_close and a is not None:
        prev = spy.index[spy.index < pd.Timestamp(a)]
        if len(prev):
            s0, f0 = spy.loc[prev[-1]], fx.loc[prev[-1]]
    r_usd = s.iloc[-1] / s0 - 1
    r_fx = f.iloc[-1] / f0 - 1
    r_mxn = (s.iloc[-1] * f.iloc[-1]) / (s0 * f0) - 1
    return {"start": str(s.index[0].date()), "end": str(s.index[-1].date()),
            "spy_usd_pct": round(100 * float(r_usd), 1),
            "fx_pct": round(100 * float(r_fx), 1),
            "spy_mxn_pct": round(100 * float(r_mxn), 1),
            "fx_start": round(float(f0), 2),
            "fx_end": round(float(f.iloc[-1]), 2)}


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    px = load(["SPY", "MXN=X"], refresh=args.refresh).dropna()
    spy, fx = px["SPY"], px["MXN=X"]
    cutoff = str(px.index[-1].date())
    years = (px.index[-1] - px.index[0]).days / 365.25

    def cagr(series: pd.Series) -> float:
        return round(100 * ((series.iloc[-1] / series.iloc[0]) ** (1 / years) - 1), 2)

    d_usd = np.log(spy / spy.shift(1)).dropna()
    d_fx = np.log(fx / fx.shift(1)).reindex(d_usd.index)
    d_mxn = d_usd + d_fx
    vol = lambda d: round(100 * float(d.std(ddof=1) * np.sqrt(252)), 1)  # noqa: E731
    dd = lambda s: round(100 * float((s / s.cummax() - 1).min()), 1)  # noqa: E731
    corr = float(d_usd.corr(d_fx))
    beta_fx = float(np.cov(d_fx, d_usd)[0, 1] / np.var(d_usd, ddof=1))

    # tabla anual (años completos + parcial etiquetado)
    annual = []
    for yr, grp in px.groupby(px.index.year):
        if len(grp) < 50:
            continue
        row = block(spy, fx, f"{yr}-01-01", f"{yr}-12-31", from_prev_close=True)
        row["year"] = int(yr)
        row["partial"] = bool(yr == px.index[-1].year or yr == px.index[0].year)
        annual.append(row)
    windows = [{"label": label, **block(spy, fx, a, b, label in CALENDAR_YEAR)}
               for label, a, b in WINDOWS]
    fx_helps = [r for r in annual if r["spy_usd_pct"] < 0]
    weekly = px.resample("W-FRI").last().dropna()
    eq_usd = weekly["SPY"] / weekly["SPY"].iloc[0]
    eq_mxn = (weekly["SPY"] * weekly["MXN=X"]) / (weekly["SPY"].iloc[0] * weekly["MXN=X"].iloc[0])

    payload = {
        "meta": {"source": SOURCE + "; MXN=X spot de cierre Yahoo (no FIX Banxico)",
                 "cutoff": cutoff, "start": str(px.index[0].date()),
                 "sessions": int(len(px)), "years": round(years, 1),
                 "fx_latest": round(float(fx.iloc[-1]), 2),
                 "fx_start": round(float(fx.iloc[0]), 2),
                 "cagr_usd_pct": cagr(spy), "cagr_fx_pct": cagr(fx),
                 "cagr_mxn_pct": cagr(spy * fx),
                 "vol_usd_pct": vol(d_usd), "vol_fx_pct": vol(d_fx),
                 "vol_mxn_pct": vol(d_mxn),
                 "max_dd_usd_pct": dd(spy), "max_dd_mxn_pct": dd(spy * fx),
                 "corr_daily_asset_fx": round(corr, 2),
                 "beta_fx_on_asset": round(beta_fx, 2),
                 "down_years": len(fx_helps),
                 "down_years_fx_cushioned": int(sum(
                     1 for r in fx_helps if r["fx_pct"] > 0)),
                 "identity": "(1+R_mxn) = (1+R_usd) × (1+R_fx)"},
        "annual": annual, "windows": windows,
        "series": {"dates": [str(d.date()) for d in weekly.index],
                   "spy_usd": [round(float(v), 4) for v in eq_usd],
                   "spy_mxn": [round(float(v), 4) for v in eq_mxn]},
    }
    write_js(ROOT / "docs" / "mxn-data.js", "MXN_DATA", payload)
    write_json(ROOT / "outputs" / "mxn_summary.json",
               {k: payload[k] for k in payload if k != "series"})
    m = payload["meta"]
    print(m)
    print("ventanas:", windows)
    print("años SPY<0:", [(r["year"], r["spy_usd_pct"], r["fx_pct"], r["spy_mxn_pct"])
                           for r in fx_helps])


if __name__ == "__main__":
    main()
