#!/usr/bin/env python3
"""CCXIX. Hospitales PCE: precio contra volumen.

FRED serie a serie ANUAL NSA: DHSPRC1A027NBEA hospitales
nominal (miles M, 1.612,004 en 2025), DHSPRA3A086NBEA
índice de cantidad (125,800; 2017=100) y
DHSPRG3A086NBEA índice de precios (125,297);
DHPNRC1A027NBEA hospitales+residencias nominal
(1.879,430) con cantidad/precio DHPNRA/DHPNRG,
DPHYRC1A027NBEA médicos nominal con DPHYRA/DPHYRG y
DHLCRC1A027NBEA salud PCE; PCE/PCES mensuales
promediados al año, 1929->2025, vivos verificados
2026-12-13. Hospitales contra médicos en nominal ya
salió en CLXXI y el seguro neto en CCXV: aquí se abre
el crecimiento nominal en precio y volumen (log:
nominal = precio x cantidad, con residuo de
encadenamiento declarado). Residencias = hospitales+
residencias menos hospitales (residuo nominal
calculado). El detalle trimestral no existe en FRED
(verificado en CLXXI): anual declarado. Buckets de
inflación hospitalaria i.a. (rezago 1 año) -> SPY +1
año y recesión al año siguiente.
Uso: macro/pce_hospitals_price_volume.py [--refresh]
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
from common.fred_wave51 import load_fred51, SOURCE as FRED_SOURCE

BUCKETS = [("Precio hosp. <2% i.a.", -np.inf, 2),
           ("2–4%", 2, 4), ("4–6%", 4, 6),
           ("Precio hosp. >6% i.a.", 6, np.inf)]


def bucket_of(price_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= price_pct < hi or (hi == np.inf
                                    and price_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part: float, total: float) -> float:
    """Cuota porcentual redondeada a 2 decimales."""
    return round(part / total * 100, 2)


def annual(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.year
    return s[~s.index.duplicated(keep="last")].sort_index()


def decomp(nominal: pd.Series, price: pd.Series,
           qty: pd.Series, y0: int, y1: int) -> dict:
    """Reparte el crecimiento nominal y0->y1 en precio y
    volumen con logaritmos; el residuo es encadenamiento."""
    ln_nom = float(np.log(nominal.loc[y1] / nominal.loc[y0]))
    ln_price = float(np.log(price.loc[y1] / price.loc[y0]))
    ln_qty = float(np.log(qty.loc[y1] / qty.loc[y0]))
    yrs = y1 - y0
    return {
        "from": y0, "to": y1,
        "nominal_multiple": round(float(np.exp(ln_nom)), 3),
        "price_multiple": round(float(np.exp(ln_price)), 3),
        "qty_multiple": round(float(np.exp(ln_qty)), 3),
        "nominal_cagr_pct": round((np.exp(ln_nom / yrs) - 1) * 100, 2),
        "price_cagr_pct": round((np.exp(ln_price / yrs) - 1) * 100, 2),
        "qty_cagr_pct": round((np.exp(ln_qty / yrs) - 1) * 100, 2),
        "price_share_log_pct": (round(ln_price / ln_nom * 100, 1)
                                if ln_nom else None),
        "qty_share_log_pct": (round(ln_qty / ln_nom * 100, 1)
                              if ln_nom else None),
    }


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    hosp = annual(fred["DHSPRC1A027NBEA"])
    hosp_q = annual(fred["DHSPRA3A086NBEA"])
    hosp_p = annual(fred["DHSPRG3A086NBEA"])
    hospnurs = annual(fred["DHPNRC1A027NBEA"])
    hospnurs_q = annual(fred["DHPNRA3A086NBEA"])
    hospnurs_p = annual(fred["DHPNRG3A086NBEA"])
    phys = annual(fred["DPHYRC1A027NBEA"])
    phys_q = annual(fred["DPHYRA3A086NBEA"])
    phys_p = annual(fred["DPHYRG3A086NBEA"])
    health = annual(fred["DHLCRC1A027NBEA"])
    pce_m = monthly(fred["PCE"])
    pce_y = pce_m.groupby(pce_m.index.year).mean()
    counts = pce_m.groupby(pce_m.index.year).count()
    pce_y = pce_y[counts.reindex(pce_y.index) >= 12]
    usrec = monthly(fred["USREC"])
    spy_y = prices["SPY"].dropna().resample("YE").last().dropna()
    spy_y.index = spy_y.index.year
    spy_y = spy_y[spy_y.index <= 2025]

    common = pd.DataFrame({
        "hosp": hosp, "hosp_q": hosp_q, "hosp_p": hosp_p,
        "hospnurs": hospnurs, "hospnurs_q": hospnurs_q,
        "hospnurs_p": hospnurs_p, "phys": phys,
        "phys_q": phys_q, "phys_p": phys_p,
        "health": health}).dropna()
    common["nursing"] = common["hospnurs"] - common["hosp"]
    common["hosp_health"] = common["hosp"] / common["health"] * 100
    common["nursing_hospnurs"] = (common["nursing"]
                                  / common["hospnurs"] * 100)
    common["hosp_pce"] = (common["hosp"]
                          / pce_y.reindex(common.index) * 100)
    for c in ("hosp", "hosp_p", "hosp_q", "phys_p", "phys_q",
              "nursing"):
        common[c + "_yoy"] = common[c].pct_change() * 100

    spy_fwd1 = (spy_y.shift(-1) / spy_y - 1) * 100
    rec_y = usrec.groupby(usrec.index.year).max()
    rec_fwd1 = rec_y.shift(-1)
    df = pd.DataFrame({"x": common["hosp_p_yoy"].shift(1),
                       "spy": spy_fwd1.reindex(common.index),
                       "rec": rec_fwd1.reindex(common.index)}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "years": int(len(seg)),
            "price_median_pct": (round(float(seg["x"].median()), 2)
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
            "hosp_yoy_median_pct": round(float(seg["hosp_yoy"].median()), 2),
            "price_yoy_median_pct": round(float(seg["hosp_p_yoy"].median()), 2),
            "qty_yoy_median_pct": round(float(seg["hosp_q_yoy"].median()), 2),
            "phys_price_yoy_median_pct": round(
                float(seg["phys_p_yoy"].median()), 2),
            "hosp_health_median_pct": round(
                float(seg["hosp_health"].median()), 2),
            "hosp_pce_median_pct": (round(float(seg["hosp_pce"].median()), 2)
                                    if seg["hosp_pce"].notna().any()
                                    else None)})

    last = int(common.index[-1])
    yoy = lambda s: round(float((s.loc[last] / s.shift(1).loc[last] - 1) * 100), 2)
    since = {str(y): decomp(common["hosp"], common["hosp_p"],
                            common["hosp_q"], y, last)
             for y in (1929, 1959, 2000, 2019)}
    phys_since = {str(y): decomp(common["phys"], common["phys_p"],
                                 common["phys_q"], y, last)
                  for y in (2000, 2019)}
    cur = {
        "asof": str(last),
        "hosp_bn": round(float(common.loc[last, "hosp"]), 1),
        "hospnurs_bn": round(float(common.loc[last, "hospnurs"]), 1),
        "nursing_bn": round(float(common.loc[last, "nursing"]), 1),
        "phys_bn": round(float(common.loc[last, "phys"]), 1),
        "health_bn": round(float(common.loc[last, "health"]), 1),
        "hosp_health_pct": round(float(common.loc[last, "hosp_health"]), 2),
        "nursing_hospnurs_pct": round(
            float(common.loc[last, "nursing_hospnurs"]), 2),
        "hosp_pce_pct": round(float(common.loc[last, "hosp_pce"]), 2),
        "price_index": round(float(common.loc[last, "hosp_p"]), 3),
        "qty_index": round(float(common.loc[last, "hosp_q"]), 3),
        "hosp_yoy_pct": yoy(common["hosp"]),
        "price_yoy_pct": yoy(common["hosp_p"]),
        "qty_yoy_pct": yoy(common["hosp_q"]),
        "nursing_yoy_pct": yoy(common["nursing"]),
        "phys_yoy_pct": yoy(common["phys"]),
        "phys_price_yoy_pct": yoy(common["phys_p"]),
        "phys_qty_yoy_pct": yoy(common["phys_q"]),
        "price_percentile": pctile(common["hosp_p_yoy"].dropna(),
                                   float(common.loc[last, "hosp_p_yoy"])),
        "price_max_pct": round(float(common["hosp_p_yoy"].max()), 2),
        "price_max_year": int(common["hosp_p_yoy"].idxmax()),
        "qty_min_pct": round(float(common["hosp_q_yoy"].min()), 2),
        "qty_min_year": int(common["hosp_q_yoy"].idxmin()),
        "since": since, "phys_since": phys_since,
        "years": int(len(df)),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_years": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "hosp_p_yoy"])),
    }
    grid = []
    for v in (0.0, 2.0, 3.0, 4.0, 5.0, 7.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"price_yoy_pct": v, "bucket": b["bucket"],
                     "years": b["years"],
                     "spy_fwd1_median_pct": b["spy_fwd1_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["hosp_yoy", "hosp_p_yoy", "hosp_q_yoy",
                    "phys_p_yoy"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DHSPRC1A027NBEA, DHSPRA3A086NBEA, "
                           "DHSPRG3A086NBEA, DHPNRC1A027NBEA, "
                           "DHPNRA3A086NBEA, DHPNRG3A086NBEA, "
                           "DPHYRC1A027NBEA, DPHYRA3A086NBEA, "
                           "DPHYRG3A086NBEA, DHLCRC1A027NBEA "
                           "anual; PCE, USREC; SPY anual",
                 "cutoff": cur["asof"],
                 "note": "hospitales PCE ANUAL: nominal, índice "
                         "de cantidad e índice de precios "
                         "(2017=100); hospitales contra "
                         "médicos nominal en CLXXI y seguro "
                         "neto en CCXV, aquí precio contra "
                         "volumen con descomposición log y "
                         "residuo de encadenamiento; "
                         "residencias = hospitales+residencias "
                         "menos hospitales (residuo nominal); "
                         "detalle trimestral inexistente en "
                         "FRED, anual declarado; buckets "
                         "rezago 1 año, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(int(x)) for x in chart.index],
                   "nominal": col("hosp_yoy"),
                   "price": col("hosp_p_yoy"),
                   "qty": col("hosp_q_yoy"),
                   "physprice": col("phys_p_yoy")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred51(
        ["DHSPRC1A027NBEA", "DHSPRA3A086NBEA",
         "DHSPRG3A086NBEA", "DHPNRC1A027NBEA",
         "DHPNRA3A086NBEA", "DHPNRG3A086NBEA",
         "DPHYRC1A027NBEA", "DPHYRA3A086NBEA",
         "DPHYRG3A086NBEA", "DHLCRC1A027NBEA",
         "PCE", "PCES", "USREC"], refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave51.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pcehospitals_summary.json", out)
    write_js(ROOT / "docs" / "pcehospitals-data.js",
             "PCEHOSPITALS_DATA", out)
    c = out["current"]
    s19 = c["since"]["2019"]
    print(f"Hospitales PCE anual {c['asof']}: {c['hosp_bn']} miles M, "
          f"nominal {c['hosp_yoy_pct']}% i.a. = precio "
          f"{c['price_yoy_pct']}% + volumen {c['qty_yoy_pct']}%; "
          f"desde 2019 nominal {s19['nominal_multiple']}x, precio "
          f"{s19['price_share_log_pct']}% del log y volumen "
          f"{s19['qty_share_log_pct']}%; {c['hosp_pce_pct']}% del PCE")


if __name__ == "__main__":
    main()
