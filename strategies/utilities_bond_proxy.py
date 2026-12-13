#!/usr/bin/env python3
"""XCI. Utilities (XLU) como proxy de bono: beta a tipos por régimen.

yfinance ajustado XLU/SPY/XLP/TLT, bloque común desde TLT
(2002-07), mensual sin mes parcial; FRED DGS10 diario promediado
al mes. Sensibilidad = regresión descriptiva del retorno mensual
sobre el cambio del rendimiento en pp (beta en % por pp), rodante
36 meses, buckets por cambio del 10 años y eras. XLU existe desde
1998-12 en Yahoo, pero el bloque común con TLT manda para comparar
con el bono largo; XLP es el defensivo de contraste (ya en VI/VIII
como amortiguador). Yield de distribución TTM, no SEC. Escenario:
cambio supuesto del 10a -> retorno implícito por beta (sin alfa).
Uso: strategies/utilities_bond_proxy.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave21 import load_dist21
from common.fred_wave21 import load_fred21, SOURCE as FRED_SOURCE

TICKERS = ["XLU", "SPY", "XLP", "TLT"]
BUCKETS = [("10a cae >0,25 pp", -np.inf, -0.25),
           ("10a cae ≤0,25 pp", -0.25, 0),
           ("10a sube ≤0,25 pp", 0, 0.25),
           ("10a sube >0,25 pp", 0.25, np.inf)]


def bucket_of(change_pp: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= change_pp < hi or (hi == np.inf
                                    and change_pp >= lo):
            return name
    return BUCKETS[0][0]


def slope_to(asset_pct: pd.Series, change_pp: pd.Series) -> float:
    """Beta OLS: % de retorno por pp de cambio del rendimiento."""
    return round(float(asset_pct.cov(change_pp) / change_pp.var()), 3)


def implied_return(beta: float, change_pp: float) -> float:
    """Aritmética: beta × cambio supuesto del rendimiento."""
    return round(beta * change_pp, 2)


def asset_stats(monthly_px: pd.Series, monthly_rets: pd.Series) -> dict:
    years = (monthly_px.index[-1] - monthly_px.index[0]).days / 365.25
    mult = float(monthly_px.iloc[-1] / monthly_px.iloc[0])
    dd = monthly_px / monthly_px.cummax() - 1
    return {"multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(monthly_rets.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1)}


def build(fred: pd.DataFrame, prices: pd.DataFrame,
          meta: pd.DataFrame) -> dict:
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100
    y10 = fred["DGS10"].dropna().resample("ME").mean()
    y10 = y10[y10.index <= "2026-11-30"]  # sin mes parcial
    df = pd.DataFrame({"xlu": rets["XLU"], "spy": rets["SPY"],
                       "xlp": rets["XLP"], "tlt": rets["TLT"],
                       "d10": y10.diff(), "y10": y10}).dropna()
    beta_xlu = slope_to(df["xlu"], df["d10"])
    roll = (df["xlu"].rolling(36).cov(df["d10"])
            / df["d10"].rolling(36).var()).dropna()
    alpha = round(float(df["xlu"].mean()
                        - beta_xlu * df["d10"].mean()), 3)
    ratio = monthly["XLU"] / monthly["SPY"]
    ratio = ratio / ratio.iloc[0]

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["d10"] >= lo) & (df["d10"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "d10_median_pp": round(float(seg["d10"].median()), 2),
            "xlu_median_pct": round(float(seg["xlu"].median()), 2),
            "spy_median_pct": round(float(seg["spy"].median()), 2),
            "tlt_median_pct": round(float(seg["tlt"].median()), 2),
            "xlu_win_spy_pct": round(
                float((seg["xlu"] > seg["spy"]).mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("2002-08-01", "2007-12-31", "2002–2007"),
                          ("2008-01-01", "2019-12-31", "2008–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_px = df[lo:hi], monthly[lo:hi]
        eras.append({
            "era": label,
            "xlu_pct": round(float(seg_px["XLU"].iloc[-1]
                                   / seg_px["XLU"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg_px["SPY"].iloc[-1]
                                   / seg_px["SPY"].iloc[0] - 1) * 100, 1),
            "beta_xlu_10": slope_to(seg["xlu"], seg["d10"]),
            "corr_xlu_tlt": round(float(seg["xlu"].corr(seg["tlt"])), 3),
            "y10_end_pct": round(float(seg["y10"].iloc[-1]), 2)})

    assets = []
    for t in TICKERS:
        row = {"ticker": t, **asset_stats(monthly[t], rets[t]),
               "beta_d10": slope_to(df[t.lower()], df["d10"]),
               "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
               "dist_yield_pct": float(meta.loc[t,
                                                "dist_ttm_yield_pct"])}
        assets.append(row)

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(df)),
        "xlu": asset_stats(monthly["XLU"], rets["XLU"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "tlt": asset_stats(monthly["TLT"], rets["TLT"]),
        "y10_pct": round(float(y10.dropna().iloc[-1]), 2),
        "beta_xlu_10": beta_xlu,
        "beta_spy_10": slope_to(df["spy"], df["d10"]),
        "beta_tlt_10": slope_to(df["tlt"], df["d10"]),
        "beta_xlp_10": slope_to(df["xlp"], df["d10"]),
        "alpha_xlu_pct": alpha,
        "beta_roll36": round(float(roll.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll.median()), 3),
        "beta_roll36_min": round(float(roll.min()), 3),
        "beta_roll36_max": round(float(roll.max()), 3),
        "corr_xlu_d10": round(float(df["xlu"].corr(df["d10"])), 3),
        "corr_xlu_tlt": round(float(df["xlu"].corr(df["tlt"])), 3),
        "corr_xlu_spy": round(float(df["xlu"].corr(df["spy"])), 3),
        "beta_xlu_spy": round(float(df["xlu"].cov(df["spy"])
                                    / df["spy"].var()), 3),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "xlu_dist_yield_pct": float(meta.loc["XLU",
                                             "dist_ttm_yield_pct"]),
        "spy_dist_yield_pct": float(meta.loc["SPY",
                                             "dist_ttm_yield_pct"]),
        "yield_gap_pp": round(float(meta.loc["XLU",
                                             "dist_ttm_yield_pct"])
                              - float(meta.loc["SPY",
                                               "dist_ttm_yield_pct"]), 2),
    }
    grid = [{"d10_pp": v,
             "xlu_implied_beta_pct": implied_return(beta_xlu, v),
             "xlu_implied_roll_pct": implied_return(
                 cur["beta_roll36"], v)}
            for v in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE + "; " + FRED_SOURCE,
                 "series": "XLU, SPY, XLP, TLT; DGS10 (media mensual)",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde TLT (2002-07); beta "
                         "mensual descriptiva % por pp; escenario "
                         "sin alfa, costes ni impuestos; yield de "
                         "distribución TTM, no SEC"},
        "current": cur, "assets": assets, "buckets": buckets,
        "eras": eras, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "xlu": [round(float(v), 4) for v in idx["XLU"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]],
                   "tlt": [round(float(v), 4) for v in idx["TLT"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred21(["DGS10"], refresh=args.refresh)
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave21.csv")
    _, meta = load_dist21(["XLU", "SPY"], refresh=args.refresh)
    out = build(fred, prices, meta)
    write_json(ROOT / "outputs" / "utilities_summary.json", out)
    write_js(ROOT / "docs" / "utilities-data.js", "UTILITIES_DATA", out)
    c = out["current"]
    print(f"XLU {c['xlu']['multiple']}x CAGR {c['xlu']['cagr_pct']}% vs "
          f"SPY {c['spy']['multiple']}x {c['spy']['cagr_pct']}% desde "
          f"{c['start']}; beta XLU a Δ10a {c['beta_xlu_10']} %/pp "
          f"(rodante {c['beta_roll36']}, TLT {c['beta_tlt_10']}); "
          f"yield dist. {c['xlu_dist_yield_pct']}% vs SPY "
          f"{c['spy_dist_yield_pct']}%")


if __name__ == "__main__":
    main()
