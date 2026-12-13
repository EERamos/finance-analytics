#!/usr/bin/env python3
"""LXI. Energía limpia vs energía fósil cotizada: XLE vs ICLN/TAN.

yfinance ajustado mensual, bloque común desde 2008-07 (ICLN nace
2008-06; sin la burbuja solar 2007, declarado): XLE (energía S&P),
ICLN (energía limpia global), TAN (solar), SPY referencia. El
petróleo ya se trató en la sección XLVIII: aquí es relativo entre
proxies cotizados, no transición física (MW instalados, capex).
Estadísticas por activo, ratios relativos ICLN/XLE y TAN/XLE,
eras, comportamiento en meses negativos/peor decil de SPY y mezcla
XLE + cesta limpia 50/50 ICLN/TAN con rebalanceo mensual sin
costes (rejilla de peso). ETF pequeños/concentrados: ICLN/TAN han
cambiado composición e índice; retorno pasado no es la transición.
Uso: strategies/clean_energy_relative.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE

TICKERS = ["XLE", "ICLN", "TAN", "SPY"]
LABELS = {"XLE": "XLE · energía fósil", "ICLN": "ICLN · limpia global",
          "TAN": "TAN · solar", "SPY": "SPY · mercado"}


def monthly_stats(rets_pct: pd.Series, px: pd.Series) -> dict:
    eq = px / px.iloc[0]
    years = (px.index[-1] - px.index[0]).days / 365.25
    dd = eq / eq.cummax() - 1
    return {"multiple": round(float(eq.iloc[-1]), 3),
            "cagr_pct": round(float(eq.iloc[-1] ** (1 / years) - 1)
                              * 100, 2),
            "vol_pct": round(float(rets_pct.std() * np.sqrt(12)), 1),
            "max_dd_pct": round(float(dd.min()) * 100, 1),
            "max_dd_date": str(dd.idxmin().date()),
            "current_dd_pct": round(float(dd.iloc[-1]) * 100, 1),
            "worst_month_pct": round(float(rets_pct.min()), 1),
            "worst_month_date": str(rets_pct.idxmin().date()),
            "pct_months_positive": round(
                float((rets_pct > 0).mean()) * 100, 1)}


def blend_returns(rets: pd.DataFrame, clean_weight_pct: float) -> pd.Series:
    """Retorno mensual % de XLE + cesta limpia 50/50 ICLN/TAN."""
    w = clean_weight_pct / 100.0
    clean = 0.5 * rets["ICLN"] + 0.5 * rets["TAN"]
    return (1 - w) * rets["XLE"] + w * clean


def build(prices: pd.DataFrame) -> dict:
    px = prices[TICKERS].resample("ME").last()
    px = px[px.index <= pd.Timestamp("2026-11-30")].dropna()
    rets = px.pct_change().dropna() * 100
    assets = {}
    for t in TICKERS:
        s = monthly_stats(rets[t], px[t])
        s.update({
            "beta_spy": round(float(rets[t].cov(rets["SPY"])
                                    / rets["SPY"].var()), 2),
            "corr_spy": round(float(rets[t].corr(rets["SPY"])), 3),
            "ret_1y_pct": round(float(px[t].iloc[-1]
                                      / px[t].iloc[-13] - 1) * 100, 1),
            "ret_3y_pct": round(float(px[t].iloc[-1]
                                      / px[t].iloc[-37] - 1) * 100, 1),
            "ret_5y_pct": round(float(px[t].iloc[-1]
                                      / px[t].iloc[-61] - 1) * 100, 1),
            "median_spy_down_pct": round(float(
                rets.loc[rets["SPY"] < 0, t].median()), 2),
            "median_spy_worst_decile_pct": round(float(
                rets.loc[rets["SPY"] <= rets["SPY"].quantile(0.10), t]
                .median()), 2)})
        assets[t] = s
    relative = {}
    for t in ("ICLN", "TAN"):
        ratio = (px[t] / px["XLE"])
        ratio = ratio / ratio.iloc[0] * 100
        relative[t] = {
            "current_index": round(float(ratio.iloc[-1]), 1),
            "peak_index": round(float(ratio.max()), 1),
            "peak_date": str(ratio.idxmax().date()),
            "below_peak_pct": round(float(ratio.iloc[-1] / ratio.max()
                                          - 1) * 100, 1),
            "min_index": round(float(ratio.min()), 1),
            "min_date": str(ratio.idxmin().date()),
            "ret_1y_rel_pp": round(assets[t]["ret_1y_pct"]
                                   - assets["XLE"]["ret_1y_pct"], 1)}
    eras = []
    for label, lo, hi in [("2008–2012", "2008-07-01", "2012-12-31"),
                          ("2013–2019", "2013-01-01", "2019-12-31"),
                          ("2020–2021", "2020-01-01", "2021-12-31"),
                          ("2022–2026", "2022-01-01", "2026-12-31")]:
        g = rets[(rets.index >= lo) & (rets.index <= hi)]
        row = {"era": label, "months": int(len(g))}
        for t in TICKERS:
            row[t] = round(float(((1 + g[t] / 100).prod()) ** (
                12 / len(g)) - 1) * 100, 1) if len(g) else None
        eras.append(row)
    grid = []
    for w in range(0, 101, 10):
        r = blend_returns(rets, w)
        eq = (1 + r / 100).cumprod()
        years = (px.index[-1] - px.index[0]).days / 365.25
        dd = eq / eq.cummax() - 1
        grid.append({"clean_weight_pct": w,
                     "multiple": round(float(eq.iloc[-1]), 3),
                     "cagr_pct": round(float(eq.iloc[-1] ** (1 / years)
                                             - 1) * 100, 2),
                     "vol_pct": round(float(r.std() * np.sqrt(12)), 1),
                     "max_dd_pct": round(float(dd.min()) * 100, 1)})
    clean_rets = 0.5 * rets["ICLN"] + 0.5 * rets["TAN"]
    cur = {"start": str(px.index[0].date()),
           "end": str(px.index[-1].date()), "months": int(len(rets)),
           "corr_icln_tan": round(float(rets["ICLN"].corr(rets["TAN"])), 3),
           "corr_clean_xle": round(float(clean_rets.corr(rets["XLE"])), 3),
           "corr_icln_xle": round(float(rets["ICLN"].corr(rets["XLE"])), 3),
           "pct_months_clean_beats_xle": round(float(
               (clean_rets > rets["XLE"]).mean()) * 100, 1)}
    indexed = px / px.iloc[0] * 100
    return {
        "meta": {"source": SOURCE,
                 "series": "XLE, ICLN (desde 2008-06), TAN, SPY; "
                           "mensual fin de mes, bloque común",
                 "cutoff": cur["end"],
                 "note": "proxies cotizados, no transición física; "
                         "ICLN/TAN concentrados y con cambios de "
                         "índice/composición; mezcla sin costes/"
                         "impuestos, rebalanceo mensual"},
        "labels": LABELS, "current": cur, "assets": assets,
        "relative": relative, "eras": eras, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in indexed.index],
                   **{t.lower(): [round(float(v), 2) for v in indexed[t]]
                      for t in TICKERS}},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(TICKERS + ["IEF", "TLT", "AGG"], refresh=args.refresh,
                  cache_name="cache_wave15.csv")
    out = build(prices)
    write_json(ROOT / "outputs" / "cleanenergy_summary.json", out)
    write_js(ROOT / "docs" / "cleanenergy-data.js", "CLEANENERGY_DATA", out)
    a, r = out["assets"], out["relative"]
    print(f"{out['current']['start']}→{out['current']['end']} "
          f"XLE {a['XLE']['multiple']}x CAGR {a['XLE']['cagr_pct']}% "
          f"ICLN {a['ICLN']['multiple']}x/{a['ICLN']['cagr_pct']}% "
          f"TAN {a['TAN']['multiple']}x/{a['TAN']['cagr_pct']}% "
          f"ICLN/XLE {r['ICLN']['below_peak_pct']}% bajo pico "
          f"TAN/XLE {r['TAN']['below_peak_pct']}%")


if __name__ == "__main__":
    main()
