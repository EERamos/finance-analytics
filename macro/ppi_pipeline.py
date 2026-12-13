#!/usr/bin/env python3
"""C. Pipeline PPI -> IPC: ¿los precios de producción adelantan?

FRED mensual serie a serie: PPIACO (PPI todas las commodities,
desde 1913), PPIFIS (demanda final, desde 2009-11), PPIFES
(demanda final sin alimentos ni energía), CPIAUCSL/CPILFESL.
Alquiler/OER ya se cubrió en la sección LXVI (CUSR0000SEHA/
SEHC) y la amplitud del IPC en la XCV; aquí la cadena de
producción: brecha PPI−IPC, correlación por rezago (interanual,
con el suavizado declarado) y buckets del PPIACO interanual
rezagado 1 mes (publicación) -> IPC a 12 meses y su cambio
(solapado, muestra larga con regímenes muy distintos: declarado).
PPIFGS (finished goods) termina en 2015 y WPUFD49104 no existe
con ese id en FRED (verificado): no se finge ninguno.
Escenario: PPI interanual supuesto -> bucket.
Uso: macro/ppi_pipeline.py [--refresh]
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
from common.fred_wave23 import load_fred23, SOURCE as FRED_SOURCE

BUCKETS = [("Deflación PPI (<0%)", -np.inf, 0),
           ("Suave (0–3%)", 0, 3),
           ("Caliente (3–6%)", 3, 6),
           ("Shock (>6%)", 6, np.inf)]


def bucket_of(ppi_yoy_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= ppi_yoy_pct < hi or (hi == np.inf
                                      and ppi_yoy_pct >= lo):
            return name
    return BUCKETS[0][0]


def yoy(s: pd.Series) -> pd.Series:
    return (s / s.shift(12) - 1) * 100


def pipeline_gap(ppi_yoy: float, cpi_yoy: float) -> float:
    """Brecha PPI − IPC (pp): presión en la cadena por pasar."""
    return round(ppi_yoy - cpi_yoy, 2)


def build(fred: pd.DataFrame) -> dict:
    ppi = monthly(fred["PPIACO"])
    ppifis = monthly(fred["PPIFIS"])
    ppifes = monthly(fred["PPIFES"])
    cpi = monthly(fred["CPIAUCSL"])
    core = monthly(fred["CPILFESL"])

    ppi_y, fis_y, fes_y = yoy(ppi), yoy(ppifis), yoy(ppifes)
    cpi_y, core_y = yoy(cpi), yoy(core)

    cpi_fwd12 = cpi_y.shift(-12)
    cpi_chg12 = cpi_y.shift(-12) - cpi_y
    core_fwd12 = core_y.shift(-12)
    df = pd.DataFrame({"ppi": ppi_y.shift(1), "cpi": cpi_fwd12,
                       "chg": cpi_chg12, "core": core_fwd12}).dropna()
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["ppi"] >= lo) & (df["ppi"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "ppi_median_pct": round(float(seg["ppi"].median()), 2),
            "cpi_fwd12_median_pct": round(float(seg["cpi"].median()), 2),
            "cpi_chg12_median_pp": round(float(seg["chg"].median()), 2),
            "core_fwd12_median_pct": round(
                float(seg["core"].median()), 2)})

    common = pd.DataFrame({"ppi": ppi_y, "cpi": cpi_y}).dropna()
    # corr(PPI hoy, IPC en t+rezago); positivo = PPI adelanta
    lags = {k: float(common["ppi"].corr(common["cpi"].shift(-k)))
            for k in range(-12, 13)}
    best_lag = max(lags, key=lambda k: lags[k])
    # demanda final (muestra corta) contra IPC subyacente
    fis_common = pd.DataFrame({"fis": fis_y, "core": core_y}).dropna()

    eras = []
    for lo, hi, label in [("1948-01-01", "1979-12-31", "1948–1979"),
                          ("1980-01-01", "1999-12-31", "1980–1999"),
                          ("2000-01-01", "2019-12-31", "2000–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg_p, seg_c = ppi_y[lo:hi].dropna(), cpi_y[lo:hi].dropna()
        eras.append({
            "era": label, "months": int(len(seg_c)),
            "ppi_median_pct": round(float(seg_p.median()), 2),
            "cpi_median_pct": round(float(seg_c.median()), 2),
            "gap_median_pp": round(float(
                (seg_p - seg_c.reindex(seg_p.index)).median()), 2),
            "corr": round(float(seg_p.corr(
                seg_c.reindex(seg_p.index))), 3)})

    asof = ppi_y.dropna().index[-1]
    cur = {
        "asof": str(asof.date()),
        "ppiaco_yoy_pct": round(float(ppi_y.loc[asof]), 2),
        "ppiaco_percentile": pctile(ppi_y, float(ppi_y.loc[asof])),
        "ppifis_yoy_pct": round(float(fis_y.dropna().iloc[-1]), 2),
        "ppifis_asof": str(fis_y.dropna().index[-1].date()),
        "ppifes_yoy_pct": round(float(fes_y.dropna().iloc[-1]), 2),
        "cpi_yoy_pct": round(float(cpi_y.reindex(
            ppi_y.index).loc[asof]), 2),
        "cpi_latest_pct": round(float(cpi_y.dropna().iloc[-1]), 2),
        "cpi_asof": str(cpi_y.dropna().index[-1].date()),
        "core_yoy_pct": round(float(core_y.dropna().iloc[-1]), 2),
        "gap_pp": pipeline_gap(float(ppi_y.loc[asof]),
                               float(cpi_y.reindex(ppi_y.index)
                                     .loc[asof])),
        "gap_fis_core_pp": pipeline_gap(
            float(fis_y.dropna().iloc[-1]),
            float(core_y.reindex(fis_y.index).dropna().iloc[-1])),
        "ppi_max_pct": round(float(ppi_y.max()), 2),
        "ppi_max_date": str(ppi_y.idxmax().date()),
        "ppi_min_pct": round(float(ppi_y.min()), 2),
        "ppi_min_date": str(ppi_y.idxmin().date()),
        "months": int(len(df)),
        "corr_contemp": round(float(common["ppi"].corr(
            common["cpi"])), 3),
        "corr_ppi_cpi_chg12": round(float(df["ppi"].corr(
            df["chg"])), 3),
        "best_lag_months": int(best_lag),
        "best_lag_corr": round(lags[best_lag], 3),
        "corr_fis_core": round(float(fis_common["fis"].corr(
            fis_common["core"])), 3),
        "fis_months": int(len(fis_common)),
        "bucket_now": bucket_of(float(ppi_y.loc[asof])),
    }
    grid = []
    for v in (-5, -2.5, 0, 1.5, 3, 4.5, 6, 10, 15):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"ppi_yoy_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "cpi_fwd12_median_pct": b["cpi_fwd12_median_pct"],
                     "cpi_chg12_median_pp": b["cpi_chg12_median_pp"],
                     "core_fwd12_median_pct":
                         b["core_fwd12_median_pct"]})
    chart = pd.DataFrame({"ppi": ppi_y, "cpi": cpi_y,
                          "core": core_y}).loc["1948-01-01":].dropna(
                              subset=["ppi", "cpi"])
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "PPIACO, PPIFIS, PPIFES, CPIAUCSL, "
                           "CPILFESL",
                 "cutoff": cur["asof"],
                 "note": "buckets PPIACO interanual rezagado 1 mes "
                         "por publicación, forward solapado desde "
                         "1948; demanda final solo desde 2009; "
                         "alquiler/OER ya en la sección LXVI"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "ppi": col("ppi"), "cpi": col("cpi"),
                   "core": col("core")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred23(["PPIACO", "PPIFIS", "PPIFES", "CPIAUCSL",
                        "CPILFESL"], refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "ppi_summary.json", out)
    write_js(ROOT / "docs" / "ppi-data.js", "PPI_DATA", out)
    c = out["current"]
    print(f"PPI al {c['asof']}: commodities {c['ppiaco_yoy_pct']}% "
          f"i.a. (percentil {c['ppiaco_percentile']}), demanda "
          f"final {c['ppifis_yoy_pct']}%, sin alim./energía "
          f"{c['ppifes_yoy_pct']}%, IPC {c['cpi_yoy_pct']}%, brecha "
          f"{c['gap_pp']} pp; corr. contemporánea "
          f"{c['corr_contemp']}, mejor rezago {c['best_lag_months']}m "
          f"({c['best_lag_corr']}); buckets IPC fwd12 "
          f"{[b['cpi_fwd12_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
