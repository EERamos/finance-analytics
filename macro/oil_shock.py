#!/usr/bin/env python3
"""XLVIII. Shock petrolero: WTI contra SPY y cobertura XLE.

WTI spot Cushing FRED DCOILWTICO (diario; mensual = último dato del
mes, mes parcial excluido) contra SPY y XLE mensuales (yfinance
ajustado, común desde 1999). Meses de spike (WTI mensual >15% y
>25%): retorno contemporáneo y forward de SPY/XLE, y si un 10% en
XLE amortiguó el mes. Buckets por retorno mensual del petróleo.
Spot no es futuro: sin roll yield; XLE es renta variable energética,
no petróleo. Escenario: shock mensual supuesto -> bucket histórico.
Uso: .venv/bin/python macro/oil_shock.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.fred_wave11 import pctile
from common.fred_wave12 import load_fred12, SOURCE as FRED_SOURCE

BUCKETS = [("<−15%", -np.inf, -15), ("−15 a −5%", -15, -5),
           ("−5 a +5%", -5, 5), ("+5 a +15%", 5, 15),
           ("+15 a +25%", 15, 25), (">+25%", 25, np.inf)]


def bucket_of(oil_ret_pct: float) -> str:
    """Etiqueta del bucket de retorno mensual del WTI."""
    for name, lo, hi in BUCKETS:
        if lo <= oil_ret_pct < hi or (hi == np.inf and oil_ret_pct >= lo):
            return name
    return BUCKETS[0][0]


def _fwd_median(ret_fwd: pd.Series, mask: pd.Series) -> dict:
    s = ret_fwd[mask].dropna()
    return {"n": int(len(s)),
            "median_pct": round(float(s.median()), 2) if len(s) else None,
            "mean_pct": round(float(s.mean()), 2) if len(s) else None,
            "pct_positive": round(float((s > 0).mean()) * 100, 1)
            if len(s) else None}


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    wti_d = fred["DCOILWTICO"].dropna()
    wti_m = wti_d.resample("ME").last()
    px = prices[["SPY", "XLE"]].resample("ME").last()
    df = pd.DataFrame({"wti": wti_m, "spy": px["SPY"], "xle": px["XLE"]})
    df = df[df.index <= pd.Timestamp("2026-11-30")].dropna()
    df["oil_ret"] = df["wti"].pct_change() * 100
    df["spy_ret"] = df["spy"].pct_change() * 100
    df["xle_ret"] = df["xle"].pct_change() * 100
    df["blend90_ret"] = 0.9 * df["spy_ret"] + 0.1 * df["xle_ret"]
    d = df.dropna(subset=["oil_ret"]).copy()
    buckets = []
    for name, lo, hi in BUCKETS:
        mask = (d["oil_ret"] >= lo) & (d["oil_ret"] < hi)
        g = d[mask]
        buckets.append({
            "bucket": name, "months": int(len(g)),
            "spy_same_median_pct": round(float(g["spy_ret"].median()), 2),
            "xle_same_median_pct": round(float(g["xle_ret"].median()), 2),
            "blend90_same_median_pct": round(
                float(g["blend90_ret"].median()), 2),
            "spy_fwd6_median_pct": _fwd_median(
                (d["spy"].shift(-6) / d["spy"] - 1) * 100,
                mask)["median_pct"]})
    spikes = {}
    for thr in (15, 25):
        mask = d["oil_ret"] > thr
        spikes[f"gt{thr}"] = {
            "months": int(mask.sum()),
            "spy_same": _fwd_median(d["spy_ret"], mask),
            "xle_same": _fwd_median(d["xle_ret"], mask),
            "blend90_same": _fwd_median(d["blend90_ret"], mask),
            "xle_minus_spy_median_pp": round(
                float((d.loc[mask, "xle_ret"]
                       - d.loc[mask, "spy_ret"]).median()), 2),
            **{f"spy_fwd{h}m": _fwd_median(
                (d["spy"].shift(-h) / d["spy"] - 1) * 100, mask)
               for h in (1, 3, 6, 12)},
            **{f"xle_fwd{h}m": _fwd_median(
                (d["xle"].shift(-h) / d["xle"] - 1) * 100, mask)
               for h in (6, 12)}}
    top_spikes = d.nlargest(8, "oil_ret")
    worst_spy = d.nsmallest(max(10, len(d) // 10), "spy_ret")
    def port_stats(ret_col):
        level = (1 + d[ret_col] / 100).cumprod()
        years = len(d) / 12
        dd = level / level.cummax() - 1
        return {"cagr_pct": round(
                    (float(level.iloc[-1]) ** (1 / years) - 1) * 100, 2),
                "vol_pct": round(float(d[ret_col].std())
                                 * np.sqrt(12), 1),
                "max_dd_pct": round(float(dd.min()) * 100, 1)}
    cur = {
        "wti_usd": round(float(wti_d.iloc[-1]), 2),
        "wti_asof": str(wti_d.index[-1].date()),
        "wti_percentile": pctile(wti_d, float(wti_d.iloc[-1])),
        "wti_max_usd": round(float(wti_d.max()), 2),
        "wti_max_date": str(wti_d.idxmax().date()),
        "wti_min_usd": round(float(wti_d.min()), 2),
        "wti_min_date": str(wti_d.idxmin().date()),
        "wti_vs_max_pct": round(
            float(wti_d.iloc[-1] / wti_d.max() - 1) * 100, 1),
        "monthly_asof": str(d.index[-1].date()),
        "last_month_oil_ret_pct": round(float(d["oil_ret"].iloc[-1]), 2),
        "months": int(len(d)),
        "corr_oil_spy_monthly": round(
            float(d["oil_ret"].corr(d["spy_ret"])), 3),
        "corr_oil_xle_monthly": round(
            float(d["oil_ret"].corr(d["xle_ret"])), 3),
        "corr_spy_xle_monthly": round(
            float(d["spy_ret"].corr(d["xle_ret"])), 3),
        "xle_median_in_worst_spy_decile_pct": round(
            float(worst_spy["xle_ret"].median()), 2),
        "spy_median_in_worst_decile_pct": round(
            float(worst_spy["spy_ret"].median()), 2),
    }
    grid = []
    for shock in range(-30, 41, 10):
        b = next(x for x in buckets if x["bucket"] == bucket_of(shock))
        grid.append({"shock_pct": shock, "bucket": b["bucket"],
                     "months": b["months"],
                     "spy_same_median_pct": b["spy_same_median_pct"],
                     "xle_same_median_pct": b["xle_same_median_pct"],
                     "blend90_same_median_pct":
                         b["blend90_same_median_pct"]})
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DCOILWTICO, SPY, XLE",
                 "cutoff": cur["wti_asof"],
                 "monthly_cutoff": cur["monthly_asof"],
                 "note": "WTI spot fin de mes (sin roll de futuros); "
                         "XLE es renta variable, no petróleo; "
                         "forward solapado descriptivo"},
        "current": cur, "buckets": buckets, "spikes": spikes,
        "top_spike_months": [
            {"month": str(i.date()), "oil_ret_pct": round(float(r.oil_ret), 1),
             "spy_ret_pct": round(float(r.spy_ret), 1),
             "xle_ret_pct": round(float(r.xle_ret), 1)}
            for i, r in top_spikes.iterrows()],
        "portfolios": {"spy": port_stats("spy_ret"),
                       "blend90_10_xle": port_stats("blend90_ret"),
                       "xle": port_stats("xle_ret")},
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in d.index],
                   "wti": [round(float(v), 2) for v in d["wti"]],
                   "oil_ret_pct": [round(float(v), 1)
                                   for v in d["oil_ret"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred12(["DCOILWTICO"], refresh=args.refresh)
    prices = load(["SPY", "IWM", "IWD", "IWF", "XLE"],
                  refresh=False, cache_name="cache_wave12.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "oil_summary.json", out)
    write_js(ROOT / "docs" / "oil-data.js", "OIL_DATA", out)
    c = out["current"]
    print(f"WTI ${c['wti_usd']} ({c['wti_asof']}, pct {c['wti_percentile']}) "
          f"spikes>15% {out['spikes']['gt15']['months']} meses "
          f"SPY mismo mes mediano "
          f"{out['spikes']['gt15']['spy_same']['median_pct']}%")


if __name__ == "__main__":
    main()
