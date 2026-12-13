#!/usr/bin/env python3
"""LXII. Correlación bono-acción por régimen de inflación, a fondo.

yfinance mensual SPY vs IEF (Tesoro 7-10a; robustez TLT/AGG) desde
2002-08 y FRED CPIAUCSL: régimen con inflación interanual rezagada
1 mes y los mismos umbrales de la sección XXXVI (baja <2, moderada
2-4, alta 4-6, muy alta >6; el bloque ETF no incluye los setenta:
>6% es 2021-2023, declarado). Correlación rodante 36m, correlación
agrupada por régimen (meses no contiguos: descriptiva), 60/40
SPY/IEF rebalanceado mensual sin costes condicionado al régimen y
buckets de correlación rodante -> forward 12m del 60/40 (solapado).
Pregunta: ¿cuándo deja el bono de cubrir? Hipótesis clásica: con
inflación alta el shock es de tipos y ambos caen juntos.
Uso: risk/bond_equity_correlation.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.fred_wave11 import monthly, pctile
from common.fred_wave15 import load_fred15, SOURCE as FRED_SOURCE

REGIMES = [("Baja <2%", -np.inf, 2.0), ("Moderada 2–4%", 2.0, 4.0),
           ("Alta 4–6%", 4.0, 6.0), ("Muy alta >6%", 6.0, np.inf)]
CORR_BUCKETS = [("Corr. <−0,3", -np.inf, -0.3), ("−0,3 a 0", -0.3, 0),
                ("0 a +0,3", 0, 0.3), ("Corr. >+0,3", 0.3, np.inf)]


def regime_of(infl_yoy_pct: float) -> str:
    for name, lo, hi in REGIMES:
        if lo <= infl_yoy_pct < hi:
            return name
    return REGIMES[-1][0]


def rolling_corr(a: pd.Series, b: pd.Series, window: int = 36) -> pd.Series:
    return a.rolling(window).corr(b)


def portfolio_6040(rets: pd.DataFrame) -> pd.Series:
    """Retorno mensual % 60/40 SPY/IEF, rebalanceo mensual."""
    return 0.6 * rets["SPY"] + 0.4 * rets["IEF"]


def equity_stats(rets_pct: pd.Series) -> dict:
    eq = (1 + rets_pct / 100).cumprod()
    years = len(rets_pct) / 12
    dd = eq / eq.cummax() - 1
    return {"multiple": round(float(eq.iloc[-1]), 3),
            "cagr_pct": round(float(eq.iloc[-1] ** (1 / years) - 1)
                              * 100, 2),
            "vol_pct": round(float(rets_pct.std() * np.sqrt(12)), 1),
            "max_dd_pct": round(float(dd.min()) * 100, 1),
            "max_dd_date": str(dd.idxmin().date()),
            "worst_month_pct": round(float(rets_pct.min()), 2),
            "worst_month_date": str(rets_pct.idxmin().date())}


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    px = prices[["SPY", "IEF", "TLT", "AGG"]].resample("ME").last()
    px = px[px.index <= pd.Timestamp("2026-11-30")]
    rets = px.pct_change() * 100
    cpi = monthly(fred["CPIAUCSL"])
    infl_yoy = (cpi.pct_change(12) * 100)
    df = rets.join(infl_yoy.rename("infl_yoy"))
    df["infl_lag"] = df["infl_yoy"].shift(1)
    df = df.dropna(subset=["SPY", "IEF", "infl_lag"])
    df["regime"] = df["infl_lag"].apply(regime_of)
    df["p6040"] = portfolio_6040(df)
    roll = rolling_corr(df["SPY"], df["IEF"], 36).dropna()
    roll_tlt = rolling_corr(df["SPY"], df["TLT"], 36).dropna()
    agg_df = df.dropna(subset=["AGG"])
    roll_agg = rolling_corr(agg_df["SPY"], agg_df["AGG"], 36).dropna()

    regimes = []
    for name, _, _ in REGIMES:
        g = df[df["regime"] == name]
        regimes.append({
            "regime": name, "months": int(len(g)),
            "share_pct": round(len(g) / len(df) * 100, 1),
            "infl_lag_mean_pct": round(float(g["infl_lag"].mean()), 2)
            if len(g) else None,
            "corr_spy_ief": round(float(g["SPY"].corr(g["IEF"])), 3)
            if len(g) > 2 else None,
            "spy_ann_mean_pct": round(float(g["SPY"].mean()) * 12, 1)
            if len(g) else None,
            "ief_ann_mean_pct": round(float(g["IEF"].mean()) * 12, 1)
            if len(g) else None,
            "p6040_ann_mean_pct": round(float(g["p6040"].mean()) * 12, 1)
            if len(g) else None,
            "p6040_vol_pct": round(float(g["p6040"].std()
                                         * np.sqrt(12)), 1)
            if len(g) else None,
            "p6040_worst_month_pct": round(float(g["p6040"].min()), 2)
            if len(g) else None,
            "p6040_pct_positive": round(
                float((g["p6040"] > 0).mean()) * 100, 1) if len(g) else None,
            "first_month": str(g.index[0].date()) if len(g) else None,
            "last_month": str(g.index[-1].date()) if len(g) else None})
    eras = []
    for label, lo, hi in [("2002–2007", "2002-01-01", "2007-12-31"),
                          ("2008–2019", "2008-01-01", "2019-12-31"),
                          ("2020–2021", "2020-01-01", "2021-12-31"),
                          ("2022–2026", "2022-01-01", "2026-12-31")]:
        g = df[(df.index >= lo) & (df.index <= hi)]
        eras.append({"era": label, "months": int(len(g)),
                     "corr_spy_ief": round(float(
                         g["SPY"].corr(g["IEF"])), 3),
                     "infl_mean_pct": round(float(g["infl_lag"].mean()), 2),
                     "p6040_ann_mean_pct": round(
                         float(g["p6040"].mean()) * 12, 1)})
    fwd = df.copy()
    fwd["roll_corr"] = rolling_corr(df["SPY"], df["IEF"], 36)
    for col in ("p6040", "SPY"):
        eq = (1 + df[col] / 100).cumprod()
        fwd[f"{col}_fwd12"] = (eq.shift(-12) / eq - 1) * 100
    buckets = []
    for name, lo, hi in CORR_BUCKETS:
        g = fwd[(fwd["roll_corr"] >= lo) & (fwd["roll_corr"] < hi)]
        buckets.append({
            "bucket": name, "months": int(g["p6040_fwd12"].notna().sum()),
            "p6040_fwd12_median_pct": round(float(
                g["p6040_fwd12"].median()), 1)
            if g["p6040_fwd12"].notna().any() else None,
            "spy_fwd12_median_pct": round(float(g["SPY_fwd12"].median()), 1)
            if g["SPY_fwd12"].notna().any() else None,
            "p6040_fwd12_pct_negative": round(float(
                (g["p6040_fwd12"] < 0).mean()) * 100, 1)
            if g["p6040_fwd12"].notna().any() else None})
    grid = []
    for v in (0, 1, 2, 3, 4, 5, 6, 8):
        r = next(x for x in regimes if x["regime"] == regime_of(v))
        grid.append({"inflation_pct": v, "regime": r["regime"],
                     "months": r["months"],
                     "corr_spy_ief": r["corr_spy_ief"],
                     "p6040_ann_mean_pct": r["p6040_ann_mean_pct"],
                     "p6040_vol_pct": r["p6040_vol_pct"]})
    cur = {
        "start": str(df.index[0].date()), "end": str(df.index[-1].date()),
        "months": int(len(df)),
        "inflation_yoy_pct": round(float(infl_yoy.dropna().iloc[-1]), 2),
        "inflation_asof": str(infl_yoy.dropna().index[-1].date()),
        "current_regime": regime_of(float(infl_yoy.dropna().iloc[-1])),
        "corr_full_spy_ief": round(float(df["SPY"].corr(df["IEF"])), 3),
        "corr_full_spy_tlt": round(float(df["SPY"].corr(df["TLT"])), 3),
        "corr_full_spy_agg": round(float(agg_df["SPY"].corr(
            agg_df["AGG"])), 3),
        "roll36_current": round(float(roll.iloc[-1]), 3),
        "roll36_asof": str(roll.index[-1].date()),
        "roll36_percentile": pctile(roll, float(roll.iloc[-1])),
        "roll36_median": round(float(roll.median()), 3),
        "roll36_max": round(float(roll.max()), 3),
        "roll36_max_date": str(roll.idxmax().date()),
        "roll36_min": round(float(roll.min()), 3),
        "roll36_min_date": str(roll.idxmin().date()),
        "pct_roll36_positive": round(float((roll > 0).mean()) * 100, 1),
        "roll36_tlt_current": round(float(roll_tlt.iloc[-1]), 3),
        "roll36_agg_current": round(float(roll_agg.iloc[-1]), 3),
        "spy": equity_stats(df["SPY"]), "ief": equity_stats(df["IEF"]),
        "p6040": equity_stats(df["p6040"]),
        "months_both_negative": int(((df["SPY"] < 0)
                                     & (df["IEF"] < 0)).sum()),
        "pct_months_both_negative": round(float(
            ((df["SPY"] < 0) & (df["IEF"] < 0)).mean()) * 100, 1),
        "ief_median_spy_worst_decile_pct": round(float(df.loc[
            df["SPY"] <= df["SPY"].quantile(0.10), "IEF"].median()), 2),
    }
    return {
        "meta": {"source": FRED_SOURCE + " (CPIAUCSL) + " + SOURCE,
                 "series": "SPY, IEF, TLT, AGG mensual; CPIAUCSL "
                           "interanual rezagado 1 mes",
                 "cutoff": cur["end"],
                 "note": "bloque ETF desde 2002: régimen >6% es casi "
                         "solo 2021-2023, sin los setenta; correlación "
                         "agrupada por régimen usa meses no contiguos; "
                         "60/40 sin costes/impuestos"},
        "current": cur, "regimes": regimes, "eras": eras,
        "corr_buckets": buckets, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in roll.index],
                   "roll_corr36": [round(float(v), 3) for v in roll],
                   "roll_corr36_tlt": [round(float(v), 3) for v in
                                       roll_tlt.reindex(roll.index)],
                   "inflation_lag": [round(float(v), 2) for v in
                                     df["infl_lag"].reindex(roll.index)]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred15(["CPIAUCSL"], refresh=args.refresh)
    prices = load(["XLE", "ICLN", "TAN", "SPY", "IEF", "TLT", "AGG"],
                  refresh=args.refresh, cache_name="cache_wave15.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "bondequity_summary.json", out)
    write_js(ROOT / "docs" / "bondequity-data.js", "BONDEQUITY_DATA", out)
    c = out["current"]
    print(f"{c['start']}→{c['end']} corr SPY-IEF {c['corr_full_spy_ief']} "
          f"rodante36 {c['roll36_current']} (pct {c['roll36_percentile']}, "
          f"{c['roll36_asof']}) inflación {c['inflation_yoy_pct']}% "
          f"régimen {c['current_regime']} 60/40 "
          f"{c['p6040']['multiple']}x DD {c['p6040']['max_dd_pct']}%")


if __name__ == "__main__":
    main()
