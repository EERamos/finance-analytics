#!/usr/bin/env python3
"""LXXII. Bitcoin como clase de activo: regímenes de volatilidad,
correlación rodante con QQQ y tiempos de recuperación.

Complementa la sección XXI (oro/bitcoin como diversificadores):
aquí BTC-USD muestreado en sesiones de QQQ (cotiza 7 días; el fin
de semana entra en el lunes), desde 2014-09-17 en Yahoo.
Volatilidad realizada 90 sesiones anualizada (×√252, sesiones, no
días naturales), correlación rodante 90 sesiones BTC-QQQ, buckets
de volatilidad -> retorno BTC +90 sesiones (solapado diario) y
episodios de drawdown pico-valle-recuperación (recuperar = volver
al máximo previo; el episodio abierto se marca sin recuperación).
Sin custodia, spreads de exchange, forks ni impuestos.
Uso: risk/crypto_vol_regimes.py [--refresh]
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

BUCKETS = [("Vol 90s <40%", -np.inf, 40), ("40–60%", 40, 60),
           ("60–90%", 60, 90), ("Vol 90s >90%", 90, np.inf)]


def bucket_of(vol90_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= vol90_pct < hi or (hi == np.inf
                                    and vol90_pct >= lo):
            return name
    return BUCKETS[0][0]


def drawdown_episodes(px: pd.Series) -> list[dict]:
    """Episodios pico->valle->recuperación (máximo previo)."""
    dd = px / px.cummax() - 1
    eps, in_dd = [], False
    peak_date = px.index[0]
    start = trough = None
    min_dd = 0.0
    for date in px.index:
        if dd[date] == 0:
            if in_dd:
                eps.append((peak_date, trough, min_dd, date))
                in_dd = False
            peak_date = date
        elif not in_dd:
            in_dd, start, trough, min_dd = True, date, date, dd[date]
        elif dd[date] < min_dd:
            min_dd, trough = dd[date], date
    if in_dd:
        eps.append((peak_date, trough, min_dd, None))
    out = []
    for peak, trough, depth, rec in eps:
        out.append({
            "peak_date": str(peak.date()),
            "trough_date": str(trough.date()),
            "depth_pct": round(float(depth) * 100, 1),
            "recovery_date": str(rec.date()) if rec is not None else None,
            "days_peak_to_trough": int((trough - peak).days),
            "days_peak_to_recovery": (
                int((rec - peak).days) if rec is not None
                else int((px.index[-1] - peak).days)),
            "recovered": rec is not None})
    return sorted(out, key=lambda e: e["depth_pct"])


def build(prices: pd.DataFrame) -> dict:
    qqq = prices["QQQ"].dropna()
    btc = prices["BTC-USD"].reindex(qqq.index).dropna()
    qqq = qqq.loc[btc.index]
    rb, rq = btc.pct_change() * 100, qqq.pct_change() * 100
    vol90 = (rb.rolling(90).std() * np.sqrt(252)).dropna()
    corr90 = rb.rolling(90).corr(rq).dropna()
    fwd90 = (btc.shift(-90) / btc - 1) * 100

    df = pd.DataFrame({"vol": vol90, "fwd": fwd90}).dropna()
    buckets = []
    for name, lo, hi in BUCKETS:
        m = (df["vol"] >= lo) & (df["vol"] < hi)
        buckets.append({
            "bucket": name, "days": int(m.sum()),
            "btc_fwd90_median_pct": round(
                float(df.loc[m, "fwd"].median()), 1),
            "btc_fwd90_pct_positive": round(
                float((df.loc[m, "fwd"] > 0).mean()) * 100, 1)})

    years = []
    for yr in range(btc.index[0].year + 1, btc.index[-1].year + 1):
        seg_b, seg_q = rb[str(yr)], rq[str(yr)]
        px_yr = btc[str(yr)]
        if len(seg_b) < 50:
            continue
        years.append({
            "year": yr,
            # base = último cierre del año anterior (retorno calendario completo)
            "btc_return_pct": round(
                float(px_yr.iloc[-1] / btc[:f"{yr - 1}-12-31"].iloc[-1] - 1) * 100, 1),
            "btc_vol_pct": round(
                float(seg_b.std() * np.sqrt(252)), 1),
            "qqq_vol_pct": round(
                float(seg_q.std() * np.sqrt(252)), 1),
            "corr_btc_qqq": round(float(seg_b.corr(seg_q)), 2)})

    eps = drawdown_episodes(btc)
    dd_now = float(btc.iloc[-1] / btc.cummax().iloc[-1] - 1) * 100
    both = pd.DataFrame({"b": rb, "q": rq}).dropna()
    cur = {
        "start": str(btc.index[0].date()),
        "asof": str(btc.index[-1].date()),
        "sessions": int(len(btc)),
        "btc_price": round(float(btc.iloc[-1]), 0),
        "ath_price": round(float(btc.max()), 0),
        "ath_date": str(btc.idxmax().date()),
        "drawdown_now_pct": round(dd_now, 1),
        "vol90_pct": round(float(vol90.iloc[-1]), 1),
        "vol90_percentile": pctile(vol90, float(vol90.iloc[-1])),
        "vol90_median_pct": round(float(vol90.median()), 1),
        "vol90_max_pct": round(float(vol90.max()), 1),
        "vol90_max_date": str(vol90.idxmax().date()),
        "vol90_min_pct": round(float(vol90.min()), 1),
        "vol90_min_date": str(vol90.idxmin().date()),
        "corr90": round(float(corr90.iloc[-1]), 3),
        "corr90_median": round(float(corr90.median()), 3),
        "corr90_max": round(float(corr90.max()), 3),
        "corr90_max_date": str(corr90.idxmax().date()),
        "corr90_min": round(float(corr90.min()), 3),
        "corr90_min_date": str(corr90.idxmin().date()),
        "pct_days_corr_above_05": round(
            float((corr90 > 0.5).mean()) * 100, 1),
        "corr_full_daily": round(float(both["b"].corr(both["q"])), 3),
        "beta_qqq_full": round(float(
            np.cov(both["b"], both["q"])[0, 1]
            / np.var(both["q"], ddof=1)), 2),
        "episodes_total": len(eps),
        "episodes_deeper_50": int(
            sum(1 for e in eps if e["depth_pct"] < -50)),
    }
    grid = []
    for v in (30, 40, 50, 60, 75, 90, 110):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"vol90_pct": v, "bucket": b["bucket"],
                     "days": b["days"],
                     "btc_fwd90_median_pct":
                         b["btc_fwd90_median_pct"],
                     "btc_fwd90_pct_positive":
                         b["btc_fwd90_pct_positive"]})
    weekly_corr = corr90.resample("W-FRI").last().dropna()
    weekly_vol = vol90.resample("W-FRI").last().dropna()
    chart = pd.DataFrame({"corr": weekly_corr,
                          "vol": weekly_vol}).dropna()
    return {
        "meta": {"source": SOURCE, "series": "BTC-USD, QQQ",
                 "cutoff": cur["asof"],
                 "note": "BTC muestreado en sesiones QQQ; vol/"
                         "correlación 90 sesiones anualizadas ×√252; "
                         "buckets forward solapados a diario; "
                         "episodio abierto sin recuperación al corte"},
        "current": cur, "years": years, "buckets": buckets,
        "episodes": eps[:8], "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "corr90": [round(float(v), 3)
                              for v in chart["corr"]],
                   "vol90": [round(float(v), 1)
                             for v in chart["vol"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(["BTC-USD", "QQQ"], refresh=args.refresh,
                  cache_name="cache_wave17.csv")
    out = build(prices)
    write_json(ROOT / "outputs" / "cryptovol_summary.json", out)
    write_js(ROOT / "docs" / "cryptovol-data.js", "CRYPTOVOL_DATA", out)
    c = out["current"]
    print(f"BTC {c['btc_price']} USD ({c['drawdown_now_pct']}% vs ATH "
          f"{c['ath_date']}), vol90 {c['vol90_pct']}%, corr90 QQQ "
          f"{c['corr90']} (mediana {c['corr90_median']}) al {c['asof']}")


if __name__ == "__main__":
    main()
