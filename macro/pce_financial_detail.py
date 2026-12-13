#!/usr/bin/env python3
"""CLXXXVII. Finanzas PCE por dentro: seguros contra el resto.

FRED serie a serie nominal ANUAL NSA (miles M):
DIFSRC1A027NBEA servicios financieros y seguros total,
DINSRC1A027NBEA seguros, DIMPRC1A027NBEA servicios
financieros prestados sin pago (imputados: instituciones
de depósito, sociedades de inversión reguladas y fondos
de pensiones) y DOFIRC1A027NBEA cargos, comisiones y
honorarios, desde 1929 hasta 2025; identidad total =
seguros + imputados + cargos (residuo máximo 0,001
miles M). PCE/PCES mensuales promediados al año como
denominadores (declarado, desde 1959). Pivote declarado:
el detalle trimestral no existe en FRED (DINS/DIMP/DOFI
trimestrales muertos verificados serie a serie
2026-12-13); el total financiero trimestral ya está en
CLV como cuota del PCE y la composición PCE en CLI:
aquí dentro de finanzas, anual. El subcomponente puro
de depósito no se finge: DIMP es imputado/depositario
y otros sin pago. Buckets de cuota de seguros en el
total (rezago 1 año) -> SPY +1 año y recesión en el
año siguiente.
Uso: macro/pce_financial_detail.py [--refresh]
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
from common.fred_wave43 import load_fred43, SOURCE as FRED_SOURCE

BUCKETS = [("Seguros <38% finanzas", -np.inf, 38),
           ("38–45%", 38, 45), ("45–55%", 45, 55),
           ("Seguros >55% finanzas", 55, np.inf)]


def bucket_of(ins_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= ins_pct < hi or (hi == np.inf
                                  and ins_pct >= lo):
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
    fin = annual(fred["DIFSRC1A027NBEA"])
    ins = annual(fred["DINSRC1A027NBEA"])
    imp = annual(fred["DIMPRC1A027NBEA"])
    chg = annual(fred["DOFIRC1A027NBEA"])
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

    common = pd.DataFrame({"fin": fin, "ins": ins,
                           "imp": imp, "chg": chg}).dropna()
    common["other"] = common["imp"] + common["chg"]
    common["identity_resid"] = (common["fin"] - common["ins"]
                                - common["imp"] - common["chg"])
    for c in ("ins", "imp", "chg", "other"):
        common[c + "_fin"] = common[c] / common["fin"] * 100
    common["ratio_ins_other"] = common["ins"] / common["other"]
    common["fin_pce"] = (common["fin"]
                         / pce_y.reindex(common.index) * 100)
    common["ins_pce"] = (common["ins"]
                         / pce_y.reindex(common.index) * 100)
    common["other_pce"] = (common["other"]
                           / pce_y.reindex(common.index) * 100)
    common["fin_serv"] = (common["fin"]
                          / serv_y.reindex(common.index) * 100)

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["ins_fin"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "ins_median_pct": (round(float(seg["x"].median()), 2)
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
            "ins_median_pct": round(float(seg["ins_fin"].median()), 2),
            "imp_median_pct": round(float(seg["imp_fin"].median()), 2),
            "chg_median_pct": round(float(seg["chg_fin"].median()), 2),
            "other_median_pct": round(float(seg["other_fin"].median()), 2),
            "fin_pce_median_pct": (round(
                float(seg["fin_pce"].median()), 2)
                if seg["fin_pce"].notna().any() else None),
            "ratio_median": round(float(seg["ratio_ins_other"].median()), 3)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "fin_bn": round(float(common.loc[last, "fin"]), 1),
        "ins_bn": round(float(common.loc[last, "ins"]), 1),
        "imp_bn": round(float(common.loc[last, "imp"]), 1),
        "chg_bn": round(float(common.loc[last, "chg"]), 1),
        "other_bn": round(float(common.loc[last, "other"]), 1),
        "ins_fin_pct": share_pct(float(common.loc[last, "ins"]),
                                 float(common.loc[last, "fin"])),
        "imp_fin_pct": share_pct(float(common.loc[last, "imp"]),
                                 float(common.loc[last, "fin"])),
        "chg_fin_pct": share_pct(float(common.loc[last, "chg"]),
                                 float(common.loc[last, "fin"])),
        "other_fin_pct": round(float(common.loc[last, "other_fin"]), 2),
        "ratio_ins_other": round(
            float(common.loc[last, "ratio_ins_other"]), 3),
        "ins_percentile": pctile(common["ins_fin"],
                                 float(common.loc[last, "ins_fin"])),
        "ins_max_pct": round(float(common["ins_fin"].max()), 2),
        "ins_max_year": int(common["ins_fin"].idxmax()),
        "ins_min_pct": round(float(common["ins_fin"].min()), 2),
        "ins_min_year": int(common["ins_fin"].idxmin()),
        "fin_pce_pct": round(float(common.loc[last, "fin_pce"]), 2),
        "ins_pce_pct": round(float(common.loc[last, "ins_pce"]), 2),
        "other_pce_pct": round(float(common.loc[last, "other_pce"]), 2),
        "fin_serv_pct": round(float(common.loc[last, "fin_serv"]), 2),
        "identity_resid_max_bn": round(
            float(common["identity_resid"].abs().max()), 3),
        "fin_yoy_pct": yoy(common["fin"]),
        "ins_yoy_pct": yoy(common["ins"]),
        "imp_yoy_pct": yoy(common["imp"]),
        "chg_yoy_pct": yoy(common["chg"]),
        "years": int(len(df)),
        "corr_ins_other": round(float(common["ins_fin"].corr(
            common["other_fin"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "ins_fin"])),
    }
    grid = []
    for v in (30.0, 38.0, 42.0, 48.0, 55.0, 65.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"ins_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["ins_fin", "imp_fin", "chg_fin"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DIFSRC1A027NBEA, DINSRC1A027NBEA, "
                           "DIMPRC1A027NBEA, DOFIRC1A027NBEA "
                           "anual; PCE, PCES, USREC; "
                           "SPY anual",
                 "cutoff": cur["asof"],
                 "note": "detalle finanzas PCE nominal ANUAL "
                         "(precio incluido); pivote "
                         "declarado: detalle trimestral "
                         "DINS/DIMP/DOFI inexistente en "
                         "FRED, total trimestral ya en CLV; "
                         "denominadores PCE/PCES mensuales "
                         "promediados al año; DIMP es "
                         "imputado/depositario y otros sin "
                         "pago, no depósito puro; buckets "
                         "rezago 1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "ins": col("ins_fin"),
                   "imp": col("imp_fin"),
                   "chg": col("chg_fin")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred43(["DIFSRC1A027NBEA", "DINSRC1A027NBEA",
                        "DIMPRC1A027NBEA", "DOFIRC1A027NBEA",
                        "PCE", "PCES", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave43.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pcefin_summary.json", out)
    write_js(ROOT / "docs" / "pcefin-data.js",
             "PCEFIN_DATA", out)
    c = out["current"]
    print(f"Finanzas PCE anual {c['asof']}: seguros "
          f"{c['ins_fin_pct']}% del total (ratio "
          f"{c['ratio_ins_other']}x sobre el resto, "
          f"p{c['ins_percentile']}) vs imputados "
          f"{c['imp_fin_pct']}% y cargos {c['chg_fin_pct']}%; "
          f"total {c['fin_pce_pct']}% del PCE; i.a. seguros "
          f"{c['ins_yoy_pct']}% imputados {c['imp_yoy_pct']}% "
          f"cargos {c['chg_yoy_pct']}%; forward SPY "
          f"{c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
