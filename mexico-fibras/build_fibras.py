#!/usr/bin/env python3
"""FIBRAs contra el NAFTRAC: genera docs/fibras-data.js para docs/fibras.html.

Uso: .venv/bin/python mexico-fibras/build_fibras.py [--end 2026-12-11]
Datos: Yahoo Finance vía yfinance, precios ajustados por distribuciones y splits.
Ventana común desde que cotizan las cinco series. Canasta en partes iguales con
rebalanceo diario, sin costos ni impuestos. Sharpe con tasa libre de riesgo en cero.
Análisis y educación, no asesoramiento de inversión.
"""
from __future__ import annotations

import argparse
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "fibras-data.js"

LABELS = {
    "FIBRAPL14.MX": "Fibra Prologis (industrial)",
    "FUNO11.MX": "Fibra Uno (diversificada)",
    "FMTY14.MX": "Fibra Monterrey (industrial)",
    "DANHOS13.MX": "Fibra Danhos (comercial)",
    "NAFTRACISHRS.MX": "NAFTRAC (IPC)",
}
FIBRAS = ["FIBRAPL14.MX", "FUNO11.MX", "FMTY14.MX", "DANHOS13.MX"]
BENCH = "NAFTRACISHRS.MX"
START = "2014-12-01"


def stats(r: pd.Series) -> dict:
    """Múltiplo, CAGR por años calendario, volatilidad anual, peor caída y Sharpe (rf=0)."""
    wealth = (1 + r).cumprod()
    years = (r.index[-1] - r.index[0]).days / 365.25
    multiple = float(wealth.iloc[-1])
    cagr = multiple ** (1 / years) - 1
    vol = float(r.std(ddof=1) * np.sqrt(252))
    max_dd = float((wealth / wealth.cummax() - 1).min())
    sharpe0 = float(r.mean() * 252 / vol)
    return {
        "multiple": round(multiple, 2),
        "cagr_pct": round(cagr * 100, 1),
        "vol_pct": round(vol * 100, 1),
        "max_dd_pct": round(max_dd * 100, 1),
        "sharpe0": round(sharpe0, 2),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--end", default="2026-12-11", help="fecha de corte, inclusive (AAAA-MM-DD)")
    args = ap.parse_args()
    end_excl = (date.fromisoformat(args.end) + timedelta(days=1)).isoformat()
    tickers = FIBRAS + [BENCH]
    px = yf.download(tickers, start=START, end=end_excl, auto_adjust=True, progress=False)["Close"]
    px = px[tickers].dropna(how="any")  # ventana común: días con las cinco series
    rets = px.pct_change().dropna(how="any")
    rets["EW_FIBRAS"] = rets[FIBRAS].mean(axis=1)

    keys = ["EW_FIBRAS"] + tickers
    wealth = (1 + rets[keys]).cumprod() * 100
    first = pd.DataFrame([[100.0] * len(keys)], columns=keys, index=[px.index[0]])
    wealth = pd.concat([first, wealth])
    monthly = wealth.resample("ME").last()
    monthly.iloc[-1] = wealth.iloc[-1]

    data = {
        "cutoff": args.end,
        "window": [px.index[0].date().isoformat(), px.index[-1].date().isoformat()],
        "sessions": int(len(px)),
        "labels": LABELS,
        "stats": {k: stats(rets[k]) for k in keys},
        "corr_with_naf": {k: round(float(rets[k].corr(rets[BENCH])), 2) for k in FIBRAS},
        "corr_ew_naf": round(float(rets["EW_FIBRAS"].corr(rets[BENCH])), 2),
        "dates": [d.date().isoformat() for d in monthly.index],
        "series": {k: [round(float(v), 1) for v in monthly[k]] for k in keys},
        "source": "Yahoo Finance vía yfinance, precios ajustados. Análisis y educación, no asesoramiento.",
    }
    OUT.write_text("window.FIBRAS_DATA=" + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(json.dumps({k: data[k] for k in ("window", "sessions", "stats", "corr_with_naf", "corr_ew_naf")},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
