#!/usr/bin/env python3
"""LXIV. Productividad, compensación real y coste laboral unitario.

FRED trimestral (BLS vía FRED): OPHNFB producción real por hora,
COMPRNFB compensación real por hora, COMPNFB compensación nominal
por hora y ULCNFB coste laboral unitario (sector empresarial no
agrícola), con CPIAUCSL (media trimestral) para el enlace con la
inflación. Identidad aproximada: crecimiento del coste laboral
unitario ≈ compensación nominal − productividad. La brecha
productividad/compensación real depende del deflactor (la
compensación real usa IPC; la producción, deflactor de producción)
y de la cobertura: se declara, no se esconde. Buckets de coste
unitario -> IPC forward 4 trimestres (solapado, descriptivo).
Uso: macro/productivity_unit_labor.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import write_js, write_json
from common.fred_wave11 import pctile
from common.fred_wave16 import load_fred16, SOURCE as FRED_SOURCE

BUCKETS = [("ULC <0%", -np.inf, 0), ("0–2%", 0, 2), ("2–4%", 2, 4),
           ("ULC >4%", 4, np.inf)]


def bucket_of(ulc_yoy_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= ulc_yoy_pct < hi or (hi == np.inf
                                      and ulc_yoy_pct >= lo):
            return name
    return BUCKETS[0][0]


def implied_ulc(comp_nominal_pct: float, productivity_pct: float) -> float:
    """Aritmética: ULC ≈ compensación nominal − productividad."""
    return round(comp_nominal_pct - productivity_pct, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp()
    return s[~s.index.duplicated(keep="last")].sort_index()


def cagr(s: pd.Series, start: str, end: str | None = None) -> float:
    s = s.dropna()
    a = s.asof(pd.Timestamp(start))
    b = s.iloc[-1] if end is None else s.asof(pd.Timestamp(end))
    t_end = s.index[-1] if end is None else pd.Timestamp(end)
    years = (t_end - pd.Timestamp(start)).days / 365.25
    return round(float((b / a) ** (1 / years) - 1) * 100, 2)


def build(fred: pd.DataFrame) -> dict:
    prod = quarterly(fred["OPHNFB"])
    ulc = quarterly(fred["ULCNFB"])
    comp_r = quarterly(fred["COMPRNFB"])
    comp_n = quarterly(fred["COMPNFB"])
    cpi_m = fred["CPIAUCSL"].dropna()
    cpi_q = cpi_m.resample("QE").mean()
    cpi_q = cpi_q[cpi_m.resample("QE").count() == 3]  # sin trimestre parcial
    cpi_q.index = cpi_q.index.to_period("Q").to_timestamp()

    def yoy(s): return (s.pct_change(4) * 100).dropna()
    prod_yoy, ulc_yoy = yoy(prod), yoy(ulc)
    compr_yoy, compn_yoy, cpi_yoy = yoy(comp_r), yoy(comp_n), yoy(cpi_q)
    common = pd.DataFrame({"ulc": ulc_yoy, "cpi": cpi_yoy}).dropna()

    # brecha acumulada: ambos indexados al primer trimestre común
    both = pd.DataFrame({"prod": prod, "comp": comp_r}).dropna()
    idx = both / both.iloc[0] * 100
    ratio = idx["comp"] / idx["prod"] * 100  # 100 = sin brecha

    def ratio_at(date):
        return round(float(ratio.asof(pd.Timestamp(date))), 1)

    eras = []
    for lo, hi, label in [("1947-01-01", "1973-01-01", "1947–1973"),
                          ("1973-01-01", "1995-01-01", "1973–1995"),
                          ("1995-01-01", "2005-01-01", "1995–2005"),
                          ("2005-01-01", "2019-10-01", "2005–2019"),
                          ("2019-10-01", None, "2019–corte")]:
        u = ulc_yoy[(ulc_yoy.index >= lo)
                    & (hi is None or ulc_yoy.index <= hi)]
        c = cpi_yoy[(cpi_yoy.index >= lo)
                    & (hi is None or cpi_yoy.index <= hi)]
        eras.append({
            "era": label,
            "productivity_cagr_pct": cagr(prod, lo, hi),
            "real_comp_cagr_pct": cagr(comp_r, lo, hi),
            "ulc_yoy_mean_pct": round(float(u.mean()), 2),
            "cpi_yoy_mean_pct": round(float(c.mean()), 2)})

    lag_corrs = [{"lag_quarters": int(l),
                  "corr": round(float(common["ulc"].corr(
                      common["cpi"].shift(-l))), 3)}
                 for l in range(-4, 5)]
    best = max(lag_corrs, key=lambda r: r["corr"])

    fwd = common["cpi"].shift(-4)
    buckets = []
    for name, lo, hi in BUCKETS:
        m = (common["ulc"] >= lo) & (common["ulc"] < hi)
        buckets.append({
            "bucket": name, "quarters": int(m.sum()),
            "cpi_same_median_pct": round(
                float(common.loc[m, "cpi"].median()), 2),
            "cpi_fwd4q_median_pct": round(float(fwd[m].median()), 2),
            "cpi_change_fwd4q_median_pp": round(
                float((fwd - common["cpi"])[m].median()), 2)})

    cur = {
        "asof": str(prod.index[-1].date()),
        "productivity_yoy_pct": round(float(prod_yoy.iloc[-1]), 2),
        "productivity_yoy_percentile": pctile(
            prod_yoy, float(prod_yoy.iloc[-1])),
        "productivity_cagr_5y_pct": cagr(
            prod, str((prod.index[-1]
                       - pd.DateOffset(years=5)).date())),
        "productivity_cagr_10y_pct": cagr(
            prod, str((prod.index[-1]
                       - pd.DateOffset(years=10)).date())),
        "ulc_yoy_pct": round(float(ulc_yoy.iloc[-1]), 2),
        "ulc_yoy_percentile": pctile(ulc_yoy, float(ulc_yoy.iloc[-1])),
        "ulc_yoy_mean_5y_pct": round(
            float(ulc_yoy.iloc[-20:].mean()), 2),
        "real_comp_yoy_pct": round(float(compr_yoy.iloc[-1]), 2),
        "nominal_comp_yoy_pct": round(float(compn_yoy.iloc[-1]), 2),
        "nominal_comp_yoy_mean_5y_pct": round(
            float(compn_yoy.iloc[-20:].mean()), 2),
        "cpi_yoy_pct": round(float(cpi_yoy.iloc[-1]), 2),
        "cpi_asof": str(cpi_yoy.index[-1].date()),
        "gap_ratio_now": round(float(ratio.iloc[-1]), 1),
        "gap_ratio_1973": ratio_at("1973-01-01"),
        "gap_ratio_2000": ratio_at("2000-01-01"),
        "gap_ratio_2019": ratio_at("2019-10-01"),
        "gap_start": str(both.index[0].date()),
        "prod_multiple_since_start": round(
            float(idx["prod"].iloc[-1] / 100), 2),
        "comp_multiple_since_start": round(
            float(idx["comp"].iloc[-1] / 100), 2),
        "corr_ulc_cpi_same": round(
            float(common["ulc"].corr(common["cpi"])), 3),
        "best_lag_quarters": best["lag_quarters"],
        "best_lag_corr": best["corr"],
        "common_quarters": int(len(common)),
        "identity_residual_pp": round(
            float(ulc_yoy.iloc[-1]
                  - (compn_yoy.iloc[-1] - prod_yoy.iloc[-1])), 2),
    }
    # escenario: productividad supuesta, compensación nominal = media 5a
    grid = []
    for p in (0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4):
        u = implied_ulc(cur["nominal_comp_yoy_mean_5y_pct"], p)
        b = next(x for x in buckets if x["bucket"] == bucket_of(u))
        grid.append({"productivity_pct": p, "implied_ulc_pct": u,
                     "bucket": b["bucket"], "quarters": b["quarters"],
                     "cpi_fwd4q_median_pct": b["cpi_fwd4q_median_pct"]})
    chart = idx[idx.index >= "1970-01-01"]
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "OPHNFB, ULCNFB, COMPNFB, COMPRNFB, CPIAUCSL",
                 "cutoff": cur["asof"],
                 "note": "sector empresarial no agrícola; compensación "
                         "real deflactada con IPC y producción con "
                         "deflactor de producción (la brecha mezcla "
                         "deflactores y cobertura); buckets solapados"},
        "current": cur, "eras": eras, "buckets": buckets,
        "lag_corrs": lag_corrs, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "productivity": [round(float(v), 1)
                                    for v in chart["prod"]],
                   "real_comp": [round(float(v), 1)
                                 for v in chart["comp"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred16(["OPHNFB", "ULCNFB", "COMPNFB", "COMPRNFB",
                        "CPIAUCSL"], refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "productivity_summary.json", out)
    write_js(ROOT / "docs" / "productivity-data.js",
             "PRODUCTIVITY_DATA", out)
    c = out["current"]
    print(f"productividad {c['productivity_yoy_pct']}% i.a. "
          f"({c['asof']}, CAGR5a {c['productivity_cagr_5y_pct']}%) "
          f"ULC {c['ulc_yoy_pct']}% comp. real "
          f"{c['real_comp_yoy_pct']}% brecha ratio "
          f"{c['gap_ratio_now']} corr ULC-IPC "
          f"{c['corr_ulc_cpi_same']}")


if __name__ == "__main__":
    main()
