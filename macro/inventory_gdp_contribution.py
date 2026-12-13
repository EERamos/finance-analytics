#!/usr/bin/env python3
"""CXIV. Inventarios como flujo: contribución al crecimiento del PIB.

FRED serie a serie: CBI (cambio en inventarios privados nominal,
miles M SAAR trimestral desde 1947), CBIC1 (real encadenado),
A014RE1Q156NBEA (contribución al crecimiento real del PIB, pp),
GDPC1 (PIB real), INDPRO (media trimestral), USREC e ISRATIO/
BUSINV solo como contraste. El ratio inventarios/ventas ya mandó
en la sección LXXV (ola 18) y el ahorro en la LXXIV; aquí manda el
flujo: acumular o liquidar existencias mueve el PIB aunque el
stock parezca tranquilo, y la contribución es aritmética del PIB,
no una señal. Pregunta: ¿una contribución muy negativa (liquidación)
anuncia recesión/bolsa mala o marca el suelo? Buckets de la
contribución (pp, rezago 1 trimestre por publicación) -> PIB real
+4 trimestres, SPY +4 trimestres y recesión en 4 trimestres
(solapado). Escenario: contribución supuesta -> bucket.
Uso: macro/inventory_gdp_contribution.py [--refresh]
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
from common.fred_wave26 import load_fred26, SOURCE as FRED_SOURCE

BUCKETS = [("Liquidación (<−0,5 pp)", -np.inf, -0.5),
           ("Freno (−0,5–0 pp)", -0.5, 0),
           ("Acumulación (0–0,5 pp)", 0, 0.5),
           ("Atracón (>0,5 pp)", 0.5, np.inf)]


def bucket_of(contrib_pp: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= contrib_pp < hi or (hi == np.inf
                                     and contrib_pp >= lo):
            return name
    return BUCKETS[0][0]


def contrib_share(cbi_busd: float, gdp_busd: float) -> float:
    """Flujo de inventarios como % del PIB (encadenado, aproximado)."""
    return round(cbi_busd / gdp_busd * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    cbi = quarterly(fred["CBI"])                # nominal, miles M SAAR
    cbic = quarterly(fred["CBIC1"])             # real encadenado
    contrib = quarterly(fred["A014RE1Q156NBEA"])  # pp al crec. PIB
    gdp = quarterly(fred["GDPC1"])
    indpro_q = monthly(fred["INDPRO"]).resample("QE").mean()
    usrec = monthly(fred["USREC"])
    isr = monthly(fred["ISRATIO"])
    businv = monthly(fred["BUSINV"]) / 1e6      # billones USD
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]  # sin trimestre parcial

    gdp_growth = (gdp.pct_change(1) * 4 * 100)  # aprox. anualizada
    gdp_fwd4 = (gdp.shift(-4) / gdp - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    # buckets historia completa; SPY solo desde 1993 (submuestra)
    df = pd.DataFrame({"pp": contrib.shift(1), "gdp": gdp_fwd4,
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["pp", "gdp", "rec"])

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["pp"] >= lo) & (df["pp"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "pp_median": round(float(seg["pp"].median()), 2),
            "gdp_fwd4_median_pct": round(
                float(seg["gdp"].median()), 2),
            "spy_quarters": int(seg["spy"].notna().sum()),
            "spy_fwd4_median_pct": round(
                float(seg["spy"].median()), 2),
            "recession_share_pct": round(
                float(seg["rec"].mean()) * 100, 1)})

    common = pd.DataFrame({
        "pp": contrib, "gdp_g": gdp_growth,
        "ind": indpro_q.pct_change(4) * 100}).dropna(subset=["pp"])
    eras = []
    for lo, hi, label in [("1947-01-01", "1969-12-31", "1947–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2019-12-31", "1990–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = contrib[lo:hi].dropna()
        if seg.empty:
            continue
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "pp_median": round(float(seg.median()), 2),
            "pp_std": round(float(seg.std()), 2),
            "liquidation_share_pct": round(
                float((cbi[lo:hi] < 0).mean()) * 100, 1),
            "cbi_median_busd": round(
                float(cbi[lo:hi].median()), 1)})

    last = contrib.index[-1]
    cur = {
        "asof": str(last.date()),
        "contrib_pp": round(float(contrib.loc[last]), 2),
        "contrib_prev_pp": round(float(contrib.shift(1).loc[last]), 2),
        "contrib_percentile": pctile(contrib,
                                     float(contrib.loc[last])),
        "contrib_max_pp": round(float(contrib.max()), 2),
        "contrib_max_date": str(contrib.idxmax().date()),
        "contrib_min_pp": round(float(contrib.min()), 2),
        "contrib_min_date": str(contrib.idxmin().date()),
        "contrib_std_pp": round(float(contrib.std()), 2),
        "cbi_busd": round(float(cbi.loc[last]), 1),
        "cbic_busd": round(float(cbic.loc[last]), 1),
        "cbi_share_gdp_pct": contrib_share(float(cbic.loc[last]),
                                           float(gdp.loc[last])),
        "gdp_growth_pct": round(float(gdp_growth.loc[last]), 2),
        "liquidation_share_pct": round(
            float((cbi < 0).mean()) * 100, 1),
        "quarters": int(len(df)),
        "corr_pp_gdp_growth": round(float(common["pp"].corr(
            common["gdp_g"])), 3),
        "corr_pp_indpro": round(float(common["pp"].corr(
            common["ind"])), 3),
        "corr_forward_spy": round(float(df["pp"].corr(df["spy"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "corr_forward_gdp": round(float(df["pp"].corr(df["gdp"])), 3),
        "isr": round(float(isr.dropna().iloc[-1]), 2),
        "isr_asof": str(isr.dropna().index[-1].date()),
        "businv_trn": round(float(businv.dropna().iloc[-1]), 2),
        "bucket_now": bucket_of(float(contrib.loc[last])),
    }
    grid = []
    for v in (-2, -1, -0.5, -0.25, 0, 0.25, 0.5, 1, 2):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"contrib_pp": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"pp": contrib,
                          "pp4": contrib.rolling(4).mean()}).dropna(
                              how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "CBI, CBIC1, A014RE1Q156NBEA, GDPC1, "
                           "INDPRO, USREC, ISRATIO, BUSINV; "
                           "SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "contribución en pp al crecimiento real "
                         "del PIB (aritmética, no señal); flujo "
                         "distinto del ratio ISRATIO de la LXXV; "
                         "buckets rezagados 1 trimestre, forward "
                         "solapado, historia completa y SPY submuestra "
                         "desde 1993; cuota CBIC1/GDPC1 encadenada, "
                         "aproximada"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "pp": col("pp"), "pp4": col("pp4")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred26(["CBI", "CBIC1", "A014RE1Q156NBEA", "GDPC1",
                        "INDPRO", "USREC", "ISRATIO", "BUSINV"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave26.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "inventorygdp_summary.json", out)
    write_js(ROOT / "docs" / "inventorygdp-data.js",
             "INVENTORYGDP_DATA", out)
    c = out["current"]
    print(f"Inventarios al {c['asof']}: contribución "
          f"{c['contrib_pp']:+} pp (antes {c['contrib_prev_pp']:+}), "
          f"flujo nominal {c['cbi_busd']} miles M SAAR, real "
          f"{c['cbic_busd']}; ISRATIO contraste {c['isr']} al "
          f"{c['isr_asof']}; corr. con crec. PIB "
          f"{c['corr_pp_gdp_growth']}, forward SPY "
          f"{c['corr_forward_spy']}; buckets SPY+4t "
          f"{[b['spy_fwd4_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
