#!/usr/bin/env python3
"""CLV. Detalle de servicios PCE: salud, vivienda, finanzas.

FRED serie a serie trimestral SAAR nominal (miles M):
DHLCRC1Q027SBEA salud, DHUTRC1Q027SBEA vivienda y
suministros, DIFSRC1Q027SBEA servicios financieros y
seguros, desde 1959; PCE/PCES mensuales promediados al
trimestre como denominadores (declarado). Composición PCE
ya en CLI: aquí dentro de servicios, cuotas del PCE y de
servicios, resto de servicios como residuo calculado.
Códigos mensuales y vivienda sola devuelven error en FRED
(verificado 2026-12-13): no se fingen. Buckets de cuota
salud+vivienda en el PCE (rezago 1 trimestre) -> SPY +4t y
recesión en 4t (solapado).
Uso: macro/pce_services_detail.py [--refresh]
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
from common.fred_wave35 import load_fred35, SOURCE as FRED_SOURCE

BUCKETS = [("Salud+vivienda <25% PCE", -np.inf, 25), ("25–30%", 25, 30),
           ("30–33%", 30, 33), ("Salud+vivienda >33% PCE", 33, np.inf)]


def bucket_of(share_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= share_pct < hi or (hi == np.inf
                                    and share_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part: float, total: float) -> float:
    """Cuota nominal de un componente (%) ."""
    return round(part / total * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    health = quarterly(fred["DHLCRC1Q027SBEA"])
    housing = quarterly(fred["DHUTRC1Q027SBEA"])
    fin = quarterly(fred["DIFSRC1Q027SBEA"])
    # denominadores: PCE/PCES mensuales SAAR, media del trimestre
    pce_q = monthly(fred["PCE"]).resample("QE").mean()
    serv_q = monthly(fred["PCES"]).resample("QE").mean()
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    common = pd.DataFrame({"health": health, "housing": housing,
                           "fin": fin, "pce": pce_q,
                           "serv": serv_q}).dropna()
    # trimestre incompleto de PCE mensual (solo 1 mes) fuera
    counts = monthly(fred["PCE"]).resample("QE").count()
    common = common[counts.reindex(common.index) >= 3]
    for c in ("health", "housing", "fin"):
        common[c + "_pce"] = common[c] / common["pce"] * 100
        common[c + "_serv"] = common[c] / common["serv"] * 100
    common["hh_pce"] = common["health_pce"] + common["housing_pce"]
    common["hh_serv"] = common["health_serv"] + common["housing_serv"]
    common["other_serv"] = (common["serv"] - common["health"]
                            - common["housing"] - common["fin"])
    common["other_serv_share"] = (common["other_serv"]
                                  / common["serv"] * 100)

    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": common["hh_pce"].shift(1),
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "hh_median_pct": round(float(seg["x"].median()), 2),
            "spy_quarters": int(seg["spy"].notna().sum()),
            "spy_fwd4_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": round(float(seg["rec"].mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("1959-01-01", "1969-12-31", "1959–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2019-12-31", "1990–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = common[lo:hi]
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "health_median_pct": round(float(seg["health_pce"].median()), 2),
            "housing_median_pct": round(float(seg["housing_pce"].median()), 2),
            "fin_median_pct": round(float(seg["fin_pce"].median()), 2),
            "hh_median_pct": round(float(seg["hh_pce"].median()), 2),
            "hh_serv_median_pct": round(float(seg["hh_serv"].median()), 2)})

    last = common.index[-1]
    yoy = lambda s: round(float((s.loc[last] / s.shift(4).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last.date()),
        "health_bn": round(float(common.loc[last, "health"]), 1),
        "housing_bn": round(float(common.loc[last, "housing"]), 1),
        "fin_bn": round(float(common.loc[last, "fin"]), 1),
        "health_pce_pct": share_pct(float(common.loc[last, "health"]),
                                    float(common.loc[last, "pce"])),
        "housing_pce_pct": share_pct(float(common.loc[last, "housing"]),
                                     float(common.loc[last, "pce"])),
        "fin_pce_pct": share_pct(float(common.loc[last, "fin"]),
                                 float(common.loc[last, "pce"])),
        "hh_pce_pct": round(float(common.loc[last, "hh_pce"]), 2),
        "health_serv_pct": share_pct(float(common.loc[last, "health"]),
                                     float(common.loc[last, "serv"])),
        "housing_serv_pct": share_pct(float(common.loc[last, "housing"]),
                                      float(common.loc[last, "serv"])),
        "fin_serv_pct": share_pct(float(common.loc[last, "fin"]),
                                  float(common.loc[last, "serv"])),
        "hh_serv_pct": round(float(common.loc[last, "hh_serv"]), 2),
        "other_serv_share_pct": round(float(
            common.loc[last, "other_serv_share"]), 2),
        "health_percentile": pctile(common["health_pce"],
                                    float(common.loc[last, "health_pce"])),
        "housing_percentile": pctile(common["housing_pce"],
                                     float(common.loc[last, "housing_pce"])),
        "hh_percentile": pctile(common["hh_pce"],
                                float(common.loc[last, "hh_pce"])),
        "health_yoy_pct": yoy(common["health"]),
        "housing_yoy_pct": yoy(common["housing"]),
        "fin_yoy_pct": yoy(common["fin"]),
        "pce_yoy_pct": yoy(common["pce"]),
        "health_max_pct": round(float(common["health_pce"].max()), 2),
        "health_max_date": str(common["health_pce"].idxmax().date()),
        "housing_max_pct": round(float(common["housing_pce"].max()), 2),
        "housing_max_date": str(common["housing_pce"].idxmax().date()),
        "hh_max_pct": round(float(common["hh_pce"].max()), 2),
        "hh_max_date": str(common["hh_pce"].idxmax().date()),
        "quarters": int(len(df)),
        "corr_health_housing": round(float(common["health_pce"].corr(
            common["housing_pce"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "hh_pce"])),
    }
    grid = []
    for v in (15.0, 20.0, 25.0, 28.0, 30.0, 32.0, 35.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"hh_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["health_pce", "housing_pce", "fin_pce", "hh_pce"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DHLCRC1Q027SBEA, DHUTRC1Q027SBEA, "
                           "DIFSRC1Q027SBEA, PCE, PCES, USREC; "
                           "SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "cuotas nominales trimestrales (precio "
                         "incluido); denominadores PCE/PCES "
                         "mensuales promediados al trimestre; "
                         "composición PCE en CLI; códigos "
                         "mensuales de detalle no existen en "
                         "FRED; buckets rezago 1 trimestre, "
                         "forward solapado, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "health": col("health_pce"),
                   "housing": col("housing_pce"),
                   "fin": col("fin_pce"), "hh": col("hh_pce")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred35(["DHLCRC1Q027SBEA", "DHUTRC1Q027SBEA",
                        "DIFSRC1Q027SBEA", "PCE", "PCES", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave35.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pceserv_summary.json", out)
    write_js(ROOT / "docs" / "pceserv-data.js", "PCESERV_DATA", out)
    c = out["current"]
    print(f"Servicios PCE al {c['asof']}: salud {c['health_pce_pct']}% "
          f"del PCE ({c['health_serv_pct']}% de servicios) + vivienda "
          f"{c['housing_pce_pct']}% ({c['housing_serv_pct']}%) = "
          f"{c['hh_pce_pct']}% PCE / {c['hh_serv_pct']}% servicios; "
          f"finanzas {c['fin_pce_pct']}%; i.a. salud "
          f"{c['health_yoy_pct']}% vivienda {c['housing_yoy_pct']}%; "
          f"forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
