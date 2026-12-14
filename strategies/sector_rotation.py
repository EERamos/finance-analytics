#!/usr/bin/env python3
"""Rotación sectorial XLP (consumo defensivo) vs XLK (tecnología).

Mide -no predice- la fuerza relativa: ratio XLK/XLP, retornos rodantes de
12 meses, correlación rodante, drawdowns y tabla por año calendario.
Datos: misma caché/fuente que soxl_timing.py (yfinance, ajustados).
Análisis/educación únicamente, no es asesoramiento de inversión.
Uso: python strategies/sector_rotation.py
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soxl_timing import load_prices, ROOT  # noqa: E402


def analyse(px: pd.DataFrame) -> dict:
    d = px[["XLP", "XLK", "SPY"]].dropna().copy()
    ratio = d["XLK"] / d["XLP"]
    out = {"start": str(d.index[0].date()), "end": str(d.index[-1].date()),
           "ratio_now": round(float(ratio.iloc[-1]), 3),
           "ratio_percentile": round(float((ratio <= ratio.iloc[-1]).mean() * 100), 1),
           "ratio_max": round(float(ratio.max()), 3),
           "ratio_max_date": str(ratio.idxmax().date()),
           "ratio_min": round(float(ratio.min()), 3),
           "ratio_min_date": str(ratio.idxmin().date())}
    for c in ["XLP", "XLK", "SPY"]:
        eq = d[c] / d[c].iloc[0]
        years = (d.index[-1] - d.index[0]).days / 365.25
        r = d[c].pct_change().dropna()
        out[c] = {"multiple": round(float(eq.iloc[-1]), 2),
                  "cagr_pct": round(float(eq.iloc[-1] ** (1 / years) - 1) * 100, 2),
                  "vol_pct": round(float(r.std() * np.sqrt(252)) * 100, 1),
                  "max_drawdown_pct": round(float((eq / eq.cummax() - 1).min()) * 100, 1)}
    # retornos rodantes 12m (252 sesiones): ¿con qué frecuencia gana XLK?
    r12 = d[["XLP", "XLK"]].pct_change(252).dropna()
    out["rolling12m"] = {
        "xlk_wins_pct": round(float((r12["XLK"] > r12["XLP"]).mean() * 100), 1),
        "median_gap_pp": round(float((r12["XLK"] - r12["XLP"]).median()) * 100, 1),
        "xlp_now_pct": round(float(r12["XLP"].iloc[-1]) * 100, 1),
        "xlk_now_pct": round(float(r12["XLK"].iloc[-1]) * 100, 1)}
    corr = d["XLP"].pct_change().rolling(252).corr(d["XLK"].pct_change()).dropna()
    out["corr252_now"] = round(float(corr.iloc[-1]), 2)
    out["corr252_median"] = round(float(corr.median()), 2)
    # años calendario con base en el cierre del año anterior (no en el primer cierre del año)
    yrs, prev = [], None
    for y, g in d.groupby(d.index.year):
        if len(g) >= 100:
            base = prev if prev is not None else g.iloc[0]
            row = {"year": int(y)}
            for c in ["XLP", "XLK"]:
                row[c.lower() + "_pct"] = round(
                    float(g[c].iloc[-1] / base[c] - 1) * 100, 1)
            row["winner"] = "XLK" if row["xlk_pct"] > row["xlp_pct"] else "XLP"
            yrs.append(row)
        prev = g.iloc[-1]
    out["years"] = yrs
    out["xlk_years_won"] = sum(1 for y in yrs if y["winner"] == "XLK")
    # series semanales para la web
    wk = pd.DataFrame({"ratio": ratio / ratio.iloc[0],
                       "xlp": d["XLP"] / d["XLP"].iloc[0],
                       "xlk": d["XLK"] / d["XLK"].iloc[0]})
    key = wk.index.isocalendar()
    wk["_yw"] = list(zip(key["year"].astype(int), key["week"].astype(int)))
    wk = wk[~wk.duplicated("_yw", keep="last")].drop(columns="_yw")
    out["series"] = {"dates": [str(x.date()) for x in wk.index],
                     **{c: [round(float(v), 4) for v in wk[c]]
                        for c in ["ratio", "xlp", "xlk"]}}
    return out


def main() -> int:
    px, source = load_prices()
    res = analyse(px.sort_index())
    res["source"] = ("yfinance (Yahoo Finance, precios ajustados)" if "yfinance" in source else source)
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "sector-data.js").write_text(
        "window.SECTOR_DATA = " + json.dumps(res) + ";\n", encoding="utf-8")
    (ROOT / "outputs" / "sector_summary.json").write_text(
        json.dumps({k: v for k, v in res.items() if k != "series"},
                   indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k not in ("series", "years")},
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
