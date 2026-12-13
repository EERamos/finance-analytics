#!/usr/bin/env python3
"""CC. Estructuras por dentro: oficina contra salud.

FRED serie a serie nominal ANUAL NSA (miles M):
W031RC1A027NBEA oficina y W032RC1A027NBEA salud,
ambas dentro de comercial y salud
W001RC1A027NBEA,
B009RC1A027NBEA estructuras total, desde 1929 hasta
2025, vivos verificados 2026-12-13; USREC, SPY anual.
Detalle trimestral W031/W032 muerto en FRED (verificado
en olas 42/45): anual declarado. Oficina ya salió
contra alojamiento en CLXXXIV y salud contra educación
en CLXXXVIII y contra alojamiento en CLXXXXVI: el par
oficina/salud es nuevo y comparte padre, declarado.
Buckets de cuota de salud en oficina+salud (rezago 1 año) ->
SPY +1 año y recesión en el año siguiente.
Uso: macro/structures_office_health.py [--refresh]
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
from common.fred_wave46 import load_fred46, SOURCE as FRED_SOURCE

BUCKETS = [("Salud <35% of.+salud", -np.inf, 35),
           ("35–45%", 35, 45), ("45–55%", 45, 55),
           ("Salud >55% of.+salud", 55, np.inf)]


def bucket_of(health_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= health_pct < hi or (hi == np.inf
                                     and health_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part: float, total: float) -> float:
    """Cuota porcentual redondeada a 2 decimales."""
    return round(part / total * 100, 2)


def annual(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.year
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    office = annual(fred["W031RC1A027NBEA"])
    health = annual(fred["W032RC1A027NBEA"])
    commhealth = annual(fred["W001RC1A027NBEA"])
    total = annual(fred["B009RC1A027NBEA"])
    usrec = monthly(fred["USREC"])
    spy_y = prices["SPY"].dropna().resample("YE").last().dropna()
    spy_y.index = spy_y.index.year
    spy_y = spy_y[spy_y.index <= 2025]

    common = pd.DataFrame({"office": office, "health": health,
                           
                           "commhealth": commhealth,
                           "total": total}).dropna()
    common["pair"] = common["office"] + common["health"]
    common["health_pair"] = common["health"] / common["pair"] * 100
    common["office_pair"] = common["office"] / common["pair"] * 100
    common["office_commhealth"] = (common["office"]
                               / common["commhealth"] * 100)
    common["health_commhealth"] = (common["health"]
                                   / common["commhealth"] * 100)
    common["office_total"] = common["office"] / common["total"] * 100
    common["health_total"] = common["health"] / common["total"] * 100
    common["pair_total"] = common["pair"] / common["total"] * 100
    common["ratio_health_office"] = (common["health"]
                                      / common["office"])

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["health_pair"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "health_median_pct": (round(float(seg["x"].median()), 2)
                                  if len(seg) else None),
            "spy_years": int(seg["spy"].notna().sum()),
            "spy_fwd1_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": (round(float(seg["rec"].mean()) * 100, 1)
                                    if len(seg) else None)})

    eras = []
    for lo, hi, label in [(1929, 1969, "1929–1969"),
                          (1970, 1989, "1970–1989"),
                          (1990, 2019, "1990–2019"),
                          (2020, None, "2020–corte")]:
        seg = common.loc[lo:hi]
        eras.append({
            "era": label, "years": int(len(seg)),
            "health_pair_median_pct": round(float(seg["health_pair"].median()), 2),
            "office_pair_median_pct": round(float(seg["office_pair"].median()), 2),
            "health_total_median_pct": round(float(seg["health_total"].median()), 2),
            "office_total_median_pct": round(float(seg["office_total"].median()), 2),
            "pair_total_median_pct": round(float(seg["pair_total"].median()), 2),
            "ratio_median": round(float(seg["ratio_health_office"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "office_bn": round(float(common.loc[last, "office"]), 1),
        "health_bn": round(float(common.loc[last, "health"]), 1),
        "pair_bn": round(float(common.loc[last, "pair"]), 1),
        
        "commhealth_bn": round(float(common.loc[last, "commhealth"]), 1),
        "total_bn": round(float(common.loc[last, "total"]), 1),
        "health_pair_pct": share_pct(float(common.loc[last, "health"]),
                                     float(common.loc[last, "pair"])),
        "office_pair_pct": share_pct(float(common.loc[last, "office"]),
                                      float(common.loc[last, "pair"])),
        "office_commhealth_pct": round(float(common.loc[last, "office_commhealth"]), 2),
        "health_commhealth_pct": round(
            float(common.loc[last, "health_commhealth"]), 2),
        "office_total_pct": round(float(common.loc[last, "office_total"]), 2),
        "health_total_pct": round(float(common.loc[last, "health_total"]), 2),
        "pair_total_pct": round(float(common.loc[last, "pair_total"]), 2),
        "ratio_health_office": round(
            float(common.loc[last, "ratio_health_office"]), 3),
        "health_percentile": pctile(common["health_pair"],
                                    float(common.loc[last, "health_pair"])),
        "health_max_pct": round(float(common["health_pair"].max()), 2),
        "health_max_year": int(common["health_pair"].idxmax()),
        "health_min_pct": round(float(common["health_pair"].min()), 2),
        "health_min_year": int(common["health_pair"].idxmin()),
        "office_yoy_pct": yoy(common["office"]),
        "health_yoy_pct": yoy(common["health"]),
        
        "commhealth_yoy_pct": yoy(common["commhealth"]),
        "total_yoy_pct": yoy(common["total"]),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "health_pair"])),
    }
    grid = []
    for v in (25.0, 35.0, 40.0, 45.0, 55.0, 65.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"health_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["health_pair", "office_pair",
                    "health_total", "pair_total"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "W031RC1A027NBEA, W032RC1A027NBEA, "
                           "W001RC1A027NBEA, "
                           "B009RC1A027NBEA anual; USREC; "
                           "SPY anual",
                 "cutoff": cur["asof"],
                 "note": "estructuras nominal ANUAL (precio "
                         "incluido); detalle trimestral "
                         "W031/W032 inexistente en FRED, "
                         "anual declarado; oficina en "
                         "CLXXXIV contra alojamiento y salud en "
                         "CLXXXVIII contra educación y "
                         "CLXXXXVI contra alojamiento, par "
                         "nuevo con el mismo padre; "
                         "buckets rezago 1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "health": col("health_pair"),
                   "office": col("office_pair"),
                   "healthtotal": col("health_total"),
                   "pairtotal": col("pair_total")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred46(["W031RC1A027NBEA", "W032RC1A027NBEA",
                        "W001RC1A027NBEA",
                        "B009RC1A027NBEA", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave46.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "structofficehealth_summary.json", out)
    write_js(ROOT / "docs" / "structofficehealth-data.js",
             "STRUCTOFFICEHEALTH_DATA", out)
    c = out["current"]
    print(f"Estructuras anual {c['asof']}: salud "
          f"{c['health_pair_pct']}% de oficina+salud "
          f"(ratio {c['ratio_health_office']}x, "
          f"p{c['health_percentile']}) vs oficina "
          f"{c['office_pair_pct']}%; par {c['pair_total_pct']}% "
          f"de estructuras; corr SPY +1a {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
