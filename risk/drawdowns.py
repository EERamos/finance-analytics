#!/usr/bin/env python3
"""Drawdown y tiempo de recuperación: SPY, XLP, SOXL.

Un episodio = de un máximo histórico (cierre) al siguiente cierre que lo
iguala o supera. Dentro: valle (peor cierre), profundidad, sesiones y
días calendario hasta el valle y hasta recuperar. Si al corte no ha
recuperado, el episodio queda abierto y se dice.
Ventanas según disponibilidad real: SPY desde 1993, XLP desde 1998
(no cubre 1990-97), SOXL desde 2010 (no cubre 2008). Precios ajustados:
la recuperación incluye dividendos reinvertidos, no solo precio.
Datos: yfinance. Análisis/educación únicamente — no es asesoramiento.
Uso: python risk/drawdowns.py [--refresh]
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from risk_data import load_risk_prices, series_payload, write_js  # noqa: E402

ASSETS = ["SPY", "XLP", "SOXL"]


def episodes(price: pd.Series) -> list[dict]:
    """Episodios peak→valle→recuperación sobre cierres diarios."""
    p = price.dropna()
    eps, peak_date, peak_val = [], p.index[0], p.iloc[0]
    trough_date, trough_val = peak_date, peak_val
    peak_i = 0
    for i, (dt, v) in enumerate(p.items()):
        if v >= peak_val:
            if trough_val < peak_val:  # cierra un episodio
                eps.append(_ep(p, peak_i, peak_date, peak_val,
                               trough_date, trough_val, dt, i))
            peak_date, peak_val, peak_i = dt, v, i
            trough_date, trough_val = dt, v
        elif v < trough_val:
            trough_date, trough_val = dt, v
    if trough_val < peak_val:  # episodio abierto al corte
        eps.append(_ep(p, peak_i, peak_date, peak_val,
                       trough_date, trough_val, None, len(p) - 1))
    return eps


def _ep(p, peak_i, peak_date, peak_val, trough_date, trough_val,
        rec_date, end_i) -> dict:
    trough_i = p.index.get_loc(trough_date)
    return {
        "peak_date": str(peak_date.date()),
        "trough_date": str(trough_date.date()),
        "recovery_date": str(rec_date.date()) if rec_date is not None else None,
        "depth_pct": round(float(trough_val / peak_val - 1) * 100, 1),
        "sessions_to_trough": int(trough_i - peak_i),
        "sessions_underwater": int(end_i - peak_i),
        "days_underwater": int(((rec_date or p.index[-1]) - peak_date).days),
        "years_underwater": round(((rec_date or p.index[-1]) - peak_date).days / 365.25, 1),
        "recovered": rec_date is not None,
        # subida necesaria desde el valle para volver al máximo: 1/(1+dd)-1
        "gain_needed_from_trough_pct": round(float(peak_val / trough_val - 1) * 100, 1),
    }


def analyse(px: pd.DataFrame) -> dict:
    out = {"assets": {}}
    dd = pd.DataFrame(index=px.index)
    for a in ASSETS:
        p = px[a].dropna()
        d = p / p.cummax() - 1
        dd[a] = (d * 100).reindex(px.index)
        eps = episodes(p)
        worst = sorted(eps, key=lambda e: e["depth_pct"])[:8]
        longest = max(eps, key=lambda e: e["days_underwater"])
        closed = [e for e in eps if e["recovered"]]
        out["assets"][a] = {
            "start": str(p.index[0].date()), "end": str(p.index[-1].date()),
            "max_drawdown_pct": round(float(d.min()) * 100, 1),
            "max_dd_date": str(d.idxmin().date()),
            "current_dd_pct": round(float(d.iloc[-1]) * 100, 1),
            "pct_sessions_underwater": round(float((d < -0.001).mean()) * 100, 1),
            "pct_sessions_dd10": round(float((d <= -0.10).mean()) * 100, 1),
            "pct_sessions_dd20": round(float((d <= -0.20).mean()) * 100, 1),
            "n_episodes": len(eps),
            "n_episodes_deeper_10pct": sum(1 for e in eps if e["depth_pct"] <= -10),
            "n_episodes_deeper_20pct": sum(1 for e in eps if e["depth_pct"] <= -20),
            # mediana solo entre episodios serios (≤−10%): la mediana de
            # todos sería ~0 porque la mayoría son retrocesos de días
            "median_years_underwater_deep10": round(float(np.median(
                [e["years_underwater"] for e in closed
                 if e["depth_pct"] <= -10])), 1) if any(
                     e["depth_pct"] <= -10 for e in closed) else None,
            "longest_episode": longest,
            "worst_episodes": worst,
        }
    out["series"] = series_payload(dd, ASSETS, nd=2)
    out["cutoff"] = str(px[ASSETS].dropna(how="all").index[-1].date())
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    px, source = load_risk_prices(refresh=args.refresh)
    res = analyse(px)
    res["source"] = source
    write_js("drawdown", "DRAWDOWN_DATA", res)
    print(json.dumps({k: v for k, v in res.items() if k != "series"},
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
