#!/usr/bin/env python3
"""XCVI. Infraestructura PAVE/IGF contra SPY: beta a tipos.

yfinance ajustado PAVE/IGF/SPY/TLT, bloque común desde PAVE
(2017-03), mensual sin mes parcial; FRED DGS10 diario promediado
al mes. REITs ya se cubrieron en la sección XXIX y utilities en
la XCI; aquí la infraestructura cotizada (EE. UU. PAVE, global
IGF): ¿activo real defensivo o acción cíclica con sesgo a tipos?
Sensibilidad = regresión descriptiva del retorno mensual sobre
el cambio del rendimiento en pp (beta %/pp), rodante 36 meses,
buckets por cambio del 10 años y eras. IGF existe desde 2007:
su bloque largo se reporta aparte, no se mezcla con el común.
Yield de distribución TTM, no SEC. Escenario: cambio supuesto
del 10a -> retorno implícito por beta (sin alfa).
Uso: strategies/infrastructure_rates.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave22 import load_dist22
from common.fred_wave22 import load_fred22, SOURCE as FRED_SOURCE

TICKERS = ["PAVE", "IGF", "SPY", "TLT"]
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
    df = pd.DataFrame({"pave": rets["PAVE"], "igf": rets["IGF"],
                       "spy": rets["SPY"], "tlt": rets["TLT"],
                       "d10": y10.diff(), "y10": y10}).dropna()
    beta_pave = slope_to(df["pave"], df["d10"])
    beta_igf = slope_to(df["igf"], df["d10"])
    roll = (df["pave"].rolling(36).cov(df["d10"])
            / df["d10"].rolling(36).var()).dropna()
    ratio = monthly["PAVE"] / monthly["SPY"]
    ratio = ratio / ratio.iloc[0]

    # bloque largo IGF (desde 2007) contra SPY, aparte del común
    long_px = prices[["IGF", "SPY"]].dropna().resample("ME").last()
    long_px = long_px[long_px.index <= "2026-11-30"]
    long_rets = long_px.pct_change().dropna() * 100
    long_df = pd.DataFrame({"igf": long_rets["IGF"],
                            "d10": y10.diff()}).dropna()

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["d10"] >= lo) & (df["d10"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "pave_median_pct": round(float(seg["pave"].median()), 2),
            "igf_median_pct": round(float(seg["igf"].median()), 2),
            "spy_median_pct": round(float(seg["spy"].median()), 2),
            "pave_win_spy_pct": round(
                float((seg["pave"] > seg["spy"]).mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("2017-04-01", "2019-12-31", "2017–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg, seg_px = df[lo:hi], monthly[lo:hi]
        eras.append({
            "era": label,
            "pave_pct": round(float(seg_px["PAVE"].iloc[-1]
                                    / seg_px["PAVE"].iloc[0] - 1)
                              * 100, 1),
            "igf_pct": round(float(seg_px["IGF"].iloc[-1]
                                   / seg_px["IGF"].iloc[0] - 1)
                             * 100, 1),
            "spy_pct": round(float(seg_px["SPY"].iloc[-1]
                                   / seg_px["SPY"].iloc[0] - 1)
                             * 100, 1),
            "beta_pave_10": slope_to(seg["pave"], seg["d10"]),
            "beta_igf_10": slope_to(seg["igf"], seg["d10"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_d10": slope_to(df[t.lower()], df["d10"]),
            "beta_spy": round(float(rets[t].cov(rets["SPY"])
                                    / rets["SPY"].var()), 3),
            "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"])})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(df)),
        "pave": asset_stats(monthly["PAVE"], rets["PAVE"]),
        "igf": asset_stats(monthly["IGF"], rets["IGF"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "y10_pct": round(float(y10.dropna().iloc[-1]), 2),
        "beta_pave_10": beta_pave, "beta_igf_10": beta_igf,
        "beta_spy_10": slope_to(df["spy"], df["d10"]),
        "beta_tlt_10": slope_to(df["tlt"], df["d10"]),
        "beta_roll36": round(float(roll.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll.median()), 3),
        "corr_pave_spy": round(float(df["pave"].corr(df["spy"])), 3),
        "corr_pave_igf": round(float(df["pave"].corr(df["igf"])), 3),
        "corr_pave_d10": round(float(df["pave"].corr(df["d10"])), 3),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "pave_dist_yield_pct": float(meta.loc["PAVE",
                                              "dist_ttm_yield_pct"]),
        "igf_dist_yield_pct": float(meta.loc["IGF",
                                             "dist_ttm_yield_pct"]),
        "spy_dist_yield_pct": float(meta.loc["SPY",
                                             "dist_ttm_yield_pct"]),
        "igf_long_start": str(long_px.index[0].date()),
        "igf_long": asset_stats(long_px["IGF"], long_rets["IGF"]),
        "spy_long": asset_stats(long_px["SPY"], long_rets["SPY"]),
        "beta_igf_long_10": slope_to(long_df["igf"], long_df["d10"]),
    }
    grid = [{"d10_pp": v,
             "pave_implied_beta_pct": implied_return(beta_pave, v),
             "igf_implied_beta_pct": implied_return(beta_igf, v),
             "pave_implied_roll_pct": implied_return(
                 cur["beta_roll36"], v)}
            for v in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE + "; " + FRED_SOURCE,
                 "series": "PAVE, IGF, SPY, TLT; DGS10 (media mensual)",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde PAVE (2017-03), sin GFC; "
                         "IGF largo desde 2007 aparte; beta mensual "
                         "descriptiva % por pp; escenario sin alfa, "
                         "costes ni impuestos; yield de distribución "
                         "TTM, no SEC"},
        "current": cur, "assets": assets, "buckets": buckets,
        "eras": eras, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "pave": [round(float(v), 4) for v in idx["PAVE"]],
                   "igf": [round(float(v), 4) for v in idx["IGF"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred22(["DGS10"], refresh=args.refresh)
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave22.csv")
    _, meta = load_dist22(["PAVE", "IGF", "SPY"], refresh=args.refresh)
    out = build(fred, prices, meta)
    write_json(ROOT / "outputs" / "infra_summary.json", out)
    write_js(ROOT / "docs" / "infra-data.js", "INFRA_DATA", out)
    c = out["current"]
    print(f"PAVE {c['pave']['multiple']}x CAGR {c['pave']['cagr_pct']}% "
          f"vs IGF {c['igf']['multiple']}x {c['igf']['cagr_pct']}% vs "
          f"SPY {c['spy']['multiple']}x {c['spy']['cagr_pct']}% desde "
          f"{c['start']}; beta PAVE a Δ10a {c['beta_pave_10']} %/pp "
          f"(IGF {c['beta_igf_10']}, rodante {c['beta_roll36']}); "
          f"yield dist. PAVE {c['pave_dist_yield_pct']}% IGF "
          f"{c['igf_dist_yield_pct']}%")


if __name__ == "__main__":
    main()
