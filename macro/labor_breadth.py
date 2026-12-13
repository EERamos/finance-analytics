#!/usr/bin/env python3
"""XLIX. Amplitud laboral: EPOP prime-age, participación, quits y salarios.

FRED mensual: LNS12300060 (empleo/población 25-54, desde 1948),
CIVPART (participación total), JTSQUR/JTSJOR (quits y vacantes JOLTS,
desde 2000-12), CES0500000003 (salario medio por hora, desde 2006-03)
y ECIALLCIV trimestral (coste laboral total). Niveles/percentiles y
lead-lag honesto quits -> crecimiento salarial (AHE interanual
mensual y ECI interanual trimestral): correlaciones en rezagos
simétricos, sin elegir el mejor ex post como «la señal».
Escenario: quits supuesto -> bucket histórico de salario forward.
Uso: .venv/bin/python macro/labor_breadth.py [--refresh]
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

BUCKETS = [("<2,0%", -np.inf, 2.0), ("2,0–2,5%", 2.0, 2.5),
           ("2,5–3,0%", 2.5, 3.0), (">3,0%", 3.0, np.inf)]


def bucket_of(quits_pct: float) -> str:
    """Etiqueta del bucket de tasa de renuncias (quits)."""
    for name, lo, hi in BUCKETS:
        if lo <= quits_pct < hi or (hi == np.inf and quits_pct >= lo):
            return name
    return BUCKETS[0][0]


def lead_lag(x: pd.Series, y: pd.Series, lags: list[int]) -> list[dict]:
    """corr(x_t, y_{t+lag}); lag>0 = x adelanta a y."""
    out = []
    for lag in lags:
        df = pd.DataFrame({"x": x, "y": y.shift(-lag)}).dropna()
        out.append({"lag": lag, "n": int(len(df)),
                    "corr": round(float(df["x"].corr(df["y"])), 3)})
    return out


def _stat(s: pd.Series) -> dict:
    s = s.dropna()
    return {"asof": str(s.index[-1].date()),
            "current_pct": round(float(s.iloc[-1]), 2),
            "percentile": pctile(s, float(s.iloc[-1])),
            "median_pct": round(float(s.median()), 2),
            "max_pct": round(float(s.max()), 2),
            "max_date": str(s.idxmax().date()),
            "min_pct": round(float(s.min()), 2),
            "min_date": str(s.idxmin().date()),
            "start": str(s.index[0].date()), "obs": int(len(s))}


def build(fred: pd.DataFrame) -> dict:
    epop = monthly(fred["LNS12300060"])
    part = monthly(fred["CIVPART"])
    quits = monthly(fred["JTSQUR"])
    openings = monthly(fred["JTSJOR"])
    ahe = monthly(fred["CES0500000003"])
    wage_yoy = (ahe / ahe.shift(12) - 1) * 100
    eci = fred["ECIALLCIV"].dropna()
    eci.index = eci.index.to_period("Q").to_timestamp()  # inicio trimestre
    eci_yoy = (eci / eci.shift(4) - 1) * 100
    quits_q = quits.resample("QE").mean()
    quits_q.index = quits_q.index.to_period("Q").to_timestamp()

    lags_m = lead_lag(quits, wage_yoy, list(range(-12, 13)))
    lags_q = lead_lag(quits_q, eci_yoy, list(range(-4, 5)))
    best_m = max(lags_m, key=lambda r: r["corr"])
    best_q = max(lags_q, key=lambda r: r["corr"])

    df = pd.DataFrame({"quits": quits, "wage": wage_yoy,
                       "wage_fwd": wage_yoy.shift(-12),
                       "epop_fwd": epop.shift(-12) - epop,
                       "epop": epop}).dropna(subset=["quits"])
    buckets = []
    for name, lo, hi in BUCKETS:
        mask = (df["quits"] >= lo) & (df["quits"] < hi)
        g = df[mask]
        w_fwd = g["wage_fwd"].dropna()
        e_fwd = g["epop_fwd"].dropna()
        buckets.append({
            "bucket": name, "months": int(len(g)),
            "wage_yoy_same_median_pct": round(float(g["wage"].median()), 2)
            if g["wage"].notna().any() else None,
            "wage_yoy_fwd12_median_pct": round(float(w_fwd.median()), 2)
            if len(w_fwd) else None,
            "epop_chg_fwd12_median_pp": round(float(e_fwd.median()), 2)
            if len(e_fwd) else None})
    grid = []
    for q in (1.5, 2.0, 2.5, 3.0, 3.5):
        b = next(x for x in buckets if x["bucket"] == bucket_of(q))
        grid.append({"quits_pct": q, "bucket": b["bucket"],
                     "months": b["months"],
                     "wage_yoy_fwd12_median_pct":
                         b["wage_yoy_fwd12_median_pct"],
                     "epop_chg_fwd12_median_pp":
                         b["epop_chg_fwd12_median_pp"]})
    pre = pd.Timestamp("2020-02-29")
    cur = {
        "epop": _stat(epop), "participation": _stat(part),
        "quits": _stat(quits), "openings": _stat(openings),
        "wage_yoy": _stat(wage_yoy),
        "eci_yoy": _stat(eci_yoy),
        "epop_vs_2020_02_pp": round(float(epop.iloc[-1] - epop[pre]), 2),
        "part_vs_2020_02_pp": round(float(part.iloc[-1] - part[pre]), 2),
        "quits_vs_peak_pp": round(
            float(quits.iloc[-1] - quits.max()), 2),
        "openings_vs_peak_pp": round(
            float(openings.iloc[-1] - openings.max()), 2),
        "corr_quits_wage_same": [r for r in lags_m if r["lag"] == 0][0]["corr"],
        "best_lag_months": best_m, "best_lag_quarters_eci": best_q,
        "corr_quits_eci_same": [r for r in lags_q if r["lag"] == 0][0]["corr"],
    }
    # serie gráfica: EPOP y participación desde 1948 (ambas %)
    both = pd.DataFrame({"epop": epop, "part": part}).dropna()
    qw = pd.DataFrame({"quits": quits, "wage": wage_yoy}).dropna()
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "LNS12300060, CIVPART, JTSQUR, JTSJOR, "
                           "CES0500000003, ECIALLCIV",
                 "cutoff": cur["epop"]["asof"],
                 "note": "EPOP/participación desde 1948; JOLTS desde "
                         "2000-12 (muestra corta, un ciclo largo); "
                         "AHE es salario medio (composición sesga); "
                         "lead-lag descriptivo, sin causalidad"},
        "current": cur, "buckets": buckets, "scenario_grid": grid,
        "lead_lag_monthly": [r for r in lags_m
                             if r["lag"] in (-12, -6, -3, 0, 3, 6, 12)],
        "lead_lag_quarterly_eci": lags_q,
        "series": {"dates": [str(x.date()) for x in both.index],
                   "epop": [round(float(v), 1) for v in both["epop"]],
                   "participation": [round(float(v), 1)
                                     for v in both["part"]]},
        "series_quits_wage": {
            "dates": [str(x.date()) for x in qw.index],
            "quits": [round(float(v), 2) for v in qw["quits"]],
            "wage_yoy": [round(float(v), 2) for v in qw["wage"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred13(["LNS12300060", "CIVPART", "JTSQUR", "JTSJOR",
                        "CES0500000003", "ECIALLCIV"],
                       refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "labor_summary.json", out)
    write_js(ROOT / "docs" / "labor-data.js", "LABOR_DATA", out)
    c = out["current"]
    print(f"EPOP {c['epop']['current_pct']}% ({c['epop']['asof']}, pct "
          f"{c['epop']['percentile']}) quits {c['quits']['current_pct']}% "
          f"salario i.a. {c['wage_yoy']['current_pct']}% "
          f"corr quits-salario {c['corr_quits_wage_same']} "
          f"mejor rezago {c['best_lag_months']}")


if __name__ == "__main__":
    main()
