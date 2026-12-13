#!/usr/bin/env python3
"""CLI. Composición del PCE: duraderos, no duraderos y servicios.

FRED serie a serie mensual SAAR nominal (miles M): PCE total,
PCEDG duraderos, PCEND no duraderos, PCES servicios, desde
1959, más USREC y SPY mensual. Duraderos solos ya en CXV y
ventas/control en LXXXIX; aquí las tres cuotas nominales que
suman el consumo (precio incluido: no es volumen real).
Buckets de cuota de servicios (rezago 1 mes) -> SPY +12m y
recesión en 12m (solapado).
Uso: macro/pce_composition.py [--refresh]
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
from common.fred_wave34 import load_fred34, SOURCE as FRED_SOURCE

BUCKETS = [("Servicios <60% PCE", -np.inf, 60), ("60–65%", 60, 65),
           ("65–68%", 65, 68), ("Servicios >68% PCE", 68, np.inf)]


def bucket_of(services_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= services_pct < hi or (hi == np.inf
                                       and services_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part: float, total: float) -> float:
    """Cuota nominal de un componente en el PCE (%)."""
    return round(part / total * 100, 2)


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    total = monthly(fred["PCE"])
    dur = monthly(fred["PCEDG"])
    nondur = monthly(fred["PCEND"])
    serv = monthly(fred["PCES"])
    usrec = monthly(fred["USREC"])
    spy_m = prices["SPY"].dropna().resample("ME").last().dropna()
    spy_m = spy_m[spy_m.index <= "2026-11-30"]

    common = pd.DataFrame({"total": total, "dur": dur,
                           "nondur": nondur, "serv": serv}).dropna()
    for c in ("dur", "nondur", "serv"):
        common[c + "_share"] = common[c] / common["total"] * 100
    common["goods_share"] = common["dur_share"] + common["nondur_share"]
    identity_err = (common["dur"] + common["nondur"] + common["serv"]
                    - common["total"]).abs() / common["total"] * 100

    spy_fwd12 = (spy_m.shift(-12) / spy_m - 1) * 100
    rec_fwd12 = usrec.shift(-1).rolling(12).max().shift(-11)
    df = pd.DataFrame({"x": common["serv_share"].shift(1),
                       "spy": spy_fwd12, "rec": rec_fwd12}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "services_median_pct": round(float(seg["x"].median()), 2),
            "spy_months": int(seg["spy"].notna().sum()),
            "spy_fwd12_median_pct": (round(float(seg["spy"].median()), 2)
                                     if seg["spy"].notna().any() else None),
            "recession_share_pct": round(float(seg["rec"].mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("1959-01-01", "1969-12-31", "1959–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2019-12-31", "1990–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = common[lo:hi]
        eras.append({
            "era": label, "months": int(len(seg)),
            "dur_median_pct": round(float(seg["dur_share"].median()), 2),
            "nondur_median_pct": round(float(seg["nondur_share"].median()), 2),
            "serv_median_pct": round(float(seg["serv_share"].median()), 2),
            "goods_median_pct": round(float(seg["goods_share"].median()), 2)})

    last = common.index[-1]
    yoy = lambda s: round(float((s.loc[last] / s.shift(12).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last.date()),
        "total_bn": round(float(common.loc[last, "total"]), 1),
        "dur_share_pct": share_pct(float(common.loc[last, "dur"]),
                                   float(common.loc[last, "total"])),
        "nondur_share_pct": share_pct(float(common.loc[last, "nondur"]),
                                      float(common.loc[last, "total"])),
        "serv_share_pct": share_pct(float(common.loc[last, "serv"]),
                                    float(common.loc[last, "total"])),
        "goods_share_pct": round(float(common.loc[last, "goods_share"]), 2),
        "serv_percentile": pctile(common["serv_share"],
                                  float(common.loc[last, "serv_share"])),
        "dur_percentile": pctile(common["dur_share"],
                                 float(common.loc[last, "dur_share"])),
        "nondur_percentile": pctile(common["nondur_share"],
                                    float(common.loc[last, "nondur_share"])),
        "total_yoy_pct": yoy(common["total"]),
        "dur_yoy_pct": yoy(common["dur"]),
        "nondur_yoy_pct": yoy(common["nondur"]),
        "serv_yoy_pct": yoy(common["serv"]),
        "serv_max_pct": round(float(common["serv_share"].max()), 2),
        "serv_max_date": str(common["serv_share"].idxmax().date()),
        "serv_min_pct": round(float(common["serv_share"].min()), 2),
        "serv_min_date": str(common["serv_share"].idxmin().date()),
        "dur_max_pct": round(float(common["dur_share"].max()), 2),
        "dur_max_date": str(common["dur_share"].idxmax().date()),
        "nondur_max_pct": round(float(common["nondur_share"].max()), 2),
        "nondur_max_date": str(common["nondur_share"].idxmax().date()),
        "identity_max_err_pct": round(float(identity_err.max()), 4),
        "months": int(len(df)),
        "corr_serv_goods": round(float(common["serv_share"].corr(
            common["goods_share"])), 3),
        "corr_dur_nondur": round(float(common["dur_share"].corr(
            common["nondur_share"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_months": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "serv_share"])),
    }
    grid = []
    for v in (55.0, 60.0, 62.5, 65.0, 66.5, 68.0, 70.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"services_share_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "spy_fwd12_median_pct": b["spy_fwd12_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["dur_share", "nondur_share", "serv_share",
                    "goods_share"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "PCE, PCEDG, PCEND, PCES, USREC; SPY mensual",
                 "cutoff": cur["asof"],
                 "note": "cuotas nominales del PCE (precio incluido, "
                         "no volumen); duraderos ya en CXV, "
                         "ventas/control en LXXXIX; buckets cuota "
                         "servicios rezagada 1 mes, forward solapado, "
                         "SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "dur": col("dur_share"), "nondur": col("nondur_share"),
                   "serv": col("serv_share"), "goods": col("goods_share")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred34(["PCE", "PCEDG", "PCEND", "PCES", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave34.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pcecomp_summary.json", out)
    write_js(ROOT / "docs" / "pcecomp-data.js", "PCECOMP_DATA", out)
    c = out["current"]
    print(f"PCE al {c['asof']}: duraderos {c['dur_share_pct']}% + "
          f"no duraderos {c['nondur_share_pct']}% + servicios "
          f"{c['serv_share_pct']}% (p{c['serv_percentile']}); "
          f"i.a. nominal total {c['total_yoy_pct']}% "
          f"serv {c['serv_yoy_pct']}%; forward SPY "
          f"{c['corr_forward_spy']}; buckets SPY+12m "
          f"{[b['spy_fwd12_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
