#!/usr/bin/env python3
"""LXXXIV. PIB real, nowcast GDPNow y regímenes de crecimiento vs SPY.

FRED: GDPC1 (nivel trimestral), A191RL1Q225SBEA (crecimiento
trimestral anualizado, vintage actual revisada), GDPNOW (nowcast de
Atlanta Fed archivado en FRED desde 2011; mismo trimestre que el
realizado) e INDPRO/PAYEMS como proxies mensuales. Precisión del
nowcast contra el realizado revisado (no contra el avance BEA:
mezcla de vintages declarada). Regímenes por crecimiento interanual
del PIB real con rezago de 1 trimestre (publicación) -> SPY +4
trimestres (yfinance, solapado, era SPY); retorno contemporáneo del
trimestre solo descriptivo. La curva ya se cubrió (XVII/XLV): aquí
manda el crecimiento, no el tipo. Escenario: crecimiento supuesto
-> bucket histórico (consulta de tabla).
Uso: macro/gdp_nowcast_regimes.py [--refresh]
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
from common.fred_wave20 import load_fred20, SOURCE as FRED_SOURCE

REGIMES = [("Contracción (<0%)", -np.inf, 0), ("Débil (0–2%)", 0, 2),
           ("Normal (2–3,5%)", 2, 3.5), ("Fuerte (>3,5%)", 3.5, np.inf)]


def regime_of(growth_pct: float) -> str:
    for name, lo, hi in REGIMES:
        if lo <= growth_pct < hi or (hi == np.inf and growth_pct >= lo):
            return name
    return REGIMES[0][0]


def nowcast_error(nowcast_pct: float, realized_pct: float) -> float:
    """Error en pp: realizado revisado menos nowcast."""
    return round(realized_pct - nowcast_pct, 2)


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    gdp = fred["GDPC1"].dropna()
    qoq = fred["A191RL1Q225SBEA"].dropna()
    yoy = (gdp.pct_change(4) * 100).dropna()
    now = fred["GDPNOW"].dropna()
    indpro = monthly(fred["INDPRO"])
    payems = monthly(fred["PAYEMS"])
    ind_yoy = (indpro.pct_change(12) * 100).dropna()
    pay_yoy = (payems.pct_change(12) * 100).dropna()
    pay_3m = ((payems / payems.shift(3)) ** 4 - 1) * 100

    # precisión nowcast: mismo trimestre, solo trimestres ya realizados
    nc = pd.DataFrame({"now": now, "real": qoq}).dropna()
    nc["err"] = nc["real"] - nc["now"]
    nc_ex = nc[~nc.index.isin(pd.to_datetime(
        ["2020-01-01", "2020-04-01", "2020-07-01"]))]
    accuracy = []
    for label, seg in [("2011–2019", nc[:"2019-12-31"]),
                       ("2020–2021", nc["2020-01-01":"2021-12-31"]),
                       ("2022–corte", nc["2022-01-01":]),
                       ("Total", nc), ("Total sin 2020T1–T3", nc_ex)]:
        accuracy.append({
            "sample": label, "quarters": int(len(seg)),
            "bias_pp": round(float(seg["err"].mean()), 2),
            "mae_pp": round(float(seg["err"].abs().mean()), 2),
            "rmse_pp": round(float(np.sqrt((seg["err"] ** 2).mean())), 2),
            "corr": round(float(seg["now"].corr(seg["real"])), 3)})
    worst = nc.reindex(nc["err"].abs().sort_values(
        ascending=False).index).head(3)
    worst_rows = [{"quarter": str(d.date()),
                   "nowcast_pct": round(float(r["now"]), 2),
                   "realized_pct": round(float(r["real"]), 2),
                   "error_pp": round(float(r["err"]), 2)}
                  for d, r in worst.iterrows()]

    # SPY trimestral (cierre de trimestre, índice = inicio de trimestre)
    spy = prices["SPY"].dropna().resample("QE").last().dropna()
    spy.index = spy.index.to_period("Q").to_timestamp()
    spy = spy[spy.index <= "2026-07-01"]  # último trimestre completo
    fwd4 = (spy.shift(-4) / spy - 1) * 100
    same_q = (spy.pct_change() * 100)
    lag = yoy.shift(1)
    regimes = []
    for name, lo, hi in REGIMES:
        m = (lag >= lo) & (lag < hi)
        f = fwd4[m].dropna()
        ms = (yoy >= lo) & (yoy < hi)
        s = same_q[ms].dropna()
        regimes.append({
            "regime": name, "quarters_spy": int(len(f)),
            "quarters_all": int(((yoy >= lo) & (yoy < hi)).sum()),
            "gdp_yoy_median_pct": round(float(yoy[ms].median()), 2),
            "spy_fwd4q_median_pct": round(float(f.median()), 2),
            "spy_fwd4q_pct_positive": round(float((f > 0).mean()) * 100, 1),
            "spy_same_q_median_pct": round(float(s.median()), 2)})

    cur = {
        "gdp_asof": str(gdp.index[-1].date()),
        "gdp_level_bn": round(float(gdp.iloc[-1]), 1),
        "gdp_qoq_ann_pct": round(float(qoq.iloc[-1]), 2),
        "gdp_yoy_pct": round(float(yoy.iloc[-1]), 2),
        "gdp_yoy_median_pct": round(float(yoy.median()), 2),
        "gdp_yoy_percentile": pctile(yoy, float(yoy.iloc[-1])),
        "gdp_yoy_min_pct": round(float(yoy.min()), 2),
        "gdp_yoy_min_date": str(yoy.idxmin().date()),
        "nowcast_asof": str(now.index[-1].date()),
        "nowcast_pct": round(float(now.iloc[-1]), 2),
        "nowcast_prev_pct": round(float(now.iloc[-2]), 2),
        "nowcast_quarters": int(len(nc)),
        "indpro_asof": str(indpro.index[-1].date()),
        "indpro_yoy_pct": round(float(ind_yoy.iloc[-1]), 2),
        "payems_asof": str(payems.index[-1].date()),
        "payems_yoy_pct": round(float(pay_yoy.iloc[-1]), 2),
        "payems_3m_ann_pct": round(float(pay_3m.dropna().iloc[-1]), 2),
        "corr_yoy_spy_fwd4q": round(float(lag.corr(fwd4)), 3),
        "corr_qoq_spy_same": round(float(qoq.corr(same_q)), 3),
        "quarters": int(len(yoy)),
    }
    grid = []
    for v in (-2, -1, 0, 1, 2, 3, 4, 5):
        r = next(x for x in regimes if x["regime"] == regime_of(v))
        grid.append({"growth_pct": v, "regime": r["regime"],
                     "quarters_spy": r["quarters_spy"],
                     "spy_fwd4q_median_pct": r["spy_fwd4q_median_pct"],
                     "spy_fwd4q_pct_positive":
                         r["spy_fwd4q_pct_positive"]})
    ind_q = ind_yoy.resample("QE").mean()
    ind_q.index = ind_q.index.to_period("Q").to_timestamp()
    chart = pd.DataFrame({"yoy": yoy, "now": now,
                          "ind": ind_q}).loc["1970-01-01":]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; SPY " + SOURCE,
                 "series": "GDPC1, A191RL1Q225SBEA, GDPNOW, INDPRO, "
                           "PAYEMS; SPY",
                 "cutoff": cur["gdp_asof"],
                 "note": "nowcast contra realizado revisado (vintage "
                         "actual), no contra avance BEA; regímenes "
                         "con rezago 1T, SPY forward solapado era SPY; "
                         "proxies mensuales no son un nowcast propio"},
        "current": cur, "regimes": regimes, "accuracy": accuracy,
        "worst_errors": worst_rows, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "yoy": col("yoy"), "now": col("now"),
                   "ind": col("ind")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred20(["GDPC1", "A191RL1Q225SBEA", "GDPNOW", "INDPRO",
                        "PAYEMS"], refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave20.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "gdpnow_summary.json", out)
    write_js(ROOT / "docs" / "gdpnow-data.js", "GDPNOW_DATA", out)
    c = out["current"]
    print(f"PIB real {c['gdp_qoq_ann_pct']}% anualizado, "
          f"{c['gdp_yoy_pct']}% i.a. al {c['gdp_asof']}; GDPNow "
          f"{c['nowcast_pct']}% ({c['nowcast_asof']}); INDPRO "
          f"{c['indpro_yoy_pct']}% i.a.; precisión "
          f"{[(a['sample'], a['mae_pp']) for a in out['accuracy']]}; "
          f"regímenes {[(r['regime'], r['spy_fwd4q_median_pct']) for r in out['regimes']]}")


if __name__ == "__main__":
    main()
