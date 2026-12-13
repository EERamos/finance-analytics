#!/usr/bin/env python3
"""XXII. Estudio de eventos FOMC: ¿hay deriva alrededor de la decisión?

Fechas de decisión (segundo día de cada reunión programada) 2021-2026
transcritas del calendario oficial de la Reserva Federal:
https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
(consultado 2026-12-13). Solo reuniones programadas; 2020 queda fuera
por las reuniones de emergencia. Retornos SPY y cambio del VIX
(yfinance ajustado / nivel) en ventana -5..+5 sesiones. Estadística
descriptiva con t de una muestra; n pequeño y un solo régimen
(inflación, subidas y bajadas): no es una señal operable.
Uso: .venv/bin/python macro/fomc_event_study.py [--refresh]
"""
from __future__ import annotations
import argparse, math, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE

# Decisiones FOMC programadas 2021-2026 (calendario oficial Fed).
FOMC_DATES = [
    "2021-01-27","2021-03-17","2021-04-28","2021-06-16","2021-07-28",
    "2021-09-22","2021-11-03","2021-12-15",
    "2022-01-26","2022-03-16","2022-05-04","2022-06-15","2022-07-27",
    "2022-09-21","2022-11-02","2022-12-14",
    "2023-02-01","2023-03-22","2023-05-03","2023-06-14","2023-07-26",
    "2023-09-20","2023-11-01","2023-12-13",
    "2024-01-31","2024-03-20","2024-05-01","2024-06-12","2024-07-31",
    "2024-09-18","2024-11-07","2024-12-18",
    "2025-01-29","2025-03-19","2025-05-07","2025-06-18","2025-07-30",
    "2025-09-17","2025-10-29","2025-12-10",
    "2026-01-28","2026-03-18","2026-04-29","2026-06-17","2026-07-29",
    "2026-09-16","2026-10-28","2026-12-09",
]
OFFSETS = list(range(-5, 6))


def event_matrix(returns: pd.Series, dates: list[str]) -> pd.DataFrame:
    """Filas = eventos, columnas = offset en sesiones vs día FOMC."""
    pos = {d: i for i, d in enumerate(returns.index)}
    rows = {}
    for ds in dates:
        d = pd.Timestamp(ds)
        if d not in pos:
            continue
        i = pos[d]
        if i + min(OFFSETS) < 0 or i + max(OFFSETS) >= len(returns):
            continue
        rows[ds] = [returns.iloc[i + o] for o in OFFSETS]
    return pd.DataFrame.from_dict(rows, orient="index", columns=OFFSETS)


def summarize(mat: pd.DataFrame) -> list[dict]:
    out = []
    for o in OFFSETS:
        x = mat[o].dropna() * 100
        t = float(x.mean() / (x.std() / math.sqrt(len(x)))) if x.std() > 0 else 0.0
        out.append({"offset": o, "n": int(len(x)),
                    "mean_pct": round(float(x.mean()), 3),
                    "median_pct": round(float(x.median()), 3),
                    "std_pct": round(float(x.std()), 3),
                    "t_stat": round(t, 2),
                    "positive_pct": round(float((x > 0).mean()) * 100, 1)})
    return out


def build(prices: pd.DataFrame) -> dict:
    spy = prices["SPY"].dropna()
    spy = spy.loc["2020-12-01":]           # calienta la ventana -5
    rets = spy.pct_change()
    mat = event_matrix(rets, FOMC_DATES)
    used = list(mat.index)
    fomc_set = set(pd.Timestamp(d) for d in used)
    non = rets.loc["2021-01-01":].dropna()
    non = non[~non.index.isin(fomc_set)] * 100
    vix = prices["^VIX"].dropna().reindex(spy.index)
    vix_chg = vix.diff()
    vix_mat = event_matrix(vix_chg, FOMC_DATES)
    # acumulado medio -5..+5 (suma de medias, aprox. log)
    means = mat.mean() * 100
    cum = means.cumsum()
    # por año: retorno del día FOMC
    by_year = []
    for y, grp in mat.groupby(pd.to_datetime(mat.index).year):
        x = grp[0] * 100
        by_year.append({"year": int(y), "n": int(len(x)),
                        "fomc_day_mean_pct": round(float(x.mean()), 3),
                        "positive_pct": round(float((x > 0).mean()) * 100, 1)})
    events = [{"date": d, "spy_day_pct": round(float(mat.loc[d, 0]) * 100, 2),
               "spy_pre_pct": round(float(mat.loc[d, -1]) * 100, 2),
               "spy_post5_pct": round(float(mat.loc[d, 1:5].sum()) * 100, 2),
               "vix_day_change": round(float(vix_mat.loc[d, 0]), 2)
               if d in vix_mat.index else None} for d in used]
    return {
        "meta": {"source": SOURCE + "; fechas FOMC: calendario oficial Fed",
                 "fed_url": "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm",
                 "cutoff": str(spy.index[-1].date()), "events": len(used),
                 "first_event": used[0], "last_event": used[-1],
                 "note": "Solo reuniones programadas 2021-2026; sin 2020 "
                         "(emergencias). Un régimen, n pequeño."},
        "by_offset": summarize(mat),
        "vix_by_offset": [{"offset": o,
                           "mean_change": round(float(vix_mat[o].mean()), 3)}
                          for o in OFFSETS],
        "cumulative_mean": [{"offset": o, "cum_pct": round(float(cum[o]), 3)}
                            for o in OFFSETS],
        "non_fomc": {"n": int(len(non)),
                     "mean_pct": round(float(non.mean()), 3),
                     "median_pct": round(float(non.median()), 3),
                     "std_pct": round(float(non.std()), 3),
                     "positive_pct": round(float((non > 0).mean()) * 100, 1)},
        "by_year": by_year, "events_list": events,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    prices = load(["SPY", "^VIX"], refresh=args.refresh, cache_name="cache_wave6.csv")
    payload = build(prices)
    write_js(ROOT / "docs/fomc-data.js", "FOMC_DATA", payload)
    write_json(ROOT / "outputs/fomc_summary.json", payload)
    for r in payload["by_offset"]:
        print("offset", r["offset"], "media", r["mean_pct"], "% t", r["t_stat"])
    print("eventos", payload["meta"]["events"], "no-FOMC media",
          payload["non_fomc"]["mean_pct"], "%")


if __name__ == "__main__":
    main()
