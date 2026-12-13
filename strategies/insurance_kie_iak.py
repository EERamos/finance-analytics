#!/usr/bin/env python3
"""
CLXI. Seguros KIE contra IAK: aseguradoras, no insurtech.

yfinance ajustado KIE/IAK/SPY/XLF, bloque común desde IAK
(2006-05), mensual sin mes parcial, con GFC. KIE (SPDR S&P
Insurance, desde 2005-11-15) contra IAK (iShares U.S.
Insurance, desde 2006-05-05), vivos verificados
2026-12-13. Duplicado comprobado: ninguno de los dos
aparecía en el repo; fintech ya en CLVII, esto es
aseguradoras tradicionales. SPY contraste, XLF
(financiero amplio) contraste; KIE/XLF propios sin
truncar el común. Comisiones declaradas (netExpenseRatio
Yahoo 2026-12-13): KIE 0,35%, IAK 0,37%. Beta/captura
contra SPY, exceso rodante 36 meses KIE/IAK, diferencia
mensual, eras, yield TTM y crecimiento de distribución
2010->2025. Mezcla KIE/IAK rebalanceada mensual sin
costes. Yield TTM, no SEC.
Uso: strategies/insurance_kie_iak.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave36 import load_dist36

TICKERS = ["KIE", "IAK", "SPY", "XLF"]
FEES_PCT = {"KIE": 0.35, "IAK": 0.37}
OWN_TICKERS = ["KIE"]


def beta_to(asset_pct: pd.Series, bench_pct: pd.Series) -> float:
    """Beta OLS mensual contra el benchmark."""
    return round(float(asset_pct.cov(bench_pct) / bench_pct.var()), 3)


def capture(asset_pct: pd.Series, bench_pct: pd.Series) -> dict:
    """Captura = media del activo / media del benchmark en meses
    del benchmark positivos (subida) y negativos (bajada)."""
    up, dn = bench_pct > 0, bench_pct < 0
    return {"up_capture": round(float(asset_pct[up].mean()
                                      / bench_pct[up].mean()), 3),
            "down_capture": round(float(asset_pct[dn].mean()
                                        / bench_pct[dn].mean()), 3)}


def mix_stats(rets_pct: pd.DataFrame, weight_kie_pct: float) -> dict:
    """Mezcla KIE/IAK rebalanceada mensual, sin costes."""
    w = weight_kie_pct / 100
    mix = w * rets_pct["KIE"] + (1 - w) * rets_pct["IAK"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_kie_pct": weight_kie_pct,
            "multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(mix.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1)}


def dist_growth(dist: pd.DataFrame, ticker: str,
                y0: int = 2022, y1: int = 2025):
    """CAGR de la distribución anual por acción, años completos.
    None declarado si no hubo distribución en el año base."""
    col = f"{ticker}_dist"
    if col not in dist.columns:
        return None
    annual = dist[col].groupby(pd.to_datetime(dist.index).year).sum()
    if y0 not in annual.index or y1 not in annual.index \
            or not annual[y0] or pd.isna(annual[y0]):
        return None
    return round(float((annual[y1] / annual[y0])
                       ** (1 / (y1 - y0)) - 1) * 100, 2)


def asset_stats(monthly_px: pd.Series, monthly_rets: pd.Series) -> dict:
    years = (monthly_px.index[-1] - monthly_px.index[0]).days / 365.25
    mult = float(monthly_px.iloc[-1] / monthly_px.iloc[0])
    dd = monthly_px / monthly_px.cummax() - 1
    return {"multiple": round(mult, 3),
            "cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "vol_pct": round(float(monthly_rets.std() * np.sqrt(12)), 2),
            "max_dd_monthly_pct": round(float(dd.min()) * 100, 1),
            "worst_month_pct": round(float(monthly_rets.min()), 2)}


def own_block(prices: pd.DataFrame, ticker: str):
    own = prices[[ticker]].dropna().resample("ME").last().dropna()
    own = own[own.index <= "2026-11-30"]
    rets = own[ticker].pct_change().dropna() * 100
    return (asset_stats(own[ticker], rets),
            str(prices[ticker].dropna().index[0].date()))


def build(prices: pd.DataFrame, dist: pd.DataFrame,
          meta: pd.DataFrame) -> dict:
    px = prices[TICKERS].dropna()
    monthly = px.resample("ME").last().dropna()
    monthly = monthly[monthly.index <= "2026-11-30"]
    rets = monthly.pct_change().dropna() * 100

    excess36 = ((monthly["KIE"] / monthly["KIE"].shift(36))
                / (monthly["IAK"] / monthly["IAK"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["KIE"] / monthly["IAK"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["KIE"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    kie_own, kie_own_start = own_block(prices, "KIE")
    xlf_own, xlf_own_start = own_block(prices, "XLF")

    eras = []
    for lo, hi, label in [("2006-01-01", "2009-12-31", "2006–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "kie_pct": round(float(seg["KIE"].iloc[-1]
                                    / seg["KIE"].iloc[0] - 1) * 100, 1),
            "iak_pct": round(float(seg["IAK"].iloc[-1]
                                    / seg["IAK"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_kie_spy": beta_to(seg_r["KIE"], seg_r["SPY"]),
            "beta_iak_spy": beta_to(seg_r["IAK"], seg_r["SPY"])})

    assets = []
    for t in TICKERS:
        assets.append({
            "ticker": t, **asset_stats(monthly[t], rets[t]),
            "beta_spy": beta_to(rets[t], rets["SPY"]),
            "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
            **capture(rets[t], rets["SPY"]),
            "dist_yield_pct": float(meta.loc[t,
                                             "dist_ttm_yield_pct"]),
            "fee_pct": FEES_PCT.get(t),
            "dist_growth_pct": dist_growth(dist, t, 2010, 2025)})

    cur = {
        "start": str(px.index[0].date()),
        "asof": str(monthly.index[-1].date()),
        "months": int(len(rets)),
        "kie": asset_stats(monthly["KIE"], rets["KIE"]),
        "iak": asset_stats(monthly["IAK"], rets["IAK"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "xlf": asset_stats(monthly["XLF"], rets["XLF"]),
        "beta_kie_spy": beta_to(rets["KIE"], rets["SPY"]),
        "beta_iak_spy": beta_to(rets["IAK"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_kie_iak": round(float(rets["KIE"].corr(rets["IAK"])), 3),
        "corr_kie_spy": round(float(rets["KIE"].corr(rets["SPY"])), 3),
        "corr_iak_spy": round(float(rets["IAK"].corr(rets["SPY"])), 3),
        "kie_capture_spy": capture(rets["KIE"], rets["SPY"]),
        "iak_capture_spy": capture(rets["IAK"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "kie_dist_yield_pct": float(meta.loc["KIE",
                                              "dist_ttm_yield_pct"]),
        "iak_dist_yield_pct": float(meta.loc["IAK",
                                              "dist_ttm_yield_pct"]),
        "kie_dist_growth_pct": dist_growth(dist, "KIE", 2010, 2025),
        "iak_dist_growth_pct": dist_growth(dist, "IAK", 2010, 2025),
        "kie_own": kie_own, "kie_own_start": kie_own_start,
        "xlf_own": xlf_own, "xlf_own_start": xlf_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["KIE"] - rets["IAK"]).median()), 3),
        "tracking_te_pct": round(float((rets["KIE"] - rets["IAK"]).std() * np.sqrt(12)), 3),
        "kie_win_months_pct": round(float((rets["KIE"] > rets["IAK"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "KIE, IAK, SPY, XLF ajustado mensual; "
                           "KIE/XLF bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde IAK (2006-05) con GFC; "
                         "comisiones KIE 0,35% e IAK 0,37% "
                         "declaradas; SPY contraste, XLF "
                         "contraste financiero; ninguno en el repo, "
                         "fintech en CLVII; mezcla sin costes ni "
                         "impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "kie": [round(float(v), 4) for v in idx["KIE"]],
                   "iak": [round(float(v), 4) for v in idx["IAK"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave36.csv")
    dist, meta = load_dist36(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "insurance_summary.json", out)
    write_js(ROOT / "docs" / "insurance-data.js",
             "INSURANCE_DATA", out)
    c = out["current"]
    print(f"KIE {c['kie']['multiple']}x CAGR {c['kie']['cagr_pct']}% "
          f"vol {c['kie']['vol_pct']}% vs IAK {c['iak']['multiple']}x "
          f"{c['iak']['cagr_pct']}% vs SPY contraste {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_kie_spy']}/{c['beta_iak_spy']}, corr. "
          f"{c['corr_kie_iak']}; yield dist KIE "
          f"{c['kie_dist_yield_pct']}% IAK {c['iak_dist_yield_pct']}%, "
          f"crecimiento dist {c['kie_dist_growth_pct']}%/"
          f"{c['iak_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
