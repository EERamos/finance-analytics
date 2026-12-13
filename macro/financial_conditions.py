#!/usr/bin/env python3
"""LXXIX. Condiciones financieras NFCI vs SPY forward y recesión.

FRED semanal Chicago Fed: NFCI (media 0; positivo = condiciones más
restrictivas que la media histórica), ANFCI (ajustado por el ciclo
económico) y subíndices de crédito/apalancamiento/riesgo, desde
1971. Mensual = última lectura semanal del mes; buckets con rezago
de 1 mes (publicación) -> SPY +12 meses (yfinance, solapado) y cuota
de meses con recesión NBER (USREC) en los 12 meses siguientes sobre
toda la muestra NFCI. El tipo real TIPS (DFII10) ya se cubrió en la
sección XXXI: el NFCI es más ancho (crédito, apalancamiento, riesgo)
y por eso puede estar flojo con tipos reales altos. Escenario:
nivel NFCI supuesto -> bucket histórico (consulta de tabla).
Uso: macro/financial_conditions.py [--refresh]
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
from common.fred_wave19 import load_fred19, SOURCE as FRED_SOURCE

BUCKETS = [("Muy flojo (<−0,5)", -np.inf, -0.5), ("Flojo (−0,5 a 0)", -0.5, 0),
           ("Restrictivo (0 a 0,5)", 0, 0.5), ("Muy restrictivo (>0,5)", 0.5, np.inf)]
SUBS = [("NFCI", "NFCI total"), ("ANFCI", "ANFCI (ajustado por ciclo)"),
        ("NFCICREDIT", "Crédito"), ("NFCILEVERAGE", "Apalancamiento"),
        ("NFCIRISK", "Riesgo")]


def bucket_of(nfci: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= nfci < hi or (hi == np.inf and nfci >= lo):
            return name
    return BUCKETS[0][0]


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    weekly = {c: fred[c].dropna() for c, _ in SUBS}
    nfci = weekly["NFCI"].resample("ME").last().dropna()
    anfci = weekly["ANFCI"].resample("ME").last().dropna()
    usrec = monthly(fred["USREC"]).reindex(nfci.index)
    spy = prices["SPY"].dropna().resample("ME").last().dropna()
    spy = spy[spy.index <= "2026-11-30"]  # sin mes parcial
    fwd12 = (spy.shift(-12) / spy - 1) * 100
    lag = nfci.shift(1)  # el NFCI de fin de mes se conoce el mes siguiente
    # recesión en algún mes de t+1..t+12 (muestra NFCI completa)
    rec_next = pd.Series(
        [usrec.iloc[i + 1:i + 13].max() if i + 1 < len(usrec) else np.nan
         for i in range(len(usrec))], index=usrec.index)

    buckets = []
    for name, lo, hi in BUCKETS:
        m = (lag >= lo) & (lag < hi)
        f = fwd12[m].dropna()
        buckets.append({
            "bucket": name, "months_spy": int(len(f)),
            "months_all": int(m.sum()),
            "nfci_median": round(float(lag[m].median()), 2),
            "spy_fwd12_median_pct": round(float(f.median()), 2),
            "spy_fwd12_pct_positive": round(float((f > 0).mean()) * 100, 1),
            "recession_same_share_pct": round(float(usrec[m].mean()) * 100, 1),
            "recession_next12_share_pct": round(
                float(rec_next[m].mean()) * 100, 1)})

    subindices = []
    for code, label in SUBS:
        s = weekly[code]
        subindices.append({
            "code": code, "label": label,
            "value": round(float(s.iloc[-1]), 3),
            "percentile": pctile(s, float(s.iloc[-1])),
            "max": round(float(s.max()), 2),
            "max_date": str(s.idxmax().date()),
            "min": round(float(s.min()), 2),
            "min_date": str(s.idxmin().date())})

    eras = []
    for lo, hi, label in [("1971-01-01", "1979-12-31", "1971–1979"),
                          ("1980-01-01", "1989-12-31", "1980–1989"),
                          ("1990-01-01", "1999-12-31", "1990–1999"),
                          ("2000-01-01", "2009-12-31", "2000–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = nfci[lo:hi]
        eras.append({"era": label,
                     "nfci_median": round(float(seg.median()), 2),
                     "nfci_max": round(float(seg.max()), 2),
                     "share_tight_pct": round(float((seg > 0).mean()) * 100, 1),
                     "recession_share_pct": round(
                         float(usrec[lo:hi].mean()) * 100, 1)})

    # episodios mensuales NFCI > 1 (contiguos)
    episodes, start = [], None
    for date, v in nfci.items():
        if v > 1 and start is None:
            start = date
        if (v <= 1 or date == nfci.index[-1]) and start is not None:
            end = date if v > 1 else nfci.index[nfci.index.get_loc(date) - 1]
            seg = nfci[start:end]
            episodes.append({"start": str(start.date()),
                             "end": str(end.date()),
                             "months": int(len(seg)),
                             "peak": round(float(seg.max()), 2),
                             "peak_date": str(seg.idxmax().date())})
            start = None

    w = weekly["NFCI"]
    cur = {
        "asof": str(w.index[-1].date()),
        "nfci": round(float(w.iloc[-1]), 3),
        "nfci_percentile": pctile(w, float(w.iloc[-1])),
        "anfci": round(float(weekly["ANFCI"].iloc[-1]), 3),
        "nfci_max": round(float(w.max()), 2),
        "nfci_max_date": str(w.idxmax().date()),
        "nfci_min": round(float(w.min()), 2),
        "nfci_min_date": str(w.idxmin().date()),
        "share_tight_pct": round(float((nfci > 0).mean()) * 100, 1),
        "months": int(len(nfci)), "weeks": int(len(w)),
        "corr_nfci_spy_fwd12": round(float(lag.corr(fwd12)), 3),
        "corr_change3_spy_fwd12": round(
            float(nfci.diff(3).shift(1).corr(fwd12)), 3),
        "spy_months_fwd": int(fwd12.dropna().shape[0]),
        "episodes_over_1": len(episodes),
    }
    grid = []
    for v in (-1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"nfci": v, "bucket": b["bucket"],
                     "months_spy": b["months_spy"],
                     "spy_fwd12_median_pct": b["spy_fwd12_median_pct"],
                     "spy_fwd12_pct_positive": b["spy_fwd12_pct_positive"],
                     "recession_next12_share_pct":
                         b["recession_next12_share_pct"]})
    chart = pd.DataFrame({"nfci": nfci, "anfci": anfci}).dropna()
    return {
        "meta": {"source": FRED_SOURCE + "; SPY " + SOURCE,
                 "series": "NFCI, ANFCI, NFCICREDIT, NFCILEVERAGE, "
                           "NFCIRISK, USREC; SPY",
                 "cutoff": cur["asof"],
                 "note": "mensual = última semana del mes; buckets con "
                         "rezago 1 mes; SPY forward solapado desde 1993; "
                         "recesión +12m sobre muestra NFCI desde 1971"},
        "current": cur, "buckets": buckets, "subindices": subindices,
        "eras": eras, "episodes": episodes, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "nfci": [round(float(v), 3) for v in chart["nfci"]],
                   "anfci": [round(float(v), 3) for v in chart["anfci"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred19(["NFCI", "ANFCI", "NFCICREDIT", "NFCILEVERAGE",
                        "NFCIRISK", "USREC"], refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave19.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "nfci_summary.json", out)
    write_js(ROOT / "docs" / "nfci-data.js", "NFCI_DATA", out)
    c = out["current"]
    print(f"NFCI {c['nfci']} (percentil {c['nfci_percentile']}) al "
          f"{c['asof']}; ANFCI {c['anfci']}; máx {c['nfci_max']} "
          f"({c['nfci_max_date']}); corr con SPY +12m "
          f"{c['corr_nfci_spy_fwd12']}; buckets "
          f"{[(b['bucket'], b['spy_fwd12_median_pct'], b['recession_next12_share_pct']) for b in out['buckets']]}")


if __name__ == "__main__":
    main()
