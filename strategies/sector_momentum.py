#!/usr/bin/env python3
"""Momentum sectorial mensual (ola 5) — datos reales, costes y fragilidad.

Universo: los 11 ETF sectoriales SPDR. Nueve existen desde 1998-12-22;
XLRE (2015) y XLC (2018) se incorporan solo cuando acumulan la historia
que exige la señal (universo cambiante, declarado: no hay backfill).
Señal al cierre de mes t: retorno acumulado de t-12 a t-1 (12-1, se
salta el último mes, convención clásica de momentum). Se mantienen los
3 sectores con mayor señal, equiponderados, durante el mes t+1.
Coste: 10 pb sobre el turnover |w_nueva - w_derivada| en cada rebalanceo
mensual (la deriva intra-mes se calcula, no se aproxima). Sin impuestos,
efectivo al 0% (nunca hay efectivo: siempre 100% invertido).
Comparadores: SPY buy & hold (coste inicial 10 pb), equiponderado de
los sectores elegibles (mismo coste) y baja volatilidad sectorial
(3 sectores con menor vol realizada 12m, misma mecánica).
Fragilidad: rejilla lookback 6/9/12 × top 1/2/3/5 y coste 0/10/25 pb.
Análisis/educación, no asesoramiento.

Uso: python strategies/sector_momentum.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "common"))
from market_data import load, write_js, write_json, SOURCE  # noqa: E402

SECTORS = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU",
           "XLB", "XLRE", "XLC"]
NAMES = {"XLK": "Tecnología", "XLF": "Finanzas", "XLE": "Energía",
         "XLV": "Salud", "XLI": "Industria", "XLY": "Consumo discrecional",
         "XLP": "Consumo básico", "XLU": "Utilities", "XLB": "Materiales",
         "XLRE": "Real estate", "XLC": "Comunicaciones"}
COST_BP = 10.0


def monthly(prices: pd.DataFrame) -> pd.DataFrame:
    """Último cierre de cada mes, fechado en la sesión real (no en el
    fin de mes natural: diciembre parcial no se fecha 31-dic)."""
    m = prices.resample("ME").last()
    actual = prices.groupby(prices.index.to_period("M")).apply(
        lambda g: g.index.max())
    m.index = pd.DatetimeIndex(actual.values)
    return m


def signal(m: pd.DataFrame, lookback: int = 12, skip: int = 1) -> pd.DataFrame:
    """Retorno acumulado entre t-lookback y t-skip (conocido al cierre t)."""
    return m.shift(skip) / m.shift(lookback) - 1


def lowvol_signal(m: pd.DataFrame, window: int = 12) -> pd.DataFrame:
    """Vol realizada de retornos mensuales hasta t (menor = mejor)."""
    return m.pct_change().rolling(window).std(ddof=1)


def run(m: pd.DataFrame, sig: pd.DataFrame, top_n: int,
        cost_bp: float = COST_BP, ascending: bool = False) -> dict:
    """Backtest mensual. Pesos decididos al cierre t, aplicados al mes t+1.

    Devuelve equity mensual (desde 1 antes del primer mes), retornos,
    turnover anual y frecuencia de tenencia. Sin look-ahead: la señal de
    t solo usa precios hasta t y gana el retorno de t+1.
    """
    rets = m.pct_change()
    dates, port_rets, turnovers, holdings = [], [], [], []
    w_prev = pd.Series(0.0, index=m.columns)  # pesos derivados al rebalanceo
    equity = 1.0
    for i in range(len(m) - 1):
        s = sig.iloc[i].dropna()
        if len(s) < max(top_n, 5):
            continue
        picked = s.sort_values(ascending=ascending).index[:top_n]
        w = pd.Series(0.0, index=m.columns)
        w[picked] = 1.0 / top_n
        r_next = rets.iloc[i + 1]
        if r_next[picked].isna().any():
            continue
        turnover = float((w - w_prev).abs().sum())
        gross = float((w * r_next.fillna(0)).sum())
        net = gross - cost_bp / 10000.0 * turnover
        equity *= 1 + net
        dates.append(m.index[i + 1]); port_rets.append(net)
        turnovers.append(turnover); holdings.append(list(picked))
        # deriva: pesos al final del mes, antes del siguiente rebalanceo
        w_prev = w * (1 + r_next.fillna(0)) / (1 + gross)
    idx = pd.DatetimeIndex(dates)
    eq = pd.Series(np.cumprod(1 + np.array(port_rets)), index=idx)
    return {"equity": eq, "rets": pd.Series(port_rets, index=idx),
            "turnover_per_year": float(np.sum(turnovers) / (len(idx) / 12)),
            "holdings": holdings}


def stats(eq: pd.Series, rets: pd.Series) -> dict:
    years = len(rets) / 12.0
    dd = eq / eq.cummax() - 1
    vol = float(rets.std(ddof=1) * np.sqrt(12))
    return {
        "start_month": str(rets.index[0].date()),
        "end_month": str(rets.index[-1].date()), "months": int(len(rets)),
        "final_multiple": round(float(eq.iloc[-1]), 3),
        "cagr_pct": round(100 * (float(eq.iloc[-1]) ** (1 / years) - 1), 2),
        "vol_pct": round(100 * vol, 1),
        "sharpe": round(float(rets.mean() / rets.std(ddof=1) * np.sqrt(12)), 2),
        "max_drawdown_pct": round(100 * float(dd.min()), 1),
        "max_dd_month": str(dd.idxmin().date()),
        "worst_month_pct": round(100 * float(rets.min()), 1),
        "best_month_pct": round(100 * float(rets.max()), 1),
        "positive_months_pct": round(100 * float((rets > 0).mean()), 1),
    }


def equal_weight(m: pd.DataFrame, sig: pd.DataFrame,
                 cost_bp: float = COST_BP) -> dict:
    """Equiponderado de todos los sectores elegibles (señal válida)."""
    rets = m.pct_change()
    dates, port, turns = [], [], []
    w_prev = pd.Series(0.0, index=m.columns)
    for i in range(len(m) - 1):
        elig = sig.iloc[i].dropna().index
        if len(elig) < 5 or rets.iloc[i + 1][elig].isna().any():
            continue
        w = pd.Series(0.0, index=m.columns); w[elig] = 1.0 / len(elig)
        r_next = rets.iloc[i + 1]
        turnover = float((w - w_prev).abs().sum())
        gross = float((w * r_next.fillna(0)).sum())
        dates.append(m.index[i + 1])
        port.append(gross - cost_bp / 10000.0 * turnover); turns.append(turnover)
        w_prev = w * (1 + r_next.fillna(0)) / (1 + gross)
    idx = pd.DatetimeIndex(dates)
    eq = pd.Series(np.cumprod(1 + np.array(port)), index=idx)
    return {"equity": eq, "rets": pd.Series(port, index=idx),
            "turnover_per_year": float(np.sum(turns) / (len(idx) / 12))}


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    px = load(SECTORS + ["SPY"], refresh=args.refresh)
    cutoff = str(px["SPY"].dropna().index[-1].date())
    m_all = monthly(px)
    m, spy_m = m_all[SECTORS], m_all["SPY"]
    sig = signal(m, 12, 1)

    mom = run(m, sig, 3)
    low = run(m, lowvol_signal(m), 3, ascending=True)
    ew = equal_weight(m, sig)
    # SPY alineado a los mismos meses que el momentum
    spy_rets = spy_m.pct_change().reindex(mom["rets"].index)
    spy_eq = (1 + spy_rets).cumprod() * (1 - COST_BP / 10000.0)  # base 1 pre-mes 1

    rows = []
    for key, label, res in [
            ("momentum_top3", "Momentum 12-1 · top 3", mom),
            ("lowvol_top3", "Baja volatilidad · 3 más tranquilos", low),
            ("equal_weight", "Sectores equiponderados", ew)]:
        rows.append({"key": key, "label": label,
                     **stats(res["equity"], res["rets"]),
                     "turnover_per_year": round(res["turnover_per_year"], 2)})
    rows.append({"key": "spy", "label": "SPY buy & hold",
                 **stats(spy_eq, spy_rets), "turnover_per_year": 0.0})

    # fragilidad: lookback × top N (coste 10 pb) y coste sobre la base
    fragility = []
    for lb in (6, 9, 12):
        for n in (1, 2, 3, 5):
            r = run(m, signal(m, lb, 1), n)
            st = stats(r["equity"], r["rets"])
            fragility.append({"lookback_months": lb, "top_n": n,
                              "cagr_pct": st["cagr_pct"], "sharpe": st["sharpe"],
                              "max_drawdown_pct": st["max_drawdown_pct"],
                              "final_multiple": st["final_multiple"],
                              "turnover_per_year": round(r["turnover_per_year"], 2),
                              "months": st["months"]})
    cost_grid = []
    for c in (0.0, 10.0, 25.0, 50.0):
        r = run(m, sig, 3, cost_bp=c); st = stats(r["equity"], r["rets"])
        cost_grid.append({"cost_bp": c, "cagr_pct": st["cagr_pct"],
                          "final_multiple": st["final_multiple"]})

    # subperiodos y acierto mensual vs SPY
    subperiods = []
    for label, a, b in [("2000–2009", "2000", "2009"), ("2010–2019", "2010", "2019"),
                        ("2020–corte", "2020", "2099")]:
        sel = mom["rets"].loc[a:b]; sspy = spy_rets.loc[a:b]
        if len(sel) < 12:
            continue
        yrs = len(sel) / 12
        subperiods.append({
            "label": label, "months": int(len(sel)),
            "momentum_cagr_pct": round(100 * ((1 + sel).prod() ** (1 / yrs) - 1), 1),
            "spy_cagr_pct": round(100 * ((1 + sspy).prod() ** (1 / yrs) - 1), 1)})
    beat = float((mom["rets"] > spy_rets).mean())

    from collections import Counter
    freq = Counter(t for h in mom["holdings"] for t in h)
    total_months = len(mom["holdings"])
    holding_freq = [{"ticker": t, "name": NAMES[t],
                     "months_held_pct": round(100 * freq.get(t, 0) / total_months, 1)}
                    for t in SECTORS]
    latest_sig = sig.dropna(how="all").iloc[-1].dropna().sort_values(ascending=False)
    current = [{"ticker": t, "name": NAMES[t],
                "signal_12_1_pct": round(100 * float(v), 1)}
               for t, v in latest_sig.items()]

    eq = mom["equity"]
    payload = {
        "meta": {"source": SOURCE, "cutoff": cutoff, "cost_bp": COST_BP,
                 "rule": "top 3 sectores por retorno 12-1, equiponderados, "
                         "rebalanceo mensual",
                 "universe_note": "XLRE desde 2015 y XLC desde 2018 entran "
                                  "cuando tienen historia; sin backfill",
                 "first_month": rows[0]["start_month"],
                 "beat_spy_months_pct": round(100 * beat, 1),
                 "current_signal_month": str(sig.dropna(how="all").index[-1].date())},
        "rows": rows, "fragility": fragility, "cost_grid": cost_grid,
        "subperiods": subperiods, "holding_freq": holding_freq,
        "current_ranking": current,
        "series": {"dates": [str(d.date()) for d in eq.index],
                   "momentum": [round(float(v), 4) for v in eq],
                   "spy": [round(float(v), 4) for v in spy_eq.reindex(eq.index)],
                   "equal_weight": [round(float(v), 4) for v in
                                    ew["equity"].reindex(eq.index)],
                   "lowvol": [round(float(v), 4) for v in
                              low["equity"].reindex(eq.index)]},
    }
    write_js(ROOT / "docs" / "momentum-data.js", "MOMENTUM_DATA", payload)
    write_json(ROOT / "outputs" / "momentum_summary.json",
               {k: payload[k] for k in payload if k != "series"})
    for r in rows:
        print(r["label"], r["final_multiple"], "x CAGR", r["cagr_pct"],
              "Sharpe", r["sharpe"], "DD", r["max_drawdown_pct"],
              "turn", r["turnover_per_year"])
    print("meses", rows[0]["months"], rows[0]["start_month"], "->",
          rows[0]["end_month"], "| bate a SPY", payload["meta"]["beat_spy_months_pct"], "% meses")
    print("ranking actual:", [(c["ticker"], c["signal_12_1_pct"]) for c in current])
    print("fragilidad CAGR rango:", min(f["cagr_pct"] for f in fragility),
          max(f["cagr_pct"] for f in fragility), "| coste:", cost_grid)
    print("subperiodos:", subperiods)


if __name__ == "__main__":
    main()
