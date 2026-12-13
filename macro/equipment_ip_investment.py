#!/usr/bin/env python3
"""CLX. Equipo contra propiedad intelectual dentro de PNFI.

FRED serie a serie trimestral SAAR nominal (miles M):
Y033RC1Q027SBEA equipo, Y001RC1Q027SBEA propiedad
intelectual, B009RC1Q027SBEA estructuras, PNFI, GDP,
GDPC1/USREC, SPY trimestral, desde 1947. Equipo/IP/
estructuras como cuota del PIB ya en CXXV (duplicado
comprobado): aquí composición interna de la inversión
no residencial y de equipo+IP, ratio IP/equipo y cruce
histórico, con cuota del PIB solo como contexto.
Buckets de cuota IP en equipo+IP (rezago 1 trimestre)
-> PIB real +4t, SPY +4t y recesión en 4t (solapado).
Uso: macro/equipment_ip_investment.py [--refresh]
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
from common.fred_wave36 import load_fred36, SOURCE as FRED_SOURCE

BUCKETS = [("IP <25% equipo+IP", -np.inf, 25), ("25–40%", 25, 40),
           ("40–50%", 40, 50), ("IP >50% equipo+IP", 50, np.inf)]


def bucket_of(ip_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= ip_pct < hi or (hi == np.inf
                                 and ip_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part: float, total: float) -> float:
    """Cuota nominal interna o del PIB (%)."""
    return round(part / total * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    equip = quarterly(fred["Y033RC1Q027SBEA"])
    ip = quarterly(fred["Y001RC1Q027SBEA"])
    struct = quarterly(fred["B009RC1Q027SBEA"])
    pnfi = quarterly(fred["PNFI"])
    gdp = quarterly(fred["GDP"])
    gdpc1 = quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    common = pd.DataFrame({"equip": equip, "ip": ip,
                           "struct": struct, "pnfi": pnfi,
                           "gdp": gdp}).dropna()
    common["equip_ip"] = common["equip"] + common["ip"]
    for c in ("equip", "ip", "struct"):
        common[c + "_pnfi"] = common[c] / common["pnfi"] * 100
        common[c + "_gdp"] = common[c] / common["gdp"] * 100
    common["ip_equipip"] = common["ip"] / common["equip_ip"] * 100
    common["equip_equipip"] = (common["equip"]
                               / common["equip_ip"] * 100)
    common["ratio_ip_equip"] = common["ip"] / common["equip"]
    # primer trimestre con IP > equipo y cruce sostenido (4t seguidos)
    above = common["ip"] > common["equip"]
    first_above = above[above].index[0] if above.any() else None
    sustained = above.rolling(4).sum() >= 4
    first_sustained = (sustained[sustained].index[0]
                       if sustained.any() else None)

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": common["ip_equipip"].shift(1),
                       "gdp": gdp_fwd4, "spy": spy_fwd4,
                       "rec": rec_fwd4}).dropna(subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "ip_median_pct": round(float(seg["x"].median()), 2),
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
        seg = common[lo:hi]
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "equip_pnfi_median_pct": round(float(seg["equip_pnfi"].median()), 2),
            "ip_pnfi_median_pct": round(float(seg["ip_pnfi"].median()), 2),
            "struct_pnfi_median_pct": round(float(seg["struct_pnfi"].median()), 2),
            "ip_equipip_median_pct": round(float(seg["ip_equipip"].median()), 2),
            "ratio_median": round(float(seg["ratio_ip_equip"].median()), 3)})

    last = common.index[-1]
    yoy = lambda s: round(float((s.loc[last] / s.shift(4).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last.date()),
        "equip_bn": round(float(common.loc[last, "equip"]), 1),
        "ip_bn": round(float(common.loc[last, "ip"]), 1),
        "struct_bn": round(float(common.loc[last, "struct"]), 1),
        "pnfi_bn": round(float(common.loc[last, "pnfi"]), 1),
        "equip_pnfi_pct": share_pct(float(common.loc[last, "equip"]),
                                    float(common.loc[last, "pnfi"])),
        "ip_pnfi_pct": share_pct(float(common.loc[last, "ip"]),
                                 float(common.loc[last, "pnfi"])),
        "struct_pnfi_pct": share_pct(float(common.loc[last, "struct"]),
                                     float(common.loc[last, "pnfi"])),
        "ip_equipip_pct": round(float(common.loc[last, "ip_equipip"]), 2),
        "equip_equipip_pct": round(float(common.loc[last, "equip_equipip"]), 2),
        "ratio_ip_equip": round(float(common.loc[last, "ratio_ip_equip"]), 3),
        "equip_gdp_pct": share_pct(float(common.loc[last, "equip"]),
                                   float(common.loc[last, "gdp"])),
        "ip_gdp_pct": share_pct(float(common.loc[last, "ip"]),
                                float(common.loc[last, "gdp"])),
        "ip_percentile": pctile(common["ip_equipip"],
                                float(common.loc[last, "ip_equipip"])),
        "equip_yoy_pct": yoy(common["equip"]),
        "ip_yoy_pct": yoy(common["ip"]),
        "struct_yoy_pct": yoy(common["struct"]),
        "pnfi_yoy_pct": yoy(common["pnfi"]),
        "ip_max_pct": round(float(common["ip_equipip"].max()), 2),
        "ip_max_date": str(common["ip_equipip"].idxmax().date()),
        "ip_min_pct": round(float(common["ip_equipip"].min()), 2),
        "ip_min_date": str(common["ip_equipip"].idxmin().date()),
        "first_ip_above_equip": (str(first_above.date())
                                 if first_above is not None else None),
        "first_sustained_cross": (str(first_sustained.date())
                                  if first_sustained is not None else None),
        "quarters": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "ip_equipip"])),
    }
    grid = []
    for v in (15.0, 25.0, 35.0, 45.0, 50.0, 55.0, 60.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"ip_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["equip_pnfi", "ip_pnfi", "struct_pnfi",
                    "ip_equipip"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "Y033RC1Q027SBEA, Y001RC1Q027SBEA, "
                           "B009RC1Q027SBEA, PNFI, GDP, GDPC1, "
                           "USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "composición interna nominal de PNFI "
                         "y de equipo+IP (precio incluido); "
                         "cuotas del PIB ya en CXXV, aquí solo "
                         "contexto; buckets rezago 1 trimestre, "
                         "forward solapado, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "equip": col("equip_pnfi"),
                   "ip": col("ip_pnfi"),
                   "struct": col("struct_pnfi"),
                   "ip_equipip": col("ip_equipip")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred36(["Y033RC1Q027SBEA", "Y001RC1Q027SBEA",
                        "B009RC1Q027SBEA", "PNFI", "GDP",
                        "GDPC1", "USREC"], refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave36.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "equipip_summary.json", out)
    write_js(ROOT / "docs" / "equipip-data.js", "EQUIPIP_DATA", out)
    c = out["current"]
    print(f"Equipo/IP al {c['asof']}: equipo {c['equip_pnfi_pct']}% "
          f"de PNFI, IP {c['ip_pnfi_pct']}%, estructuras "
          f"{c['struct_pnfi_pct']}%; IP {c['ip_equipip_pct']}% de "
          f"equipo+IP (ratio {c['ratio_ip_equip']}x, p"
          f"{c['ip_percentile']}); i.a. equipo {c['equip_yoy_pct']}% "
          f"IP {c['ip_yoy_pct']}%; forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
