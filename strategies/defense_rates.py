#!/usr/bin/env python3
"""CI. Aeroespacial/defensa ITA vs XAR: beta a tipos y captura.

yfinance ajustado ITA/XAR/SPY/TLT, bloque común desde XAR
(2011-09), mensual sin mes parcial; FRED DGS10 diario promediado
al mes. Infraestructura PAVE/IGF ya se cubrió en la sección
XCVI y utilities en la XCI; aquí defensa cotizada: ¿refugio
presupuestario o acción cíclica con beta de mercado? ITA
(ponderado por capitalización, grandes contratistas) contra
XAR (equiponderado, más small/mid). Sensibilidad = regresión
descriptiva del retorno mensual sobre el cambio del rendimiento
en pp (beta %/pp), rodante 36 meses, captura subida/bajada,
buckets por cambio del 10 años y eras. En Yahoo ITA arranca en
2006-05: su bloque largo (con GFC) se reporta aparte.
Yield de distribución TTM, no SEC. Escenario: cambio supuesto
del 10a -> retorno implícito por beta (sin alfa).
Uso: strategies/defense_rates.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave23 import load_dist23
from common.fred_wave23 import load_fred23, SOURCE as FRED_SOURCE

TICKERS = ["ITA", "XAR", "SPY", "TLT"]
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


def capture(asset_pct: pd.Series, spy_pct: pd.Series) -> dict:
    """Captura = media del activo / media de SPY en meses SPY
    positivos (subida) y negativos (bajada)."""
    up, dn = spy_pct > 0, spy_pct < 0
    return {"up_capture": round(float(asset_pct[up].mean()
                                      / spy_pct[up].mean()), 3),
            "down_capture": round(float(asset_pct[dn].mean()
                                        / spy_pct[dn].mean()), 3)}


def asset_stats(monthly_px: pd.Series, monthly_rets: pd.Series) -> dict:
    years = (monthly_px.index[-1] - monthly_px.index[0]).days / 365.25
    mult = float(monthly_px.iloc[-1] / monthly_px.iloc[0])
    dd = monthly_px / monthly_px.cummax() - 1
    return {"multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(monthly_rets.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1),
            "worst_month_pct": round(float(monthly_rets.min()), 2)}


def build(fred: pd.DataFrame, prices: pd.DataFrame,
          meta: pd.DataFrame) -> dict:
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100
    y10 = fred["DGS10"].dropna().resample("ME").mean()
    y10 = y10[y10.index <= "2026-11-30"]  # sin mes parcial
    df = pd.DataFrame({"ita": rets["ITA"], "xar": rets["XAR"],
                       "spy": rets["SPY"], "tlt": rets["TLT"],
                       "d10": y10.diff(), "y10": y10}).dropna()
    beta_ita = slope_to(df["ita"], df["d10"])
    beta_xar = slope_to(df["xar"], df["d10"])
    roll = (df["ita"].rolling(36).cov(df["d10"])
            / df["d10"].rolling(36).var()).dropna()
    ratio = monthly["ITA"] / monthly["SPY"]
    ratio = ratio / ratio.iloc[0]

    long_px = prices[["ITA", "SPY"]].dropna().resample("ME").last()
    long_px = long_px[long_px.index <= "2026-11-30"]
    long_rets = long_px.pct_change().dropna() * 100
    long_df = pd.DataFrame({"ita": long_rets["ITA"],
                            "d10": y10.diff()}).dropna()

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["d10"] >= lo) & (df["d10"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "ita_median_pct": round(float(seg["ita"].median()), 2),
            "xar_median_pct": round(float(seg["xar"].median()), 2),
            "spy_median_pct": round(float(seg["spy"].median()), 2),
            "ita_win_spy_pct": round(
                float((seg["ita"] > seg["spy"]).mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("2011-10-01", "2019-12-31", "2011–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_px = df[lo:hi], monthly[lo:hi]
        eras.append({
            "era": label,
            "ita_pct": round(float(seg_px["ITA"].iloc[-1]
                                   / seg_px["ITA"].iloc[0] - 1)
                             * 100, 1),
            "xar_pct": round(float(seg_px["XAR"].iloc[-1]
                                   / seg_px["XAR"].iloc[0] - 1)
                             * 100, 1),
            "spy_pct": round(float(seg_px["SPY"].iloc[-1]
                                   / seg_px["SPY"].iloc[0] - 1)
                             * 100, 1),
            "beta_ita_10": slope_to(seg["ita"], seg["d10"]),
            "beta_xar_10": slope_to(seg["xar"], seg["d10"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_d10": slope_to(df[t.lower()], df["d10"]),
            "beta_spy": round(float(rets[t].cov(rets["SPY"])
                                    / rets["SPY"].var()), 3),
            "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
            **capture(rets[t], rets["SPY"]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"])})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(df)),
        "ita": asset_stats(monthly["ITA"], rets["ITA"]),
        "xar": asset_stats(monthly["XAR"], rets["XAR"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "y10_pct": round(float(y10.dropna().iloc[-1]), 2),
        "beta_ita_10": beta_ita, "beta_xar_10": beta_xar,
        "beta_spy_10": slope_to(df["spy"], df["d10"]),
        "beta_tlt_10": slope_to(df["tlt"], df["d10"]),
        "beta_roll36": round(float(roll.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll.median()), 3),
        "beta_ita_spy": round(float(rets["ITA"].cov(rets["SPY"])
                                    / rets["SPY"].var()), 3),
        "beta_xar_spy": round(float(rets["XAR"].cov(rets["SPY"])
                                    / rets["SPY"].var()), 3),
        "corr_ita_spy": round(float(df["ita"].corr(df["spy"])), 3),
        "corr_ita_xar": round(float(df["ita"].corr(df["xar"])), 3),
        "corr_ita_d10": round(float(df["ita"].corr(df["d10"])), 3),
        "ita_capture": capture(rets["ITA"], rets["SPY"]),
        "xar_capture": capture(rets["XAR"], rets["SPY"]),
        "excess36_pct": round(float(
            (monthly["ITA"].iloc[-1] / monthly["ITA"].iloc[-37])
            / (monthly["SPY"].iloc[-1] / monthly["SPY"].iloc[-37])
            * 100 - 100), 2),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ita_dist_yield_pct": float(meta.loc["ITA",
                                             "dist_ttm_yield_pct"]),
        "xar_dist_yield_pct": float(meta.loc["XAR",
                                             "dist_ttm_yield_pct"]),
        "spy_dist_yield_pct": float(meta.loc["SPY",
                                             "dist_ttm_yield_pct"]),
        "ita_long_start": str(long_px.index[0].date()),
        "ita_long": asset_stats(long_px["ITA"], long_rets["ITA"]),
        "spy_long": asset_stats(long_px["SPY"], long_rets["SPY"]),
        "beta_ita_long_10": slope_to(long_df["ita"], long_df["d10"]),
    }
    grid = [{"d10_pp": v,
             "ita_implied_beta_pct": implied_return(beta_ita, v),
             "xar_implied_beta_pct": implied_return(beta_xar, v),
             "ita_implied_roll_pct": implied_return(
                 cur["beta_roll36"], v)}
            for v in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE + "; " + FRED_SOURCE,
                 "series": "ITA, XAR, SPY, TLT; DGS10 (media mensual)",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde XAR (2011-09), sin GFC; "
                         "ITA largo desde 2006-05 en Yahoo aparte; beta mensual "
                         "descriptiva % por pp; escenario sin alfa, "
                         "costes ni impuestos; yield de distribución "
                         "TTM, no SEC"},
        "current": cur, "assets": assets, "buckets": buckets,
        "eras": eras, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "ita": [round(float(v), 4) for v in idx["ITA"]],
                   "xar": [round(float(v), 4) for v in idx["XAR"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred23(["DGS10"], refresh=args.refresh)
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave23.csv")
    _, meta = load_dist23(["ITA", "XAR", "SPY"], refresh=args.refresh)
    out = build(fred, prices, meta)
    write_json(ROOT / "outputs" / "defense_summary.json", out)
    write_js(ROOT / "docs" / "defense-data.js", "DEFENSE_DATA", out)
    c = out["current"]
    print(f"ITA {c['ita']['multiple']}x CAGR {c['ita']['cagr_pct']}% "
          f"vs XAR {c['xar']['multiple']}x {c['xar']['cagr_pct']}% vs "
          f"SPY {c['spy']['multiple']}x {c['spy']['cagr_pct']}% desde "
          f"{c['start']}; beta ITA a Δ10a {c['beta_ita_10']} %/pp "
          f"(XAR {c['beta_xar_10']}, rodante {c['beta_roll36']}), "
          f"beta a SPY {c['beta_ita_spy']}/{c['beta_xar_spy']}; "
          f"yield dist. ITA {c['ita_dist_yield_pct']}% XAR "
          f"{c['xar_dist_yield_pct']}%")


if __name__ == "__main__":
    main()
