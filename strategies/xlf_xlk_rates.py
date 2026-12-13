#!/usr/bin/env python3
"""LXXXVI. XLF vs XLK: sensibilidad relativa a tipos de interés.

yfinance ajustado XLF/XLK/SPY (bloque común desde 1998-12), mensual
sin mes parcial; FRED DGS10/DGS2 diarios promediados al mes.
Sensibilidad = regresión descriptiva del retorno mensual (y del
relativo XLF−XLK) sobre el cambio mensual del rendimiento en pp:
beta en % por pp. Buckets por cambio del 10 años, eras y beta
rodante 36 meses. Sin beneficios sectoriales fingidos (no hay fuente
gratuita verificada): el precio y el tipo, nada más. La rotación
XLP/XLK ya se cubrió en la sección VI; aquí bancos contra tecnología
ante la curva. Escenario: cambio supuesto del 10a -> relativo
implícito por beta (aritmética sin alfa).
Uso: strategies/xlf_xlk_rates.py [--refresh]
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
from common.fred_wave20 import load_fred20, SOURCE as FRED_SOURCE

TICKERS = ["XLF", "XLK", "SPY"]
BUCKETS = [("10a cae >0,25 pp", -np.inf, -0.25),
           ("10a cae ≤0,25 pp", -0.25, 0),
           ("10a sube ≤0,25 pp", 0, 0.25),
           ("10a sube >0,25 pp", 0.25, np.inf)]


def bucket_of(change_pp: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= change_pp < hi or (hi == np.inf and change_pp >= lo):
            return name
    return BUCKETS[0][0]


def slope_to(asset_pct: pd.Series, change_pp: pd.Series) -> float:
    """Beta OLS: % de retorno por pp de cambio del rendimiento."""
    return round(float(asset_pct.cov(change_pp) / change_pp.var()), 3)


def implied_relative(beta: float, change_pp: float) -> float:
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
    y2 = fred["DGS2"].dropna().resample("ME").mean()
    df = pd.DataFrame({"xlf": rets["XLF"], "xlk": rets["XLK"],
                       "spy": rets["SPY"],
                       "d10": y10.diff(), "d2": y2.diff(),
                       "y10": y10, "y2": y2}).dropna()
    df["rel"] = df["xlf"] - df["xlk"]
    df["curve"] = df["y10"] - df["y2"]
    df["dcurve"] = df["curve"].diff()
    beta_rel_10 = slope_to(df["rel"], df["d10"])
    beta_rel_2 = slope_to(df["rel"], df["d2"])
    beta_rel_curve = slope_to(df["rel"], df["dcurve"])
    roll = (df["rel"].rolling(36).cov(df["d10"])
            / df["d10"].rolling(36).var()).dropna()
    alpha = round(float(df["rel"].mean()
                        - beta_rel_10 * df["d10"].mean()), 3)
    ratio = monthly["XLF"] / monthly["XLK"]
    ratio = ratio / ratio.iloc[0]

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["d10"] >= lo) & (df["d10"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "d10_median_pp": round(float(seg["d10"].median()), 2),
            "xlf_median_pct": round(float(seg["xlf"].median()), 2),
            "xlk_median_pct": round(float(seg["xlk"].median()), 2),
            "rel_median_pct": round(float(seg["rel"].median()), 2),
            "rel_win_pct": round(float((seg["rel"] > 0).mean())
                                 * 100, 1)})

    eras = []
    for lo, hi, label in [("1999-01-01", "2007-12-31", "1999–2007"),
                          ("2008-01-01", "2019-12-31", "2008–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_px = df[lo:hi], monthly[lo:hi]
        eras.append({
            "era": label,
            "xlf_pct": round(float(seg_px["XLF"].iloc[-1]
                                   / seg_px["XLF"].iloc[0] - 1) * 100, 1),
            "xlk_pct": round(float(seg_px["XLK"].iloc[-1]
                                   / seg_px["XLK"].iloc[0] - 1) * 100, 1),
            "beta_rel_10": slope_to(seg["rel"], seg["d10"]),
            "corr_rel_d10": round(float(seg["rel"].corr(seg["d10"])), 3),
            "y10_end_pct": round(float(seg["y10"].iloc[-1]), 2)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(df)),
        "xlf": asset_stats(monthly["XLF"], rets["XLF"]),
        "xlk": asset_stats(monthly["XLK"], rets["XLK"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "y10_pct": round(float(y10.dropna().iloc[-1]), 2),
        "y2_pct": round(float(y2.dropna().iloc[-1]), 2),
        "curve_pp": round(float(y10.dropna().iloc[-1]
                                - y2.dropna().iloc[-1]), 2),
        "beta_rel_10": beta_rel_10, "beta_rel_2": beta_rel_2,
        "beta_rel_curve": beta_rel_curve, "alpha_rel_pct": alpha,
        "beta_xlf_10": slope_to(df["xlf"], df["d10"]),
        "beta_xlk_10": slope_to(df["xlk"], df["d10"]),
        "beta_roll36": round(float(roll.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll.median()), 3),
        "corr_rel_d10": round(float(df["rel"].corr(df["d10"])), 3),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "rel_12m_pct": round(float(
            (monthly["XLF"].iloc[-1] / monthly["XLF"].iloc[-13])
            / (monthly["XLK"].iloc[-1] / monthly["XLK"].iloc[-13])
            * 100 - 100), 2),
        "xlf_dist_yield_pct": float(meta.loc["XLF",
                                             "dist_ttm_yield_pct"]),
        "xlk_dist_yield_pct": float(meta.loc["XLK",
                                             "dist_ttm_yield_pct"]),
    }
    grid = [{"d10_pp": v,
             "rel_implied_beta_pct": implied_relative(beta_rel_10, v),
             "rel_implied_roll_pct": implied_relative(
                 cur["beta_roll36"], v)}
            for v in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE + "; " + FRED_SOURCE,
                 "series": "XLF, XLK, SPY; DGS10, DGS2 (media mensual)",
                 "cutoff": cur["asof"],
                 "note": "beta mensual descriptiva % por pp, sin "
                         "beneficios sectoriales; escenario sin alfa, "
                         "costes ni impuestos; XLF cambió de "
                         "composición en 2016 (real estate fuera)"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "xlf": [round(float(v), 4) for v in idx["XLF"]],
                   "xlk": [round(float(v), 4) for v in idx["XLK"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred20(["DGS10", "DGS2"], refresh=args.refresh)
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave20.csv")
    _, meta = load_dist20(["XLF", "XLK"], refresh=args.refresh)
    out = build(fred, prices, meta)
    write_json(ROOT / "outputs" / "sectorrates_summary.json", out)
    write_js(ROOT / "docs" / "sectorrates-data.js",
             "SECTORRATES_DATA", out)
    c = out["current"]
    print(f"XLF {c['xlf']['multiple']}x CAGR {c['xlf']['cagr_pct']}% vs "
          f"XLK {c['xlk']['multiple']}x {c['xlk']['cagr_pct']}% desde "
          f"{c['start']}; beta relativo a Δ10a {c['beta_rel_10']} "
          f"%/pp (rodante {c['beta_roll36']}); 10a {c['y10_pct']}%, "
          f"curva {c['curve_pp']} pp")


if __name__ == "__main__":
    main()
