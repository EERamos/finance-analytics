#!/usr/bin/env python3
"""CLXVII. Comida fuera contra comida en casa (PCE).

FRED serie a serie trimestral SAAR nominal (miles M):
DFSARC1Q027SBEA servicios de comida y alojamiento
(desde 1959; incluye alojamiento, declarado: subserie
pura de restaurantes inexistente en FRED, códigos
DFSER/DFSMR/DMEAR muertos verificados 2026-12-13) y
DFXARC1Q027SBEA alimentos y bebidas para consumo en
casa (desde 1947, ya en CLIX como detalle de bienes);
PCE/PCES/PCEND mensuales promediados al trimestre
como denominadores (declarado). Composición PCE en
CLI, salud/vivienda en CLV, recreación/transporte en
CLXIII: aquí comida fuera (servicios+alojamiento)
contra comida en casa como cuota del PCE, de
servicios/no duraderos y del total comida. Buckets
de cuota de servicios en el total comida (rezago 1
trimestre) -> SPY +4t y recesión en 4t (solapado).
Uso: macro/pce_food_services_home.py [--refresh]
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
from common.fred_wave38 import load_fred38, SOURCE as FRED_SOURCE

BUCKETS = [("Servicios <35% comida", -np.inf, 35), ("35–45%", 35, 45),
           ("45–55%", 45, 55), ("Servicios >55% comida", 55, np.inf)]


def bucket_of(share_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= share_pct < hi or (hi == np.inf
                                    and share_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part: float, total: float) -> float:
    """CLXVII. Comida fuera contra comida en casa (PCE).

FRED serie a serie trimestral SAAR nominal (miles M):
DFSARC1Q027SBEA servicios de comida y alojamiento
(desde 1959; incluye alojamiento, declarado: subserie
pura de restaurantes inexistente en FRED, códigos
DFSER/DFSMR/DMEAR muertos verificados 2026-12-13) y
DFXARC1Q027SBEA alimentos y bebidas para consumo en
casa (desde 1947, ya en CLIX como detalle de bienes);
PCE/PCES/PCEND mensuales promediados al trimestre
como denominadores (declarado). Composición PCE en
CLI, salud/vivienda en CLV, recreación/transporte en
CLXIII: aquí comida fuera (servicios+alojamiento)
contra comida en casa como cuota del PCE, de
servicios/no duraderos y del total comida. Buckets
de cuota de servicios en el total comida (rezago 1
trimestre) -> SPY +4t y recesión en 4t (solapado).
Uso: macro/pce_food_services_home.py [--refresh]
"""
    return round(part / total * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    rec = quarterly(fred["DFSARC1Q027SBEA"])
    trans = quarterly(fred["DFXARC1Q027SBEA"])
    pce_q = monthly(fred["PCE"]).resample("QE").mean()
    serv_q = monthly(fred["PCES"]).resample("QE").mean()
    nondur_q = monthly(fred["PCEND"]).resample("QE").mean()
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    common = pd.DataFrame({"fserv": rec, "fhome": trans,
                           "pce": pce_q, "serv": serv_q,
                           "nondur": nondur_q}).dropna()
    counts = monthly(fred["PCE"]).resample("QE").count()
    common = common[counts.reindex(common.index) >= 3]
    for c in ("fserv", "fhome"):
        common[c + "_pce"] = common[c] / common["pce"] * 100
        common[c + "_serv"] = common[c] / common["serv"] * 100
    common["food_pce"] = common["fserv_pce"] + common["fhome_pce"]
    common["food_serv"] = common["fserv_serv"] + common["fhome_serv"]
    common["fhome_nondur"] = common["fhome"] / common["nondur"] * 100
    common["food_bn"] = common["fserv"] + common["fhome"]
    common["fserv_food"] = common["fserv"] / common["food_bn"] * 100
    common["fhome_food"] = common["fhome"] / common["food_bn"] * 100
    common["ratio_fserv_fhome"] = common["fserv"] / common["fhome"]

    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": common["fserv_food"].shift(1),
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "fserv_median_pct": (round(float(seg["x"].median()), 2)
                                    if len(seg) else None),
            "spy_quarters": int(seg["spy"].notna().sum()),
            "spy_fwd4_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": (round(float(seg["rec"].mean()) * 100, 1)
                                    if len(seg) else None)})

    eras = []
    for lo, hi, label in [("1959-01-01", "1969-12-31", "1959–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2019-12-31", "1990–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = common[lo:hi]
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "fserv_median_pct": round(float(seg["fserv_pce"].median()), 2),
            "fhome_median_pct": round(float(seg["fhome_pce"].median()), 2),
            "food_median_pct": round(float(seg["food_pce"].median()), 2),
            "food_serv_median_pct": round(float(seg["food_serv"].median()), 2),
            "fserv_serv_median_pct": round(float(seg["fserv_serv"].median()), 2),
            "fhome_nondur_median_pct": round(float(seg["fhome_nondur"].median()), 2),
            "fserv_food_median_pct": round(float(seg["fserv_food"].median()), 2),
            "ratio_median": round(float(seg["ratio_fserv_fhome"].median()), 3)})

    last = common.index[-1]
    yoy = lambda s: round(float((s.loc[last] / s.shift(4).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last.date()),
        "fserv_bn": round(float(common.loc[last, "fserv"]), 1),
        "fhome_bn": round(float(common.loc[last, "fhome"]), 1),
        "fserv_pce_pct": share_pct(float(common.loc[last, "fserv"]),
                                   float(common.loc[last, "pce"])),
        "fhome_pce_pct": share_pct(float(common.loc[last, "fhome"]),
                                  float(common.loc[last, "pce"])),
        "food_pce_pct": round(float(common.loc[last, "food_pce"]), 2),
        "fserv_serv_pct": share_pct(float(common.loc[last, "fserv"]),
                                     float(common.loc[last, "serv"])),
        "food_serv_pct": round(float(common.loc[last, "food_serv"]), 2),
        "fhome_nondur_pct": round(float(common.loc[last, "fhome_nondur"]), 2),
        "fserv_food_pct": round(float(common.loc[last, "fserv_food"]), 2),
        "fhome_food_pct": round(float(common.loc[last, "fhome_food"]), 2),
        "ratio_fserv_fhome": round(float(common.loc[last, "ratio_fserv_fhome"]), 3),
        "fserv_food_percentile": pctile(common["fserv_food"],
                                   float(common.loc[last, "fserv_food"])),
        "fserv_food_max_pct": round(float(common["fserv_food"].max()), 2),
        "fserv_food_max_date": str(common["fserv_food"].idxmax().date()),
        "fserv_food_min_pct": round(float(common["fserv_food"].min()), 2),
        "fserv_food_min_date": str(common["fserv_food"].idxmin().date()),
        "fserv_percentile": pctile(common["fserv_pce"],
                                   float(common.loc[last, "fserv_pce"])),
        "fhome_percentile": pctile(common["fhome_pce"],
                                  float(common.loc[last, "fhome_pce"])),
        "food_percentile": pctile(common["food_pce"],
                                float(common.loc[last, "food_pce"])),
        "fserv_yoy_pct": yoy(common["fserv"]),
        "fhome_yoy_pct": yoy(common["fhome"]),
        "pce_yoy_pct": yoy(common["pce"]),
        "fserv_max_pct": round(float(common["fserv_pce"].max()), 2),
        "fserv_max_date": str(common["fserv_pce"].idxmax().date()),
        "fhome_max_pct": round(float(common["fhome_pce"].max()), 2),
        "fhome_max_date": str(common["fhome_pce"].idxmax().date()),
        "fhome_min_pct": round(float(common["fhome_pce"].min()), 2),
        "fhome_min_date": str(common["fhome_pce"].idxmin().date()),
        "food_max_pct": round(float(common["food_pce"].max()), 2),
        "food_max_date": str(common["food_pce"].idxmax().date()),
        "quarters": int(len(df)),
        "corr_fserv_fhome": round(float(common["fserv_pce"].corr(
            common["fhome_pce"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "fserv_food"])),
    }
    grid = []
    for v in (30.0, 35.0, 40.0, 45.0, 50.0, 55.0, 60.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"fserv_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["fserv_pce", "fhome_pce", "food_pce"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DFSARC1Q027SBEA, DFXARC1Q027SBEA, "
                           "PCE, PCES, PCEND, USREC; "
                           "SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "cuotas nominales trimestrales (precio "
                         "incluido); servicios incluye "
                         "alojamiento (declarado); denominadores "
                         "PCE/PCES/PCEND mensuales promediados; "
                         "comida en casa ya en CLIX, composición "
                         "en CLI; buckets rezago 1 "
                         "trimestre, forward solapado, SPY "
                         "desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "fserv": col("fserv_pce"),
                   "fhome": col("fhome_pce"), "food": col("food_pce")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred38(["DFSARC1Q027SBEA", "DFXARC1Q027SBEA",
                        "PCE", "PCES", "PCEND", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave38.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pcefood_summary.json", out)
    write_js(ROOT / "docs" / "pcefood-data.js", "PCEFOOD_DATA", out)
    c = out["current"]
    print(f"Comida PCE al {c['asof']}: servicios+alojamiento "
          f"{c['fserv_pce_pct']}% del PCE ({c['fserv_food_pct']}% "
          f"del total comida) vs en casa {c['fhome_pce_pct']}% "
          f"({c['fhome_food_pct']}%), ratio {c['ratio_fserv_fhome']}x; "
          f"i.a. servicios {c['fserv_yoy_pct']}% en casa "
          f"{c['fhome_yoy_pct']}%; forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
