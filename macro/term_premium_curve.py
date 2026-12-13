#!/usr/bin/env python3
"""XLV. Prima por plazo y descomposición de la curva (FRED, real).

Spreads T10Y2Y y T10Y3M (diarios; episodios sobre media mensual <0,
fusionando huecos <=3 meses) contrastados con inicios de recesión
NBER (USREC, ex post): adelanto en meses desde el inicio del
episodio, falsas alarmas sin recesión en 24 meses. Descomposición
ACM: rendimiento 10a (DGS10) = componente de expectativas (media
esperada de tipos cortos, modelo) + prima por plazo THREEFYTP10
(estimación de modelo de la Fed de NY, no observable). Escenario:
prima supuesta -> 10a implícito manteniendo expectativas.
Uso: .venv/bin/python macro/term_premium_curve.py [--refresh]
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
from common.fred_wave12 import load_fred12, SOURCE as FRED_SOURCE


def implied_10y(expectations_pct: float, term_premium_pct: float) -> float:
    """10a implícito = expectativas + prima por plazo (identidad ACM)."""
    return round(expectations_pct + term_premium_pct, 3)


def recession_starts(usrec: pd.Series) -> list:
    u = usrec.dropna()
    return list(u.index[(u == 1) & (u.shift(1).fillna(0) == 0)])


def inversion_episodes(spread_m: pd.Series, usrec: pd.Series,
                       merge_gap: int = 3, window_m: int = 24) -> list:
    """Episodios de inversión (media mensual <0) y adelanto a recesión.

    Huecos positivos de <=merge_gap meses dentro de un episodio se
    fusionan (la curva parpadea cerca de cero). Adelanto = meses
    desde el primer mes invertido hasta el siguiente inicio NBER si
    cae en <=window_m meses; si no, falsa alarma en esa ventana.
    """
    s = spread_m.dropna()
    inv = (s < 0)
    starts = recession_starts(usrec)
    eps, i = [], 0
    idx = list(s.index)
    while i < len(idx):
        if not inv.iloc[i]:
            i += 1
            continue
        j, last_inv = i, i
        while j + 1 < len(idx):
            if inv.iloc[j + 1]:
                j += 1
                last_inv = j
            elif j + 1 - last_inv <= merge_gap and \
                    inv.iloc[j + 2:j + 2 + merge_gap].any():
                j += 1
            else:
                break
        start, end = idx[i], idx[last_inv]
        nxt = [r for r in starts if r >= start]
        lead = None
        if nxt:
            lead_m = (nxt[0].year - start.year) * 12 + nxt[0].month - start.month
            if lead_m <= window_m:
                lead = int(lead_m)
        eps.append({
            "start": str(start.date()), "end": str(end.date()),
            "months_inverted": int(inv.iloc[i:last_inv + 1].sum()),
            "min_spread_pp": round(float(s.iloc[i:last_inv + 1].min()), 2),
            "lead_to_recession_m": lead,
            "recession_start": (str(nxt[0].date())
                                if lead is not None else None),
            "false_alarm_24m": lead is None,
        })
        i = last_inv + 1
    return eps


def _monthly_mean(s: pd.Series) -> pd.Series:
    m = s.dropna().resample("ME").mean()
    return m[m.index <= pd.Timestamp("2026-11-30")]


def build(fred: pd.DataFrame) -> dict:
    t2, t3 = fred["T10Y2Y"].dropna(), fred["T10Y3M"].dropna()
    tp, dgs10, dgs2 = (fred["THREEFYTP10"].dropna(),
                       fred["DGS10"].dropna(), fred["DGS2"].dropna())
    usrec = monthly(fred["USREC"])
    # descomposición en la última fecha común DGS10/TP
    common = pd.DataFrame({"dgs10": dgs10, "tp": tp}).dropna()
    last_common = common.iloc[-1]
    expectations = float(last_common["dgs10"] - last_common["tp"])
    eps2 = inversion_episodes(_monthly_mean(t2), usrec)
    eps3 = inversion_episodes(_monthly_mean(t3), usrec)
    leads2 = [e["lead_to_recession_m"] for e in eps2
              if e["lead_to_recession_m"] is not None]
    leads3 = [e["lead_to_recession_m"] for e in eps3
              if e["lead_to_recession_m"] is not None]
    tp_m = _monthly_mean(tp)
    exp_m = (_monthly_mean(dgs10) - tp_m).dropna()
    eras = []
    for name, a, b in [("1982–1999", 1982, 1999),
                       ("2000–2007", 2000, 2007), ("2008–2019", 2008, 2019),
                       ("2020–2026", 2020, 2026)]:
        seg = _monthly_mean(t3)
        seg = seg[(seg.index.year >= a) & (seg.index.year <= b)]
        eras.append({"era": name, "months": int(len(seg)),
                     "t10y3m_median_pp": round(float(seg.median()), 2),
                     "pct_months_inverted": round(
                         float((seg < 0).mean()) * 100, 1)})
    cur = {
        "t10y2y_pp": round(float(t2.iloc[-1]), 2),
        "t10y2y_asof": str(t2.index[-1].date()),
        "t10y3m_pp": round(float(t3.iloc[-1]), 2),
        "t10y3m_asof": str(t3.index[-1].date()),
        "dgs10_pct": round(float(dgs10.iloc[-1]), 2),
        "dgs10_asof": str(dgs10.index[-1].date()),
        "dgs2_pct": round(float(dgs2.iloc[-1]), 2),
        "term_premium_pct": round(float(tp.iloc[-1]), 2),
        "term_premium_asof": str(tp.index[-1].date()),
        "term_premium_percentile": pctile(tp, float(tp.iloc[-1])),
        "term_premium_min_pct": round(float(tp.min()), 2),
        "term_premium_min_date": str(tp.idxmin().date()),
        "term_premium_max_pct": round(float(tp.max()), 2),
        "term_premium_max_date": str(tp.idxmax().date()),
        "term_premium_median_pct": round(float(tp.median()), 2),
        "pct_days_tp_negative": round(float((tp < 0).mean()) * 100, 1),
        "decomp_asof": str(common.index[-1].date()),
        "decomp_dgs10_pct": round(float(last_common["dgs10"]), 2),
        "expectations_pct": round(expectations, 3),
        "pct_days_t10y2y_inverted": round(float((t2 < 0).mean()) * 100, 1),
        "pct_days_t10y3m_inverted": round(float((t3 < 0).mean()) * 100, 1),
        "t10y2y_min_pp": round(float(t2.min()), 2),
        "t10y2y_min_date": str(t2.idxmin().date()),
        "t10y3m_min_pp": round(float(t3.min()), 2),
        "t10y3m_min_date": str(t3.idxmin().date()),
        "last_inversion_end_10y2y": eps2[-1]["end"] if eps2 else None,
        "last_inversion_end_10y3m": eps3[-1]["end"] if eps3 else None,
    }
    def lead_stats(leads, eps):
        return {"episodes": len(eps), "with_recession_24m": len(leads),
                "false_alarms_24m": len(eps) - len(leads),
                "lead_median_m": (round(float(np.median(leads)), 1)
                                  if leads else None),
                "lead_min_m": min(leads) if leads else None,
                "lead_max_m": max(leads) if leads else None,
                "longest_episode_months": max(
                    e["months_inverted"] for e in eps)}
    stats = {"t10y2y": lead_stats(leads2, eps2),
             "t10y3m": lead_stats(leads3, eps3), "eras_t10y3m": eras,
             "corr_tp_vs_dgs10_monthly": round(
                 float(pd.DataFrame({"tp": tp_m, "d": _monthly_mean(dgs10)})
                       .dropna().corr().iloc[0, 1]), 3),
             "expectations_median_pct": round(float(exp_m.median()), 2),
             "recession_starts_since_1962": len(
                 [r for r in recession_starts(usrec) if r.year >= 1962])}
    grid = [{"term_premium_pct": round(float(x), 1),
             "implied_10y_pct": implied_10y(round(expectations, 3),
                                            float(x))}
            for x in np.arange(-1.0, 2.51, 0.5)]
    series = pd.DataFrame({"t10y2y": _monthly_mean(t2),
                           "t10y3m": _monthly_mean(t3),
                           "tp": tp_m}).dropna(how="all")
    series = series[series.index >= "1962-01-01"]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in series[name]]
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "T10Y2Y, T10Y3M, THREEFYTP10 (ACM), DGS10, "
                           "DGS2, USREC",
                 "cutoff": cur["t10y2y_asof"],
                 "note": "Prima por plazo = estimación de modelo ACM, no "
                         "observable; episodios sobre media mensual <0 "
                         "fusionando huecos <=3 meses; NBER ex post"},
        "current": cur, "stats": stats,
        "episodes_10y2y": eps2, "episodes_10y3m": eps3,
        "scenario_grid": grid,
        "series": {"dates": [str(d.date()) for d in series.index],
                   "t10y2y": col("t10y2y"), "t10y3m": col("t10y3m"),
                   "term_premium": col("tp")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred12(["T10Y2Y", "T10Y3M", "THREEFYTP10", "DGS10",
                        "DGS2", "USREC"], refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "termpremium_summary.json", out)
    write_js(ROOT / "docs" / "termp-data.js", "TERMP_DATA", out)
    c = out["current"]
    print(f"10a-2a {c['t10y2y_pp']} pp 10a-3m {c['t10y3m_pp']} pp "
          f"TP {c['term_premium_pct']}% ({c['term_premium_asof']}) "
          f"expectativas {c['expectations_pct']}%")


if __name__ == "__main__":
    main()
