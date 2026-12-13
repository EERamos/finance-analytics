#!/usr/bin/env python3
"""XC. Confianza empresarial sin NFIB: Filadelfia y Empire State.

El optimismo NFIB no está en FRED (verificado 2026-12-13: OPTIMISM,
NFIB y SBOI devuelven HTML de error) y la confianza CEO de
Conference Board no tiene fuente gratuita verificada; la OCDE
(BSCICP03USM665S) termina en 2024-01. Proxy declarado: encuestas
de actividad general a ejecutivos manufactureros — Filadelfia
(GACDFSA066MSFRBPHI, difusión, desde 1968) y Empire State
(GACDISA066MSFRBNY, desde 2001), FRED serie a serie. No es la
pequeña empresa ni el CEO: es la fábrica encuestada. Buckets por
nivel de Filadelfia, rezago 1 mes: producción industrial y empleo
a 6 meses anualizados, SPY a 6 meses (era SPY, yfinance) y cuota
de recesión NBER en los 6 meses siguientes (solapado). El
sentimiento del consumidor ya era la XLIII y Michigan la LXXXV.
Escenario: nivel supuesto de Filadelfia -> bucket histórico.
Uso: macro/business_confidence_proxy.py [--refresh]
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
from common.fred_wave21 import load_fred21, SOURCE as FRED_SOURCE

BUCKETS = [("Contracción (<−10)", -np.inf, -10),
           ("Floja (−10 a 0)", -10, 0),
           ("Expansión (0–15)", 0, 15),
           ("Fuerte (>15)", 15, np.inf)]


def bucket_of(level: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= level < hi or (hi == np.inf and level >= lo):
            return name
    return BUCKETS[0][0]


def diffusion_avg(philly: float, empire: float) -> float:
    """Media simple de dos índices de difusión (proxy, no oficial)."""
    return round((philly + empire) / 2, 1)


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    philly = monthly(fred["GACDFSA066MSFRBPHI"])
    empire = monthly(fred["GACDISA066MSFRBNY"])
    oecd = monthly(fred["BSCICP03USM665S"])
    indpro = monthly(fred["INDPRO"])
    payems = monthly(fred["PAYEMS"])
    usrec = monthly(fred["USREC"])
    umc = monthly(fred["UMCSENT"])
    spy = prices["SPY"].dropna().resample("ME").last().dropna()
    spy = spy[spy.index <= "2026-11-30"]

    def fwd_ann(level: pd.Series, months: int = 6) -> pd.Series:
        return ((level.shift(-months) / level)
                ** (12 / months) - 1) * 100

    rec_fwd6 = usrec.shift(-1).rolling(6).max().shift(-5)
    df = pd.DataFrame({
        "philly": philly.shift(1), "ind": fwd_ann(indpro),
        "pay": fwd_ann(payems), "rec": rec_fwd6,
        "spy": (spy.shift(-6) / spy - 1) * 100}).dropna(
            subset=["philly", "ind", "pay", "rec"])

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["philly"] >= lo) & (df["philly"] < hi)]
        seg_spy = seg["spy"].dropna()
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "philly_median": round(float(seg["philly"].median()), 1),
            "indpro_fwd6_median_pct": round(
                float(seg["ind"].median()), 2),
            "payems_fwd6_median_pct": round(
                float(seg["pay"].median()), 2),
            "spy_fwd6_median_pct": round(
                float(seg_spy.median()), 2) if len(seg_spy) else None,
            "spy_months": int(len(seg_spy)),
            "recession_share_pct": round(
                float(seg["rec"].mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("1968-01-01", "1989-12-31", "1968–1989"),
                          ("1990-01-01", "2007-12-31", "1990–2007"),
                          ("2008-01-01", "2019-12-31", "2008–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = philly[lo:hi]
        eras.append({
            "era": label, "months": int(len(seg)),
            "philly_median": round(float(seg.median()), 1),
            "share_negative_pct": round(
                float((seg < 0).mean()) * 100, 1)})

    common = pd.DataFrame({"p": philly, "e": empire}).dropna()
    cur = {
        "asof": str(philly.index[-1].date()),
        "philly": round(float(philly.iloc[-1]), 1),
        "philly_percentile": pctile(philly, float(philly.iloc[-1])),
        "philly_median": round(float(philly.median()), 1),
        "philly_3m_avg": round(float(philly.iloc[-3:].mean()), 1),
        "empire": round(float(empire.iloc[-1]), 1),
        "empire_asof": str(empire.index[-1].date()),
        "empire_percentile": pctile(empire, float(empire.iloc[-1])),
        "avg_diffusion": diffusion_avg(float(philly.iloc[-1]),
                                       float(empire.iloc[-1])),
        "corr_philly_empire": round(
            float(common["p"].corr(common["e"])), 3),
        "oecd_last": round(float(oecd.iloc[-1]), 1),
        "oecd_asof": str(oecd.index[-1].date()),
        "umcsent": round(float(umc.iloc[-1]), 1),
        "umcsent_asof": str(umc.index[-1].date()),
        "months": int(len(df)),
        "share_negative_pct": round(
            float((philly < 0).mean()) * 100, 1),
        "corr_philly_ind_fwd6": round(
            float(df["philly"].corr(df["ind"])), 3),
        "corr_philly_spy_fwd6": round(float(
            df["philly"].corr(df["spy"])), 3),
    }
    grid = []
    for v in (-20, -10, -5, 0, 7, 15, 25, 35):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"philly": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "indpro_fwd6_median_pct":
                         b["indpro_fwd6_median_pct"],
                     "spy_fwd6_median_pct": b["spy_fwd6_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"philly": philly, "empire": empire})
    chart = chart[chart.index >= "1990-01-01"]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 1)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "GACDFSA066MSFRBPHI, GACDISA066MSFRBNY, "
                           "BSCICP03USM665S (termina 2024-01), "
                           "INDPRO, PAYEMS, USREC, UMCSENT; SPY",
                 "cutoff": cur["asof"],
                 "note": "NFIB no está en FRED (OPTIMISM/NFIB/SBOI "
                         "verificados sin serie): proxy manufacturero "
                         "declarado, no pequeña empresa ni CEO; "
                         "buckets rezagados 1 mes, forward solapado"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "philly": col("philly"), "empire": col("empire")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred21(
        ["GACDFSA066MSFRBPHI", "GACDISA066MSFRBNY",
         "BSCICP03USM665S", "INDPRO", "PAYEMS", "USREC", "UMCSENT"],
        refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave21.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "bizconf_summary.json", out)
    write_js(ROOT / "docs" / "bizconf-data.js", "BIZCONF_DATA", out)
    c = out["current"]
    print(f"Filadelfia {c['philly']} al {c['asof']} (percentil "
          f"{c['philly_percentile']}), Empire {c['empire']}, media "
          f"{c['avg_diffusion']}; OCDE terminó {c['oecd_asof']} en "
          f"{c['oecd_last']}; buckets "
          f"{[(b['bucket'], b['indpro_fwd6_median_pct'], b['recession_share_pct']) for b in out['buckets']]}")


if __name__ == "__main__":
    main()
