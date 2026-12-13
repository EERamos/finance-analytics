#!/usr/bin/env python3
"""LXXX. Phillips salarial: ECI/AHE contra desempleo, por régimen.

FRED: ECIALLCIV trimestral (coste laboral total civil, índice; en
FRED desde 2001, interanual desde 2002), CES0500000003 mensual
(salario medio por hora desde 2006-03), UNRATE y CPIAUCSL. Regímenes
por nivel de paro (<4, 4–5, 5–6, >6%): mediana de ECI/AHE/IPC
interanuales. Regresión descriptiva salario i.a. ~ paro por era
(pendiente, correlación): no es una Phillips estructural ni causal
— mezcla composición (AHE), expectativas y shocks de oferta. Enlace
con la amplitud laboral (sección XLIX): allí quits adelantaba al
salario; aquí el nivel de paro ordena el salario, con pendiente que
se rompe en AHE tras 2020. Escenario: paro supuesto -> bucket +
predicción de la regresión ECI completa (aritmética etiquetada).
Uso: macro/wage_phillips.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import write_js, write_json
from common.fred_wave11 import monthly, pctile
from common.fred_wave19 import load_fred19, SOURCE as FRED_SOURCE

REGIMES = [("Paro <4%", -np.inf, 4), ("4–5%", 4, 5),
           ("5–6%", 5, 6), ("Paro >6%", 6, np.inf)]


def regime_of(unrate_pct: float) -> str:
    for name, lo, hi in REGIMES:
        if lo <= unrate_pct < hi or (hi == np.inf and unrate_pct >= lo):
            return name
    return REGIMES[0][0]


def predicted_wage(slope: float, intercept: float,
                   unrate_pct: float) -> float:
    """Aritmética: intercepto + pendiente × paro supuesto."""
    return round(intercept + slope * unrate_pct, 2)


def _ols(x: pd.Series, y: pd.Series) -> dict:
    slope, intercept = np.polyfit(x, y, 1)
    return {"n": int(len(x)), "slope": round(float(slope), 3),
            "intercept": round(float(intercept), 2),
            "corr": round(float(x.corr(y)), 3)}


def build(fred: pd.DataFrame) -> dict:
    eci = fred["ECIALLCIV"].dropna()
    eci_yoy = (eci.pct_change(4) * 100).dropna()
    ahe = monthly(fred["CES0500000003"])
    ahe_yoy = (ahe.pct_change(12) * 100).dropna()
    unr = monthly(fred["UNRATE"])
    cpi = monthly(fred["CPIAUCSL"])
    cpi_yoy = (cpi.pct_change(12) * 100).dropna()
    # paro trimestral medio alineado al trimestre del ECI
    unr_q = unr.resample("QE").mean()
    unr_q.index = unr_q.index.to_period("Q").to_timestamp()
    eci_q = eci_yoy.copy()
    eci_q.index = eci_q.index.to_period("Q").to_timestamp()
    dfq = pd.DataFrame({"eci": eci_q, "unr": unr_q}).dropna()
    dfm = pd.DataFrame({"ahe": ahe_yoy, "unr": unr,
                        "cpi": cpi_yoy}).dropna()
    dfm["real_ahe"] = dfm["ahe"] - dfm["cpi"]

    regimes = []
    for name, lo, hi in REGIMES:
        mq = (dfq["unr"] >= lo) & (dfq["unr"] < hi)
        mm = (dfm["unr"] >= lo) & (dfm["unr"] < hi)
        regimes.append({
            "regime": name, "quarters_eci": int(mq.sum()),
            "eci_median_pct": round(float(dfq.loc[mq, "eci"].median()), 2),
            "months_ahe": int(mm.sum()),
            "ahe_median_pct": round(float(dfm.loc[mm, "ahe"].median()), 2),
            "cpi_median_pct": round(float(dfm.loc[mm, "cpi"].median()), 2),
            "real_ahe_median_pct": round(
                float(dfm.loc[mm, "real_ahe"].median()), 2)})

    regressions = []
    for label, lo, hi in [("ECI 2002–corte", None, None),
                          ("ECI 2002–2019", None, "2019-12-31"),
                          ("ECI 2020–corte", "2020-01-01", None)]:
        seg = dfq[lo:hi]
        regressions.append({"sample": label,
                            **_ols(seg["unr"], seg["eci"])})
    for label, lo, hi in [("AHE 2007–corte", None, None),
                          ("AHE 2007–2019", None, "2019-12-31"),
                          ("AHE 2020–corte", "2020-01-01", None)]:
        seg = dfm[lo:hi]
        regressions.append({"sample": label,
                            **_ols(seg["unr"], seg["ahe"])})

    cur = {
        "asof": str(unr.index[-1].date()),
        "unrate_pct": round(float(unr.iloc[-1]), 1),
        "eci_asof": str(eci.index[-1].date()),
        "eci_yoy_pct": round(float(eci_yoy.iloc[-1]), 2),
        "eci_yoy_max_pct": round(float(eci_yoy.max()), 2),
        "eci_yoy_max_date": str(eci_yoy.idxmax().date()),
        "eci_yoy_median_pct": round(float(eci_yoy.median()), 2),
        "ahe_asof": str(ahe.index[-1].date()),
        "ahe_usd": round(float(ahe.iloc[-1]), 2),
        "ahe_yoy_pct": round(float(ahe_yoy.iloc[-1]), 2),
        "cpi_yoy_pct": round(float(cpi_yoy.iloc[-1]), 2),
        "real_ahe_yoy_pct": round(
            float(ahe_yoy.iloc[-1] - cpi_yoy.iloc[-1]), 2),
        "unrate_percentile": pctile(unr, float(unr.iloc[-1])),
        "quarters_eci": int(len(dfq)), "months_ahe": int(len(dfm)),
    }
    full = regressions[0]
    grid = []
    for u in (3, 4, 5, 6, 7, 8):
        r = next(x for x in regimes if x["regime"] == regime_of(u))
        grid.append({"unrate_pct": u, "regime": r["regime"],
                     "eci_median_pct": r["eci_median_pct"],
                     "ahe_median_pct": r["ahe_median_pct"],
                     "eci_predicted_pct": predicted_wage(
                         full["slope"], full["intercept"], u)})
    # gráfica mensual desde 2006: paro, AHE i.a. y ECI i.a. en escalón
    eci_step = eci_yoy.copy()
    eci_step.index = eci_step.index.to_period("M").to_timestamp("M")
    chart = pd.DataFrame({"unr": unr, "ahe": ahe_yoy,
                          "eci": eci_step}).loc["2006-01-01":]
    chart["eci"] = chart["eci"].ffill()
    chart = chart.dropna(subset=["unr", "ahe"])
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "ECIALLCIV, CES0500000003, UNRATE, CPIAUCSL",
                 "cutoff": cur["asof"],
                 "note": "ECI trimestral interanual desde 2002 (en "
                         "escalón mensual en la gráfica, sin rezago de "
                         "publicación); AHE con sesgo de composición; "
                         "regresiones descriptivas, no causales"},
        "current": cur, "regimes": regimes,
        "regressions": regressions, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "unr": [round(float(v), 1) for v in chart["unr"]],
                   "ahe": [round(float(v), 2) for v in chart["ahe"]],
                   "eci": [round(float(v), 2) for v in chart["eci"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred19(["ECIALLCIV", "CES0500000003", "UNRATE",
                        "CPIAUCSL"], refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "phillips_summary.json", out)
    write_js(ROOT / "docs" / "phillips-data.js", "PHILLIPS_DATA", out)
    c = out["current"]
    print(f"paro {c['unrate_pct']}% al {c['asof']}; ECI {c['eci_yoy_pct']}% "
          f"i.a. ({c['eci_asof']}); AHE {c['ahe_yoy_pct']}% vs IPC "
          f"{c['cpi_yoy_pct']}%; regresiones "
          f"{[(r['sample'], r['slope'], r['corr']) for r in out['regressions']]}")


if __name__ == "__main__":
    main()
