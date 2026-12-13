#!/usr/bin/env python3
"""XLI. Desempleo e indicadores de recesión (FRED, datos reales).

UNRATE (paro %), PAYEMS (empleo no agrícola, miles), SAHMREALTIME
(regla de Sahm en tiempo real: media 3m del paro menos mínimo de esa
media en los 12 meses previos; >=0.50 pp ha marcado recesiones),
USREC (dummy NBER, fechado ex post) e ICSA (solicitudes semanales de
subsidio). Episodios Sahm>=0.50 contrastados con USREC; SPY forward
12m según régimen Sahm rezagado. Escenario: paro supuesto sostenido
3 meses -> Sahm aproximado (aritmética etiquetada).
Uso: .venv/bin/python macro/recession_indicators.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.fred_wave11 import (load_fred11, monthly, spy_monthly,
                                forward_by_regime, pctile,
                                SOURCE as FRED_SOURCE)

SAHM_TRIGGER = 0.50


def sahm_scenario(unrate_pct: float, base_min_pct: float) -> float:
    """Sahm aprox. si el paro se sostiene en `unrate_pct` 3 meses:
    media 3m = ese nivel; base = mínimo previo de la media 3m."""
    return round(unrate_pct - base_min_pct, 3)


def sahm_episodes(sahm: pd.Series, usrec: pd.Series) -> list:
    """Episodios contiguos con Sahm>=0.50 y solape con recesión NBER."""
    on = (sahm >= SAHM_TRIGGER).fillna(False)
    eps, start = [], None
    for date, flag in on.items():
        if flag and start is None:
            start = date
        if start is not None and (not flag or date == on.index[-1]):
            end = date if flag and date == on.index[-1] else prev
            window = usrec.loc[start:end + pd.offsets.MonthEnd(6)]
            eps.append({"start": str(start.date()), "end": str(end.date()),
                        "months": int(on.loc[start:end].sum()),
                        "peak_sahm": round(float(sahm.loc[start:end].max()), 2),
                        "recession_within_6m": bool((window == 1).any())})
            start = None
        prev = date
    return eps


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    unrate, payems = monthly(fred["UNRATE"]), monthly(fred["PAYEMS"])
    sahm, usrec = monthly(fred["SAHMREALTIME"]), monthly(fred["USREC"])
    claims = fred["ICSA"].dropna()
    claims4 = claims.rolling(4).mean()
    spy = spy_monthly(prices)
    pay_chg = payems.diff()
    base_min = float(unrate.rolling(3).mean().iloc[-13:-1].min())
    regime = pd.Series(np.where(sahm >= SAHM_TRIGGER,
                                "Sahm ≥0,50 (alerta)", "Sahm <0,50"),
                       index=sahm.index)
    rec_months = usrec[usrec == 1].index
    cur = {
        "asof_month": str(unrate.index[-1].date()),
        "unrate_pct": round(float(unrate.iloc[-1]), 2),
        "unrate_percentile": pctile(unrate, float(unrate.iloc[-1])),
        "unrate_max_pct": round(float(unrate.max()), 2),
        "unrate_max_date": str(unrate.idxmax().date()),
        "unrate_min_pct": round(float(unrate.min()), 2),
        "unrate_12m_min_pct": round(float(unrate.iloc[-12:].min()), 2),
        "sahm_pp": round(float(sahm.iloc[-1]), 2),
        "sahm_max_pp": round(float(sahm.max()), 2),
        "sahm_max_date": str(sahm.idxmax().date()),
        "sahm_trigger_pp": SAHM_TRIGGER,
        "distance_to_trigger_pp": round(SAHM_TRIGGER - float(sahm.iloc[-1]), 2),
        "base_min_3m_pct": round(base_min, 3),
        "payroll_chg_k": int(pay_chg.iloc[-1]),
        "payroll_chg_3m_avg_k": round(float(pay_chg.iloc[-3:].mean()), 1),
        "payroll_chg_12m_avg_k": round(float(pay_chg.iloc[-12:].mean()), 1),
        "claims_asof": str(claims.index[-1].date()),
        "claims_k": round(float(claims.iloc[-1]) / 1000, 1),
        "claims_4w_avg_k": round(float(claims4.iloc[-1]) / 1000, 1),
        "claims_4w_percentile": pctile(claims4, float(claims4.iloc[-1])),
        "claims_4w_max_k": round(float(claims4.max()) / 1000, 1),
        "claims_4w_max_date": str(claims4.idxmax().date()),
        "in_recession_nber": bool(usrec.iloc[-1] == 1),
        "months_since_recession_end": int(
            (usrec.index[-1] - rec_months[-1]).days // 30),
        "last_recession_end": str(rec_months[-1].date()),
    }
    eps = sahm_episodes(sahm, usrec)
    joined = pd.DataFrame({"unrate": unrate, "usrec": usrec}).dropna()
    stats = {
        "unrate_median_recession": round(float(
            joined.loc[joined.usrec == 1, "unrate"].median()), 2),
        "unrate_median_expansion": round(float(
            joined.loc[joined.usrec == 0, "unrate"].median()), 2),
        "pct_months_recession": round(float((usrec == 1).mean()) * 100, 1),
        "sahm_episodes": len(eps),
        "sahm_episodes_with_recession": int(
            sum(e["recession_within_6m"] for e in eps)),
        "pct_months_sahm_trigger": round(
            float((sahm >= SAHM_TRIGGER).mean()) * 100, 1),
    }
    grid = [{"unrate_pct": round(float(x), 1),
             "sahm_pp": sahm_scenario(float(x), base_min),
             "trigger": bool(sahm_scenario(float(x), base_min) >= SAHM_TRIGGER)}
            for x in np.arange(3.0, 8.01, 0.5)]
    series = pd.DataFrame({"unrate": unrate, "sahm": sahm}).dropna()
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "UNRATE, PAYEMS, SAHMREALTIME, USREC, ICSA",
                 "cutoff_month": cur["asof_month"],
                 "note": "USREC/NBER se fecha ex post; Sahm en tiempo real; "
                         "régimen rezagado 1 mes para forward SPY"},
        "current": cur, "stats": stats, "episodes": eps,
        "forward_12m_by_sahm": forward_by_regime(regime, spy),
        "scenario_grid": grid,
        "series": {"dates": [str(d.date()) for d in series.index],
                   "unrate": [round(float(v), 2) for v in series.unrate],
                   "sahm": [round(float(v), 2) for v in series.sahm],
                   "trigger": [SAHM_TRIGGER] * len(series)},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred11(["UNRATE", "PAYEMS", "SAHMREALTIME", "USREC", "ICSA"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=False, cache_name="cache_wave10.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "recession_summary.json", out)
    write_js(ROOT / "docs" / "recession-data.js", "RECESSION_DATA", out)
    c = out["current"]
    print(f"paro {c['unrate_pct']}% ({c['asof_month']}) Sahm {c['sahm_pp']} pp "
          f"claims4w {c['claims_4w_avg_k']}k nóminas3m {c['payroll_chg_3m_avg_k']}k")


if __name__ == "__main__":
    main()
