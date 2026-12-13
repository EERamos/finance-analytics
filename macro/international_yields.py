#!/usr/bin/env python3
"""LXVII. Rendimientos internacionales: diferencial DE/JP vs EE. UU.

FRED (OCDE, mensual): IRLTLT01DEM156N / IRLTLT01JPM156N /
IRLTLT01USM156N rendimiento a 10 años de Alemania/Japón/EE. UU. e
IR3TIB01DEM156N / IR3TIB01JPM156N / IR3TIB01USM156N interbancario
a 3 meses. Diferencial 10a US−DE y US−JP: nivel, percentil, eras y
si un diferencial ancho se cierra (cambio forward 12m por bucket).
Rendimiento cubierto aproximado (aritmética etiquetada, paridad
cubierta de tipos): bono extranjero cubierto a USD ≈ rendimiento
extranjero 10a + (tipo corto US − tipo corto extranjero). Ignora
base cross-currency, duración/roll-down, convexidad y costes: es
la cuenta que hace que un Bund «barato» cubierto rinda como un
Treasury, no un precio ejecutable. El carry del peso se trató en
LVI; la curva US en XVII/XLV.
Uso: macro/international_yields.py [--refresh]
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
from common.fred_wave16 import load_fred16, SOURCE as FRED_SOURCE


def hedged_yield(foreign_10y_pct: float, us_short_pct: float,
                 foreign_short_pct: float) -> float:
    """Aprox. paridad cubierta: y_ext + (corto US − corto ext)."""
    return round(foreign_10y_pct + us_short_pct - foreign_short_pct, 2)


def bucket_of(diff_pp: float, country: str) -> str:
    if country == "DE":
        edges = [("Diferencial <0 pp", -np.inf, 0), ("0–1 pp", 0, 1),
                 ("1–2 pp", 1, 2), ("Diferencial >2 pp", 2, np.inf)]
    else:
        edges = [("Diferencial <1 pp", -np.inf, 1), ("1–2 pp", 1, 2),
                 ("2–3 pp", 2, 3), ("Diferencial >3 pp", 3, np.inf)]
    for name, lo, hi in edges:
        if lo <= diff_pp < hi or (hi == np.inf and diff_pp >= lo):
            return name
    return edges[0][0]


def level_stats(s: pd.Series) -> dict:
    s = s.dropna()
    return {"current": round(float(s.iloc[-1]), 2),
            "asof": str(s.index[-1].date()),
            "percentile": pctile(s, float(s.iloc[-1])),
            "median": round(float(s.median()), 2),
            "max": round(float(s.max()), 2),
            "max_date": str(s.idxmax().date()),
            "min": round(float(s.min()), 2),
            "min_date": str(s.idxmin().date()),
            "start": str(s.index[0].date()), "n": int(len(s))}


def build(fred: pd.DataFrame) -> dict:
    de = monthly(fred["IRLTLT01DEM156N"])
    jp = monthly(fred["IRLTLT01JPM156N"])
    us = monthly(fred["IRLTLT01USM156N"])
    de3 = monthly(fred["IR3TIB01DEM156N"])
    jp3 = monthly(fred["IR3TIB01JPM156N"])
    us3 = monthly(fred["IR3TIB01USM156N"])
    diff_de = (us - de).dropna()
    diff_jp = (us - jp).dropna()

    def buckets(diff, country):
        fwd_change = diff.shift(-12) - diff
        out = []
        names = []
        for v in diff:
            b = bucket_of(float(v), country)
            if b not in names:
                names.append(b)
        # orden por borde inferior: reordenar según la definición
        order = ([n for n, _, _ in
                  [("Diferencial <0 pp", 0, 0), ("0–1 pp", 0, 0),
                   ("1–2 pp", 0, 0), ("Diferencial >2 pp", 0, 0)]]
                 if country == "DE" else
                 ["Diferencial <1 pp", "1–2 pp", "2–3 pp",
                  "Diferencial >3 pp"])
        for name in order:
            m = diff.map(lambda v: bucket_of(float(v), country)) == name
            if m.sum():
                out.append({
                    "bucket": name, "months": int(m.sum()),
                    "diff_median_pp": round(float(diff[m].median()), 2),
                    "diff_change_fwd12_median_pp": round(
                        float(fwd_change[m].median()), 2),
                    "pct_diff_widens_fwd12": round(
                        float((fwd_change[m] > 0).mean()) * 100, 1)})
        return out

    def corr_changes(a, b):
        d = pd.DataFrame({"a": a.diff(12), "b": b.diff(12)}).dropna()
        return round(float(d["a"].corr(d["b"])), 3), int(len(d))

    c_de, n_de = corr_changes(de, us)
    c_jp, n_jp = corr_changes(jp, us)

    eras = []
    for lo, hi, label in [("1990-01-01", "1999-12-31", "1990s"),
                          ("2000-01-01", "2009-12-31", "2000s"),
                          ("2010-01-01", "2019-12-31", "2010s"),
                          ("2020-01-01", None, "2020–corte")]:
        def seg(s):
            return s[(s.index >= lo) & (hi is None or s.index <= hi)]
        eras.append({
            "era": label,
            "us_mean_pct": round(float(seg(us).mean()), 2),
            "de_mean_pct": round(float(seg(de).mean()), 2),
            "jp_mean_pct": round(float(seg(jp).mean()), 2),
            "diff_de_mean_pp": round(float(seg(diff_de).mean()), 2),
            "diff_jp_mean_pp": round(float(seg(diff_jp).mean()), 2)})

    # cobertura al último mes común de cortos y largos por país
    def hedge_block(long_f, short_f):
        d = pd.DataFrame({"y": long_f, "s": short_f, "us": us,
                          "us3": us3}).dropna()
        r = d.iloc[-1]
        h = hedged_yield(float(r["y"]), float(r["us3"]), float(r["s"]))
        return {"asof": str(d.index[-1].date()),
                "foreign_10y_pct": round(float(r["y"]), 2),
                "foreign_short_pct": round(float(r["s"]), 2),
                "us_10y_pct": round(float(r["us"]), 2),
                "us_short_pct": round(float(r["us3"]), 2),
                "hedge_pickup_pp": round(
                    float(r["us3"] - r["s"]), 2),
                "hedged_yield_pct": h,
                "hedged_vs_us_pp": round(h - float(r["us"]), 2)}

    hedge_de, hedge_jp = hedge_block(de, de3), hedge_block(jp, jp3)
    cur = {
        "us": level_stats(us), "de": level_stats(de),
        "jp": level_stats(jp),
        "diff_de": level_stats(diff_de), "diff_jp": level_stats(diff_jp),
        "hedge_de": hedge_de, "hedge_jp": hedge_jp,
        "corr_change12_de_us": c_de, "months_de": n_de,
        "corr_change12_jp_us": c_jp, "months_jp": n_jp,
        "pct_months_diff_de_above_2": round(
            float((diff_de > 2).mean()) * 100, 1),
        "pct_months_jp_negative": round(
            float((jp < 0).mean()) * 100, 1),
        "jp_negative_first": (str(jp[jp < 0].index[0].date())
                              if (jp < 0).any() else None),
        "jp_negative_last": (str(jp[jp < 0].index[-1].date())
                             if (jp < 0).any() else None),
    }
    # escenario: pickup de cobertura supuesto (corto US − corto ext)
    grid = []
    for pickup in (-2, -1, 0, 1, 2, 3, 4):
        grid.append({
            "hedge_pickup_pp": pickup,
            "de_hedged_yield_pct": round(
                hedge_de["foreign_10y_pct"] + pickup, 2),
            "de_vs_us_pp": round(hedge_de["foreign_10y_pct"] + pickup
                                 - hedge_de["us_10y_pct"], 2),
            "jp_hedged_yield_pct": round(
                hedge_jp["foreign_10y_pct"] + pickup, 2),
            "jp_vs_us_pp": round(hedge_jp["foreign_10y_pct"] + pickup
                                 - hedge_jp["us_10y_pct"], 2)})
    chart_idx = us[us.index >= "1990-01-01"].index
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "IRLTLT01DEM156N, IRLTLT01JPM156N, "
                           "IRLTLT01USM156N, IR3TIB01DEM156N, "
                           "IR3TIB01JPM156N, IR3TIB01USM156N",
                 "cutoff": cur["us"]["asof"],
                 "note": "rendimientos OCDE mensuales (media del mes, "
                         "no cierre); rendimiento cubierto = "
                         "aproximación de paridad cubierta sin base "
                         "cross-currency, duración/roll ni costes"},
        "current": cur, "eras": eras,
        "buckets_de": buckets(diff_de, "DE"),
        "buckets_jp": buckets(diff_jp, "JP"),
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart_idx],
                   "us": [None if pd.isna(v) else round(float(v), 2)
                          for v in us.reindex(chart_idx)],
                   "de": [None if pd.isna(v) else round(float(v), 2)
                          for v in de.reindex(chart_idx)],
                   "jp": [None if pd.isna(v) else round(float(v), 2)
                          for v in jp.reindex(chart_idx)]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred16(["IRLTLT01DEM156N", "IRLTLT01JPM156N",
                        "IRLTLT01USM156N", "IR3TIB01DEM156N",
                        "IR3TIB01JPM156N", "IR3TIB01USM156N"],
                       refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "intlyields_summary.json", out)
    write_js(ROOT / "docs" / "intlyields-data.js", "INTLYIELDS_DATA", out)
    c = out["current"]
    print(f"10a US {c['us']['current']}% DE {c['de']['current']}% "
          f"JP {c['jp']['current']}% ({c['us']['asof']}) dif. DE "
          f"{c['diff_de']['current']} pp JP {c['diff_jp']['current']} "
          f"pp cubierto DE {c['hedge_de']['hedged_yield_pct']}% JP "
          f"{c['hedge_jp']['hedged_yield_pct']}%")


if __name__ == "__main__":
    main()
