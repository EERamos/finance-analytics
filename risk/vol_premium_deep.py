#!/usr/bin/env python3
"""XXXVIII. Prima de riesgo de volatilidad, a fondo (VIX vs realizada).

Extiende la sección IX: no solo VIX − RV21 en puntos de volatilidad,
sino prima de VARIANZA (VIX² − RV_futura²), varios horizontes
(5/10/21/42/63 sesiones), por quintil de VIX, colas (peores días,
% positivo), retorno forward de SPY según prima/VIX, y el producto
cotizado que cobra la prima: SVXY (−0.5x VIX futuros corto plazo,
desde 2011; antes de feb-2018 era −1x: declarado) contra UVXY.
Fuentes reales yfinance: ^VIX (desde 1990), SPY (1993), SVXY/UVXY
(2011). RV = desv. de retornos log diarios × √252. La prima ex post
usa RV futura: solo calculable a posteriori, no es señal operable
tal cual. Vender vol gana poco muchas veces y pierde mucho de golpe.
Uso: .venv/bin/python risk/vol_premium_deep.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.finance_stats import equity_stats, weekly

TICKERS = ["^VIX", "SPY", "SVXY", "UVXY"]
HORIZONS = [5, 10, 21, 42, 63]


def realized_vol(price: pd.Series, win: int) -> pd.Series:
    logret = np.log(price / price.shift(1))
    return logret.rolling(win).std() * np.sqrt(252) * 100


def variance_premium(vix_pct: float, rv_pct: float) -> float:
    """Prima de varianza en pp²: VIX² − RV² (ambas en %)."""
    return vix_pct ** 2 - rv_pct ** 2


def scenario_grid(vix_pct: float) -> list:
    return [{"rv_pct": rv,
             "premium_vol_pp": round(vix_pct - rv, 2),
             "premium_var_pp2": round(variance_premium(vix_pct, rv), 1)}
            for rv in range(5, 61, 5)]


def _summ(s: pd.Series) -> dict:
    s = s.dropna()
    return {"n": int(len(s)), "mean": round(float(s.mean()), 2),
            "median": round(float(s.median()), 2),
            "p10": round(float(s.quantile(.10)), 2),
            "p90": round(float(s.quantile(.90)), 2),
            "pct_positive": round(float((s > 0).mean()) * 100, 1),
            "min": round(float(s.min()), 2),
            "min_date": str(s.idxmin().date())}


def build(prices: pd.DataFrame) -> dict:
    vix = prices["^VIX"].dropna()
    spy = prices["SPY"].dropna()
    df = pd.DataFrame(index=spy.index)
    df["VIX"] = vix.reindex(spy.index)
    df["SPY"] = spy
    horizons = []
    for h in HORIZONS:
        rv_fwd = realized_vol(spy, h).shift(-h)
        prem = df["VIX"] - rv_fwd
        varprem = df["VIX"] ** 2 - rv_fwd ** 2
        horizons.append({"horizon_sessions": h,
                         "premium_vol": _summ(prem),
                         "premium_var_median": round(float(varprem.median()), 1),
                         "premium_var_mean": round(float(varprem.mean()), 1),
                         "corr_vix_rvfwd": round(float(
                             pd.concat([df["VIX"], rv_fwd], axis=1)
                             .dropna().corr().iloc[0, 1]), 3)})
    rv21_fwd = realized_vol(spy, 21).shift(-21)
    df["RV21_PAST"] = realized_vol(spy, 21)
    df["PREM21"] = df["VIX"] - rv21_fwd
    df["VARPREM21"] = df["VIX"] ** 2 - rv21_fwd ** 2
    df["SPY_FWD21"] = (spy.shift(-21) / spy - 1) * 100
    core = df.dropna(subset=["VIX", "RV21_PAST"])
    prem = df.dropna(subset=["PREM21"])
    # por quintil de VIX
    q = prem.copy()
    q["quintile"] = pd.qcut(q["VIX"], 5, labels=False)
    by_quintile = []
    for i, g in q.groupby("quintile"):
        by_quintile.append({
            "quintile": int(i) + 1, "days": int(len(g)),
            "vix_min": round(float(g["VIX"].min()), 1),
            "vix_max": round(float(g["VIX"].max()), 1),
            "premium_median_pp": round(float(g["PREM21"].median()), 2),
            "premium_mean_pp": round(float(g["PREM21"].mean()), 2),
            "pct_positive": round(float((g["PREM21"] > 0).mean()) * 100, 1),
            "spy_fwd21_median_pct": round(float(g["SPY_FWD21"].median()), 2),
            "spy_fwd21_pct_positive": round(
                float((g["SPY_FWD21"] > 0).mean()) * 100, 1)})
    worst = [{"date": str(d.date()), "premium_pp": round(float(v), 1),
              "vix": round(float(prem.loc[d, "VIX"]), 1),
              "spy_fwd21_pct": round(float(prem.loc[d, "SPY_FWD21"]), 1)}
             for d, v in prem["PREM21"].nsmallest(8).items()]
    # SVXY / UVXY cotizados
    prod = {}
    for t in ("SVXY", "UVXY"):
        s = prices[t].dropna()
        eq = s / s.iloc[0]
        rets = s.pct_change().dropna() * 100
        prod[t] = {"start": str(s.index[0].date()),
                   "final_multiple_exact": float(eq.iloc[-1]),
                   **equity_stats(eq),
                   "worst_5_days": [{"date": str(d.date()),
                                     "ret_pct": round(float(v), 1)}
                                    for d, v in rets.nsmallest(5).items()],
                   "pct_days_up": round(float((rets > 0).mean()) * 100, 1)}
    spy_common = spy.loc[prod["SVXY"]["start"]:]
    prod["SPY_same"] = equity_stats(spy_common / spy_common.iloc[0])
    current = {"asof": str(core.index[-1].date()),
               "vix": round(float(core["VIX"].iloc[-1]), 2),
               "rv21_past": round(float(core["RV21_PAST"].iloc[-1]), 2),
               "spread_vs_past_pp": round(float(
                   core["VIX"].iloc[-1] - core["RV21_PAST"].iloc[-1]), 2),
               "vix_percentile": round(float(
                   (core["VIX"] <= core["VIX"].iloc[-1]).mean()) * 100, 1),
               "breakeven_rv_pct": round(float(core["VIX"].iloc[-1]), 2)}
    monthly = core[["VIX", "RV21_PAST"]].resample("ME").mean()
    prem_m = prem["PREM21"].resample("ME").mean().reindex(monthly.index)
    series = {"dates": [str(d.date()) for d in monthly.index],
              "vix": [round(float(v), 2) for v in monthly["VIX"]],
              "rv21": [round(float(v), 2) for v in monthly["RV21_PAST"]],
              "premium": [None if pd.isna(v) else round(float(v), 2)
                          for v in prem_m]}
    svxy = prices["SVXY"].dropna(); uvxy = prices["UVXY"].dropna()
    sd, sv = weekly(svxy / svxy.iloc[0])
    series["prod_dates"] = sd
    series["svxy"] = sv
    series["uvxy"] = weekly(uvxy.reindex(svxy.index).ffill()
                            / uvxy.iloc[0])[1]
    return {
        "meta": {"source": SOURCE + " (^VIX, SPY, SVXY, UVXY)",
                 "start": str(core.index[0].date()),
                 "cutoff": str(core.index[-1].date()),
                 "note": "Prima ex post con RV futura (solo a posteriori). "
                         "SVXY era −1x hasta feb-2018 y −0.5x desde "
                         "entonces; UVXY 2x→1.5x. El VIX es del S&P 500."},
        "current": current, "horizons": horizons,
        "by_vix_quintile": by_quintile, "worst_premium_days": worst,
        "products": prod,
        "scenario_grid": scenario_grid(current["vix"]),
        "series": series,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh, cache_name="cache_wave10.csv")
    payload = build(prices)
    write_js(ROOT / "docs/vrp-data.js", "VRP_DATA", payload)
    write_json(ROOT / "outputs/vrp_summary.json",
               {k: v for k, v in payload.items() if k != "series"})
    print(payload["current"],
          [(h["horizon_sessions"], h["premium_vol"]["median"],
            h["premium_vol"]["pct_positive"]) for h in payload["horizons"]])


if __name__ == "__main__":
    main()
