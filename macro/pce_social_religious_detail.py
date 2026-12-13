#!/usr/bin/env python3
"""CLXXXXIX. PCE social y religioso: el agregado y su detalle NPISH.

FRED serie a serie nominal ANUAL NSA (miles M):
DSOCRC1A027NBEA servicios sociales y actividades
religiosas PCE 1929→2025 dentro de otros servicios
DOTSRC1A027NBEA. Pivote verificado 2026-12-13: el
detalle trimestral DSOC no existe en FRED (muerto) y
el reparto religioso contra bienestar tampoco es
serie PCE en FRED; solo vive el agregado. El detalle
que sí existe es el NPISH por tipo de organización,
anual 1959→2025: religiosas bruta DREORC1A027NBEA e
ingresos DRELRC1A027NBEA, servicios sociales bruta
DSSGRC1A027NBEA e ingresos DSSRRC1A027NBEA, con
final = bruta − ingresos calculado. Ojo: DSOC
clasifica el gasto de los hogares por producto y el
NPISH clasifica instituciones; son universos
distintos y no se suman entre sí (declarado). Otros
servicios ya salió en CLXXXXI con este rubro dentro
del residuo calculado y NPISH total en CLXXXXV: aquí
el rubro directo y su detalle NPISH. PCE/PCES
mensuales promediados al año como denominadores.
Buckets de cuota DSOC en otros servicios (rezago
1 año) -> SPY +1 año y recesión al año siguiente.
Uso: macro/pce_social_religious_detail.py [--refresh]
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
from common.fred_wave46 import load_fred46, SOURCE as FRED_SOURCE

BUCKETS = [("Social/relig. <15% otros serv.", -np.inf, 15),
           ("15–20%", 15, 20), ("20–25%", 20, 25),
           ("Social/relig. >25% otros serv.", 25, np.inf)]


def bucket_of(soc_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= soc_pct < hi or (hi == np.inf
                                  and soc_pct >= lo):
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
    soc = annual(fred["DSOCRC1A027NBEA"])
    other = annual(fred["DOTSRC1A027NBEA"])
    rel_gross = annual(fred["DREORC1A027NBEA"])
    rel_rec = annual(fred["DRELRC1A027NBEA"])
    ss_gross = annual(fred["DSSGRC1A027NBEA"])
    ss_rec = annual(fred["DSSRRC1A027NBEA"])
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

    common = pd.DataFrame({"soc": soc, "other": other}).dropna()
    common["soc_other"] = common["soc"] / common["other"] * 100
    common["soc_pce"] = (common["soc"]
                         / pce_y.reindex(common.index) * 100)
    common["soc_serv"] = (common["soc"]
                          / serv_y.reindex(common.index) * 100)
    # Detalle NPISH por tipo (1959→): final = bruta − ingresos.
    npish = pd.DataFrame({"rel_gross": rel_gross,
                          "rel_rec": rel_rec,
                          "ss_gross": ss_gross,
                          "ss_rec": ss_rec}).dropna()
    npish["rel_final"] = npish["rel_gross"] - npish["rel_rec"]
    npish["ss_final"] = npish["ss_gross"] - npish["ss_rec"]
    npish["pair_final"] = npish["rel_final"] + npish["ss_final"]
    npish["rel_pair"] = npish["rel_final"] / npish["pair_final"] * 100
    npish["ss_pair"] = npish["ss_final"] / npish["pair_final"] * 100
    npish["rel_rec_gross"] = (npish["rel_rec"]
                              / npish["rel_gross"] * 100)
    npish["ss_rec_gross"] = npish["ss_rec"] / npish["ss_gross"] * 100
    common = common.join(npish[["rel_pair", "ss_pair",
                                "rel_rec_gross", "ss_rec_gross"]],
                         how="left")

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["soc_other"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "soc_median_pct": (round(float(seg["x"].median()), 2)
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
            "soc_other_median_pct": round(float(seg["soc_other"].median()), 2),
            "soc_pce_median_pct": (round(float(seg["soc_pce"].median()), 2)
                                   if seg["soc_pce"].notna().any() else None),
            "rel_pair_median_pct": (round(float(seg["rel_pair"].median()), 2)
                                    if seg["rel_pair"].notna().any() else None),
            "ss_pair_median_pct": (round(float(seg["ss_pair"].median()), 2)
                                   if seg["ss_pair"].notna().any() else None),
            "rel_rec_gross_median_pct": (
                round(float(seg["rel_rec_gross"].median()), 2)
                if seg["rel_rec_gross"].notna().any() else None),
            "ss_rec_gross_median_pct": (
                round(float(seg["ss_rec_gross"].median()), 2)
                if seg["ss_rec_gross"].notna().any() else None)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last),
        "soc_bn": round(float(common.loc[last, "soc"]), 1),
        "other_bn": round(float(common.loc[last, "other"]), 1),
        "soc_other_pct": share_pct(float(common.loc[last, "soc"]),
                                   float(common.loc[last, "other"])),
        "soc_pce_pct": round(float(common.loc[last, "soc_pce"]), 2),
        "soc_serv_pct": round(float(common.loc[last, "soc_serv"]), 2),
        "soc_percentile": pctile(common["soc_other"],
                                 float(common.loc[last, "soc_other"])),
        "soc_max_pct": round(float(common["soc_other"].max()), 2),
        "soc_max_year": int(common["soc_other"].idxmax()),
        "soc_min_pct": round(float(common["soc_other"].min()), 2),
        "soc_min_year": int(common["soc_other"].idxmin()),
        "soc_yoy_pct": yoy(common["soc"]),
        "other_yoy_pct": yoy(common["other"]),
        "rel_gross_bn": round(float(npish.loc[last, "rel_gross"]), 1),
        "rel_rec_bn": round(float(npish.loc[last, "rel_rec"]), 1),
        "rel_final_bn": round(float(npish.loc[last, "rel_final"]), 1),
        "ss_gross_bn": round(float(npish.loc[last, "ss_gross"]), 1),
        "ss_rec_bn": round(float(npish.loc[last, "ss_rec"]), 1),
        "ss_final_bn": round(float(npish.loc[last, "ss_final"]), 1),
        "rel_pair_pct": round(float(npish.loc[last, "rel_pair"]), 2),
        "ss_pair_pct": round(float(npish.loc[last, "ss_pair"]), 2),
        "rel_rec_gross_pct": round(float(npish.loc[last, "rel_rec_gross"]), 2),
        "ss_rec_gross_pct": round(float(npish.loc[last, "ss_rec_gross"]), 2),
        "rel_final_yoy_pct": yoy(npish["rel_final"]),
        "ss_final_yoy_pct": yoy(npish["ss_final"]),
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "soc_other"])),
    }
    grid = []
    for v in (10.0, 15.0, 18.0, 20.0, 22.0, 28.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"soc_share_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["soc_other", "soc_pce", "rel_pair", "ss_pair"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DSOCRC1A027NBEA, DOTSRC1A027NBEA, "
                           "DREORC1A027NBEA, DRELRC1A027NBEA, "
                           "DSSGRC1A027NBEA, DSSRRC1A027NBEA "
                           "anual; PCE, PCES, USREC; SPY anual",
                 "cutoff": cur["asof"],
                 "note": "PCE social/religioso nominal ANUAL "
                         "(precio incluido); pivote declarado: "
                         "detalle trimestral DSOC inexistente en "
                         "FRED y reparto religioso/bienestar no "
                         "es serie PCE en FRED, solo agregado; "
                         "detalle NPISH por tipo desde 1959 con "
                         "final calculado, clasificación distinta "
                         "de DSOC y no sumable; otros servicios "
                         "en CLXXXXI y NPISH total en CLXXXXV; "
                         "denominadores PCE/PCES mensuales "
                         "promediados al año; buckets rezago "
                         "1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "socother": col("soc_other"),
                   "socpce": col("soc_pce"),
                   "relpair": col("rel_pair"),
                   "sspair": col("ss_pair")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred46(["DSOCRC1A027NBEA", "DOTSRC1A027NBEA",
                        "DREORC1A027NBEA", "DRELRC1A027NBEA",
                        "DSSGRC1A027NBEA", "DSSRRC1A027NBEA",
                        "PCE", "PCES", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave46.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pcesocrel_summary.json", out)
    write_js(ROOT / "docs" / "pcesocrel-data.js",
             "PCESOCREL_DATA", out)
    c = out["current"]
    print(f"PCE social/religioso anual {c['asof']}: "
          f"{c['soc_bn']} miles M, {c['soc_other_pct']}% de otros "
          f"servicios (p{c['soc_percentile']}), {c['soc_pce_pct']}% "
          f"del PCE; NPISH final religioso {c['rel_final_bn']} "
          f"({c['rel_pair_pct']}% del par) contra servicios "
          f"sociales {c['ss_final_bn']} ({c['ss_pair_pct']}%); "
          f"ingresos/bruta {c['rel_rec_gross_pct']}% contra "
          f"{c['ss_rec_gross_pct']}%; forward SPY "
          f"{c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
