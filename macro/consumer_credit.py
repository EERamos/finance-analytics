#!/usr/bin/env python3
"""LXIX. Crédito al consumo: revolving vs no revolving y morosidad.

FRED mensual (G.19): REVOLSL (revolving, sobre todo tarjetas),
NONREVSL (no revolving: auto, estudiantil, personal), TOTALSL
(total = suma, verificado), DSPI para escalar por ingreso
disponible. Composición del no revolving con proxies trimestrales
SLOAS (estudiantil) y MVLOAS (vehículo), que en FRED terminan en
2024Q4: se publican con su fecha, no como foto actual. Morosidad
trimestral DRCLACBS (tarjetas) y DRALACBS (todos los préstamos),
enlace con la sección LIV (ola 14). REVOLSL tiene un salto de
nivel en 1977-01 (redefinición, ×2,1 en un mes): crecimiento y
percentiles se calculan desde 1990. Buckets de crecimiento
revolving -> cambio de morosidad +4 trimestres (solapado).
Uso: macro/consumer_credit.py [--refresh]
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
from common.fred_wave17 import load_fred17, SOURCE as FRED_SOURCE

BUCKETS = [("Revolving <0% i.a.", -np.inf, 0), ("0–5%", 0, 5),
           ("5–10%", 5, 10), ("Revolving >10% i.a.", 10, np.inf)]


def bucket_of(revol_yoy_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= revol_yoy_pct < hi or (hi == np.inf
                                        and revol_yoy_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part: float, total: float) -> float:
    """Aritmética: cuota de un componente sobre el total, en %."""
    return round(part / total * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp()
    return s[~s.index.duplicated(keep="last")].sort_index()


def quarterly_last(s: pd.Series) -> pd.Series:
    s = s.dropna().resample("QE").last().dropna()
    s.index = s.index.to_period("Q").to_timestamp()
    return s


def build(fred: pd.DataFrame) -> dict:
    rev = monthly(fred["REVOLSL"]) / 1e6      # millones -> billones
    non = monthly(fred["NONREVSL"]) / 1e6
    tot = monthly(fred["TOTALSL"]) / 1e6
    dspi = monthly(fred["DSPI"]) / 1000.0     # miles M -> billones
    card = quarterly(fred["DRCLACBS"])
    allq = quarterly(fred["DRALACBS"])
    slo = quarterly(fred["SLOAS"]) / 1e6
    mv = quarterly(fred["MVLOAS"]) / 1e6
    non_q = quarterly_last(non)

    def yoy(s): return (s.pct_change(12) * 100).dropna()
    rev_yoy = yoy(rev).loc["1990-01-01":]     # salto 1977 fuera
    non_yoy = yoy(non).loc["1990-01-01":]
    tot_yoy = yoy(tot).loc["1990-01-01":]
    ratio = (tot / dspi * 100).dropna()       # % ingreso disponible

    # crecimiento revolving trimestral vs morosidad tarjetas
    rev_q_yoy = (quarterly_last(rev).pct_change(4) * 100).dropna()
    df = pd.DataFrame({"ry": rev_q_yoy, "card": card}).dropna()
    lag_corrs = [{"lag_quarters": int(l),
                  "corr": round(float(df["ry"].corr(
                      df["card"].shift(-l))), 3)}
                 for l in range(-4, 17)]
    best = max(lag_corrs, key=lambda r: r["corr"])
    non_q_yoy = (non_q.pct_change(4) * 100).dropna()
    dfn = pd.DataFrame({"ny": non_q_yoy, "all": allq}).dropna()

    fwd4 = df["card"].shift(-4) - df["card"]
    buckets = []
    for name, lo, hi in BUCKETS:
        m = (df["ry"] >= lo) & (df["ry"] < hi)
        buckets.append({
            "bucket": name, "quarters": int(m.sum()),
            "card_delinq_median_pct": round(
                float(df.loc[m, "card"].median()), 2),
            "card_change_fwd4q_median_pp": round(
                float(fwd4[m].median()), 2),
            "card_fwd4q_median_pct": round(
                float(df["card"].shift(-4)[m].median()), 2)})

    eras = []
    for lo, hi, label in [("1990-01-01", "2007-12-31", "1990–2007"),
                          ("2008-01-01", "2019-12-31", "2008–2019"),
                          ("2020-01-01", "2021-12-31", "2020–2021"),
                          ("2022-01-01", None, "2022–corte")]:
        seg = slice(lo, hi)
        eras.append({
            "era": label,
            "rev_yoy_mean_pct": round(float(rev_yoy[seg].mean()), 2),
            "non_yoy_mean_pct": round(float(non_yoy[seg].mean()), 2),
            "ratio_end_pct": round(float(ratio[seg].iloc[-1]), 2),
            "card_delinq_mean_pct": round(
                float(card[seg].mean()), 2) if len(card[seg]) else None})

    proxy_asof = slo.index[-1]
    cur = {
        "asof": str(rev.index[-1].date()),
        "rev_trn": round(float(rev.iloc[-1]), 3),
        "non_trn": round(float(non.iloc[-1]), 3),
        "total_trn": round(float(tot.iloc[-1]), 3),
        "sum_residual_trn": round(
            float(tot.iloc[-1] - rev.iloc[-1] - non.iloc[-1]), 6),
        "rev_share_pct": share_pct(float(rev.iloc[-1]),
                                   float(tot.iloc[-1])),
        "rev_yoy_pct": round(float(rev_yoy.iloc[-1]), 2),
        "rev_yoy_percentile_1990": pctile(
            rev_yoy, float(rev_yoy.iloc[-1])),
        "rev_yoy_max_1990_pct": round(float(rev_yoy.max()), 1),
        "rev_yoy_max_1990_date": str(rev_yoy.idxmax().date()),
        "rev_yoy_min_1990_pct": round(float(rev_yoy.min()), 1),
        "rev_yoy_min_1990_date": str(rev_yoy.idxmin().date()),
        "non_yoy_pct": round(float(non_yoy.iloc[-1]), 2),
        "total_yoy_pct": round(float(tot_yoy.iloc[-1]), 2),
        "credit_to_dspi_pct": round(float(ratio.iloc[-1]), 2),
        "rev_to_dspi_pct": round(
            float(rev.iloc[-1] / dspi.iloc[-1] * 100), 2),
        "ratio_max_pct": round(float(ratio.max()), 2),
        "ratio_max_date": str(ratio.idxmax().date()),
        "ratio_2007_pct": round(float(ratio.asof("2007-12-31")), 2),
        "ratio_2019_pct": round(float(ratio.asof("2019-12-31")), 2),
        "proxy_asof": str(proxy_asof.date()),
        "student_trn": round(float(slo.iloc[-1]), 3),
        "auto_trn": round(float(mv.iloc[-1]), 3),
        "student_share_nonrev_pct": share_pct(
            float(slo.iloc[-1]), float(non_q.asof(proxy_asof))),
        "auto_share_nonrev_pct": share_pct(
            float(mv.iloc[-1]), float(non_q.asof(proxy_asof))),
        "student_2006_trn": round(float(slo.iloc[0]), 3),
        "card_delinq_pct": round(float(card.iloc[-1]), 2),
        "card_delinq_asof": str(card.index[-1].date()),
        "card_delinq_max_pct": round(float(card.max()), 2),
        "card_delinq_max_date": str(card.idxmax().date()),
        "card_delinq_min_pct": round(float(card.min()), 2),
        "card_delinq_min_date": str(card.idxmin().date()),
        "all_delinq_pct": round(float(allq.iloc[-1]), 2),
        "all_delinq_max_pct": round(float(allq.max()), 2),
        "all_delinq_max_date": str(allq.idxmax().date()),
        "corr_rev_card_same": round(
            float(df["ry"].corr(df["card"])), 3),
        "best_lag_quarters": best["lag_quarters"],
        "best_lag_corr": best["corr"],
        "common_quarters": int(len(df)),
        "corr_nonrev_all_same": round(
            float(dfn["ny"].corr(dfn["all"])), 3),
        "corr_nonrev_all_fwd8": round(
            float(dfn["ny"].corr(dfn["all"].shift(-8))), 3),
    }
    grid = []
    for v in (-5, 0, 2.5, 5, 7.5, 10, 15):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"rev_yoy_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "card_change_fwd4q_median_pp":
                         b["card_change_fwd4q_median_pp"],
                     "card_fwd4q_median_pct":
                         b["card_fwd4q_median_pct"]})
    chart = pd.DataFrame({"rev": rev_yoy, "non": non_yoy}).dropna()
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "REVOLSL, NONREVSL, TOTALSL, SLOAS, "
                           "MVLOAS, DSPI, DRCLACBS, DRALACBS",
                 "cutoff": cur["asof"],
                 "note": "REVOLSL salta ×2,1 en 1977-01 (redefinición): "
                         "crecimiento desde 1990; SLOAS/MVLOAS "
                         "trimestrales terminan 2024Q4 en FRED "
                         "(proxies con fecha, no foto actual); "
                         "morosidad = % de saldos en bancos "
                         "comerciales; buckets solapados"},
        "current": cur, "eras": eras, "buckets": buckets,
        "lag_corrs": lag_corrs, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "rev_yoy": [round(float(v), 2)
                               for v in chart["rev"]],
                   "non_yoy": [round(float(v), 2)
                               for v in chart["non"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred17(["REVOLSL", "NONREVSL", "TOTALSL", "SLOAS",
                        "MVLOAS", "DSPI", "DRCLACBS", "DRALACBS"],
                       refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "consumercredit_summary.json", out)
    write_js(ROOT / "docs" / "consumercredit-data.js",
             "CONSUMERCREDIT_DATA", out)
    c = out["current"]
    print(f"crédito consumo {c['total_trn']} billones "
          f"(revolving {c['rev_trn']}, {c['rev_yoy_pct']}% i.a.; "
          f"no rev. {c['non_yoy_pct']}% i.a.) "
          f"{c['credit_to_dspi_pct']}% del ingreso disp.; "
          f"morosidad tarjetas {c['card_delinq_pct']}% "
          f"({c['card_delinq_asof']})")


if __name__ == "__main__":
    main()
