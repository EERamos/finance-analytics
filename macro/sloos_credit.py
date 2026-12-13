#!/usr/bin/env python3
"""L. SLOOS: cuando los bancos endurecen, ¿qué pasa con el crédito?

FRED trimestral DRTSCILM/DRTSCIS (% neto de bancos que endurecen
estándares C&I a empresas grandes/medianas y pequeñas, desde 1990),
BUSLOANS mensual (préstamos comerciales e industriales, $ mil M) y
USREC (recesión NBER ex post). Episodios de endurecimiento neto
>=20% (huecos de 1 trimestre fusionados), adelanto a recesión en
8 trimestres y crecimiento del crédito 4 trimestres después.
Encuesta, no precio: el % neto mide dirección, no magnitud del
endurecimiento ni demanda de crédito. Escenario: endurecimiento
supuesto -> bucket histórico. Uso: macro/sloos_credit.py [--refresh]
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
from common.fred_wave13 import load_fred13, SOURCE as FRED_SOURCE

BUCKETS = [("Aflojando (<0%)", -np.inf, 0), ("0–10%", 0, 10),
           ("10–30%", 10, 30), (">30%", 30, np.inf)]
THRESHOLD = 20.0


def bucket_of(tightening_pct: float) -> str:
    """Etiqueta del bucket de endurecimiento neto SLOOS."""
    for name, lo, hi in BUCKETS:
        if lo <= tightening_pct < hi or (hi == np.inf
                                         and tightening_pct >= lo):
            return name
    return BUCKETS[0][0]


def tightening_episodes(sloos: pd.Series, usrec_q: pd.Series,
                        loan_yoy_q: pd.Series,
                        threshold: float = THRESHOLD) -> list[dict]:
    """Episodios >=threshold, fusionando huecos de 1 trimestre."""
    s = sloos.dropna()
    hot = [i for i, v in enumerate(s) if v >= threshold]
    groups: list[list[int]] = []
    for i in hot:
        if groups and i - groups[-1][-1] <= 2:
            groups[-1].append(i)
        else:
            groups.append([i])
    out = []
    for g in groups:
        start, end = s.index[g[0]], s.index[g[-1]]
        rec = usrec_q[(usrec_q.index > start)
                      & (usrec_q.index <= start + pd.DateOffset(months=24))]
        rec_start = rec[rec > 0].index
        lead = (None if len(rec_start) == 0 else
                int(round((rec_start[0] - start).days / 91.3)))
        fwd_idx = start + pd.DateOffset(months=12)
        loan_fwd = loan_yoy_q.asof(fwd_idx)
        out.append({
            "start": str(start.date()), "end": str(end.date()),
            "quarters_above": int(len(g)),
            "peak_pct": round(float(s.iloc[g].max()), 1),
            "peak_date": str(s.iloc[g].idxmax().date()),
            "recession_within_8q": bool(len(rec_start)),
            "recession_start": (str(rec_start[0].date())
                                if len(rec_start) else None),
            "lead_quarters": lead,
            "loan_yoy_fwd4q_pct": (round(float(loan_fwd), 2)
                                   if pd.notna(loan_fwd) else None)})
    return out


def build(fred: pd.DataFrame) -> dict:
    def quarterly(col):
        s = fred[col].dropna()
        s.index = s.index.to_period("Q").to_timestamp()  # fecha encuesta (inicio trim.)
        return s[~s.index.duplicated(keep="last")].sort_index()
    large, small = quarterly("DRTSCILM"), quarterly("DRTSCIS")
    loans_m = monthly(fred["BUSLOANS"])
    loan_yoy_m = (loans_m / loans_m.shift(12) - 1) * 100
    loan_yoy_q = loan_yoy_m.resample("QE").last()
    loan_yoy_q.index = loan_yoy_q.index.to_period("Q").to_timestamp()
    usrec_m = monthly(fred["USREC"])
    usrec_q = usrec_m.resample("QE").max()
    usrec_q.index = usrec_q.index.to_period("Q").to_timestamp()

    eps = tightening_episodes(large, usrec_q, loan_yoy_q)
    df = pd.DataFrame({"sloos": large, "loan": loan_yoy_q}).dropna()
    rec_next8 = pd.Series(
        [float(usrec_q[(usrec_q.index > t)
                        & (usrec_q.index <= t + pd.DateOffset(months=24))]
               .max() > 0) if len(usrec_q[usrec_q.index > t]) >= 4
         else np.nan for t in df.index], index=df.index)
    buckets = []
    for name, lo, hi in BUCKETS:
        mask = (df["sloos"] >= lo) & (df["sloos"] < hi)
        g = df[mask]
        lf = df["loan"].shift(-4)[mask].dropna()
        rn = rec_next8[mask].dropna()
        buckets.append({
            "bucket": name, "quarters": int(len(g)),
            "loan_yoy_same_median_pct": round(float(g["loan"].median()), 2),
            "loan_yoy_fwd4q_median_pct": round(float(lf.median()), 2)
            if len(lf) else None,
            "pct_recession_next8q": round(float(rn.mean()) * 100, 1)
            if len(rn) else None})
    grid = []
    for v in (-10, 0, 10, 20, 40, 60):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"tightening_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "loan_yoy_fwd4q_median_pct":
                         b["loan_yoy_fwd4q_median_pct"],
                     "pct_recession_next8q": b["pct_recession_next8q"]})
    lead_corr = []
    for lag in range(0, 9):
        d = pd.DataFrame({"x": large,
                          "y": loan_yoy_q.shift(-lag)}).dropna()
        lead_corr.append({"lag_quarters": lag, "n": int(len(d)),
                          "corr": round(float(d["x"].corr(d["y"])), 3)})
    cur = {
        "sloos_large_pct": round(float(large.iloc[-1]), 1),
        "sloos_small_pct": round(float(small.iloc[-1]), 1),
        "asof_quarter": str(large.index[-1].date()),
        "percentile_large": pctile(large, float(large.iloc[-1])),
        "median_large_pct": round(float(large.median()), 1),
        "max_large_pct": round(float(large.max()), 1),
        "max_large_date": str(large.idxmax().date()),
        "min_large_pct": round(float(large.min()), 1),
        "min_large_date": str(large.idxmin().date()),
        "pct_quarters_tightening": round(
            float((large > 0).mean()) * 100, 1),
        "loan_yoy_pct": round(float(loan_yoy_m.dropna().iloc[-1]), 2),
        "loan_yoy_asof": str(loan_yoy_m.dropna().index[-1].date()),
        "episodes": len(eps),
        "episodes_with_recession_8q": int(
            sum(e["recession_within_8q"] for e in eps)),
        "corr_sloos_loan_same": lead_corr[0]["corr"],
        "corr_sloos_loan_fwd4q": lead_corr[4]["corr"],
    }
    both = pd.DataFrame({"large": large, "small": small,
                         "loan": loan_yoy_q}).reindex(large.index)
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "DRTSCILM, DRTSCIS, BUSLOANS, USREC",
                 "cutoff": cur["asof_quarter"],
                 "note": "SLOOS trimestral desde 1990 (pocos ciclos); "
                         "% neto = dirección, no magnitud; NBER ex "
                         "post; episodios >=20% fusionando hueco 1T"},
        "current": cur, "episodes": eps, "buckets": buckets,
        "scenario_grid": grid, "lead_corr": lead_corr,
        "series": {"dates": [str(x.date()) for x in both.index],
                   "large": [round(float(v), 1) for v in both["large"]],
                   "small": [None if pd.isna(v) else round(float(v), 1)
                             for v in both["small"]],
                   "loan_yoy": [None if pd.isna(v) else round(float(v), 1)
                                for v in both["loan"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred13(["DRTSCILM", "DRTSCIS", "BUSLOANS", "USREC"],
                       refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "sloos_summary.json", out)
    write_js(ROOT / "docs" / "sloos-data.js", "SLOOS_DATA", out)
    c = out["current"]
    print(f"SLOOS grandes {c['sloos_large_pct']}% neto ({c['asof_quarter']}, "
          f"pct {c['percentile_large']}) crédito i.a. {c['loan_yoy_pct']}% "
          f"episodios>={THRESHOLD:.0f}%: {c['episodes']} "
          f"({c['episodes_with_recession_8q']} con recesión en 8T)")


if __name__ == "__main__":
    main()
