#!/usr/bin/env python3
"""LXXXV. Expectativas Michigan (MICH) contra inflación realizada.

FRED: MICH (inflación esperada a 1 año, encuesta Michigan, mensual
desde 1978), CPIAUCSL y CPILFESL. Realizado = IPC de los 12 meses
siguientes a la encuesta; error = realizado − esperado (positivo:
la encuesta se quedó corta). Buckets por nivel esperado y eras por
década. Los breakevens TIPS ya se cubrieron en la sección XXXI: esto
es el hogar, no el mercado, y suele ir por encima. Escenario:
expectativa supuesta -> bucket histórico (consulta de tabla).
Uso: macro/michigan_expectations.py [--refresh]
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
from common.fred_wave20 import load_fred20, SOURCE as FRED_SOURCE

BUCKETS = [("Baja (<3%)", -np.inf, 3), ("Moderada (3–4%)", 3, 4),
           ("Alta (4–5%)", 4, 5), ("Muy alta (>5%)", 5, np.inf)]


def bucket_of(expected_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= expected_pct < hi or (hi == np.inf
                                       and expected_pct >= lo):
            return name
    return BUCKETS[0][0]


def forecast_error(realized_pct: float, expected_pct: float) -> float:
    """Error en pp: realizado menos esperado."""
    return round(realized_pct - expected_pct, 2)


def build(fred: pd.DataFrame) -> dict:
    mich = monthly(fred["MICH"])
    cpi = monthly(fred["CPIAUCSL"])
    core = monthly(fred["CPILFESL"])
    cpi_yoy = (cpi.pct_change(12) * 100).dropna()
    core_yoy = (core.pct_change(12) * 100).dropna()
    realized = ((cpi.shift(-12) / cpi - 1) * 100).dropna()
    df = pd.DataFrame({"exp": mich, "real": realized,
                       "cpi": cpi_yoy}).dropna()
    df["err"] = df["real"] - df["exp"]
    df["gap_now"] = df["exp"] - df["cpi"]

    buckets = []
    for name, lo, hi in BUCKETS:
        m = (df["exp"] >= lo) & (df["exp"] < hi)
        seg = df[m]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "expected_median_pct": round(float(seg["exp"].median()), 2),
            "realized_median_pct": round(float(seg["real"].median()), 2),
            "error_median_pp": round(float(seg["err"].median()), 2),
            "error_mean_pp": round(float(seg["err"].mean()), 2),
            "mae_pp": round(float(seg["err"].abs().mean()), 2),
            "share_under_pct": round(float((seg["err"] > 0).mean())
                                     * 100, 1)})

    eras = []
    for lo, hi, label in [("1978-01-01", "1989-12-31", "1978–1989"),
                          ("1990-01-01", "1999-12-31", "1990–1999"),
                          ("2000-01-01", "2009-12-31", "2000–2009"),
                          ("2010-01-01", "2019-12-31", "2010–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = df[lo:hi]
        eras.append({
            "era": label, "months": int(len(seg)),
            "expected_median_pct": round(float(seg["exp"].median()), 2),
            "realized_median_pct": round(float(seg["real"].median()), 2),
            "error_median_pp": round(float(seg["err"].median()), 2),
            "mae_pp": round(float(seg["err"].abs().mean()), 2)})

    cur = {
        "asof": str(mich.index[-1].date()),
        "expected_pct": round(float(mich.iloc[-1]), 1),
        "expected_percentile": pctile(mich, float(mich.iloc[-1])),
        "expected_median_pct": round(float(mich.median()), 2),
        "expected_max_pct": round(float(mich.max()), 1),
        "expected_max_date": str(mich.idxmax().date()),
        "cpi_asof": str(cpi.index[-1].date()),
        "cpi_yoy_pct": round(float(cpi_yoy.iloc[-1]), 2),
        "core_yoy_pct": round(float(core_yoy.iloc[-1]), 2),
        "gap_pp": round(float(mich.iloc[-1] - cpi_yoy.iloc[-1]), 2),
        "months": int(len(df)),
        "bias_pp": round(float(df["err"].mean()), 2),
        "mae_pp": round(float(df["err"].abs().mean()), 2),
        "rmse_pp": round(float(np.sqrt((df["err"] ** 2).mean())), 2),
        "share_under_pct": round(float((df["err"] > 0).mean()) * 100, 1),
        "corr_exp_realized": round(float(df["exp"].corr(df["real"])), 3),
        "corr_exp_cpi_now": round(float(df["exp"].corr(df["cpi"])), 3),
        "worst_under_date": str(df["err"].idxmax().date()),
        "worst_under_pp": round(float(df["err"].max()), 2),
        "worst_over_date": str(df["err"].idxmin().date()),
        "worst_over_pp": round(float(df["err"].min()), 2),
    }
    grid = []
    for v in range(0, 9):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"expected_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "realized_median_pct": b["realized_median_pct"],
                     "error_median_pp": b["error_median_pp"],
                     "mae_pp": b["mae_pp"]})
    chart = pd.DataFrame({"exp": mich, "cpi": cpi_yoy,
                          "real": realized}).dropna(subset=["exp", "cpi"])
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "MICH, CPIAUCSL, CPILFESL",
                 "cutoff": cur["asof"],
                 "note": "realizado = IPC 12 meses tras la encuesta "
                         "(en la gráfica se dibuja en la fecha de la "
                         "encuesta: es información futura en ese "
                         "punto); error = realizado − esperado; "
                         "buckets solapados por construcción"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "exp": col("exp"), "cpi": col("cpi"),
                   "real": col("real")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred20(["MICH", "CPIAUCSL", "CPILFESL"],
                       refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "michigan_summary.json", out)
    write_js(ROOT / "docs" / "michigan-data.js", "MICHIGAN_DATA", out)
    c = out["current"]
    print(f"Michigan espera {c['expected_pct']}% al {c['asof']} "
          f"(percentil {c['expected_percentile']}) vs IPC "
          f"{c['cpi_yoy_pct']}%; sesgo histórico {c['bias_pp']} pp, "
          f"MAE {c['mae_pp']} pp; buckets "
          f"{[(b['bucket'], b['realized_median_pct'], b['error_median_pp']) for b in out['buckets']]}")


if __name__ == "__main__":
    main()
