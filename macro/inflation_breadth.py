#!/usr/bin/env python3
"""XCV. Amplitud de la inflación: ¿cuántos componentes suben?

FRED mensual serie a serie: IPC general/sub yacente y ocho
componentes (alimentos y bebidas, energía, vivienda, medicina,
transporte, vestido, recreación, educación) más PCE trimmed mean
(Dallas), IPC mediano (Cleveland), IPC sticky (Atlanta) y PCE
subyacente. Los regímenes de inflación ya se cubrieron en la
sección XXXVI y las expectativas Michigan en la LXXXV; aquí manda
la difusión: cuota de componentes con interanual >3% (proxy sin
ponderar, declarado: los componentes se solapan y no forman una
partición; CPICOMSL no existe en FRED, verificado). Regímenes por
amplitud rezagada 1 mes: IPC general 12 meses después y su cambio
(solapado). Escenario: amplitud supuesta -> bucket histórico.
Uso: macro/inflation_breadth.py [--refresh]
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
from common.fred_wave22 import load_fred22, SOURCE as FRED_SOURCE

COMPONENTS = [("Alimentos y bebidas", "CPIFABSL"),
              ("Energía", "CPIENGSL"), ("Vivienda", "CPIHOSSL"),
              ("Medicina", "CPIMEDSL"), ("Transporte", "CPITRNSL"),
              ("Vestido", "CPIAPPSL"), ("Recreación", "CPIRECSL"),
              ("Educación", "CPIEDUSL")]
BUCKETS = [("Estrecha (<25%)", -np.inf, 25),
           ("Moderada (25–50%)", 25, 50), ("Amplia (50–74%)", 50, 75),
           ("Generalizada (≥75%)", 75, np.inf)]


def bucket_of(breadth_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= breadth_pct < hi or (hi == np.inf
                                      and breadth_pct >= lo):
            return name
    return BUCKETS[0][0]


def breadth_share(yoy_values: list[float],
                  threshold: float = 3.0) -> float:
    """Cuota (%) de componentes con interanual sobre el umbral."""
    return round(float(np.mean([v > threshold
                                for v in yoy_values])) * 100, 1)


def build(fred: pd.DataFrame) -> dict:
    headline = monthly(fred["CPIAUCSL"]).pct_change(12) * 100
    core = monthly(fred["CPILFESL"]).pct_change(12) * 100
    yoy = pd.DataFrame({label: monthly(fred[sid]).pct_change(12) * 100
                        for label, sid in COMPONENTS}).dropna()
    breadth3 = (yoy > 3).mean(axis=1) * 100
    breadth2 = (yoy > 2).mean(axis=1) * 100
    median_comp = yoy.median(axis=1)
    iqr = yoy.quantile(0.75, axis=1) - yoy.quantile(0.25, axis=1)
    trimmed = monthly(fred["PCETRIM12M159SFRBDAL"])
    medcpi = monthly(fred["MEDCPIM158SFRBCLE"])
    sticky = monthly(fred["CORESTICKM159SFRBATL"])
    pce_core = monthly(fred["PCEPILFE"]).pct_change(12) * 100

    df = pd.DataFrame({"breadth": breadth3.shift(1),
                       "cpi_fwd12": headline.shift(-12),
                       "cpi_chg12": headline.shift(-12) - headline,
                       "trim_fwd12": trimmed.shift(-12)}).dropna()
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["breadth"] >= lo) & (df["breadth"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "breadth_median_pct": round(
                float(seg["breadth"].median()), 1),
            "cpi_fwd12_median_pct": round(
                float(seg["cpi_fwd12"].median()), 2),
            "cpi_chg12_median_pp": round(
                float(seg["cpi_chg12"].median()), 2),
            "trim_fwd12_median_pct": round(
                float(seg["trim_fwd12"].median()), 2)})

    components = []
    for label, sid in COMPONENTS:
        s = yoy[label]
        components.append({
            "component": label, "series": sid,
            "yoy_pct": round(float(s.iloc[-1]), 2),
            "percentile": pctile(s, float(s.iloc[-1])),
            "above_3": bool(s.iloc[-1] > 3)})
    components.sort(key=lambda c: -c["yoy_pct"])

    cur = {
        "asof": str(yoy.index[-1].date()),
        "breadth3_pct": round(float(breadth3.iloc[-1]), 1),
        "breadth2_pct": round(float(breadth2.iloc[-1]), 1),
        "breadth3_percentile": pctile(breadth3,
                                      float(breadth3.iloc[-1])),
        "components_above_3": int((yoy.iloc[-1] > 3).sum()),
        "median_component_pct": round(float(median_comp.iloc[-1]), 2),
        "iqr_pp": round(float(iqr.iloc[-1]), 2),
        "headline_pct": round(float(headline.iloc[-1]), 2),
        "core_pct": round(float(core.iloc[-1]), 2),
        "trimmed_pct": round(float(trimmed.iloc[-1]), 2),
        "trimmed_asof": str(trimmed.index[-1].date()),
        "median_cpi_pct": round(float(medcpi.iloc[-1]), 2),
        "sticky_pct": round(float(sticky.iloc[-1]), 2),
        "pce_core_pct": round(float(pce_core.iloc[-1]), 2),
        "pce_core_asof": str(pce_core.index[-1].date()),
        "months": int(len(df)),
        "corr_breadth_headline": round(float(
            breadth3.corr(headline.reindex(breadth3.index))), 3),
        "corr_breadth_cpi_fwd12": round(float(
            df["breadth"].corr(df["cpi_fwd12"])), 3),
        "corr_breadth_cpi_chg12": round(float(
            df["breadth"].corr(df["cpi_chg12"])), 3),
    }
    grid = []
    for v in (0, 12.5, 25, 37.5, 50, 62.5, 75, 87.5):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"breadth_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "cpi_fwd12_median_pct": b["cpi_fwd12_median_pct"],
                     "cpi_chg12_median_pp": b["cpi_chg12_median_pp"]})
    chart = pd.DataFrame({"breadth": breadth3,
                          "median": median_comp,
                          "headline": headline}).dropna()
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "CPIAUCSL, CPILFESL, CPIFABSL, CPIENGSL, "
                           "CPIHOSSL, CPIMEDSL, CPITRNSL, CPIAPPSL, "
                           "CPIRECSL, CPIEDUSL, "
                           "PCETRIM12M159SFRBDAL, "
                           "MEDCPIM158SFRBCLE, "
                           "CORESTICKM159SFRBATL, PCEPILFE",
                 "cutoff": cur["asof"],
                 "note": "amplitud = cuota sin ponderar de 8 "
                         "componentes solapados con i.a. >3% (proxy "
                         "declarado, no partición del IPC); "
                         "CPICOMSL no existe en FRED; regímenes "
                         "rezagados 1 mes y forward solapado"},
        "current": cur, "buckets": buckets,
        "components": components, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "breadth": col("breadth"), "median": col("median"),
                   "headline": col("headline")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred22(
        ["CPIAUCSL", "CPILFESL"] + [s for _, s in COMPONENTS]
        + ["PCETRIM12M159SFRBDAL", "MEDCPIM158SFRBCLE",
           "CORESTICKM159SFRBATL", "PCEPILFE"], refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "breadth_summary.json", out)
    write_js(ROOT / "docs" / "breadth-data.js", "BREADTH_DATA", out)
    c = out["current"]
    print(f"Amplitud al {c['asof']}: {c['components_above_3']}/8 "
          f"componentes >3% i.a. ({c['breadth3_pct']}%, percentil "
          f"{c['breadth3_percentile']}), mediana "
          f"{c['median_component_pct']}%, IPC {c['headline_pct']}%, "
          f"subyacente {c['core_pct']}%, trimmed {c['trimmed_pct']}%; "
          f"buckets {[(b['bucket'], b['cpi_fwd12_median_pct']) for b in out['buckets']]}")


if __name__ == "__main__":
    main()
