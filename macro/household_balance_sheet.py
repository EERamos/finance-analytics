#!/usr/bin/env python3
"""LIV. Balance de los hogares: servicio de deuda y morosidad.

FRED trimestral: TDSP/MDSP (pagos de deuda total/hipotecaria como %
del ingreso disponible, desde 2005), DRSFRMACBS/DRCLACBS (morosidad
hipotecaria unifamiliar desde 1991 y de tarjetas desde 1987, % de
saldos en bancos), HHMSDODNS (saldo hipotecario 1-4 familias, Z.1)
sobre DSPI (ingreso disponible mensual SAAR, media trimestral) =
hipoteca/ingreso, HDTGPDUSQ163N (deuda hogares % PIB) y USREC.
Pregunta honesta: ¿la morosidad adelanta a la recesión o la sigue?
Episodios NBER desde 1991 con morosidad 4T antes, al inicio y pico
en los 8T siguientes; buckets de morosidad de tarjetas -> recesión
en 8T (solapado). Escenario: morosidad de tarjetas supuesta ->
bucket. Uso: macro/household_balance_sheet.py [--refresh]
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
from common.fred_wave14 import load_fred14, SOURCE as FRED_SOURCE

BUCKETS = [("<2,5%", -np.inf, 2.5), ("2,5–3,5%", 2.5, 3.5),
           ("3,5–4,5%", 3.5, 4.5), (">4,5%", 4.5, np.inf)]


def bucket_of(card_delinq_pct: float) -> str:
    """Etiqueta del bucket de morosidad de tarjetas (% de saldos)."""
    for name, lo, hi in BUCKETS:
        if lo <= card_delinq_pct < hi or (hi == np.inf
                                          and card_delinq_pct >= lo):
            return name
    return BUCKETS[0][0]


def quarterly(s: pd.Series) -> pd.Series:
    """Serie FRED trimestral (día 1) -> índice inicio de trimestre."""
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp()
    return s[~s.index.duplicated(keep="last")].sort_index()


def recession_starts(usrec_m: pd.Series, since: str = "1991-01-01") -> list:
    """Primer mes de cada episodio NBER (USREC ex post)."""
    u = usrec_m.dropna()
    starts = u[(u > 0) & (u.shift(1).fillna(0) == 0)].index
    return [t for t in starts if t >= pd.Timestamp(since)]


def delinq_around_recessions(mort: pd.Series, card: pd.Series,
                             usrec_m: pd.Series) -> list[dict]:
    """Morosidad 4T antes / al inicio / pico +8T de cada recesión."""
    out = []
    for start in recession_starts(usrec_m):
        q0 = start.to_period("Q").to_timestamp()
        row = {"recession_start": str(start.date())}
        for key, s in (("mort", mort), ("card", card)):
            before = s.asof(q0 - pd.DateOffset(months=12))
            at = s.asof(q0)
            window = s[(s.index >= q0)
                       & (s.index <= q0 + pd.DateOffset(months=24))]
            peak_date = window.idxmax() if len(window) else None
            row[f"{key}_4q_before_pct"] = round(float(before), 2)
            row[f"{key}_at_start_pct"] = round(float(at), 2)
            row[f"{key}_peak_8q_pct"] = (round(float(window.max()), 2)
                                         if len(window) else None)
            row[f"{key}_peak_lag_q"] = (
                int(round((peak_date - q0).days / 91.3))
                if peak_date is not None else None)
        out.append(row)
    return out


def level_stats(s: pd.Series) -> dict:
    s = s.dropna()
    return {"current_pct": round(float(s.iloc[-1]), 2),
            "asof": str(s.index[-1].date()),
            "percentile": pctile(s, float(s.iloc[-1])),
            "median_pct": round(float(s.median()), 2),
            "max_pct": round(float(s.max()), 2),
            "max_date": str(s.idxmax().date()),
            "min_pct": round(float(s.min()), 2),
            "min_date": str(s.idxmin().date()),
            "start": str(s.index[0].date())}


def build(fred: pd.DataFrame) -> dict:
    tdsp, mdsp = quarterly(fred["TDSP"]), quarterly(fred["MDSP"])
    mort, card = quarterly(fred["DRSFRMACBS"]), quarterly(fred["DRCLACBS"])
    hh_mort = quarterly(fred["HHMSDODNS"])  # millones USD
    dspi_m = monthly(fred["DSPI"])          # miles de millones SAAR
    dspi_q = dspi_m.resample("QE").mean()
    dspi_q.index = dspi_q.index.to_period("Q").to_timestamp()
    mort_income = (hh_mort / (dspi_q * 1000) * 100).dropna()
    debt_gdp = quarterly(fred["HDTGPDUSQ163N"])
    usrec_m = monthly(fred["USREC"])
    usrec_q = usrec_m.resample("QE").max()
    usrec_q.index = usrec_q.index.to_period("Q").to_timestamp()

    episodes = delinq_around_recessions(mort, card, usrec_m)
    df = pd.DataFrame({"card": card}).dropna()
    rec_next8 = pd.Series(
        [float(usrec_q[(usrec_q.index > t)
                        & (usrec_q.index <= t + pd.DateOffset(months=24))]
               .max() > 0) if len(usrec_q[usrec_q.index > t]) >= 4
         else np.nan for t in df.index], index=df.index)
    buckets = []
    for name, lo, hi in BUCKETS:
        mask = (df["card"] >= lo) & (df["card"] < hi)
        rn = rec_next8[mask].dropna()
        fwd = df["card"].shift(-4)[mask].dropna()
        buckets.append({
            "bucket": name, "quarters": int(mask.sum()),
            "pct_recession_next8q": round(float(rn.mean()) * 100, 1)
            if len(rn) else None,
            "card_fwd4q_median_pct": round(float(fwd.median()), 2)
            if len(fwd) else None})
    grid = []
    for v in (1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"card_delinq_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "pct_recession_next8q": b["pct_recession_next8q"],
                     "card_fwd4q_median_pct": b["card_fwd4q_median_pct"]})
    # cambio 4T de morosidad vs recesión contemporánea/futura
    card_chg4 = card - card.shift(4)
    both = pd.DataFrame({"chg": card_chg4, "rec": usrec_q}).dropna()
    corr_same = float(both["chg"].corr(both["rec"]))
    fwd_rec = pd.DataFrame(
        {"chg": card_chg4,
         "rec": rec_next8.reindex(card_chg4.index)}).dropna()
    corr_fwd = float(fwd_rec["chg"].corr(fwd_rec["rec"]))
    cur = {
        "tdsp": level_stats(tdsp), "mdsp": level_stats(mdsp),
        "mort_delinq": level_stats(mort), "card_delinq": level_stats(card),
        "mort_income": level_stats(mort_income),
        "debt_gdp": level_stats(debt_gdp),
        "card_chg4_pp": round(float(card_chg4.dropna().iloc[-1]), 2),
        "mort_chg4_pp": round(float((mort - mort.shift(4)).dropna()
                                    .iloc[-1]), 2),
        "corr_card_chg4_recession_same": round(corr_same, 3),
        "corr_card_chg4_recession_next8q": round(corr_fwd, 3),
        "recessions_since_1991": len(episodes),
        "mort_peak_after_start": int(sum(
            e["mort_peak_lag_q"] > 0 for e in episodes)),
        "card_peak_after_start": int(sum(
            e["card_peak_lag_q"] > 0 for e in episodes)),
    }
    chart = pd.DataFrame({"tdsp": tdsp, "mdsp": mdsp}).dropna()
    delinq = pd.DataFrame({"mort": mort, "card": card})
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "TDSP, MDSP, DRSFRMACBS, DRCLACBS, "
                           "HHMSDODNS, DSPI, HDTGPDUSQ163N, USREC",
                 "cutoff": cur["card_delinq"]["asof"],
                 "note": "TDSP/MDSP y deuda/PIB desde 2005 (pocos "
                         "ciclos); morosidad = saldos en bancos "
                         "comerciales, no todo el crédito; NBER ex "
                         "post; buckets solapados"},
        "current": cur, "episodes": episodes, "buckets": buckets,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "tdsp": [round(float(v), 2) for v in chart["tdsp"]],
                   "mdsp": [round(float(v), 2) for v in chart["mdsp"]]},
        "delinq_series": {
            "dates": [str(x.date()) for x in delinq.index],
            "mort": [None if pd.isna(v) else round(float(v), 2)
                     for v in delinq["mort"]],
            "card": [None if pd.isna(v) else round(float(v), 2)
                     for v in delinq["card"]]},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred14(["TDSP", "MDSP", "DRSFRMACBS", "DRCLACBS",
                        "HHMSDODNS", "DSPI", "HDTGPDUSQ163N", "USREC"],
                       refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "household_summary.json", out)
    write_js(ROOT / "docs" / "household-data.js", "HOUSEHOLD_DATA", out)
    c = out["current"]
    print(f"TDSP {c['tdsp']['current_pct']}% ({c['tdsp']['asof']}, pct "
          f"{c['tdsp']['percentile']}) MDSP {c['mdsp']['current_pct']}% "
          f"morosidad hip {c['mort_delinq']['current_pct']}% tarjetas "
          f"{c['card_delinq']['current_pct']}% ({c['card_delinq']['asof']}) "
          f"hipoteca/ingreso {c['mort_income']['current_pct']}% "
          f"deuda/PIB {c['debt_gdp']['current_pct']}%")


if __name__ == "__main__":
    main()
