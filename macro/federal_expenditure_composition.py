#!/usr/bin/env python3
"""CXLIII. Gasto federal por función: defensa, salud, SS, intereses.

FRED serie a serie trimestral SAAR: FGEXPND (gasto corriente
federal), FDEFX (defensa consumo+inversión; el consumo de
defensa nominal A824RC1Q027SBEA no existe en FRED, verificado
2026-12-13), W823RC1Q027SBEA (Seguridad Social),
W824RC1Q027SBEA (Medicare), W729RC1Q027SBEA (Medicaid,
compartido federal/estatal: salud = Medicare+Medicaid es cota
alta del nivel federal), A091RC1Q027SBEA (intereses),
B087RC1Q027SBEA (beneficios sociales federales a personas),
W014RC1Q027SBEA (transferencias corrientes), GDP/GDPC1/USREC,
más SPY trimestral. Flujos de gobierno ya en CXXIX e
impuestos federales en CXXXIX; aquí manda en qué se va: las
cuotas son proxies declarados sobre gasto corriente y PIB,
no una identidad que sume 100 (defensa incluye inversión y
Medicaid incluye la parte estatal). Buckets de intereses/
gasto (rezago 1 trimestre) -> PIB real +4t, SPY +4t y
recesión (solapado).
Uso: macro/federal_expenditure_composition.py [--refresh]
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
from common.fred_wave32 import load_fred32, SOURCE as FRED_SOURCE

BUCKETS = [("Intereses <8% gasto", -np.inf, 8), ("8–12%", 8, 12),
           ("12–16%", 12, 16), ("Intereses >16% gasto", 16, np.inf)]


def bucket_of(interest_share_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= interest_share_pct < hi or (hi == np.inf
                                             and interest_share_pct >= lo):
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
    total = quarterly(fred["FGEXPND"])
    defense = quarterly(fred["FDEFX"])
    social = quarterly(fred["W823RC1Q027SBEA"])
    medicare = quarterly(fred["W824RC1Q027SBEA"])
    medicaid = quarterly(fred["W729RC1Q027SBEA"])
    interest = quarterly(fred["A091RC1Q027SBEA"])
    benefits = quarterly(fred["B087RC1Q027SBEA"])
    transfers = quarterly(fred["W014RC1Q027SBEA"])
    gdp, gdpc1 = quarterly(fred["GDP"]), quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    health = medicare + medicaid  # cota alta federal, declarado
    total_gdp = total / gdp * 100
    defense_s, social_s = defense / total * 100, social / total * 100
    health_s, interest_s = health / total * 100, interest / total * 100
    medicare_s, medicaid_s = medicare / total * 100, medicaid / total * 100
    benefits_s = benefits / total * 100
    transfers_s = transfers / total * 100
    assigned_s = defense_s + social_s + health_s + interest_s
    interest_gdp = interest / gdp * 100
    defense_gdp = defense / gdp * 100

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": interest_s.shift(1), "gdp": gdp_fwd4,
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "gdp", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "interest_median_pct": round(float(seg["x"].median()), 2),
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
            "defense_median_pct": round(float(defense_s[lo:hi].median()), 2),
            "social_median_pct": round(float(social_s[lo:hi].median()), 2),
            "health_median_pct": round(float(health_s[lo:hi].median()), 2),
            "interest_median_pct": round(float(interest_s[lo:hi].median()), 2)})

    last = total.dropna().index[-1]
    cur = {
        "asof": str(last.date()),
        "total_busd": round(float(total.loc[last]), 1),
        "total_gdp_pct": share_pct(float(total.loc[last]),
                                   float(gdp.loc[last])),
        "total_gdp_percentile": pctile(total_gdp, float(total_gdp.loc[last])),
        "defense_share_pct": round(float(defense_s.loc[last]), 2),
        "defense_gdp_pct": round(float(defense_gdp.loc[last]), 2),
        "defense_share_max_pct": round(float(defense_s.max()), 2),
        "defense_share_max_date": str(defense_s.idxmax().date()),
        "social_share_pct": round(float(social_s.loc[last]), 2),
        "social_gdp_pct": round(float(social.loc[last] / gdp.loc[last] * 100), 2),
        "health_share_pct": round(float(health_s.loc[last]), 2),
        "health_gdp_pct": round(float(health.loc[last] / gdp.loc[last] * 100), 2),
        "medicare_share_pct": round(float(medicare_s.loc[last]), 2),
        "medicaid_share_pct": round(float(medicaid_s.loc[last]), 2),
        "interest_share_pct": round(float(interest_s.loc[last]), 2),
        "interest_gdp_pct": round(float(interest_gdp.loc[last]), 2),
        "interest_share_percentile": pctile(interest_s,
                                            float(interest_s.loc[last])),
        "interest_share_max_pct": round(float(interest_s.max()), 2),
        "interest_share_max_date": str(interest_s.idxmax().date()),
        "interest_vs_defense_pp": round(float(interest_s.loc[last]
                                              - defense_s.loc[last]), 2),
        "assigned_share_pct": round(float(assigned_s.loc[last]), 2),
        "benefits_share_pct": round(float(benefits_s.loc[last]), 2),
        "transfers_share_pct": round(float(transfers_s.loc[last]), 2),
        "total_yoy_pct": round(float(total.pct_change(4).loc[last] * 100), 2),
        "interest_yoy_pct": round(float(interest.pct_change(4).loc[last] * 100), 2),
        "health_yoy_pct": round(float(health.pct_change(4).loc[last] * 100), 2),
        "defense_yoy_pct": round(float(defense.pct_change(4).loc[last] * 100), 2),
        "quarters": int(len(df)),
        "corr_defense_health_share": round(float(defense_s.corr(health_s)), 3),
        "corr_interest_social_share": round(float(interest_s.corr(social_s)), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(interest_s.loc[last])),
    }
    grid = []
    for v in (5.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"interest_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"defense": defense_s, "social": social_s,
                          "health": health_s,
                          "interest": interest_s}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "FGEXPND, FDEFX, W823RC1Q027SBEA, "
                           "W824RC1Q027SBEA, W729RC1Q027SBEA, "
                           "A091RC1Q027SBEA, B087RC1Q027SBEA, "
                           "W014RC1Q027SBEA, GDP, GDPC1, USREC; "
                           "SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "composición por función (flujos ya en "
                         "CXXIX, impuestos en CXXXIX); defensa "
                         "consumo+inversión y salud Medicare+"
                         "Medicaid compartido: proxies declarados, "
                         "no suman 100; buckets rezagados 1 "
                         "trimestre, forward solapado, SPY "
                         "submuestra desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "defense": col("defense"), "social": col("social"),
                   "health": col("health"), "interest": col("interest")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    ids = ["FGEXPND", "FDEFX", "W823RC1Q027SBEA", "W824RC1Q027SBEA",
           "W729RC1Q027SBEA", "A091RC1Q027SBEA", "B087RC1Q027SBEA",
           "W014RC1Q027SBEA", "GDP", "GDPC1", "USREC"]
    fred = load_fred32(ids, refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave32.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "fedexp_summary.json", out)
    write_js(ROOT / "docs" / "fedexp-data.js", "FEDEXP_DATA", out)
    c = out["current"]
    print(f"Gasto federal al {c['asof']}: {c['total_gdp_pct']}% PIB "
          f"(p{c['total_gdp_percentile']}); defensa "
          f"{c['defense_share_pct']}% del gasto, SS "
          f"{c['social_share_pct']}%, salud {c['health_share_pct']}%, "
          f"intereses {c['interest_share_pct']}% "
          f"(p{c['interest_share_percentile']}); forward SPY "
          f"{c['corr_forward_spy']}; buckets SPY+4t "
          f"{[b['spy_fwd4_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
