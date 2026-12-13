#!/usr/bin/env python3
"""CCVII. Comunicación PCE por dentro: internet ya pesa.

FRED serie a serie nominal ANUAL NSA (miles M):
DCOMRC1A027NBEA comunicación 1929→2025 dentro de
otros servicios DOTSRC1A027NBEA; detalle
DTCSRC1A027NBEA telecomunicación y DPSSRC1A027NBEA
postal y entrega 1929→2025, DINTRC1A027NBEA acceso
a internet desde 1987 (0,000 ese año: la BEA lo
contabiliza desde 1987; antes se trata como 0,
declarado), vivos verificados 2026-12-13 e identidad
telecom+postal+internet = comunicación verificada
2025. Pivote verificado 2026-12-13: el detalle
trimestral DTCS/DPSS/DINT/DCOM no existe en FRED
(devuelve HTML de error); anual declarado.
Comunicación ya salió en CLXXXXI como una cuota de
otros servicios: aquí dentro del rubro. PCE/PCES
mensuales promediados al año como denominadores.
Buckets de cuota de internet en comunicación
(rezago 1 año) -> SPY +1 año y recesión al año
siguiente.
Uso: macro/pce_communication_detail.py [--refresh]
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
from common.fred_wave48 import load_fred48, SOURCE as FRED_SOURCE

BUCKETS = [("Internet <10% comunicación", -np.inf, 10),
           ("10–25%", 10, 25), ("25–35%", 25, 35),
           ("Internet >35% comunicación", 35, np.inf)]


def bucket_of(internet_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= internet_pct < hi or (hi == np.inf
                                       and internet_pct >= lo):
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
    comm = annual(fred["DCOMRC1A027NBEA"])
    telecom = annual(fred["DTCSRC1A027NBEA"])
    postal = annual(fred["DPSSRC1A027NBEA"])
    internet = annual(fred["DINTRC1A027NBEA"])
    other = annual(fred["DOTSRC1A027NBEA"])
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

    common = pd.DataFrame({"comm": comm, "telecom": telecom,
                           "postal": postal,
                           "other": other}).dropna()
    # internet: la BEA lo contabiliza desde 1987 (0,000);
    # antes de 1987 vale 0, declarado, no imputado.
    common["internet"] = internet.reindex(common.index).fillna(0.0)
    common["resid"] = (common["comm"] - common["telecom"]
                       - common["postal"] - common["internet"])
    for c in ("telecom", "postal", "internet"):
        common[c + "_comm"] = common[c] / common["comm"] * 100
    common["comm_other"] = common["comm"] / common["other"] * 100
    common["comm_pce"] = (common["comm"]
                          / pce_y.reindex(common.index) * 100)
    common["internet_pce"] = (common["internet"]
                              / pce_y.reindex(common.index) * 100)
    common["ratio_telecom_internet"] = (common["telecom"]
                                        / common["internet"].replace(0, np.nan))

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["internet_comm"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "internet_median_pct": (round(float(seg["x"].median()), 2)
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
            "telecom_comm_median_pct": round(float(seg["telecom_comm"].median()), 2),
            "postal_comm_median_pct": round(float(seg["postal_comm"].median()), 2),
            "internet_comm_median_pct": round(float(seg["internet_comm"].median()), 2),
            "comm_other_median_pct": round(float(seg["comm_other"].median()), 2),
            "comm_pce_median_pct": (round(float(seg["comm_pce"].median()), 2)
                                    if seg["comm_pce"].notna().any() else None),
            # ratio solo con internet ya presente en la era
            # (antes de 1987 el denominador es ~0 y el ratio
            # no dice nada: None declarado)
            "ratio_median": (round(float(seg["ratio_telecom_internet"].median()), 3)
                             if seg["internet_comm"].median() > 1 else None)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "comm_bn": round(float(common.loc[last, "comm"]), 1),
        "telecom_bn": round(float(common.loc[last, "telecom"]), 1),
        "postal_bn": round(float(common.loc[last, "postal"]), 1),
        "internet_bn": round(float(common.loc[last, "internet"]), 1),
        "resid_bn": round(float(common.loc[last, "resid"]), 3),
        "other_bn": round(float(common.loc[last, "other"]), 1),
        "telecom_comm_pct": share_pct(float(common.loc[last, "telecom"]),
                                      float(common.loc[last, "comm"])),
        "postal_comm_pct": share_pct(float(common.loc[last, "postal"]),
                                     float(common.loc[last, "comm"])),
        "internet_comm_pct": share_pct(float(common.loc[last, "internet"]),
                                       float(common.loc[last, "comm"])),
        "comm_other_pct": round(float(common.loc[last, "comm_other"]), 2),
        "comm_pce_pct": round(float(common.loc[last, "comm_pce"]), 2),
        "internet_pce_pct": round(float(common.loc[last, "internet_pce"]), 2),
        "ratio_telecom_internet": round(
            float(common.loc[last, "ratio_telecom_internet"]), 3),
        "internet_percentile": pctile(common["internet_comm"],
                                      float(common.loc[last, "internet_comm"])),
        "internet_max_pct": round(float(common["internet_comm"].max()), 2),
        "internet_max_year": int(common["internet_comm"].idxmax()),
        "telecom_max_pct": round(float(common["telecom_comm"].max()), 2),
        "telecom_max_year": int(common["telecom_comm"].idxmax()),
        "comm_yoy_pct": yoy(common["comm"]),
        "telecom_yoy_pct": yoy(common["telecom"]),
        "postal_yoy_pct": yoy(common["postal"]),
        "internet_yoy_pct": yoy(common["internet"]),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "internet_comm"])),
    }
    grid = []
    for v in (0.0, 10.0, 17.0, 25.0, 30.0, 40.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"internet_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["telecom_comm", "postal_comm",
                    "internet_comm", "comm_other"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DCOMRC1A027NBEA, DTCSRC1A027NBEA, "
                           "DPSSRC1A027NBEA, DINTRC1A027NBEA, "
                           "DOTSRC1A027NBEA anual; PCE, PCES, "
                           "USREC; SPY anual",
                 "cutoff": cur["asof"],
                 "note": "comunicación PCE nominal ANUAL "
                         "(precio incluido); pivote declarado: "
                         "detalle trimestral DTCS/DPSS/DINT/DCOM "
                         "inexistente en FRED, anual desde "
                         "1929; internet contabilizado por la "
                         "BEA desde 1987 (0 antes, declarado); "
                         "identidad telecom+postal+internet "
                         "= comunicación; comunicación en "
                         "CLXXXXI como cuota; denominadores "
                         "PCE/PCES mensuales promediados "
                         "al año; buckets rezago 1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "telecom": col("telecom_comm"),
                   "postal": col("postal_comm"),
                   "internet": col("internet_comm"),
                   "commother": col("comm_other")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred48(["DCOMRC1A027NBEA", "DTCSRC1A027NBEA",
                        "DPSSRC1A027NBEA", "DINTRC1A027NBEA",
                        "DOTSRC1A027NBEA", "PCE", "PCES", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave48.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pcecomm_summary.json", out)
    write_js(ROOT / "docs" / "pcecomm-data.js",
             "PCECOMM_DATA", out)
    c = out["current"]
    print(f"Comunicación PCE anual {c['asof']}: "
          f"{c['comm_bn']} miles M, telecom {c['telecom_comm_pct']}% "
          f"internet {c['internet_comm_pct']}% "
          f"(p{c['internet_percentile']}), postal "
          f"{c['postal_comm_pct']}%; {c['comm_other_pct']}% de "
          f"otros servicios y {c['comm_pce_pct']}% del PCE; "
          f"forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
