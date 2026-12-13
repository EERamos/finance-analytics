#!/usr/bin/env python3
"""LI. Equiponderado (RSP) vs capitalización (SPY): régimen top-heavy.

yfinance ajustado mensual, común desde 2003-05 (RSP no cubre el
dot-com). El ratio RSP/SPY es un proxy de concentración: cuando los
gigantes tiran del índice, el equiponderado se queda atrás. No es
medida pura de concentración (RSP carga sesgo a tamaño medio y
rebalancea trimestral vendiendo ganadores). Eras, exceso rodante,
drawdown relativo, test de reversión (exceso 12m pasado vs forward)
y mezcla RSP/SPY sin costes. Escenario: peso en RSP.
Uso: .venv/bin/python strategies/equal_weight_concentration.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE

ERAS = [("2003–2009", "2003-05-31", "2009-12-31"),
        ("2010–2019", "2010-01-31", "2019-12-31"),
        ("2020–2026", "2020-01-31", "2026-11-30")]


def max_drawdown(level: pd.Series) -> tuple[float, str]:
    dd = level / level.cummax() - 1
    return round(float(dd.min()) * 100, 1), str(dd.idxmin().date())


def _stats(px: pd.Series) -> dict:
    ret = px.pct_change().dropna()
    years = len(ret) / 12
    mult = float(px.iloc[-1] / px.iloc[0])
    dd, dd_date = max_drawdown(px)
    return {"multiple": round(mult, 2),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(ret.std()) * np.sqrt(12) * 100, 1),
            "max_dd_pct": dd, "max_dd_date": dd_date}


def build(prices: pd.DataFrame) -> dict:
    px = prices[["RSP", "SPY"]].resample("ME").last()
    px = px[px.index <= pd.Timestamp("2026-11-30")].dropna()
    ratio = px["RSP"] / px["SPY"]
    ratio_idx = ratio / ratio.iloc[0] * 100
    peak_date = ratio_idx.idxmax()
    rel_dd, rel_dd_date = max_drawdown(ratio_idx)
    ret = px.pct_change().dropna()
    excess_m = (ret["RSP"] - ret["SPY"]) * 100
    roll36 = ((px["RSP"] / px["RSP"].shift(36))
              / (px["SPY"] / px["SPY"].shift(36))) ** (1 / 3)
    roll36_pp = (roll36 - 1) * 100
    roll36_pp = roll36_pp.dropna()
    eras = []
    for name, a, b in ERAS:
        seg = px[(px.index >= a) & (px.index <= b)]
        yrs = (len(seg) - 1) / 12
        def cagr(col):
            return (float(seg[col].iloc[-1] / seg[col].iloc[0])
                    ** (1 / yrs) - 1) * 100
        eras.append({"era": name, "months": int(len(seg) - 1),
                     "rsp_cagr_pct": round(cagr("RSP"), 2),
                     "spy_cagr_pct": round(cagr("SPY"), 2),
                     "excess_cagr_pp": round(cagr("RSP") - cagr("SPY"), 2)})
    # reversión: exceso relativo 12m pasado vs forward 12m (solapado)
    rel12 = (ratio / ratio.shift(12) - 1) * 100
    fwd12 = (ratio.shift(-12) / ratio - 1) * 100
    rev = pd.DataFrame({"past": rel12, "fwd": fwd12}).dropna()
    qs = rev["past"].quantile([0.25, 0.75])
    rev_buckets = []
    for name, mask in [("Peor cuartil (RSP rezagado)", rev["past"] <= qs.iloc[0]),
                       ("Mitad central", (rev["past"] > qs.iloc[0])
                        & (rev["past"] < qs.iloc[1])),
                       ("Mejor cuartil (RSP líder)", rev["past"] >= qs.iloc[1])]:
        g = rev[mask]
        rev_buckets.append({
            "bucket": name, "months": int(len(g)),
            "past12_median_pct": round(float(g["past"].median()), 2),
            "fwd12_median_pct": round(float(g["fwd"].median()), 2),
            "fwd12_pct_positive": round(float((g["fwd"] > 0).mean()) * 100, 1)})
    blend = []
    for w in range(0, 101, 10):
        r = (w / 100) * ret["RSP"] + (1 - w / 100) * ret["SPY"]
        level = (1 + r).cumprod() * 100
        years = len(r) / 12
        dd, _ = max_drawdown(level)
        blend.append({"rsp_weight_pct": w,
                      "multiple": round(float(level.iloc[-1] / 100), 2),
                      "cagr_pct": round(
                          (float(level.iloc[-1] / 100) ** (1 / years) - 1)
                          * 100, 2),
                      "vol_pct": round(float(r.std()) * np.sqrt(12) * 100, 1),
                      "max_dd_pct": dd})
    cur = {
        "start_month": str(px.index[0].date()),
        "asof_month": str(px.index[-1].date()),
        "months": int(len(px) - 1),
        "ratio_index": round(float(ratio_idx.iloc[-1]), 1),
        "ratio_peak": round(float(ratio_idx.max()), 1),
        "ratio_peak_date": str(peak_date.date()),
        "vs_peak_pct": round(
            float(ratio_idx.iloc[-1] / ratio_idx.max() - 1) * 100, 1),
        "max_rel_dd_pct": rel_dd, "max_rel_dd_date": rel_dd_date,
        "roll36_current_pp": round(float(roll36_pp.iloc[-1]), 2),
        "roll36_pct_positive": round(
            float((roll36_pp > 0).mean()) * 100, 1),
        "roll36_worst_pp": round(float(roll36_pp.min()), 2),
        "roll36_best_pp": round(float(roll36_pp.max()), 2),
        "corr_monthly": round(float(ret["RSP"].corr(ret["SPY"])), 3),
        "corr_past12_fwd12_excess": round(
            float(rev["past"].corr(rev["fwd"])), 3),
        "excess_last12_pct": round(float(rel12.dropna().iloc[-1]), 2),
    }
    return {
        "meta": {"source": SOURCE, "series": "RSP, SPY",
                 "cutoff": cur["asof_month"],
                 "note": "mensual fin de mes, mes parcial excluido; "
                         "RSP desde 2003-05 (sin dot-com); proxy de "
                         "concentración con sesgo a tamaño medio; "
                         "mezcla sin costes ni impuestos"},
        "current": cur,
        "assets": {"RSP": _stats(px["RSP"]), "SPY": _stats(px["SPY"])},
        "eras": eras, "reversion_buckets": rev_buckets,
        "blend_grid": blend,
        "series": {"dates": [str(x.date()) for x in px.index],
                   "rsp_spy": [round(float(v), 1) for v in ratio_idx]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(["RSP", "SPY", "HG=F", "GC=F"], refresh=args.refresh,
                  cache_name="cache_wave13.csv")
    out = build(prices)
    write_json(ROOT / "outputs" / "equalweight_summary.json", out)
    write_js(ROOT / "docs" / "equalweight-data.js", "EQUALWEIGHT_DATA", out)
    c = out["current"]
    print(f"RSP/SPY {c['ratio_index']} ({c['asof_month']}, "
          f"{c['vs_peak_pct']}% vs pico {c['ratio_peak_date']}) "
          f"exceso 3a {c['roll36_current_pp']} pp/año "
          f"corr reversión {c['corr_past12_fwd12_excess']}")


if __name__ == "__main__":
    main()
