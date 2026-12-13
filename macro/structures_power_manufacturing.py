#!/usr/bin/env python3
"""CCXVI. Estructuras por dentro: energía contra manufactura.

FRED serie a serie trimestral SAAR nominal (miles M):
W003RC1Q027SBEA energía y comunicaciones y
C307RC1Q027SBEA manufactura desde 1958,
W004RC1Q027SBEA otras estructuras, W001RC1Q027SBEA
comercial y salud, E318RC1Q027SBEA minería,
B009RC1Q027SBEA estructuras total (los cinco
componentes suman el total), GDP/GDPC1/USREC, SPY
trimestral, vivos verificados 2026-12-13 al
2026-Q3. Energía contra minería ya en CLXXVI,
manufactura/comercial en CLXIV/CCVIII y minería/
manufactura anual en CCXII: aquí el par directo
energía/manufactura trimestral, nuevo declarado,
con comercial/minería/otras como contexto. Energía
incluye comunicaciones (declarado). Buckets de cuota
de energía en energía+manufactura (rezago 1
trimestre) -> PIB real +4t, SPY +4t y recesión en
4t (solapado).
Uso: macro/structures_power_manufacturing.py [--refresh]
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
from common.fred_wave50 import load_fred50, SOURCE as FRED_SOURCE

BUCKETS = [("Energía <45% energía+manuf.", -np.inf, 45),
           ("45–55%", 45, 55), ("55–65%", 55, 65),
           ("Energía >65% energía+manuf.", 65, np.inf)]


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
    manuf = quarterly(fred["C307RC1Q027SBEA"])
    other = quarterly(fred["W004RC1Q027SBEA"])
    comm = quarterly(fred["W001RC1Q027SBEA"])
    mining = quarterly(fred["E318RC1Q027SBEA"])
    structtot = quarterly(fred["B009RC1Q027SBEA"])
    gdp = quarterly(fred["GDP"])
    gdpc1 = quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    common = pd.DataFrame({"power": power, "manuf": manuf,
                           "other": other, "comm": comm,
                           "mining": mining,
                           "structtot": structtot,
                           "gdp": gdp}).dropna()
    common["parts_sum"] = (common["power"] + common["manuf"]
                           + common["other"] + common["comm"]
                           + common["mining"])
    common["power_manuf"] = common["power"] + common["manuf"]
    for c in ("power", "manuf", "other", "comm", "mining"):
        common[c + "_struct"] = common[c] / common["structtot"] * 100
        common[c + "_gdp"] = common[c] / common["gdp"] * 100
    common["power_powermanuf"] = (common["power"]
                                   / common["power_manuf"] * 100)
    common["manuf_powermanuf"] = (common["manuf"]
                                    / common["power_manuf"] * 100)
    common["ratio_power_manuf"] = common["power"] / common["manuf"]
    common["struct_gdp"] = common["structtot"] / common["gdp"] * 100

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": common["power_powermanuf"].shift(1),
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
            "manuf_median_pct": round(float(seg["manuf_struct"].median()), 2),
            "comm_median_pct": round(float(seg["comm_struct"].median()), 2),
            "mining_median_pct": round(float(seg["mining_struct"].median()), 2),
            "power_powermanuf_median_pct": round(
                float(seg["power_powermanuf"].median()), 2),
            "ratio_median": round(float(seg["ratio_power_manuf"].median()), 3)})

    last = common.index[-1]
    yoy = lambda s: round(float((s.loc[last] / s.shift(4).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last.date()),
        "power_bn": round(float(common.loc[last, "power"]), 1),
        "manuf_bn": round(float(common.loc[last, "manuf"]), 1),
        "other_bn": round(float(common.loc[last, "other"]), 1),
        "comm_bn": round(float(common.loc[last, "comm"]), 1),
        "mining_bn": round(float(common.loc[last, "mining"]), 1),
        "struct_bn": round(float(common.loc[last, "structtot"]), 1),
        "parts_sum_bn": round(float(common.loc[last, "parts_sum"]), 1),
        "power_struct_pct": share_pct(float(common.loc[last, "power"]),
                                      float(common.loc[last, "structtot"])),
        "manuf_struct_pct": share_pct(float(common.loc[last, "manuf"]),
                                       float(common.loc[last, "structtot"])),
        "other_struct_pct": share_pct(float(common.loc[last, "other"]),
                                      float(common.loc[last, "structtot"])),
        "comm_struct_pct": share_pct(float(common.loc[last, "comm"]),
                                     float(common.loc[last, "structtot"])),
        "mining_struct_pct": share_pct(float(common.loc[last, "mining"]),
                                      float(common.loc[last, "structtot"])),
        "power_powermanuf_pct": round(
            float(common.loc[last, "power_powermanuf"]), 2),
        "manuf_powermanuf_pct": round(
            float(common.loc[last, "manuf_powermanuf"]), 2),
        "ratio_power_manuf": round(
            float(common.loc[last, "ratio_power_manuf"]), 3),
        "pair_total_pct": round(float((common.loc[last, "power"]
            + common.loc[last, "manuf"]) / common.loc[last, "structtot"] * 100), 2),
        "power_percentile": pctile(common["power_powermanuf"],
                                   float(common.loc[last,
                                                    "power_powermanuf"])),
        "power_max_pct": round(float(common["power_powermanuf"].max()), 2),
        "power_max_date": str(common["power_powermanuf"].idxmax().date()),
        "power_min_pct": round(float(common["power_powermanuf"].min()), 2),
        "power_min_date": str(common["power_powermanuf"].idxmin().date()),
        "manuf_max_struct_pct": round(float(common["manuf_struct"].max()), 2),
        "manuf_max_date": str(common["manuf_struct"].idxmax().date()),
        "struct_gdp_pct": round(float(common.loc[last, "struct_gdp"]), 2),
        "power_gdp_pct": round(float(common.loc[last, "power_gdp"]), 2),
        "manuf_gdp_pct": round(float(common.loc[last, "manuf_gdp"]), 2),
        "power_yoy_pct": yoy(common["power"]),
        "manuf_yoy_pct": yoy(common["manuf"]),
        "other_yoy_pct": yoy(common["other"]),
        "comm_yoy_pct": yoy(common["comm"]),
        "mining_yoy_pct": yoy(common["mining"]),
        "struct_yoy_pct": yoy(common["structtot"]),
        "quarters": int(len(df)),
        "corr_power_manuf": round(float(common["power_struct"].corr(
            common["manuf_struct"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last,
                                                 "power_powermanuf"])),
    }
    grid = []
    for v in (35.0, 45.0, 50.0, 55.0, 60.0, 65.0, 75.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"power_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["power_struct", "manuf_struct", "comm_struct",
                    "mining_struct", "other_struct"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "W003RC1Q027SBEA, C307RC1Q027SBEA, "
                           "W004RC1Q027SBEA, W001RC1Q027SBEA, "
                           "E318RC1Q027SBEA, B009RC1Q027SBEA, "
                           "GDP, GDPC1, USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "composición interna nominal de "
                         "estructuras no residenciales (precio "
                         "incluido; energía incluye "
                         "comunicaciones); los cinco "
                         "componentes suman B009; energía "
                         "contra minería en CLXXVI, "
                         "manufactura/comercial en "
                         "CLXIV/CCVIII y minería/manufactura "
                         "anual en CCXII: par directo "
                         "energía/manufactura trimestral "
                         "nuevo declarado; buckets rezago 1 "
                         "trimestre, forward solapado, SPY "
                         "desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "power": col("power_struct"),
                   "manuf": col("manuf_struct"),
                   "comm": col("comm_struct"),
                   "mining": col("mining_struct"),
                   "other": col("other_struct")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred50(["W003RC1Q027SBEA", "C307RC1Q027SBEA",
                        "W004RC1Q027SBEA", "W001RC1Q027SBEA",
                        "E318RC1Q027SBEA", "B009RC1Q027SBEA",
                        "GDP", "GDPC1", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave50.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "structpowermanuf_summary.json", out)
    write_js(ROOT / "docs" / "structpowermanuf-data.js",
             "STRUCTPOWERMANUF_DATA", out)
    c = out["current"]
    print(f"Estructuras al {c['asof']}: energía+comunicaciones "
          f"{c['power_struct_pct']}% de estructuras "
          f"({c['power_powermanuf_pct']}% de energía+manufactura, ratio "
          f"{c['ratio_power_manuf']}x) vs manufactura "
          f"{c['manuf_struct_pct']}%, comercial "
          f"{c['comm_struct_pct']}%, minería "
          f"{c['mining_struct_pct']}%, otras "
          f"{c['other_struct_pct']}%; i.a. energía "
          f"{c['power_yoy_pct']}% manufactura {c['manuf_yoy_pct']}%; "
          f"forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
