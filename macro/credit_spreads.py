#!/usr/bin/env python3
"""XXXV. Spreads de crédito: nivel, historia y qué pagó el riesgo.

Fuentes reales:
- FRED Moody's: BAA10Y (Baa menos Tesoro 10a, desde 1986) y
  AAA10Y (desde 1983) para la historia larga de grado de inversión.
- FRED ICE BofA OAS: BAMLH0A0HYM2 (high yield), BAMLC0A0CM (IG),
  BAMLC0A4CBBB (BBB), BAMLH0A3HYC (CCC). LICENCIA: fredgraph.csv
  solo sirve ~3 años (desde 2023-12-12, comprobado con cosd=1996);
  se declara en sitio/README y no se finge historia HY larga.
- yfinance ajustado: HYG/LQD/IEF/SPY/AGG retorno total desde el
  común 2007-04-11 (incluye GFC). Forward tras quintiles del
  spread Baa: solapado y descriptivo, no test formal.
El spread no es retorno esperado: hay que restar pérdidas por
impago (default × LGD) y el efecto precio si el spread se abre.
Escenario = aritmética etiquetada de ese breakeven.
Uso: .venv/bin/python macro/credit_spreads.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.finance_stats import (equity_stats, weekly, window_return,
                                  rebalance_annual)
from common.fred_data import load_fred, series_stats, SOURCE as FRED_SOURCE

FRED_IDS = ["BAA10Y", "AAA10Y", "BAMLH0A0HYM2", "BAMLC0A0CM",
            "BAMLC0A4CBBB", "BAMLH0A3HYC"]
OAS_LABELS = {"BAMLH0A0HYM2": "ICE BofA HY OAS",
              "BAMLC0A0CM": "ICE BofA IG OAS",
              "BAMLC0A4CBBB": "ICE BofA BBB OAS",
              "BAMLH0A3HYC": "ICE BofA CCC OAS"}
TICKERS = ["HYG", "LQD", "IEF", "AGG", "SPY"]
LABELS = {"HYG": "HYG · high yield", "LQD": "LQD · IG corporativo",
          "IEF": "IEF · Tesoro 7–10a", "AGG": "AGG · bonos agregados",
          "SPY": "SPY · acciones EE. UU."}
WINDOWS = [("GFC 2007–2009", "2007-10-09", "2009-03-09"),
           ("Euro 2011", "2011-04-29", "2011-10-03"),
           ("COVID 2020", "2020-02-19", "2020-03-23"),
           ("Bear 2022", "2022-01-03", "2022-10-14")]


def breakeven_default_pct(spread_pp: float, lgd_pct: float) -> float:
    """Tasa de impago anual que consume el spread: spread / LGD."""
    return spread_pp / (lgd_pct / 100) if lgd_pct > 0 else float("nan")


def scenario_grid(spread_pp: float) -> list:
    return [{"lgd_pct": lgd,
             "breakeven_default_pct": round(
                 breakeven_default_pct(spread_pp, lgd), 3)}
            for lgd in (30, 40, 50, 60, 70, 80)]


def forward_by_quintile(spread: pd.Series, prices: pd.DataFrame,
                        years: int = 1) -> list:
    """Retorno forward (años) de cada ETF por quintil del spread Baa
    al inicio. Mensual, solapado: descriptivo."""
    sp_m = spread.resample("ME").last().dropna()
    px_m = prices.resample("ME").last()
    fwd = (px_m.shift(-12 * years) / px_m - 1) * 100
    df = pd.concat([sp_m.rename("spread"), fwd], axis=1, sort=True).dropna()
    df["q"] = pd.qcut(df["spread"], 5, labels=False)
    out = []
    for q, g in df.groupby("q"):
        out.append({"quintile": int(q) + 1, "months": int(len(g)),
                    "spread_min_pp": round(float(g["spread"].min()), 2),
                    "spread_max_pp": round(float(g["spread"].max()), 2),
                    **{t: round(float(g[t].median()), 2)
                       for t in prices.columns},
                    **{t + "_mean": round(float(g[t].mean()), 2)
                       for t in prices.columns}})
    return out


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    baa, aaa = fred["BAA10Y"].dropna(), fred["AAA10Y"].dropna()
    common_fred = pd.concat([baa.rename("BAA"), aaa.rename("AAA")],
                            axis=1, sort=True).dropna()
    asof = common_fred.index[-1]
    current = {"asof": str(asof.date()),
               "baa10y_pp": round(float(common_fred["BAA"].iloc[-1]), 3),
               "aaa10y_pp": round(float(common_fred["AAA"].iloc[-1]), 3),
               "baa_minus_aaa_pp": round(float(
                   common_fred["BAA"].iloc[-1]
                   - common_fred["AAA"].iloc[-1]), 3)}
    stats = {"BAA10Y": series_stats(baa), "AAA10Y": series_stats(aaa)}
    oas = []
    for sid, label in OAS_LABELS.items():
        s = fred[sid].dropna()
        oas.append({"id": sid, "label": label, **series_stats(s)})
    hy_oas = fred["BAMLH0A0HYM2"].dropna()
    # episodios: spread Baa por encima de umbrales
    episodes = []
    for thr in (2.0, 3.0, 4.0):
        above = baa > thr
        episodes.append({
            "threshold_pp": thr,
            "pct_days_above": round(float(above.mean()) * 100, 1),
            "days_above": int(above.sum()),
            "last_above": (str(baa[above].index[-1].date())
                           if above.any() else None)})
    # ETF retorno total común desde HYG 2007
    px = prices[TICKERS].dropna()
    eq = px / px.iloc[0]
    rets = px.pct_change().dropna()
    solo = []
    for t in TICKERS:
        r = {"ticker": t, "label": LABELS[t],
             "inception_in_data": str(prices[t].first_valid_index().date()),
             **equity_stats(eq[t]),
             "corr_vs_spy": round(float(rets[t].corr(rets["SPY"])), 3),
             "corr_vs_ief": round(float(rets[t].corr(rets["IEF"])), 3)}
        solo.append(r)
    rows, series_eq = [], {}
    for key, label, w in [
            ("base6040", "60 SPY / 40 AGG", {"SPY": .60, "AGG": .40}),
            ("hyg_bond", "60 SPY / 20 AGG / 20 HYG",
             {"SPY": .60, "AGG": .20, "HYG": .20}),
            ("lqd_bond", "60 SPY / 20 AGG / 20 LQD",
             {"SPY": .60, "AGG": .20, "LQD": .20})]:
        e, turn = rebalance_annual(px, w)
        series_eq[key] = e
        rows.append({"key": key, "label": label,
                     "turnover_per_year": turn, **equity_stats(e)})
    grid = []
    for pct in range(0, 41, 5):
        w = {"SPY": .60, "AGG": .40 - pct / 100, "HYG": pct / 100}
        w = {k: v for k, v in w.items() if v > 0}
        e, _ = rebalance_annual(px, w)
        st = equity_stats(e)
        grid.append({"hyg_pct": pct, "cagr_pct": st["cagr_pct"],
                     "vol_pct": st["vol_pct"], "sharpe": st["sharpe"],
                     "max_dd_pct": st["max_dd_pct"]})
    windows = [{"window": n, "start": a, "end": b,
                **{t: window_return(px[t], a, b) for t in TICKERS}}
               for n, a, b in WINDOWS]
    # spread Baa en ventanas de estrés (máximo dentro)
    spread_windows = []
    for n, a, b in WINDOWS + [("2022–corte", "2022-01-03",
                               str(asof.date()))]:
        x = baa.loc[a:b]
        spread_windows.append({"window": n,
                               "baa_start_pp": round(float(x.iloc[0]), 2),
                               "baa_max_pp": round(float(x.max()), 2),
                               "baa_max_date": str(x.idxmax().date()),
                               "baa_end_pp": round(float(x.iloc[-1]), 2)})
    fwd1 = forward_by_quintile(baa, px[["HYG", "LQD", "IEF", "SPY"]], 1)
    fwd3 = forward_by_quintile(baa, px[["HYG", "LQD", "IEF", "SPY"]], 3)
    monthly = common_fred.resample("ME").mean()
    series = {"dates": [str(d.date()) for d in monthly.index],
              "baa": [round(float(v), 3) for v in monthly["BAA"]],
              "aaa": [round(float(v), 3) for v in monthly["AAA"]]}
    dates_w, _ = weekly(series_eq["base6040"])
    etf_series = {"dates": dates_w,
                  **{k: weekly(series_eq[k])[1] for k in series_eq},
                  "hyg": weekly(eq["HYG"])[1]}
    return {
        "meta": {"source": FRED_SOURCE + " (BAA10Y/AAA10Y + ICE BofA OAS) + "
                 + SOURCE,
                 "asof": current["asof"],
                 "etf_start": str(px.index[0].date()),
                 "etf_cutoff": str(px.index[-1].date()),
                 "oas_start": str(hy_oas.index[0].date()),
                 "note": "ICE BofA OAS en FRED solo trae ~3 años por "
                         "licencia (desde 2023-12-12); la historia larga "
                         "es Moody's Baa/Aaa (grado de inversión)."},
        "current": current, "stats": stats, "oas": oas,
        "episodes": episodes, "solo": solo, "rows": rows,
        "grid_hyg": grid, "windows": windows,
        "spread_windows": spread_windows,
        "forward_1y_by_baa_quintile": fwd1,
        "forward_3y_by_baa_quintile": fwd3,
        "scenario_grid_hy": scenario_grid(float(hy_oas.iloc[-1])),
        "hy_oas_current_pp": round(float(hy_oas.iloc[-1]), 3),
        "series": series, "etf_series": etf_series,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred(FRED_IDS, refresh=args.refresh)
    prices = load(TICKERS, refresh=args.refresh, cache_name="cache_wave9.csv")
    payload = build(fred, prices)
    write_js(ROOT / "docs/credit-data.js", "CREDIT_DATA", payload)
    write_json(ROOT / "outputs/credit_summary.json",
               {k: v for k, v in payload.items()
                if k not in ("series", "etf_series")})
    print("al", payload["meta"]["asof"], payload["current"],
          "HY OAS", payload["hy_oas_current_pp"],
          "desde", payload["meta"]["oas_start"])


if __name__ == "__main__":
    main()
