#!/usr/bin/env python3
"""CLXXXXV. PCE sin fines de lucro (NPISH) por dentro.

FRED serie a serie nominal ANUAL NSA (miles M):
DNPIRC1A027NBEA consumo final de instituciones sin
fines de lucro que sirven a hogares (NPISH) 1929→2025,
DNPERC1A027NBEA producción bruta y DNPSRC1A027NBEA
ingresos por ventas de bienes y servicios, detalle
anual 1959→2025 (identidad bruta − ingresos = final).
Verificado serie a serie 2026-12-13: el detalle
trimestral SÍ existe en FRED (sufijo RC1Q027SBEA,
1959→2026T3); aquí se usa el anual para la identidad y
la cuota larga, declarado, y se publica el último
trimestral como referencia. PCE/PCES mensuales
promediados al año como denominadores (declarado, desde
1959). Composición PCE en CLI y servicios en CLV: aquí
dentro de NPISH. Buckets de cuota final/PCE (rezago
1 año) -> SPY +1 año y recesión en el año siguiente.
Uso: macro/pce_nonprofit_detail.py [--refresh]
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
from common.fred_wave45 import load_fred45, SOURCE as FRED_SOURCE

BUCKETS = [("NPISH <1,8% PCE", -np.inf, 1.8),
           ("1,8–2,2%", 1.8, 2.2), ("2,2–2,7%", 2.2, 2.7),
           ("NPISH >2,7% PCE", 2.7, np.inf)]


def bucket_of(final_pce_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= final_pce_pct < hi or (hi == np.inf
                                        and final_pce_pct >= lo):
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
    final = annual(fred["DNPIRC1A027NBEA"])
    gross = annual(fred["DNPERC1A027NBEA"])
    receipts = annual(fred["DNPSRC1A027NBEA"])
    q_final = fred["DNPIRC1Q027SBEA"].dropna()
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

    common = pd.DataFrame({"final": final, "gross": gross,
                           "receipts": receipts}).dropna()
    common["identity_resid"] = (common["gross"]
                                - common["receipts"]
                                - common["final"])
    common["receipts_gross"] = (common["receipts"]
                                / common["gross"] * 100)
    common["final_gross"] = (common["final"]
                             / common["gross"] * 100)
    common["ratio_gross_final"] = common["gross"] / common["final"]
    common["final_pce"] = (common["final"]
                           / pce_y.reindex(common.index) * 100)
    common["final_serv"] = (common["final"]
                            / serv_y.reindex(common.index) * 100)
    common["gross_pce"] = (common["gross"]
                           / pce_y.reindex(common.index) * 100)

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["final_pce"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "final_pce_median_pct": (round(float(seg["x"].median()), 2)
                                     if len(seg) else None),
            "spy_years": int(seg["spy"].notna().sum()),
            "spy_fwd1_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": (round(float(seg["rec"].mean()) * 100, 1)
                                    if len(seg) else None)})

    eras = []
    for lo, hi, label in [(1959, 1989, "1959–1989"),
                          (1990, 2019, "1990–2019"),
                          (2020, None, "2020–corte")]:
        seg = common.loc[lo:hi]
        eras.append({
            "era": label, "years": int(len(seg)),
            "final_pce_median_pct": round(float(seg["final_pce"].median()), 2),
            "final_serv_median_pct": round(float(seg["final_serv"].median()), 2),
            "receipts_gross_median_pct": round(
                float(seg["receipts_gross"].median()), 2),
            "final_gross_median_pct": round(
                float(seg["final_gross"].median()), 2),
            "gross_pce_median_pct": round(float(seg["gross_pce"].median()), 2),
            "ratio_median": round(float(seg["ratio_gross_final"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "final_bn": round(float(common.loc[last, "final"]), 1),
        "gross_bn": round(float(common.loc[last, "gross"]), 1),
        "receipts_bn": round(float(common.loc[last, "receipts"]), 1),
        "receipts_gross_pct": share_pct(
            float(common.loc[last, "receipts"]),
            float(common.loc[last, "gross"])),
        "final_gross_pct": share_pct(float(common.loc[last, "final"]),
                                     float(common.loc[last, "gross"])),
        "ratio_gross_final": round(
            float(common.loc[last, "ratio_gross_final"]), 3),
        "final_pce_pct": round(float(common.loc[last, "final_pce"]), 2),
        "final_serv_pct": round(float(common.loc[last, "final_serv"]), 2),
        "gross_pce_pct": round(float(common.loc[last, "gross_pce"]), 2),
        "final_pce_percentile": pctile(
            common["final_pce"], float(common.loc[last, "final_pce"])),
        "final_pce_max_pct": round(float(common["final_pce"].max()), 2),
        "final_pce_max_year": int(common["final_pce"].idxmax()),
        "final_pce_min_pct": round(float(common["final_pce"].min()), 2),
        "final_pce_min_year": int(common["final_pce"].idxmin()),
        "identity_resid_max_bn": round(
            float(common["identity_resid"].abs().max()), 3),
        "final_yoy_pct": yoy(common["final"]),
        "gross_yoy_pct": yoy(common["gross"]),
        "receipts_yoy_pct": yoy(common["receipts"]),
        "final_1929_bn": round(float(final.loc[1929]), 3),
        "q_asof": str(q_final.index[-1].date()),
        "q_final_bn_saar": round(float(q_final.iloc[-1]), 1),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "final_pce"])),
    }
    grid = []
    for v in (1.5, 1.8, 2.0, 2.4, 2.7, 3.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"final_pce_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["final_pce", "final_serv",
                    "receipts_gross", "final_gross"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DNPIRC1A027NBEA, DNPERC1A027NBEA, "
                           "DNPSRC1A027NBEA anual; "
                           "DNPIRC1Q027SBEA trimestral de "
                           "referencia; PCE, PCES, USREC; "
                           "SPY anual",
                 "cutoff": cur["asof"],
                 "note": "NPISH nominal ANUAL (precio incluido), "
                         "detalle 1959-2025 e identidad bruta "
                         "menos ingresos = final; el detalle "
                         "trimestral SÍ existe en FRED "
                         "(1959-2026T3), anual usado para "
                         "identidad y cuota larga, declarado; "
                         "denominadores PCE/PCES mensuales "
                         "promediados al año; buckets rezago "
                         "1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "finalpce": col("final_pce"),
                   "finalserv": col("final_serv"),
                   "receiptsgross": col("receipts_gross"),
                   "finalgross": col("final_gross")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred45(["DNPIRC1A027NBEA", "DNPERC1A027NBEA",
                        "DNPSRC1A027NBEA", "DNPIRC1Q027SBEA",
                        "PCE", "PCES", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave45.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pcenonprofit_summary.json", out)
    write_js(ROOT / "docs" / "pcenonprofit-data.js",
             "PCENONPROFIT_DATA", out)
    c = out["current"]
    print(f"NPISH PCE anual {c['asof']}: final {c['final_bn']} miles M "
          f"({c['final_pce_pct']}% PCE, p{c['final_pce_percentile']}), "
          f"bruta {c['gross_bn']} e ingresos {c['receipts_bn']} "
          f"({c['receipts_gross_pct']}% de la bruta); "
          f"trimestral {c['q_asof']} {c['q_final_bn_saar']} SAAR; "
          f"corr SPY +1a {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
