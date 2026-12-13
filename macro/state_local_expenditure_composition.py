#!/usr/bin/env python3
"""CXLVII. Gasto estatal/local por función: servicios, beneficios, intereses.

FRED serie a serie trimestral SAAR: SLEXPND (gasto corriente
estatal/local), A991RC1Q027SBEA (consumo: servicios públicos,
sobre todo nómina; NIPA no separa educación trimestral aquí),
B109RC1Q027SBEA (beneficios sociales a personas),
W729RC1Q027SBEA (Medicaid dentro de beneficios, financiado
en parte con transferencias federales), B111RC1Q027SBEA
(intereses), B251RC1Q027SBEA (compensación de empleados
dentro del consumo), GDP/GDPC1/USREC, más SPY trimestral.
Flujos ya en CXXIX, impuestos E/L en CXXXIV y gasto federal
por función en CXLIII; aquí manda en qué se va el nivel
estatal/local. Consumo+beneficios+intereses casi suman el
total (residuo = subsidios, calculado y declarado;
B110RC1Q027SBEA no existe en FRED, HTML de error verificado
2026-12-13, no se finge). Buckets de beneficios/gasto
(rezago 1 trimestre) -> PIB real +4t, SPY +4t y recesión
(solapado).
Uso: macro/state_local_expenditure_composition.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.fred_wave11 import monthly, pctile
from common.fred_wave33 import load_fred33, SOURCE as FRED_SOURCE

BUCKETS = [("Beneficios <20% gasto", -np.inf, 20), ("20–25%", 20, 25),
           ("25–28%", 25, 28), ("Beneficios >28% gasto", 28, np.inf)]


def bucket_of(benefits_share_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= benefits_share_pct < hi or (hi == np.inf
                                             and benefits_share_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part_busd: float, total_busd: float) -> float:
    """Cuota de una función en el total (%)."""
    return round(part_busd / total_busd * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    total = quarterly(fred["SLEXPND"])
    consumption = quarterly(fred["A991RC1Q027SBEA"])
    benefits = quarterly(fred["B109RC1Q027SBEA"])
    medicaid = quarterly(fred["W729RC1Q027SBEA"])
    interest = quarterly(fred["B111RC1Q027SBEA"])
    compensation = quarterly(fred["B251RC1Q027SBEA"])
    gdp, gdpc1 = quarterly(fred["GDP"]), quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    total_gdp = total / gdp * 100
    cons_s = consumption / total * 100
    ben_s = benefits / total * 100
    int_s = interest / total * 100
    medicaid_ben_s = medicaid / benefits * 100
    medicaid_s = medicaid / total * 100
    comp_cons_s = compensation / consumption * 100
    assigned_s = cons_s + ben_s + int_s
    residual_s = 100 - assigned_s

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": ben_s.shift(1), "gdp": gdp_fwd4,
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "gdp", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "benefits_median_pct": round(float(seg["x"].median()), 2),
            "gdp_fwd4_median_pct": round(float(seg["gdp"].median()), 2),
            "spy_quarters": int(seg["spy"].notna().sum()),
            "spy_fwd4_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": round(float(seg["rec"].mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("1947-01-01", "1969-12-31", "1947–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2019-12-31", "1990–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = total_gdp[lo:hi].dropna()
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "total_gdp_median_pct": round(float(seg.median()), 2),
            "consumption_median_pct": round(float(cons_s[lo:hi].median()), 2),
            "benefits_median_pct": round(float(ben_s[lo:hi].median()), 2),
            "medicaid_benefits_median_pct": round(
                float(medicaid_ben_s[lo:hi].median()), 2),
            "interest_median_pct": round(float(int_s[lo:hi].median()), 2)})

    last = total.dropna().index[-1]
    cur = {
        "asof": str(last.date()),
        "total_busd": round(float(total.loc[last]), 1),
        "total_gdp_pct": share_pct(float(total.loc[last]),
                                   float(gdp.loc[last])),
        "total_gdp_percentile": pctile(total_gdp, float(total_gdp.loc[last])),
        "consumption_share_pct": round(float(cons_s.loc[last]), 2),
        "consumption_gdp_pct": round(float(consumption.loc[last]
                                           / gdp.loc[last] * 100), 2),
        "benefits_share_pct": round(float(ben_s.loc[last]), 2),
        "benefits_gdp_pct": round(float(benefits.loc[last]
                                        / gdp.loc[last] * 100), 2),
        "benefits_share_percentile": pctile(ben_s, float(ben_s.loc[last])),
        "benefits_share_max_pct": round(float(ben_s.max()), 2),
        "benefits_share_max_date": str(ben_s.idxmax().date()),
        "medicaid_share_pct": round(float(medicaid_s.loc[last]), 2),
        "medicaid_benefits_pct": round(float(medicaid_ben_s.loc[last]), 2),
        "medicaid_gdp_pct": round(float(medicaid.loc[last]
                                        / gdp.loc[last] * 100), 2),
        "interest_share_pct": round(float(int_s.loc[last]), 2),
        "interest_gdp_pct": round(float(interest.loc[last]
                                        / gdp.loc[last] * 100), 2),
        "interest_share_max_pct": round(float(int_s.max()), 2),
        "interest_share_max_date": str(int_s.idxmax().date()),
        "compensation_consumption_pct": round(float(comp_cons_s.loc[last]), 2),
        "assigned_share_pct": round(float(assigned_s.loc[last]), 2),
        "residual_share_pct": round(float(residual_s.loc[last]), 2),
        "total_yoy_pct": round(float(total.pct_change(4).loc[last] * 100), 2),
        "benefits_yoy_pct": round(float(benefits.pct_change(4).loc[last] * 100), 2),
        "medicaid_yoy_pct": round(float(medicaid.pct_change(4).loc[last] * 100), 2),
        "consumption_yoy_pct": round(float(consumption.pct_change(4).loc[last] * 100), 2),
        "quarters": int(len(df)),
        "corr_consumption_benefits_share": round(float(cons_s.corr(ben_s)), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(ben_s.loc[last])),
    }
    grid = []
    for v in (15.0, 20.0, 22.0, 25.0, 27.0, 28.0, 30.0, 32.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"benefits_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"consumption": cons_s, "benefits": ben_s,
                          "medicaid": medicaid_s,
                          "interest": int_s}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "SLEXPND, A991RC1Q027SBEA, "
                           "B109RC1Q027SBEA, W729RC1Q027SBEA, "
                           "B111RC1Q027SBEA, B251RC1Q027SBEA, "
                           "GDP, GDPC1, USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "composición E/L por función (flujos ya "
                         "en CXXIX, impuestos E/L en CXXXIV, "
                         "federal en CXLIII); consumo NIPA sin "
                         "separar educación, Medicaid dentro de "
                         "beneficios con financiación federal "
                         "parcial; residuo subsidios calculado; "
                         "buckets rezagados 1 trimestre, forward "
                         "solapado, SPY submuestra desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "consumption": col("consumption"),
                   "benefits": col("benefits"),
                   "medicaid": col("medicaid"),
                   "interest": col("interest")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    ids = ["SLEXPND", "A991RC1Q027SBEA", "B109RC1Q027SBEA",
           "W729RC1Q027SBEA", "B111RC1Q027SBEA", "B251RC1Q027SBEA",
           "GDP", "GDPC1", "USREC"]
    fred = load_fred33(ids, refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave33.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "stateexp_summary.json", out)
    write_js(ROOT / "docs" / "stateexp-data.js", "STATEEXP_DATA", out)
    c = out["current"]
    print(f"Gasto E/L al {c['asof']}: {c['total_gdp_pct']}% PIB "
          f"(p{c['total_gdp_percentile']}); consumo "
          f"{c['consumption_share_pct']}% del gasto, beneficios "
          f"{c['benefits_share_pct']}% (Medicaid "
          f"{c['medicaid_benefits_pct']}% de beneficios), intereses "
          f"{c['interest_share_pct']}%; forward SPY "
          f"{c['corr_forward_spy']}; buckets SPY+4t "
          f"{[b['spy_fwd4_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
