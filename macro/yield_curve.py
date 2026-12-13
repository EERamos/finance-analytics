#!/usr/bin/env python3
"""Curva de tipos EE. UU. e inversión 10a-3m (ola 5) — datos reales.

Series yfinance (rendimientos en %): ^IRX (letras 13 semanas, desde
1960), ^FVX (5 años, 1962), ^TNX (10 años, 1962), ^TYX (30 años, 1977).
Ojo: ^IRX es el rendimiento de descuento de la letra a 13 semanas, no
exactamente el tipo a 3 meses de FRED (DGS3MO); se declara en el sitio.
Episodio de inversión: tramo de sesiones consecutivas con spread
10a-3m < 0; se publican los de >= 20 sesiones (los flickers de pocos
días se cuentan aparte). Retornos forward de SPY tras el primer día de
cada episodio >= 60 sesiones con SPY disponible: descriptivo, n
pequeño, sin afirmación causal ni de recesión (no hay datos NBER aquí).
Análisis/educación, no asesoramiento.

Uso: python macro/yield_curve.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "common"))
from market_data import load, write_js, write_json, SOURCE  # noqa: E402

TENORS = [("^IRX", "3 meses", 0.25), ("^FVX", "5 años", 5.0),
          ("^TNX", "10 años", 10.0), ("^TYX", "30 años", 30.0)]


def episodes(spread: pd.Series, min_sessions: int = 20) -> list[dict]:
    inv = spread < 0
    out, start = [], None
    for i, (d, v) in enumerate(inv.items()):
        if v and start is None:
            start = i
        if start is not None and (not v or i == len(inv) - 1):
            end = i if v and i == len(inv) - 1 else i - 1
            n = end - start + 1
            if n >= min_sessions:
                seg = spread.iloc[start:end + 1]
                out.append({"start": str(spread.index[start].date()),
                            "end": str(spread.index[end].date()),
                            "sessions": int(n),
                            "min_spread_pp": round(float(seg.min()), 2),
                            "min_date": str(seg.idxmin().date()),
                            "ongoing": bool(v and i == len(inv) - 1)})
            start = None
    return out


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    px = load([t for t, _, _ in TENORS] + ["SPY"], refresh=args.refresh)
    cutoff = str(px["^TNX"].dropna().index[-1].date())
    y = px[[t for t, _, _ in TENORS]].copy()
    spread = (y["^TNX"] - y["^IRX"]).dropna()  # pp, desde 1962
    eps = episodes(spread)
    flickers = episodes(spread, 1)
    n_flicker = sum(1 for e in flickers if e["sessions"] < 20)

    latest = y.dropna().iloc[-1]
    common = y.dropna()  # 4 patas: desde 1977
    med_curve = common.median()
    deepest_day = spread.idxmin(); steepest_day = spread.idxmax()

    def curve_at(day) -> list:
        row = y.loc[:day].dropna().iloc[-1]
        return [{"tenor": label, "years": yrs, "yield_pct": round(float(row[t]), 2)}
                for t, label, yrs in TENORS]

    snapshots = [
        {"key": "latest", "label": f"Última sesión ({cutoff})",
         "curve": curve_at(y.dropna().index[-1])},
        {"key": "median", "label": f"Mediana {common.index[0].year}–{common.index[-1].year} (4 patas)",
         "curve": [{"tenor": label, "years": yrs,
                    "yield_pct": round(float(med_curve[t]), 2)}
                   for t, label, yrs in TENORS]},
        {"key": "deepest", "label": f"Inversión más profunda ({deepest_day.date()})",
         "curve": curve_at(deepest_day)},
        {"key": "steepest", "label": f"Curva más empinada ({steepest_day.date()})",
         "curve": curve_at(steepest_day)},
    ]

    # forward SPY tras inicio de episodio largo (solo era SPY)
    spy = px["SPY"].dropna()
    fwd_rows = []
    for e in eps:
        if e["sessions"] < 60:
            continue
        d0 = pd.Timestamp(e["start"])
        pos = spy.index.searchsorted(d0)
        if pos >= len(spy) or spy.index[pos] > d0 + pd.Timedelta(days=7):
            continue
        row = {"episode_start": e["start"], "sessions": e["sessions"]}
        for months, days in [(6, 126), (12, 252), (24, 504)]:
            j = pos + days
            row[f"spy_fwd_{months}m_pct"] = (
                round(100 * float(spy.iloc[j] / spy.iloc[pos] - 1), 1)
                if j < len(spy) else None)
        fwd_rows.append(row)
    base_fwd = {}
    for months, days in [(6, 126), (12, 252), (24, 504)]:
        r = spy.shift(-days) / spy - 1
        base_fwd[f"spy_fwd_{months}m_median_pct"] = round(100 * float(r.median()), 1)

    weekly = spread.resample("W-FRI").last().dropna()
    payload = {
        "meta": {"source": SOURCE + "; rendimientos ^IRX/^FVX/^TNX/^TYX en %",
                 "cutoff": cutoff,
                 "spread_start": str(spread.index[0].date()),
                 "irx_note": "^IRX es descuento de letra a 13 semanas, no DGS3MO de FRED",
                 "inverted_days_pct": round(100 * float((spread < 0).mean()), 1),
                 "n_episodes_20": len(eps), "n_flickers_under_20": int(n_flicker),
                 "longest_episode": max(eps, key=lambda e: e["sessions"]) if eps else None,
                 "current_spread_pp": round(float(spread.iloc[-1]), 2),
                 "current_spread_percentile": round(
                     100 * float((spread < spread.iloc[-1]).mean()), 1),
                 "spread_median_pp": round(float(spread.median()), 2),
                 "deepest": {"date": str(deepest_day.date()),
                             "spread_pp": round(float(spread.min()), 2)},
                 "steepest": {"date": str(steepest_day.date()),
                              "spread_pp": round(float(spread.max()), 2)},
                 "latest_yields": {label: round(float(latest[t]), 2)
                                   for t, label, _ in TENORS},
                 "base_forward": base_fwd},
        "episodes": eps, "forward_after_inversion": fwd_rows,
        "snapshots": snapshots,
        "series": {"dates": [str(d.date()) for d in weekly.index],
                   "spread_pp": [round(float(v), 3) for v in weekly]},
    }
    write_js(ROOT / "docs" / "yield-data.js", "YIELD_DATA", payload)
    write_json(ROOT / "outputs" / "yield_summary.json",
               {k: payload[k] for k in payload if k != "series"})
    print("corte", cutoff, "spread", payload["meta"]["current_spread_pp"],
          "pp pctil", payload["meta"]["current_spread_percentile"],
          "| invertido", payload["meta"]["inverted_days_pct"], "% días desde",
          payload["meta"]["spread_start"])
    print("episodios>=20s:", len(eps), "flickers:", n_flicker)
    for e in eps:
        print(" ", e)
    print("forward:", fwd_rows, base_fwd)
    print("snapshots:", [(s["key"], [c["yield_pct"] for c in s["curve"]])
                          for s in snapshots])


if __name__ == "__main__":
    main()
