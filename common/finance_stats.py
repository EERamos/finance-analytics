#!/usr/bin/env python3
"""Estadísticas compartidas ola 6: CAGR/vol/Sharpe/DD sobre equity diaria."""
from __future__ import annotations
import math
import numpy as np
import pandas as pd


def equity_stats(equity: pd.Series, periods_per_year: int = 252) -> dict:
    eq = equity.dropna()
    rets = eq.pct_change().dropna()
    years = (eq.index[-1] - eq.index[0]).days / 365.25
    multiple = float(eq.iloc[-1] / eq.iloc[0])
    cagr = multiple ** (1 / years) - 1 if years > 0 else float("nan")
    vol = float(rets.std() * math.sqrt(periods_per_year))
    sharpe = float(rets.mean() / rets.std() * math.sqrt(periods_per_year)) \
        if rets.std() > 0 else float("nan")
    dd = eq / eq.cummax() - 1
    return {
        "start": str(eq.index[0].date()), "end": str(eq.index[-1].date()),
        "final_multiple": round(multiple, 3),
        "cagr_pct": round(cagr * 100, 2), "vol_pct": round(vol * 100, 2),
        "sharpe": round(sharpe, 2), "max_dd_pct": round(float(dd.min()) * 100, 1),
        "max_dd_date": str(dd.idxmin().date()),
        "worst_day_pct": round(float(rets.min()) * 100, 2),
        "best_day_pct": round(float(rets.max()) * 100, 2),
    }


def weekly(equity: pd.Series) -> tuple[list, list]:
    """Serie semanal (última sesión de cada semana) para la web."""
    w = equity.resample("W-FRI").last().dropna()
    if w.index[-1] != equity.index[-1]:
        w = pd.concat([w, equity.iloc[[-1]]])
    return [str(d.date()) for d in w.index], [round(float(v), 4) for v in w]


def window_return(prices: pd.Series, start: str, end: str) -> float | None:
    s = prices.loc[start:end].dropna()
    if len(s) < 2:
        return None
    return round(float(s.iloc[-1] / s.iloc[0] - 1) * 100, 2)


def rolling_win_rate(a: pd.Series, b: pd.Series, years: int = 3) -> dict:
    """% de ventanas rodantes (sesiones) en que a bate a b."""
    n = int(years * 252)
    ra = a / a.shift(n) - 1
    rb = b / b.shift(n) - 1
    both = pd.concat([ra, rb], axis=1).dropna()
    return {"years": years, "windows": int(len(both)),
            "win_pct": round(float((both.iloc[:, 0] > both.iloc[:, 1]).mean()) * 100, 1)}


def rebalance_annual(prices: pd.DataFrame, weights: dict,
                     cost_bp: float = 10.0):
    """Equity (inicio 1) con rebalanceo anual a pesos objetivo.

    Rebalancea en la primera sesión de cada año natural (no el primer
    día), coste `cost_bp` sobre el turnover (mitad de la suma de
    |objetivo - actual| / total). Devuelve (equity, turnover/año).
    Añadido en ola 8; misma lógica que risk/gold_bitcoin_diversification.py.
    """
    cols = list(weights)
    rets = prices[cols].pct_change().fillna(0.0)
    w = np.array([weights[c] for c in cols], dtype=float)
    assert abs(w.sum() - 1.0) < 1e-9, "los pesos deben sumar 1"
    holdings = w.copy()
    equity, turnover_total, years_seen = [], 0.0, set()
    for i, (date, r) in enumerate(rets.iterrows()):
        if i > 0:
            holdings = holdings * (1 + r.to_numpy())
        total = holdings.sum()
        if date.year not in years_seen and i > 0:
            target = w * total
            turnover = float(np.abs(target - holdings).sum() / 2 / total)
            turnover_total += turnover
            total *= (1 - turnover * cost_bp / 1e4)
            holdings = w * total
        years_seen.add(date.year)
        equity.append(holdings.sum())
    eq = pd.Series(equity, index=prices.index)
    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
    return eq, round(turnover_total / yrs, 3) if yrs else 0.0
