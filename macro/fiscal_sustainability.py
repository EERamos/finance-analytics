#!/usr/bin/env python3
"""LIX. Sostenibilidad fiscal de EE. UU.: déficit, deuda e intereses.

FRED: FYFSGDA188S (superávit/déficit federal % PIB, anual; negativo
= déficit), GFDEGDQ188S (deuda federal total % PIB, trimestral),
FYFRGDA188S (ingresos % PIB, anual), A091RC1Q027SBEA (intereses
federales, trimestral SAAR) y FGRECPT (ingresos corrientes,
trimestral SAAR) -> proxy intereses/ingresos; intereses/PIB contra
GDP. Déficit primario proxy = déficit total − intereses/PIB (media
anual). Sensibilidad a tipos = aritmética etiquetada: si TODA la
deuda se refinanciara al nuevo tipo, Δintereses/PIB ≈ deuda/PIB ×
Δtipo (cota superior instantánea; ignora vencimientos, tenencias de
la Fed, crecimiento y respuesta de ingresos). No es una previsión
ni asesoramiento fiscal. Uso: macro/fiscal_sustainability.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import write_js, write_json
from common.fred_wave11 import pctile
from common.fred_wave15 import load_fred15, SOURCE as FRED_SOURCE


def sensitivity(debt_gdp_pct: float, delta_pp: float,
                receipts_gdp_pct: float,
                interest_revenue_pct: float) -> dict:
    """Aritmética: repricing completo de la deuda a Δtipo (cota sup.)."""
    extra_gdp = debt_gdp_pct * delta_pp / 100.0
    extra_rev = extra_gdp / receipts_gdp_pct * 100.0
    return {"delta_pp": round(float(delta_pp), 2),
            "extra_interest_gdp_pp": round(extra_gdp, 2),
            "extra_interest_revenue_pp": round(extra_rev, 2),
            "new_interest_revenue_pct": round(
                interest_revenue_pct + extra_rev, 2)}


def level_stats(s: pd.Series) -> dict:
    s = s.dropna()
    return {"current": round(float(s.iloc[-1]), 2),
            "asof": str(s.index[-1].date()),
            "percentile": pctile(s, float(s.iloc[-1])),
            "median": round(float(s.median()), 2),
            "max": round(float(s.max()), 2),
            "max_date": str(s.idxmax().date()),
            "min": round(float(s.min()), 2),
            "min_date": str(s.idxmin().date()),
            "start": str(s.index[0].date()), "n": int(len(s))}


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp()
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame) -> dict:
    balance = fred["FYFSGDA188S"].dropna()          # anual, % PIB
    deficit = -balance                              # positivo = déficit
    debt = quarterly(fred["GFDEGDQ188S"])           # trimestral % PIB
    receipts_gdp = fred["FYFRGDA188S"].dropna()     # anual % PIB
    interest = quarterly(fred["A091RC1Q027SBEA"])   # SAAR miles M USD
    receipts = quarterly(fred["FGRECPT"])           # SAAR miles M USD
    gdp = quarterly(fred["GDP"])                    # SAAR miles M USD
    int_rev = (interest / receipts * 100).dropna()
    int_gdp = (interest / gdp * 100).dropna()
    # déficit primario proxy anual: total − intereses/PIB (media anual)
    int_gdp_annual = int_gdp.groupby(int_gdp.index.year).mean()
    deficit_by_year = deficit.copy()
    deficit_by_year.index = deficit_by_year.index.year
    primary = (deficit_by_year - int_gdp_annual).dropna()

    decades = []
    for lo, hi, label in [(1970, 1979, "1970s"), (1980, 1989, "1980s"),
                          (1990, 1999, "1990s"), (2000, 2009, "2000s"),
                          (2010, 2019, "2010s"), (2020, 2100, "2020s")]:
        d = deficit[(deficit.index.year >= lo)
                    & (deficit.index.year <= hi)]
        db = debt[(debt.index.year >= lo) & (debt.index.year <= hi)]
        ir = int_rev[(int_rev.index.year >= lo)
                     & (int_rev.index.year <= hi)]
        if len(d):
            decades.append({
                "era": label, "years": int(len(d)),
                "deficit_mean_pct_gdp": round(float(d.mean()), 2),
                "deficit_max_pct_gdp": round(float(d.max()), 2),
                "debt_end_pct_gdp": (round(float(db.iloc[-1]), 1)
                                     if len(db) else None),
                "interest_revenue_mean_pct": (round(float(ir.mean()), 1)
                                              if len(ir) else None)})
    cur = {
        "deficit": level_stats(deficit), "debt": level_stats(debt),
        "interest_revenue": level_stats(int_rev),
        "interest_gdp": level_stats(int_gdp),
        "receipts_gdp": level_stats(receipts_gdp),
        "primary_deficit_latest_pct_gdp": round(float(primary.iloc[-1]), 2),
        "primary_deficit_latest_year": int(primary.index[-1]),
        "deficit_mean_2015_2019_pct_gdp": round(float(
            deficit[(deficit.index.year >= 2015)
                    & (deficit.index.year <= 2019)].mean()), 2),
        "deficit_mean_2021_latest_pct_gdp": round(float(
            deficit[deficit.index.year >= 2021].mean()), 2),
        "debt_change_5y_pp": round(float(
            debt.iloc[-1] - debt.asof(debt.index[-1]
                                      - pd.DateOffset(years=5))), 1),
        "debt_change_10y_pp": round(float(
            debt.iloc[-1] - debt.asof(debt.index[-1]
                                      - pd.DateOffset(years=10))), 1),
        "interest_revenue_change_5y_pp": round(float(
            int_rev.iloc[-1] - int_rev.asof(
                int_rev.index[-1] - pd.DateOffset(years=5))), 1),
        "corr_deficit_debt_change_annual": round(float(pd.DataFrame(
            {"d": deficit_by_year,
             "chg": debt.groupby(debt.index.year).last().diff()}
            ).dropna().corr().iloc[0, 1]), 3),
        "pct_years_deficit_above_3": round(
            float((deficit > 3).mean()) * 100, 1),
        "pct_years_surplus": round(float((deficit < 0).mean()) * 100, 1),
    }
    grid = [sensitivity(cur["debt"]["current"], d,
                        cur["receipts_gdp"]["current"],
                        cur["interest_revenue"]["current"])
            for d in (-2, -1, -0.5, 0, 0.5, 1, 2, 3)]
    # gráfica: deuda trimestral y déficit anual (ambos % PIB)
    chart_debt = debt[debt.index >= "1970-01-01"]
    deficit_q = deficit.copy()
    deficit_q.index = deficit_q.index.to_period("Q").to_timestamp()
    deficit_aligned = deficit_q.reindex(chart_debt.index).ffill()
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "FYFSGDA188S, GFDEGDQ188S, FYFRGDA188S, "
                           "A091RC1Q027SBEA, FGRECPT, GDP",
                 "cutoff": cur["debt"]["asof"],
                 "note": "deuda federal TOTAL (incluye tenencias "
                         "intra-gobierno/Fed), no solo en manos del "
                         "público; déficit anual (año fiscal en la "
                         "fuente); sensibilidad = repricing completo, "
                         "cota superior aritmética, no previsión"},
        "current": cur, "decades": decades, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart_debt.index],
                   "debt_gdp": [round(float(v), 1) for v in chart_debt],
                   "deficit_gdp": [None if pd.isna(v)
                                   else round(float(v), 2)
                                   for v in deficit_aligned]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred15(["FYFSGDA188S", "GFDEGDQ188S", "FYFRGDA188S",
                        "A091RC1Q027SBEA", "FGRECPT", "GDP"],
                       refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "fiscal_summary.json", out)
    write_js(ROOT / "docs" / "fiscal-data.js", "FISCAL_DATA", out)
    c = out["current"]
    print(f"déficit {c['deficit']['current']}% PIB ({c['deficit']['asof']}) "
          f"deuda {c['debt']['current']}% PIB ({c['debt']['asof']}, pct "
          f"{c['debt']['percentile']}) intereses/ingresos "
          f"{c['interest_revenue']['current']}% "
          f"({c['interest_revenue']['asof']}) primario proxy "
          f"{c['primary_deficit_latest_pct_gdp']}% "
          f"({c['primary_deficit_latest_year']})")


if __name__ == "__main__":
    main()
