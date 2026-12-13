#!/usr/bin/env python3
"""XXV. Escalera de bonos y prima por plazo realizada.

Dos piezas separadas y etiquetadas:
1) DATOS REALES: rendimientos ^IRX/^FVX/^TNX/^TYX (yfinance, %) y
   retorno total de SHY/IEF/TLT/SPY. La «prima por plazo realizada» es
   el exceso ex post de IEF/TLT sobre SHY: NO es la prima esperada de
   los modelos de la Fed (ACM/KW), que no se estima aquí.
2) SIMULADOR (modelo): escalera equiponderada de bonos par con cupón
   anual igual al rendimiento real de cada tramo al corte
   (0.25/5/10/30 años); se reprecia ante desplazamientos paralelos.
   Simplificaciones: cupón anual, sin crédito, sin impuestos, la letra
   a 3 meses se trata como cupón cero a 0.25 años.
Uso: .venv/bin/python macro/bond_ladder.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.finance_stats import equity_stats, weekly, window_return

YIELDS = ["^IRX", "^FVX", "^TNX", "^TYX"]
ETFS = ["SHY", "IEF", "TLT", "SPY"]
LABELS = {"SHY": "SHY · Tesoro 1–3 años", "IEF": "IEF · Tesoro 7–10 años",
          "TLT": "TLT · Tesoro 20+ años", "SPY": "SPY · mercado"}
RUNGS = [(0.25, "^IRX", "3 meses"), (5, "^FVX", "5 años"),
         (10, "^TNX", "10 años"), (30, "^TYX", "30 años")]
SHIFTS_PP = [-2, -1, -0.5, -0.25, 0, 0.25, 0.5, 1, 2]
CAPITAL = 100_000.0


def bond_price(face: float, coupon_rate: float, years: float,
               ytm: float) -> float:
    """PV con cupones anuales; years<1 = cupón cero (letra)."""
    if years < 1:
        return face / (1 + ytm) ** years
    n = int(round(years))
    cfs = [face * coupon_rate] * n
    cfs[-1] += face
    return float(sum(cf / (1 + ytm) ** (i + 1) for i, cf in enumerate(cfs)))


def macaulay(face: float, coupon_rate: float, years: float, ytm: float) -> float:
    if years < 1:
        return years
    n = int(round(years))
    cfs = [face * coupon_rate] * n
    cfs[-1] += face
    pv = [cf / (1 + ytm) ** (i + 1) for i, cf in enumerate(cfs)]
    return float(sum((i + 1) * p for i, p in enumerate(pv)) / sum(pv))


def ladder(yields_pct: dict, shift_pp: float = 0.0,
           capital: float = CAPITAL) -> dict:
    """Escalera equiponderada; cada tramo nace a la par (cupón=rendimiento)."""
    per = capital / len(RUNGS)
    total, income, dur_w = 0.0, 0.0, 0.0
    rungs = []
    for years, tick, label in RUNGS:
        y0 = yields_pct[tick] / 100.0
        face = per * (1 + y0) ** years if years < 1 else per  # nace a la par
        price = bond_price(face, y0, years, y0 + shift_pp / 100.0)
        total += price
        inc = per * y0  # cupón; en la letra, acreción aprox.
        income += inc
        d = macaulay(per, y0, years, y0)
        dur_w += d / len(RUNGS)
        rungs.append({"label": label, "years": years, "yield_pct": round(y0 * 100, 3),
                      "face": round(face, 2), "value": round(price, 2),
                      "income_per_year": round(inc, 2),
                      "macaulay": round(d, 3)})
    bullet_y = yields_pct["^TNX"] / 100.0
    bullet = bond_price(capital, bullet_y, 10, bullet_y + shift_pp / 100.0)
    return {"shift_pp": shift_pp, "ladder_value": round(total, 2),
            "ladder_change_pct": round((total / capital - 1) * 100, 2),
            "bullet10_value": round(bullet, 2),
            "bullet10_change_pct": round((bullet / capital - 1) * 100, 2),
            "income_per_year": round(income, 2),
            "avg_yield_pct": round(float(np.mean([yields_pct[t] for _, t, _ in RUNGS])), 3),
            "macaulay_years": round(dur_w, 3), "rungs": rungs}


def build(prices: pd.DataFrame) -> dict:
    cutoff = prices[ETFS].dropna().index[-1]
    yrow = prices[YIELDS].loc[:cutoff].dropna().iloc[-1]
    yields_pct = {t: float(yrow[t]) for t in YIELDS}
    common = prices[ETFS].dropna()
    eq = common / common.iloc[0]
    rows = [{"ticker": t, "label": LABELS[t],
             "inception_in_data": str(prices[t].first_valid_index().date()),
             **equity_stats(eq[t])} for t in ETFS]
    rets = eq.pct_change().dropna()
    corr = {t: round(float(rets[t].corr(rets["SPY"])), 3) for t in ETFS if t != "SPY"}
    # prima realizada: exceso anualizado rodante 3a sobre SHY
    realized = {}
    for t in ("IEF", "TLT"):
        exc = ((eq[t] / eq[t].shift(756)) / (eq["SHY"] / eq["SHY"].shift(756))) ** (1 / 3) - 1
        exc = exc.dropna() * 100
        realized[t] = {"windows": int(len(exc)),
                       "median_excess_ann_pct": round(float(exc.median()), 2),
                       "mean_excess_ann_pct": round(float(exc.mean()), 2),
                       "positive_pct": round(float((exc > 0).mean()) * 100, 1),
                       "worst_pct": round(float(exc.min()), 2),
                       "worst_end": str(exc.idxmin().date()),
                       "best_pct": round(float(exc.max()), 2),
                       "best_end": str(exc.idxmax().date()),
                       "current_pct": round(float(exc.iloc[-1]), 2)}
    wins = []
    for name, a, b in [("GFC 2007–2009", "2007-10-09", "2009-03-09"),
                       ("COVID 2020", "2020-02-19", "2020-03-23"),
                       ("2022 tipos", "2022-01-03", "2022-10-14")]:
        wins.append({"window": name, "start": a, "end": b,
                     **{t: window_return(common[t], a, b) for t in ETFS}})
    dates, _ = weekly(eq["SPY"])
    series = {"dates": dates}
    for t in ETFS:
        series[t.lower()] = weekly(eq[t])[1]
    grid = [{k: v for k, v in ladder(yields_pct, s).items() if k != "rungs"}
            for s in SHIFTS_PP]
    return {
        "meta": {"source": SOURCE, "cutoff": str(cutoff.date()),
                 "common_start": str(common.index[0].date()),
                 "sessions": int(len(common)), "capital": CAPITAL,
                 "note": "Rendimientos reales al corte; escalera = modelo "
                         "de repricing con cupón anual. Prima realizada "
                         "ex post, no prima esperada ACM/KW."},
        "yields_pct": {t: round(yields_pct[t], 3) for t in YIELDS},
        "slope_10y_3m_pp": round(yields_pct["^TNX"] - yields_pct["^IRX"], 3),
        "rows": rows, "corr_vs_spy": corr, "realized_term_premium": realized,
        "windows": wins, "series": series,
        "ladder_base": ladder(yields_pct, 0.0), "shift_grid": grid,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(YIELDS + ETFS, refresh=args.refresh, cache_name="cache_wave7.csv")
    payload = build(prices)
    write_js(ROOT / "docs/ladder-data.js", "LADDER_DATA", payload)
    write_json(ROOT / "outputs/ladder_summary.json",
               {k: v for k, v in payload.items() if k != "series"})
    print("rendimientos", payload["yields_pct"], "pendiente",
          payload["slope_10y_3m_pp"], "pp corte", payload["meta"]["cutoff"])
    for r in payload["rows"]:
        print(r["ticker"], r["final_multiple"], "x CAGR", r["cagr_pct"], "%")
    print("escalera base", payload["ladder_base"]["ladder_value"],
          "ingreso/año", payload["ladder_base"]["income_per_year"],
          "duración", payload["ladder_base"]["macaulay_years"])


if __name__ == "__main__":
    main()
