#!/usr/bin/env python3
"""LXXV. Inventarios/ventas (ISRATIO) y el ciclo manufacturero.

FRED mensual desde 1992: ISRATIO total y por sector
(RETAILIRSA/MNFCTRIRSA/WHLSLRIRSA), BUSINV ($), IPMAN (producción
manufacturera) y USREC (recesión NBER). Preguntas: ¿el ratio avisa
de recesión o llega con ella? ¿y de la fábrica? Correlaciones por
rezago del cambio interanual del ratio contra IPMAN i.a., buckets
de cambio del ratio -> IPMAN +6 meses (solapado) y tabla de
recesiones desde 1992 con el ratio 12 meses antes / al inicio /
máximo dentro. Sin ISM (de pago): IPMAN es producción real, no
encuesta (enlace sección LV).
Uso: macro/inventories_cycle.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import write_js, write_json
from common.fred_wave11 import monthly, pctile
from common.fred_wave18 import load_fred18, SOURCE as FRED_SOURCE

BUCKETS = [("Ratio cae <−3% i.a.", -np.inf, -3), ("−3–0%", -3, 0),
           ("0–3%", 0, 3), ("Ratio sube >3% i.a.", 3, np.inf)]


def bucket_of(change_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= change_pct < hi or (hi == np.inf and change_pct >= lo):
            return name
    return BUCKETS[0][0]


def build(fred: pd.DataFrame) -> dict:
    isr = monthly(fred["ISRATIO"])
    ret = monthly(fred["RETAILIRSA"])
    mfg = monthly(fred["MNFCTRIRSA"])
    whl = monthly(fred["WHLSLRIRSA"])
    bus = monthly(fred["BUSINV"]) / 1e6          # millones -> billones
    ipman = monthly(fred["IPMAN"])
    usrec = monthly(fred["USREC"])
    df = pd.DataFrame({"isr": isr, "ret": ret, "mfg": mfg, "whl": whl,
                       "bus": bus, "ipman": ipman, "usrec": usrec})
    df = df.dropna(subset=["isr", "ipman", "usrec"])
    isr_yoy = (df["isr"].pct_change(12) * 100).dropna()
    ip_yoy = (df["ipman"].pct_change(12) * 100).dropna()
    both = pd.DataFrame({"x": isr_yoy, "y": ip_yoy}).dropna()
    lag_corrs = [{"lag_months": int(l),
                  "corr": round(float(both["x"].corr(
                      both["y"].shift(-l))), 3)}
                 for l in range(-12, 13)]
    best = min(lag_corrs, key=lambda r: r["corr"])  # relación negativa

    ip_fwd6 = (df["ipman"].shift(-6) / df["ipman"] - 1) * 100
    buckets = []
    for name, lo, hi in BUCKETS:
        m = (isr_yoy >= lo) & (isr_yoy < hi)
        buckets.append({
            "bucket": name, "months": int(m.sum()),
            "ipman_fwd6_median_pct": round(
                float(ip_fwd6.reindex(isr_yoy.index)[m].median()), 2),
            "ipman_fwd6_pct_positive": round(float(
                (ip_fwd6.reindex(isr_yoy.index)[m].dropna() > 0)
                .mean()) * 100, 1),
            "recession_share_pct": round(float(
                df["usrec"].reindex(isr_yoy.index)[m].mean()) * 100, 1)})

    # episodios de recesión dentro de la muestra ISRATIO (desde 1992)
    rec = df["usrec"]
    starts = rec[(rec == 1) & (rec.shift(1) == 0)].index
    episodes = []
    for s in starts:
        seg = rec.loc[s:]
        end = seg[seg == 0].index
        end = end[0] if len(end) else rec.index[-1]
        window = df["isr"].loc[s:end]
        episodes.append({
            "start": str(s.date()), "end": str(end.date()),
            "isr_12m_before": round(
                float(df["isr"].asof(s - pd.DateOffset(months=12))), 2),
            "isr_at_start": round(float(df["isr"].asof(s)), 2),
            "isr_max_in": round(float(window.max()), 2),
            "isr_max_date": str(window.idxmax().date())})

    cur = {
        "asof": str(isr.dropna().index[-1].date()),
        "isr": round(float(isr.dropna().iloc[-1]), 2),
        "isr_percentile": pctile(isr, float(isr.dropna().iloc[-1])),
        "isr_median": round(float(isr.median()), 2),
        "isr_max": round(float(isr.max()), 2),
        "isr_max_date": str(isr.idxmax().date()),
        "isr_min": round(float(isr.min()), 2),
        "isr_min_date": str(isr.idxmin().date()),
        "isr_yoy_pct": round(float(isr_yoy.iloc[-1]), 2),
        "retail": round(float(ret.dropna().iloc[-1]), 2),
        "mfg": round(float(mfg.dropna().iloc[-1]), 2),
        "wholesale": round(float(whl.dropna().iloc[-1]), 2),
        "businv_trn": round(float(bus.dropna().iloc[-1]), 2),
        "ipman_yoy_pct": round(float(ip_yoy.iloc[-1]), 2),
        "ipman_asof": str(ip_yoy.index[-1].date()),
        "isr_recession_mean": round(
            float(df.loc[df["usrec"] == 1, "isr"].mean()), 2),
        "isr_expansion_mean": round(
            float(df.loc[df["usrec"] == 0, "isr"].mean()), 2),
        "recession_months": int((df["usrec"] == 1).sum()),
        "corr_same": round(float(both["x"].corr(both["y"])), 3),
        "best_lag_months": best["lag_months"],
        "best_lag_corr": best["corr"],
        "common_months": int(len(both)),
    }
    grid = []
    for v in (-6, -3, 0, 3, 6, 10):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"isr_yoy_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "ipman_fwd6_median_pct": b["ipman_fwd6_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"isr": isr, "ret": ret, "mfg": mfg}).dropna()
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "ISRATIO, RETAILIRSA, MNFCTRIRSA, "
                           "WHLSLRIRSA, BUSINV, IPMAN, USREC",
                 "cutoff": cur["asof"],
                 "note": "ISRATIO desde 1992 (sin recesiones de los "
                         "setenta/ochenta); ratio nominal inventarios/"
                         "ventas; buckets solapados; IPMAN producción "
                         "real, no encuesta ISM"},
        "current": cur, "buckets": buckets, "episodes": episodes,
        "lag_corrs": lag_corrs, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "isr": [round(float(v), 2) for v in chart["isr"]],
                   "retail": [round(float(v), 2)
                              for v in chart["ret"]],
                   "mfg": [round(float(v), 2) for v in chart["mfg"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred18(["ISRATIO", "RETAILIRSA", "MNFCTRIRSA",
                        "WHLSLRIRSA", "BUSINV", "IPMAN", "USREC"],
                       refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "inventories_summary.json", out)
    write_js(ROOT / "docs" / "inventories-data.js",
             "INVENTORIES_DATA", out)
    c = out["current"]
    print(f"ISRATIO {c['isr']} (percentil {c['isr_percentile']}, "
          f"{c['isr_yoy_pct']}% i.a.) al {c['asof']}; IPMAN "
          f"{c['ipman_yoy_pct']}% i.a.; corr. cambio ratio-IPMAN "
          f"{c['corr_same']} contemporánea, mínima {c['best_lag_corr']} "
          f"a {c['best_lag_months']} meses")


if __name__ == "__main__":
    main()
