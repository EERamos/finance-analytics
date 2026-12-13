#!/usr/bin/env python3
"""XXVIII. Estacionalidad y efectos de calendario en SPY, con honestidad
estadística: retornos por mes, «sell in May» (nov–abr vs may–oct),
día de la semana, efecto enero y cambio de mes (turn-of-month).

Datos reales yfinance (SPY ajustado, retorno total). Cada efecto trae
n, media, mediana y t; con 12 meses probados a la vez, un |t| ~2 no
basta (comparaciones múltiples: Bonferroni 5%/12 pide |t| ≳ 2.9).
El mes parcial final (dic-2026 al corte) se excluye de las medias
mensuales. La estrategia nov–abr paga 10 pb por cambio (2/año) y el
efectivo gana 0%: sin impuestos ni dividendos perdidos extra (el
precio ajustado ya los incluye cuando se está dentro).
Uso: .venv/bin/python strategies/seasonality.py [--refresh]
"""
from __future__ import annotations
import argparse, math, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.finance_stats import equity_stats, weekly

MONTHS_ES = ["ene", "feb", "mar", "abr", "may", "jun",
             "jul", "ago", "sep", "oct", "nov", "dic"]
DOW_ES = ["lun", "mar", "mié", "jue", "vie"]
COST_BP = 10


def t_stat(x: pd.Series) -> float:
    x = x.dropna()
    if len(x) < 2 or x.std() < 1e-15:
        return float("nan")
    return float(x.mean() / (x.std() / math.sqrt(len(x))))


def welch_t(a: pd.Series, b: pd.Series) -> float:
    """t de Welch para diferencia de medias a - b."""
    a, b = a.dropna(), b.dropna()
    se = math.sqrt(a.var() / len(a) + b.var() / len(b))
    return float((a.mean() - b.mean()) / se) if se else float("nan")


def describe(x: pd.Series, scale: float = 100.0) -> dict:
    x = x.dropna()
    return {"n": int(len(x)),
            "mean_pct": round(float(x.mean()) * scale, 3),
            "median_pct": round(float(x.median()) * scale, 3),
            "sd_pct": round(float(x.std()) * scale, 3),
            "pos_pct": round(float((x > 0).mean()) * 100, 1),
            "t": round(t_stat(x), 2)}


def monthly_returns(spy: pd.Series) -> pd.Series:
    """Retorno de fin de mes a fin de mes; excluye el mes parcial final
    si el corte no es el último día natural del mes."""
    me = spy.resample("ME").last().dropna()
    # el último punto es el corte, no fin de mes: fuera si no cierra mes
    last = spy.index[-1]
    if last.day < 28 or (last + pd.Timedelta(days=3)).month == last.month:
        me = me.iloc[:-1]
    return me.pct_change().dropna()


def seasonal_strategy(spy: pd.Series, invested_months: set[int],
                      cost_bp: float = COST_BP) -> pd.Series:
    """Dentro de SPY solo en `invested_months`; cambio al cierre del
    último día del mes anterior (el retorno del primer día del mes
    nuevo ya es del régimen nuevo). Coste por cambio de posición."""
    rets = spy.pct_change().fillna(0.0)
    invested = pd.Series([d.month in invested_months for d in spy.index],
                         index=spy.index)
    strat = rets.where(invested, 0.0)
    switches = invested != invested.shift(1)
    switches.iloc[0] = False
    strat = strat - switches.astype(float) * cost_bp / 1e4
    eq = (1 + strat).cumprod()
    return eq / eq.iloc[0]


def build(prices: pd.DataFrame) -> dict:
    spy = prices["SPY"].dropna()
    cutoff = spy.index[-1]
    mret = monthly_returns(spy)
    by_month = []
    for m in range(1, 13):
        x = mret[mret.index.month == m]
        by_month.append({"month": m, "label": MONTHS_ES[m - 1],
                         **describe(x),
                         "best_pct": round(float(x.max()) * 100, 1),
                         "worst_pct": round(float(x.min()) * 100, 1)})
    winter = mret[[d.month in (11, 12, 1, 2, 3, 4) for d in mret.index]]
    summer = mret[[d.month in (5, 6, 7, 8, 9, 10) for d in mret.index]]
    halves = {
        "nov_abr": describe(winter), "may_oct": describe(summer),
        "diff_mean_pp": round(float(winter.mean() - summer.mean()) * 100, 3),
        "welch_t": round(welch_t(winter, summer), 2),
    }
    subperiods = []
    for label, a, b in [("1993–2009", "1993-01-01", "2009-12-31"),
                        ("2010–corte", "2010-01-01", str(cutoff.date()))]:
        sub = mret.loc[a:b]
        w = sub[[d.month in (11, 12, 1, 2, 3, 4) for d in sub.index]]
        s = sub[[d.month in (5, 6, 7, 8, 9, 10) for d in sub.index]]
        subperiods.append({"period": label, "nov_abr": describe(w),
                           "may_oct": describe(s),
                           "diff_mean_pp": round(float(w.mean() - s.mean()) * 100, 3),
                           "welch_t": round(welch_t(w, s), 2)})
    jan = mret[mret.index.month == 1]
    rest = mret[mret.index.month != 1]
    january = {"jan": describe(jan), "rest": describe(rest),
               "welch_t": round(welch_t(jan, rest), 2)}
    # día de la semana (retorno diario; el lunes incluye el fin de semana)
    dret = spy.pct_change().dropna()
    by_dow = []
    for d in range(5):
        x = dret[dret.index.day_of_week == d]
        by_dow.append({"dow": d, "label": DOW_ES[d],
                       "n": int(len(x)),
                       "mean_bp": round(float(x.mean()) * 1e4, 2),
                       "median_bp": round(float(x.median()) * 1e4, 2),
                       "pos_pct": round(float((x > 0).mean()) * 100, 1),
                       "t": round(t_stat(x), 2)})
    # turn-of-month: última sesión del mes + 3 primeras vs resto
    month_key = dret.index.to_period("M")
    pos_in_month = pd.Series(range(len(dret)), index=dret.index).groupby(
        month_key).cumcount()
    size_in_month = pos_in_month.groupby(month_key).transform("max") + 1
    is_tom = (pos_in_month < 3) | (pos_in_month == size_in_month - 1)
    tom = {"tom_days": {**describe(dret[is_tom]), "mean_bp":
                        round(float(dret[is_tom].mean()) * 1e4, 2)},
           "rest_days": {**describe(dret[~is_tom]), "mean_bp":
                         round(float(dret[~is_tom].mean()) * 1e4, 2)},
           "welch_t": round(welch_t(dret[is_tom], dret[~is_tom]), 2),
           "share_days_pct": round(float(is_tom.mean()) * 100, 1)}
    # estrategias estacionales vs buy & hold (mismo inicio)
    eq_bh = spy / spy.iloc[0]
    eq_winter = seasonal_strategy(spy, {11, 12, 1, 2, 3, 4})
    eq_summer = seasonal_strategy(spy, {5, 6, 7, 8, 9, 10})
    eq_winter_free = seasonal_strategy(spy, {11, 12, 1, 2, 3, 4}, cost_bp=0)
    strategies = [
        {"key": "bh", "label": "Buy & hold SPY", **equity_stats(eq_bh)},
        {"key": "nov_abr", "label": "Solo nov–abr (10 pb/cambio)",
         **equity_stats(eq_winter)},
        {"key": "nov_abr_free", "label": "Solo nov–abr (coste 0)",
         **equity_stats(eq_winter_free)},
        {"key": "may_oct", "label": "Solo may–oct (10 pb/cambio)",
         **equity_stats(eq_summer)},
    ]
    # años naturales completos en que nov-abr bate a B&H
    yearly_bh = eq_bh.resample("YE").last().pct_change().dropna()
    yearly_w = eq_winter.resample("YE").last().pct_change().dropna()
    both = pd.concat([yearly_bh, yearly_w], axis=1).dropna()
    # fuera el año parcial final
    if cutoff.month < 12 or cutoff.day < 28:
        both = both[both.index.year < cutoff.year]
    year_wins = {"years": int(len(both)),
                 "beat_bh_years": int((both.iloc[:, 1] > both.iloc[:, 0]).sum())}
    dates, _ = weekly(eq_bh)
    series = {"dates": dates, "bh": weekly(eq_bh)[1],
              "nov_abr": weekly(eq_winter)[1],
              "may_oct": weekly(eq_summer)[1]}
    best_month = max(by_month, key=lambda r: r["mean_pct"])
    worst_month = min(by_month, key=lambda r: r["mean_pct"])
    return {
        "meta": {"source": SOURCE, "cutoff": str(cutoff.date()),
                 "start": str(spy.index[0].date()),
                 "sessions": int(len(spy)),
                 "months": int(len(mret)),
                 "monthly_first": str(mret.index[0].date()),
                 "monthly_last": str(mret.index[-1].date()),
                 "cost_bp": COST_BP,
                 "note": "Mes parcial final excluido de medias mensuales; "
                         "Bonferroni 12 meses: |t| ≳ 2.9."},
        "by_month": by_month, "halves": halves, "subperiods": subperiods,
        "january": january, "by_dow": by_dow, "turn_of_month": tom,
        "strategies": strategies, "year_wins": year_wins,
        "best_month": best_month, "worst_month": worst_month,
        "series": series,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(["SPY"], refresh=args.refresh, cache_name="cache_wave8.csv")
    payload = build(prices)
    write_js(ROOT / "docs/seasonality-data.js", "SEASONALITY_DATA", payload)
    write_json(ROOT / "outputs/seasonality_summary.json",
               {k: v for k, v in payload.items() if k != "series"})
    h = payload["halves"]
    print("nov-abr media", h["nov_abr"]["mean_pct"], "% may-oct",
          h["may_oct"]["mean_pct"], "% t Welch", h["welch_t"])
    for s in payload["strategies"]:
        print(s["label"], s["final_multiple"], "x CAGR", s["cagr_pct"],
              "% DD", s["max_dd_pct"], "%")
    print("corte", payload["meta"]["cutoff"], "meses", payload["meta"]["months"])


if __name__ == "__main__":
    main()
