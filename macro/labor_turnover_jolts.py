#!/usr/bin/env python3
"""XCIV. Rotación laboral JOLTS: contrataciones contra despidos.

FRED mensual serie a serie: JTSHIL/JTSLDL (niveles, miles),
JTSHIR/JTSLDR (tasas), JTSJOL (vacantes), JTSQUR (renuncias),
UNRATE/PAYEMS/USREC. La amplitud laboral (EPOP, quits, salarios)
ya se cubrió en la sección XLIX y el desempleo/Sahm en la XLI;
aquí manda el flujo: cuánto contrata la economía por cada despido
y si una contratación fría adelanta paro. Regímenes por tasa de
contratación rezagada 2 meses (JOLTS se publica con ~2 meses de
retraso): cambio del paro a 6 meses, empleo a 6 meses anualizado
y cuota de recesión NBER en 12 meses (solapado, muestra desde
2000 con solo 3 recesiones). Escenario: tasa supuesta -> bucket.
Uso: macro/labor_turnover_jolts.py [--refresh]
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
from common.fred_wave22 import load_fred22, SOURCE as FRED_SOURCE

BUCKETS = [("Fría (<3,5%)", -np.inf, 3.5), ("Normal (3,5–3,9%)", 3.5, 3.9),
           ("Caliente (3,9–4,3%)", 3.9, 4.3),
           ("Fiebre (>4,3%)", 4.3, np.inf)]


def bucket_of(hires_rate: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= hires_rate < hi or (hi == np.inf
                                     and hires_rate >= lo):
            return name
    return BUCKETS[0][0]


def hires_per_layoff(hires_k: float, layoffs_k: float) -> float:
    """Contrataciones por cada despido (niveles JOLTS, miles)."""
    return round(hires_k / layoffs_k, 2)


def churn_rate(hires_rate: float, layoff_rate: float) -> float:
    """Rotación bruta: tasa de contratación + tasa de despido."""
    return round(hires_rate + layoff_rate, 2)


def build(fred: pd.DataFrame) -> dict:
    hires = monthly(fred["JTSHIL"])
    layoffs = monthly(fred["JTSLDL"])
    hrate = monthly(fred["JTSHIR"])
    lrate = monthly(fred["JTSLDR"])
    openings = monthly(fred["JTSJOL"])
    quits = monthly(fred["JTSQUR"])
    unrate = monthly(fred["UNRATE"])
    payems = monthly(fred["PAYEMS"])
    usrec = monthly(fred["USREC"])

    unrate_chg6 = unrate.shift(-6) - unrate
    payems_fwd6 = ((payems.shift(-6) / payems) ** 2 - 1) * 100
    rec_fwd12 = usrec.shift(-1).rolling(12).max().shift(-11)
    df = pd.DataFrame({"hrate": hrate.shift(2),
                       "dunrate": unrate_chg6, "pay": payems_fwd6,
                       "rec": rec_fwd12}).dropna()

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["hrate"] >= lo) & (df["hrate"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "hrate_median_pct": round(float(seg["hrate"].median()), 2),
            "unrate_chg6_median_pp": round(
                float(seg["dunrate"].median()), 2),
            "payems_fwd6_median_pct": round(
                float(seg["pay"].median()), 2),
            "recession_share_pct": round(
                float(seg["rec"].mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("2000-12-01", "2007-12-31", "2000–2007"),
                          ("2008-01-01", "2019-12-31", "2008–2019"),
                          ("2020-01-01", "2022-12-31", "2020–2022"),
                          ("2023-01-01", None, "2023–corte")]:
        seg_h, seg_l = hrate[lo:hi], lrate[lo:hi]
        eras.append({
            "era": label, "months": int(len(seg_h)),
            "hires_rate_median_pct": round(float(seg_h.median()), 2),
            "layoff_rate_median_pct": round(float(seg_l.median()), 2),
            "hires_per_layoff_median": round(float(
                (hires[lo:hi] / layoffs[lo:hi]).median()), 2)})

    cur = {
        "asof": str(hrate.index[-1].date()),
        "hires_k": int(hires.iloc[-1]),
        "layoffs_k": int(layoffs.iloc[-1]),
        "hires_rate_pct": float(hrate.iloc[-1]),
        "hires_rate_percentile": pctile(hrate, float(hrate.iloc[-1])),
        "layoff_rate_pct": float(lrate.iloc[-1]),
        "layoff_rate_percentile": pctile(lrate, float(lrate.iloc[-1])),
        "hires_per_layoff": hires_per_layoff(float(hires.iloc[-1]),
                                             float(layoffs.iloc[-1])),
        "churn_pct": churn_rate(float(hrate.iloc[-1]),
                                float(lrate.iloc[-1])),
        "openings_k": int(openings.iloc[-1]),
        "openings_per_hire": round(float(openings.iloc[-1]
                                         / hires.iloc[-1]), 2),
        "quits_rate_pct": float(quits.iloc[-1]),
        "unrate_pct": float(unrate.reindex(hrate.index).iloc[-1]),
        "unrate_asof": str(unrate.index[-1].date()),
        "unrate_latest_pct": float(unrate.iloc[-1]),
        "hires_peak_k": int(hires.max()),
        "hires_peak_date": str(hires.idxmax().date()),
        "layoffs_peak_k": int(layoffs.max()),
        "layoffs_peak_date": str(layoffs.idxmax().date()),
        "months": int(len(df)),
        "corr_hires_unrate": round(float(
            hrate.corr(unrate.reindex(hrate.index))), 3),
        "corr_hires_dunrate6": round(float(
            df["hrate"].corr(df["dunrate"])), 3),
        "corr_layoff_unrate": round(float(
            lrate.corr(unrate.reindex(lrate.index))), 3),
    }
    grid = []
    for v in (2.8, 3.2, 3.4, 3.7, 4.0, 4.2, 4.5, 5.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"hires_rate_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "unrate_chg6_median_pp":
                         b["unrate_chg6_median_pp"],
                     "payems_fwd6_median_pct":
                         b["payems_fwd6_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"hrate": hrate, "lrate": lrate,
                          "unrate": unrate}).dropna()
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "JTSHIL, JTSLDL, JTSHIR, JTSLDR, JTSJOL, "
                           "JTSQUR, UNRATE, PAYEMS, USREC",
                 "cutoff": cur["asof"],
                 "note": "JOLTS desde 2000-12, rezago de publicación "
                         "~2 meses (regímenes rezagados 2); forward "
                         "solapado con 3 recesiones en muestra; "
                         "despidos son parte de las separaciones, "
                         "no el total"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "hrate": col("hrate"), "lrate": col("lrate"),
                   "unrate": col("unrate")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred22(
        ["JTSHIL", "JTSLDL", "JTSHIR", "JTSLDR", "JTSJOL", "JTSQUR",
         "UNRATE", "PAYEMS", "USREC"], refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "jolts_summary.json", out)
    write_js(ROOT / "docs" / "jolts-data.js", "JOLTS_DATA", out)
    c = out["current"]
    print(f"JOLTS al {c['asof']}: contrataciones {c['hires_k']}k "
          f"({c['hires_rate_pct']}%, percentil "
          f"{c['hires_rate_percentile']}), despidos {c['layoffs_k']}k "
          f"({c['layoff_rate_pct']}%), {c['hires_per_layoff']} "
          f"contrataciones/despido, paro {c['unrate_pct']}%; buckets "
          f"{[(b['bucket'], b['unrate_chg6_median_pp']) for b in out['buckets']]}")


if __name__ == "__main__":
    main()
