#!/usr/bin/env python3
"""¿Se rompe la diversificación en crisis? Correlaciones rodantes vs SPY.

Pares: SPY-XLP (defensivo), SPY-SMH (semiconductores), SPY-SOXL (3x),
SPY-TLT (bonos largos), SPY-IEF (bonos intermedios). Correlación de
Pearson de retornos diarios simples, ventanas rodantes de 63 y 252
sesiones, más correlación y retorno dentro de ventanas de crisis
elegidas y documentadas (no optimizadas):
  GFC    2008-09-01 → 2009-03-31  (quiebra Lehman → suelo bursátil)
  COVID  2020-02-19 → 2020-03-23  (máximo SPY → valle SPY, verificado)
  2022   2022-01-01 → 2022-12-31  (año de inflación/tasas: acciones y
                                   bonos cayeron a la vez)
  Calma  2017-01-01 → 2017-12-31  (año tranquilo, como contraste)
Disponibilidad honesta: TLT/IEF desde 2002-07-30 y XLP desde 1998
cubren 2008; SOXL desde 2010-03-11 NO cubre la GFC (SMH sí, desde 2000).
Correlación ≠ cobertura: un activo puede correlacionar poco y aun así
caer mucho; por eso cada ventana muestra también el retorno de cada pata.
Datos: yfinance, precios ajustados. Análisis/educación, no asesoramiento.
Uso: python risk/correlations.py [--refresh]
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from risk_data import load_risk_prices, series_payload, write_js  # noqa: E402

PAIRS = ["XLP", "SMH", "SOXL", "TLT", "IEF"]
WINDOWS = {
    "gfc":   ("Crisis financiera 2008–09", "2008-09-01", "2009-03-31"),
    "covid": ("COVID feb–mar 2020", "2020-02-19", "2020-03-23"),
    "y2022": ("2022: inflación y tasas", "2022-01-01", "2022-12-31"),
    "calm":  ("2017: año en calma", "2017-01-01", "2017-12-31"),
}
# Las ventanas de año calendario miden el rendimiento desde el último cierre
# del año anterior, como cualquier rendimiento anual publicado. Las de crisis
# miden de cierre a cierre dentro de la ventana (pico a valle en COVID).
CALENDAR_YEAR = {"y2022", "calm"}


def rolling_corr(rets: pd.DataFrame, other: str, window: int) -> pd.Series:
    return rets["SPY"].rolling(window).corr(rets[other])


def window_stats(px: pd.DataFrame, rets: pd.DataFrame,
                 start: str, end: str, from_prev_close: bool = False) -> dict:
    out = {}
    for a in ["SPY"] + PAIRS:
        p = px[a].loc[start:end].dropna()
        if len(p) < 10:  # activo no existía en la ventana
            out[a] = None
            continue
        base = p.iloc[0]
        if from_prev_close:
            prev = px[a].loc[:start].dropna()
            prev = prev[prev.index < pd.Timestamp(start)]
            if len(prev):
                base = prev.iloc[-1]
        entry = {"return_pct": round(float(p.iloc[-1] / base - 1) * 100, 1),
                 "n_sessions": int(len(p))}
        if a != "SPY":
            r = rets[["SPY", a]].loc[start:end].dropna()
            entry["corr_vs_spy"] = (round(float(r["SPY"].corr(r[a])), 2)
                                    if len(r) >= 10 else None)
        out[a] = entry
    return out


def analyse(px: pd.DataFrame) -> dict:
    cols = ["SPY"] + PAIRS
    # retornos por activo en su calendario, alineados a sesiones de SPY
    rets = pd.concat({c: px[c].dropna().pct_change() for c in cols}, axis=1)
    rets = rets.loc[px["SPY"].dropna().index]
    out = {"pairs": {}, "windows": {}, "availability": {}}
    chart = pd.DataFrame(index=px.index)
    for a in PAIRS:
        p = px[a].dropna()
        out["availability"][a] = str(p.index[0].date())
        c63, c252 = rolling_corr(rets, a, 63), rolling_corr(rets, a, 252)
        chart[a + "63"], chart[a + "252"] = c63, c252
        full = rets[["SPY", a]].dropna()
        out["pairs"][a] = {
            "full_corr": round(float(full["SPY"].corr(full[a])), 2),
            "full_start": str(full.index[0].date()),
            "corr63_now": round(float(c63.dropna().iloc[-1]), 2),
            "corr252_now": round(float(c252.dropna().iloc[-1]), 2),
            "corr252_median": round(float(c252.median()), 2),
            "corr252_min": round(float(c252.min()), 2),
            "corr252_min_date": str(c252.idxmin().date()),
            "corr252_max": round(float(c252.max()), 2),
            "corr252_max_date": str(c252.idxmax().date()),
            "pct_time_corr252_negative": round(float((c252.dropna() < 0).mean()) * 100, 1),
        }
    for key, (label, s, e) in WINDOWS.items():
        out["windows"][key] = {"label": label, "start": s, "end": e,
                               "assets": window_stats(px, rets, s, e,
                                                      key in CALENDAR_YEAR)}
    # verificación: máximo/valle de SPY en torno al COVID
    spy = px["SPY"].loc["2020-01-01":"2020-06-30"].dropna()
    out["covid_spy_peak"] = str(spy.idxmax().date()) if len(spy) else None
    out["covid_spy_trough"] = (str(spy.loc[spy.idxmax():].idxmin().date())
                               if len(spy) else None)
    chart_cols = [a + w for a in PAIRS for w in ("63", "252")]
    # series_payload baja a minúsculas: xlp63, xlp252, ...
    out["series"] = series_payload(chart, chart_cols, nd=3)
    out["cutoff"] = str(px[cols].dropna(how="all").index[-1].date())
    out["crisis_bands"] = [{"label": v[0], "start": v[1], "end": v[2]}
                           for k, v in WINDOWS.items() if k != "calm"]
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    px, source = load_risk_prices(refresh=args.refresh)
    res = analyse(px)
    res["source"] = source
    write_js("correlation", "CORRELATION_DATA", res)
    print(json.dumps({k: v for k, v in res.items() if k != "series"},
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
