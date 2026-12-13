#!/usr/bin/env python3
"""LXXXVII. Cuota de letras del Tesoro y escalera de duración.

FRED Z.1: BOGZ1FL313161110Q (letras negociables, nivel) y
BOGZ1FL313161275Q (resto negociable: notas, bonos y TIPS), millones
USD trimestrales desde 1945. Cuota = letras/(letras+resto): la
«rolling short» del Tesoro medida, no narrada. Las series de deuda
total (FYGFDPUN/GFDEBTN) no separan letras; la Z.1 sí (verificado).
Buckets de cuota (rezago 1T por publicación Z.1) -> TLT−SHY a 4
trimestres (yfinance, solapado desde 2002). Escalera SHY/IEF/TLT
mensual con descomposición proxy carry (distribución/cierre previo
sin ajustar) y precio. Sin datos de buyback fingidos: no hay serie
FRED verificada de recompras en el repo y no se inventa.
Escenario: cuota supuesta -> bucket histórico (consulta de tabla).
Uso: macro/treasury_bill_share.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave20 import load_dist20
from common.fred_wave11 import pctile
from common.fred_wave20 import load_fred20, SOURCE as FRED_SOURCE

TICKERS = ["SHY", "IEF", "TLT"]
BUCKETS = [("Cuota <15%", -np.inf, 15), ("15–20%", 15, 20),
           ("20–25%", 20, 25), ("Cuota >25%", 25, np.inf)]


def bucket_of(share_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= share_pct < hi or (hi == np.inf and share_pct >= lo):
            return name
    return BUCKETS[0][0]


def bill_share(bills: float, other: float) -> float:
    """Cuota de letras sobre deuda negociable, en %."""
    return round(bills / (bills + other) * 100, 2)


def asset_stats(monthly_px: pd.Series, monthly_rets: pd.Series) -> dict:
    years = (monthly_px.index[-1] - monthly_px.index[0]).days / 365.25
    mult = float(monthly_px.iloc[-1] / monthly_px.iloc[0])
    dd = monthly_px / monthly_px.cummax() - 1
    return {"multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(monthly_rets.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1)}


def build(fred: pd.DataFrame, prices: pd.DataFrame,
          dist: pd.DataFrame, meta: pd.DataFrame) -> dict:
    bills = fred["BOGZ1FL313161110Q"].dropna() / 1e6  # billones USD
    other = fred["BOGZ1FL313161275Q"].dropna() / 1e6
    dfq = pd.DataFrame({"bills": bills, "other": other}).dropna()
    dfq["total"] = dfq["bills"] + dfq["other"]
    dfq["share"] = dfq["bills"] / dfq["total"] * 100
    share = dfq["share"]
    fed = fred["FEDFUNDS"].dropna()
    fed_q = fed.resample("QE").mean()
    fed_q.index = fed_q.index.to_period("Q").to_timestamp()

    # escalera de duración mensual + descomposición carry/precio
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100
    ladder = []
    for t in TICKERS:
        unadj = dist[f"{t}_close_unadj"].dropna()
        unadj = unadj[unadj.index <= "2026-11-30"]
        carry = (dist[f"{t}_dist"] / unadj.shift(1) * 100).dropna()
        price_r = (unadj.pct_change() * 100).dropna()
        common = carry.index.intersection(price_r.index)
        ladder.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "carry_ann_pct": round(float(carry[common].mean()) * 12, 2),
            "price_ann_pct": round(float(price_r[common].mean())
                                   * 12, 2),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"])})

    # buckets de cuota -> TLT-SHY a 4 trimestres (rezago 1T)
    etf_q = monthly[TICKERS].resample("QE").last().dropna()
    etf_q.index = etf_q.index.to_period("Q").to_timestamp()
    fwd = ((etf_q["TLT"].shift(-4) / etf_q["TLT"])
           / (etf_q["SHY"].shift(-4) / etf_q["SHY"]) - 1) * 100
    lag = share.shift(1).reindex(fwd.index)
    share_chg4 = share.shift(-4) - share
    buckets = []
    for name, lo, hi in BUCKETS:
        m = (lag >= lo) & (lag < hi)
        f = fwd[m].dropna()
        sc = share_chg4[(share >= lo) & (share < hi)].dropna()
        buckets.append({
            "bucket": name, "quarters_etf": int(len(f)),
            "quarters_all": int(((share >= lo)
                                 & (share < hi)).sum()),
            "share_median_pct": round(float(
                share[(share >= lo) & (share < hi)].median()), 2),
            "tlt_minus_shy_fwd4q_median_pct":
                round(float(f.median()), 2) if len(f) else None,
            "share_change4q_median_pp": round(float(sc.median()), 2)})

    eras = []
    for lo, hi, label in [("1945-01-01", "1969-12-31", "1945–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2007-12-31", "1990–2007"),
                          ("2008-01-01", "2019-12-31", "2008–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = dfq[lo:hi]
        eras.append({
            "era": label,
            "share_median_pct": round(float(seg["share"].median()), 2),
            "share_end_pct": round(float(seg["share"].iloc[-1]), 2),
            "bills_end_tn": round(float(seg["bills"].iloc[-1]), 2),
            "total_end_tn": round(float(seg["total"].iloc[-1]), 2)})

    cur = {
        "asof": str(dfq.index[-1].date()),
        "bills_tn": round(float(dfq["bills"].iloc[-1]), 2),
        "other_tn": round(float(dfq["other"].iloc[-1]), 2),
        "total_tn": round(float(dfq["total"].iloc[-1]), 2),
        "share_pct": round(float(share.iloc[-1]), 2),
        "share_percentile": pctile(share, float(share.iloc[-1])),
        "share_median_pct": round(float(share.median()), 2),
        "share_max_pct": round(float(share.max()), 2),
        "share_max_date": str(share.idxmax().date()),
        "share_min_pct": round(float(share.min()), 2),
        "share_min_date": str(share.idxmin().date()),
        "bills_change_4q_tn": round(float(
            dfq["bills"].iloc[-1] - dfq["bills"].iloc[-5]), 2),
        "share_change_4q_pp": round(float(
            share.iloc[-1] - share.iloc[-5]), 2),
        "quarters": int(len(dfq)),
        "etf_start": str(px.index[0].date()),
        "etf_asof": str(monthly.index[-1].date()),
        "corr_share_fedfunds": round(float(
            share.corr(fed_q.reindex(share.index))), 3),
    }
    grid = []
    for v in (10, 15, 20, 25, 30, 35):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"share_pct": v, "bucket": b["bucket"],
                     "quarters_etf": b["quarters_etf"],
                     "tlt_minus_shy_fwd4q_median_pct":
                         b["tlt_minus_shy_fwd4q_median_pct"],
                     "share_change4q_median_pp":
                         b["share_change4q_median_pp"]})
    chart = pd.DataFrame({"share": share,
                          "fed": fed_q}).loc["1955-01-01":]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; ETF " + SOURCE,
                 "series": "BOGZ1FL313161110Q, BOGZ1FL313161275Q, "
                           "FEDFUNDS; SHY, IEF, TLT",
                 "cutoff": cur["asof"],
                 "note": "cuota = letras/(letras+resto negociable) "
                         "Z.1 trimestral, rezago 1T en buckets; "
                         "carry/precio proxy con distribuciones; "
                         "sin serie de buyback verificada"},
        "current": cur, "buckets": buckets, "eras": eras,
        "ladder": ladder, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "share": col("share"), "fed": col("fed")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred20(["BOGZ1FL313161110Q", "BOGZ1FL313161275Q",
                        "FEDFUNDS"], refresh=args.refresh)
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave20.csv")
    dist, meta = load_dist20(TICKERS, refresh=args.refresh)
    out = build(fred, prices, dist, meta)
    write_json(ROOT / "outputs" / "billshare_summary.json", out)
    write_js(ROOT / "docs" / "billshare-data.js", "BILLSHARE_DATA", out)
    c = out["current"]
    print(f"letras {c['bills_tn']} billones USD, cuota "
          f"{c['share_pct']}% (percentil {c['share_percentile']}) al "
          f"{c['asof']}; total negociable {c['total_tn']}; escalera "
          f"{[(x['ticker'], x['cagr_pct'], x['carry_ann_pct'], x['price_ann_pct']) for x in out['ladder']]}")


if __name__ == "__main__":
    main()
