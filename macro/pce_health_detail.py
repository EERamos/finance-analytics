#!/usr/bin/env python3
"""CLXXI. Salud PCE por dentro: hospitales contra médicos.

FRED serie a serie nominal ANUAL NSA (miles M):
DHSPRC1A027NBEA hospitales y DPHYRC1A027NBEA servicios
médicos desde 1929, DHPNRC1A027NBEA hospital+residencias,
DDENRC1A027NBEA dental, DHLCRC1A027NBEA salud total;
PCE/PCES mensuales promediados al año como
denominadores (declarado, desde 1959). Pivote
declarado: el detalle trimestral nominal/real/precio
no existe en FRED (códigos DHSP/DPHY/DHPN/DDEN
trimestrales muertos verificados 2026-12-13); el total
de salud trimestral ya está en CLV y la composición
PCE en CLI: aquí dentro de la salud, anual. Resto =
salud − hospitales − médicos (residuo calculado:
residencias, dental, otros profesionales, seguro neto
y demás). Buckets de cuota hospitalaria en
hospitales+médicos (rezago 1 año) -> SPY +1 año y
recesión en el año siguiente.
Uso: macro/pce_health_detail.py [--refresh]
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
from common.fred_wave39 import load_fred39, SOURCE as FRED_SOURCE

BUCKETS = [("Hospitales <50% hosp.+méd.", -np.inf, 50),
           ("50–60%", 50, 60), ("60–70%", 60, 70),
           ("Hospitales >70% hosp.+méd.", 70, np.inf)]


def bucket_of(hosp_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= hosp_pct < hi or (hi == np.inf
                                   and hosp_pct >= lo):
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
    hosp = annual(fred["DHSPRC1A027NBEA"])
    phys = annual(fred["DPHYRC1A027NBEA"])
    hospnurs = annual(fred["DHPNRC1A027NBEA"])
    dental = annual(fred["DDENRC1A027NBEA"])
    health = annual(fred["DHLCRC1A027NBEA"])
    pce_m, serv_m = monthly(fred["PCE"]), monthly(fred["PCES"])
    pce_y = pce_m.groupby(pce_m.index.year).mean()
    serv_y = serv_m.groupby(serv_m.index.year).mean()
    counts = pce_m.groupby(pce_m.index.year).count()
    pce_y = pce_y[counts.reindex(pce_y.index) >= 12]
    serv_y = serv_y[counts.reindex(serv_y.index) >= 12]
    usrec = monthly(fred["USREC"])
    spy_y = prices["SPY"].dropna().resample("YE").last().dropna()
    spy_y.index = spy_y.index.year
    spy_y = spy_y[spy_y.index <= 2025]

    common = pd.DataFrame({"hosp": hosp, "phys": phys,
                           "hospnurs": hospnurs,
                           "dental": dental,
                           "health": health}).dropna()
    common["nursing"] = common["hospnurs"] - common["hosp"]
    common["rest"] = (common["health"] - common["hosp"]
                      - common["phys"])
    common["hosp_phys"] = common["hosp"] + common["phys"]
    for c in ("hosp", "phys", "rest", "nursing", "dental"):
        common[c + "_health"] = common[c] / common["health"] * 100
    common["hosp_hospphys"] = (common["hosp"]
                               / common["hosp_phys"] * 100)
    common["ratio_hosp_phys"] = common["hosp"] / common["phys"]
    common["health_pce"] = (common["health"]
                            / pce_y.reindex(common.index) * 100)
    common["hosp_pce"] = (common["hosp"]
                          / pce_y.reindex(common.index) * 100)
    common["phys_pce"] = (common["phys"]
                          / pce_y.reindex(common.index) * 100)
    common["health_serv"] = (common["health"]
                             / serv_y.reindex(common.index) * 100)

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["hosp_hospphys"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "hosp_median_pct": (round(float(seg["x"].median()), 2)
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
            "hosp_median_pct": round(float(seg["hosp_health"].median()), 2),
            "phys_median_pct": round(float(seg["phys_health"].median()), 2),
            "rest_median_pct": round(float(seg["rest_health"].median()), 2),
            "hosp_hospphys_median_pct": round(
                float(seg["hosp_hospphys"].median()), 2),
            "health_pce_median_pct": (round(
                float(seg["health_pce"].median()), 2)
                if seg["health_pce"].notna().any() else None),
            "ratio_median": round(float(seg["ratio_hosp_phys"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "hosp_bn": round(float(common.loc[last, "hosp"]), 1),
        "phys_bn": round(float(common.loc[last, "phys"]), 1),
        "health_bn": round(float(common.loc[last, "health"]), 1),
        "rest_bn": round(float(common.loc[last, "rest"]), 1),
        "nursing_bn": round(float(common.loc[last, "nursing"]), 1),
        "dental_bn": round(float(common.loc[last, "dental"]), 1),
        "hosp_health_pct": share_pct(float(common.loc[last, "hosp"]),
                                     float(common.loc[last, "health"])),
        "phys_health_pct": share_pct(float(common.loc[last, "phys"]),
                                     float(common.loc[last, "health"])),
        "rest_health_pct": round(float(common.loc[last, "rest_health"]), 2),
        "hosp_hospphys_pct": round(float(common.loc[last, "hosp_hospphys"]), 2),
        "ratio_hosp_phys": round(float(common.loc[last, "ratio_hosp_phys"]), 3),
        "hosp_percentile": pctile(common["hosp_hospphys"],
                                  float(common.loc[last, "hosp_hospphys"])),
        "hosp_max_pct": round(float(common["hosp_hospphys"].max()), 2),
        "hosp_max_year": int(common["hosp_hospphys"].idxmax()),
        "hosp_min_pct": round(float(common["hosp_hospphys"].min()), 2),
        "hosp_min_year": int(common["hosp_hospphys"].idxmin()),
        "health_pce_pct": round(float(common.loc[last, "health_pce"]), 2),
        "hosp_pce_pct": round(float(common.loc[last, "hosp_pce"]), 2),
        "phys_pce_pct": round(float(common.loc[last, "phys_pce"]), 2),
        "health_serv_pct": round(float(common.loc[last, "health_serv"]), 2),
        "hosp_yoy_pct": yoy(common["hosp"]),
        "phys_yoy_pct": yoy(common["phys"]),
        "health_yoy_pct": yoy(common["health"]),
        "rest_yoy_pct": yoy(common["rest"]),
        "years": int(len(df)),
        "corr_hosp_phys": round(float(common["hosp_health"].corr(
            common["phys_health"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "hosp_hospphys"])),
    }
    grid = []
    for v in (40.0, 50.0, 55.0, 60.0, 65.0, 70.0, 80.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"hosp_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["hosp_health", "phys_health", "rest_health"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DHSPRC1A027NBEA, DPHYRC1A027NBEA, "
                           "DHPNRC1A027NBEA, DDENRC1A027NBEA, "
                           "DHLCRC1A027NBEA anual; PCE, PCES, "
                           "USREC; SPY anual",
                 "cutoff": cur["asof"],
                 "note": "detalle salud nominal ANUAL (precio "
                         "incluido); pivote declarado: detalle "
                         "trimestral inexistente en FRED; "
                         "denominadores PCE/PCES mensuales "
                         "promediados al año; total salud "
                         "trimestral ya en CLV; resto residuo "
                         "calculado; buckets rezago 1 año, "
                         "SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "hosp": col("hosp_health"),
                   "phys": col("phys_health"),
                   "rest": col("rest_health")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred39(["DHSPRC1A027NBEA", "DPHYRC1A027NBEA",
                        "DHPNRC1A027NBEA", "DDENRC1A027NBEA",
                        "DHLCRC1A027NBEA", "PCE", "PCES", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave39.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pcehealth_summary.json", out)
    write_js(ROOT / "docs" / "pcehealth-data.js",
             "PCEHEALTH_DATA", out)
    c = out["current"]
    print(f"Salud PCE anual {c['asof']}: hospitales "
          f"{c['hosp_health_pct']}% de la salud "
          f"({c['hosp_hospphys_pct']}% de hosp.+méd., ratio "
          f"{c['ratio_hosp_phys']}x) vs médicos "
          f"{c['phys_health_pct']}%, resto {c['rest_health_pct']}%; "
          f"salud {c['health_pce_pct']}% del PCE; i.a. hospitales "
          f"{c['hosp_yoy_pct']}% médicos {c['phys_yoy_pct']}%; "
          f"forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
