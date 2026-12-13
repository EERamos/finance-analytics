#!/usr/bin/env python3
"""
CLXV. Bancos regionales KRE vs IAT: beta bancaria pura.

yfinance ajustado KRE/IAT/SPY/XLF, bloque común desde KRE
(2006-06), mensual sin mes parcial, con GFC y crisis
bancaria regional 2023. KRE (SPDR S&P Regional Banking,
desde 2006-06-22) contra IAT (iShares U.S. Regional Banks,
desde 2006-05-05), vivos verificados 2026-12-13.
Duplicado comprobado: ninguno aparecía en el repo; seguros
en CLXI y fintech en CLVII, esto es banca regional.
SPY contraste, XLF (financiero amplio) contraste; IAT/XLF
propios sin truncar el común. Comisiones declaradas
(netExpenseRatio Yahoo 2026-12-13): KRE 0,35%, IAT 0,37%.
Beta/captura contra SPY, exceso rodante 36 meses KRE/IAT,
diferencia mensual, eras, yield TTM y crecimiento de
distribución 2010->2025. Mezcla KRE/IAT rebalanceada
mensual sin costes. Yield TTM, no SEC.
Uso: strategies/regional_banks_kre_iat.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.dist_wave37 import load_dist37

TICKERS = ["KRE", "IAT", "SPY", "XLF"]
FEES_PCT = {"KRE": 0.35, "IAT": 0.37}
OWN_TICKERS = ["IAT"]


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


def mix_stats(rets_pct: pd.DataFrame, weight_kre_pct: float) -> dict:
    """Mezcla KRE/IAT rebalanceada mensual, sin costes."""
    w = weight_kre_pct / 100
    mix = w * rets_pct["KRE"] + (1 - w) * rets_pct["IAT"]
    equity = (1 + mix / 100).cumprod()
    years = len(mix) / 12
    mult = float(equity.iloc[-1])
    dd = equity / equity.cummax() - 1
    return {"weight_kre_pct": weight_kre_pct,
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

    excess36 = ((monthly["KRE"] / monthly["KRE"].shift(36))
                / (monthly["IAT"] / monthly["IAT"].shift(36))
                - 1) * 100
    excess36 = excess36.dropna()
    ratio = monthly["KRE"] / monthly["IAT"]
    ratio = ratio / ratio.iloc[0]
    roll_beta = (rets["KRE"].rolling(36).cov(rets["SPY"])
                 / rets["SPY"].rolling(36).var()).dropna()

    iat_own, iat_own_start = own_block(prices, "IAT")
    xlf_own, xlf_own_start = own_block(prices, "XLF")

    eras = []
    for lo, hi, label in [("2006-01-01", "2009-12-31", "2006–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg, seg_r = monthly[lo:hi], rets[lo:hi]
        eras.append({
            "era": label,
            "kre_pct": round(float(seg["KRE"].iloc[-1]
                                    / seg["KRE"].iloc[0] - 1) * 100, 1),
            "iat_pct": round(float(seg["IAT"].iloc[-1]
                                    / seg["IAT"].iloc[0] - 1) * 100, 1),
            "spy_pct": round(float(seg["SPY"].iloc[-1]
                                   / seg["SPY"].iloc[0] - 1) * 100, 1),
            "beta_kre_spy": beta_to(seg_r["KRE"], seg_r["SPY"]),
            "beta_iat_spy": beta_to(seg_r["IAT"], seg_r["SPY"])})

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
        "kre": asset_stats(monthly["KRE"], rets["KRE"]),
        "iat": asset_stats(monthly["IAT"], rets["IAT"]),
        "spy": asset_stats(monthly["SPY"], rets["SPY"]),
        "xlf": asset_stats(monthly["XLF"], rets["XLF"]),
        "beta_kre_spy": beta_to(rets["KRE"], rets["SPY"]),
        "beta_iat_spy": beta_to(rets["IAT"], rets["SPY"]),
        "beta_roll36": round(float(roll_beta.iloc[-1]), 3),
        "beta_roll36_median": round(float(roll_beta.median()), 3),
        "corr_kre_iat": round(float(rets["KRE"].corr(rets["IAT"])), 3),
        "corr_kre_spy": round(float(rets["KRE"].corr(rets["SPY"])), 3),
        "corr_iat_spy": round(float(rets["IAT"].corr(rets["SPY"])), 3),
        "kre_capture_spy": capture(rets["KRE"], rets["SPY"]),
        "iat_capture_spy": capture(rets["IAT"], rets["SPY"]),
        "excess36_pct": round(float(excess36.iloc[-1]), 2),
        "excess36_max_pct": round(float(excess36.max()), 2),
        "excess36_max_date": str(excess36.idxmax().date()),
        "ratio_end": round(float(ratio.iloc[-1]), 3),
        "ratio_max": round(float(ratio.max()), 3),
        "ratio_max_date": str(ratio.idxmax().date()),
        "kre_dist_yield_pct": float(meta.loc["KRE",
                                              "dist_ttm_yield_pct"]),
        "iat_dist_yield_pct": float(meta.loc["IAT",
                                              "dist_ttm_yield_pct"]),
        "kre_dist_growth_pct": dist_growth(dist, "KRE", 2010, 2025),
        "iat_dist_growth_pct": dist_growth(dist, "IAT", 2010, 2025),
        "iat_own": iat_own, "iat_own_start": iat_own_start,
        "xlf_own": xlf_own, "xlf_own_start": xlf_own_start,
        "fees_pct": FEES_PCT,
        "tracking_diff_median_pp": round(float((rets["KRE"] - rets["IAT"]).median()), 3),
        "tracking_te_pct": round(float((rets["KRE"] - rets["IAT"]).std() * np.sqrt(12)), 3),
        "kre_win_months_pct": round(float((rets["KRE"] > rets["IAT"]).mean()) * 100, 1),
    }
    grid = [mix_stats(rets, w) for w in (0, 25, 40, 50, 60, 75, 100)]
    idx = monthly / monthly.iloc[0]
    return {
        "meta": {"source": SOURCE,
                 "series": "KRE, IAT, SPY, XLF ajustado mensual; "
                           "IAT/XLF bloques propios",
                 "cutoff": cur["asof"],
                 "note": "bloque común desde KRE (2006-06) con "
                         "GFC y 2023; comisiones KRE 0,35% e IAT "
                         "0,37% declaradas; SPY contraste, XLF "
                         "contraste financiero; ninguno en el "
                         "repo, seguros en CLXI; mezcla sin "
                         "costes ni impuestos; yield TTM, no SEC"},
        "current": cur, "assets": assets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in idx.index],
                   "kre": [round(float(v), 4) for v in idx["KRE"]],
                   "iat": [round(float(v), 4) for v in idx["IAT"]],
                   "spy": [round(float(v), 4) for v in idx["SPY"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS, refresh=args.refresh,
                  cache_name="cache_wave37.csv")
    dist, meta = load_dist37(TICKERS, refresh=args.refresh)
    out = build(prices, dist, meta)
    write_json(ROOT / "outputs" / "regionalbanks_summary.json", out)
    write_js(ROOT / "docs" / "regionalbanks-data.js",
             "REGIONALBANKS_DATA", out)
    c = out["current"]
    print(f"KRE {c['kre']['multiple']}x CAGR {c['kre']['cagr_pct']}% "
          f"vol {c['kre']['vol_pct']}% vs IAT {c['iat']['multiple']}x "
          f"{c['iat']['cagr_pct']}% vs SPY contraste {c['spy']['cagr_pct']}% "
          f"desde {c['start']}; betas a SPY "
          f"{c['beta_kre_spy']}/{c['beta_iat_spy']}, corr. "
          f"{c['corr_kre_iat']}; yield dist KRE "
          f"{c['kre_dist_yield_pct']}% IAT {c['iat_dist_yield_pct']}%, "
          f"crecimiento dist {c['kre_dist_growth_pct']}%/"
          f"{c['iat_dist_growth_pct']}%")


if __name__ == "__main__":
    main()
