#!/usr/bin/env python3
"""CLXXVI. Estructuras por dentro: energía contra minería.

FRED serie a serie trimestral SAAR nominal (miles M):
W003RC1Q027SBEA energía y comunicaciones y
E318RC1Q027SBEA exploración minera, pozos y minas
desde 1958, W004RC1Q027SBEA otras estructuras,
W001RC1Q027SBEA comercial y salud, C307RC1Q027SBEA
manufactura, B009RC1Q027SBEA estructuras total (los
cinco componentes suman el total), GDP/GDPC1/USREC,
SPY trimestral. Manufactura/comercial ya en CLXIV y
cuotas del PIB en CXXV: aquí dentro de estructuras
(energía contra minería, con comercial/manufactura/
otras como contexto de composición). Buckets de cuota
de energía en energía+minería (rezago 1 trimestre)
-> PIB real +4t, SPY +4t y recesión en 4t (solapado).
Uso: macro/structures_power_mining.py [--refresh]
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
from common.fred_wave40 import load_fred40, SOURCE as FRED_SOURCE

BUCKETS = [("Energía <50% energía+minería", -np.inf, 50),
           ("50–60%", 50, 60), ("60–70%", 60, 70),
           ("Energía >70% energía+minería", 70, np.inf)]


def bucket_of(power_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= power_pct < hi or (hi == np.inf
                                    and power_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part: float, total: float) -> float:
    """Cuota porcentual redondeada a 2 decimales."""
    return round(part / total * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    power = quarterly(fred["W003RC1Q027SBEA"])
    mining = quarterly(fred["E318RC1Q027SBEA"])
    other = quarterly(fred["W004RC1Q027SBEA"])
    comm = quarterly(fred["W001RC1Q027SBEA"])
    manuf = quarterly(fred["C307RC1Q027SBEA"])
    structtot = quarterly(fred["B009RC1Q027SBEA"])
    gdp = quarterly(fred["GDP"])
    gdpc1 = quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    common = pd.DataFrame({"power": power, "mining": mining,
                           "other": other, "comm": comm,
                           "manuf": manuf,
                           "structtot": structtot,
                           "gdp": gdp}).dropna()
    common["parts_sum"] = (common["power"] + common["mining"]
                           + common["other"] + common["comm"]
                           + common["manuf"])
    common["power_mining"] = common["power"] + common["mining"]
    for c in ("power", "mining", "other", "comm", "manuf"):
        common[c + "_struct"] = common[c] / common["structtot"] * 100
        common[c + "_gdp"] = common[c] / common["gdp"] * 100
    common["power_powermining"] = (common["power"]
                                   / common["power_mining"] * 100)
    common["mining_powermining"] = (common["mining"]
                                    / common["power_mining"] * 100)
    common["ratio_power_mining"] = common["power"] / common["mining"]
    common["struct_gdp"] = common["structtot"] / common["gdp"] * 100

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": common["power_powermining"].shift(1),
                       "gdp": gdp_fwd4, "spy": spy_fwd4,
                       "rec": rec_fwd4}).dropna(subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "power_median_pct": (round(float(seg["x"].median()), 2)
                                 if len(seg) else None),
            "gdp_fwd4_median_pct": (round(float(seg["gdp"].median()), 2)
                                    if seg["gdp"].notna().any() else None),
            "spy_quarters": int(seg["spy"].notna().sum()),
            "spy_fwd4_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": (round(float(seg["rec"].mean()) * 100, 1)
                                    if len(seg) else None)})

    eras = []
    for lo, hi, label in [("1958-01-01", "1969-12-31", "1958–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2019-12-31", "1990–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = common[lo:hi]
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "power_median_pct": round(float(seg["power_struct"].median()), 2),
            "mining_median_pct": round(float(seg["mining_struct"].median()), 2),
            "comm_median_pct": round(float(seg["comm_struct"].median()), 2),
            "manuf_median_pct": round(float(seg["manuf_struct"].median()), 2),
            "power_powermining_median_pct": round(
                float(seg["power_powermining"].median()), 2),
            "ratio_median": round(float(seg["ratio_power_mining"].median()), 3)})

    last = common.index[-1]
    yoy = lambda s: round(float((s.loc[last] / s.shift(4).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last.date()),
        "power_bn": round(float(common.loc[last, "power"]), 1),
        "mining_bn": round(float(common.loc[last, "mining"]), 1),
        "other_bn": round(float(common.loc[last, "other"]), 1),
        "comm_bn": round(float(common.loc[last, "comm"]), 1),
        "manuf_bn": round(float(common.loc[last, "manuf"]), 1),
        "struct_bn": round(float(common.loc[last, "structtot"]), 1),
        "parts_sum_bn": round(float(common.loc[last, "parts_sum"]), 1),
        "power_struct_pct": share_pct(float(common.loc[last, "power"]),
                                      float(common.loc[last, "structtot"])),
        "mining_struct_pct": share_pct(float(common.loc[last, "mining"]),
                                       float(common.loc[last, "structtot"])),
        "other_struct_pct": share_pct(float(common.loc[last, "other"]),
                                      float(common.loc[last, "structtot"])),
        "comm_struct_pct": share_pct(float(common.loc[last, "comm"]),
                                     float(common.loc[last, "structtot"])),
        "manuf_struct_pct": share_pct(float(common.loc[last, "manuf"]),
                                      float(common.loc[last, "structtot"])),
        "power_powermining_pct": round(
            float(common.loc[last, "power_powermining"]), 2),
        "mining_powermining_pct": round(
            float(common.loc[last, "mining_powermining"]), 2),
        "ratio_power_mining": round(
            float(common.loc[last, "ratio_power_mining"]), 3),
        "power_percentile": pctile(common["power_powermining"],
                                   float(common.loc[last,
                                                    "power_powermining"])),
        "power_max_pct": round(float(common["power_powermining"].max()), 2),
        "power_max_date": str(common["power_powermining"].idxmax().date()),
        "power_min_pct": round(float(common["power_powermining"].min()), 2),
        "power_min_date": str(common["power_powermining"].idxmin().date()),
        "mining_max_struct_pct": round(float(common["mining_struct"].max()), 2),
        "mining_max_date": str(common["mining_struct"].idxmax().date()),
        "struct_gdp_pct": round(float(common.loc[last, "struct_gdp"]), 2),
        "power_gdp_pct": round(float(common.loc[last, "power_gdp"]), 2),
        "mining_gdp_pct": round(float(common.loc[last, "mining_gdp"]), 2),
        "power_yoy_pct": yoy(common["power"]),
        "mining_yoy_pct": yoy(common["mining"]),
        "other_yoy_pct": yoy(common["other"]),
        "comm_yoy_pct": yoy(common["comm"]),
        "manuf_yoy_pct": yoy(common["manuf"]),
        "struct_yoy_pct": yoy(common["structtot"]),
        "quarters": int(len(df)),
        "corr_power_mining": round(float(common["power_struct"].corr(
            common["mining_struct"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last,
                                                 "power_powermining"])),
    }
    grid = []
    for v in (30.0, 40.0, 50.0, 55.0, 60.0, 65.0, 70.0, 80.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"power_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["power_struct", "mining_struct", "comm_struct",
                    "manuf_struct", "other_struct"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "W003RC1Q027SBEA, E318RC1Q027SBEA, "
                           "W004RC1Q027SBEA, W001RC1Q027SBEA, "
                           "C307RC1Q027SBEA, B009RC1Q027SBEA, "
                           "GDP, GDPC1, USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "composición interna nominal de "
                         "estructuras no residenciales (precio "
                         "incluido; energía incluye "
                         "comunicaciones); los cinco "
                         "componentes suman B009; "
                         "manufactura/comercial en CLXIV, "
                         "cuotas del PIB en CXXV; buckets "
                         "rezago 1 trimestre, forward "
                         "solapado, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "power": col("power_struct"),
                   "mining": col("mining_struct"),
                   "comm": col("comm_struct"),
                   "manuf": col("manuf_struct"),
                   "other": col("other_struct")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred40(["W003RC1Q027SBEA", "E318RC1Q027SBEA",
                        "W004RC1Q027SBEA", "W001RC1Q027SBEA",
                        "C307RC1Q027SBEA", "B009RC1Q027SBEA",
                        "GDP", "GDPC1", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave40.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "structpower_summary.json", out)
    write_js(ROOT / "docs" / "structpower-data.js",
             "STRUCTPOWER_DATA", out)
    c = out["current"]
    print(f"Estructuras al {c['asof']}: energía+comunicaciones "
          f"{c['power_struct_pct']}% de estructuras "
          f"({c['power_powermining_pct']}% de energía+minería, ratio "
          f"{c['ratio_power_mining']}x) vs minería "
          f"{c['mining_struct_pct']}%, comercial "
          f"{c['comm_struct_pct']}%, manufactura "
          f"{c['manuf_struct_pct']}%, otras "
          f"{c['other_struct_pct']}%; i.a. energía "
          f"{c['power_yoy_pct']}% minería {c['mining_yoy_pct']}%; "
          f"forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
