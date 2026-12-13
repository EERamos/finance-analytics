#!/usr/bin/env python3
"""CXXX. Apertura comercial: exportaciones e importaciones / PIB.

FRED serie a serie trimestral SAAR desde 1947: EXPGS/IMPGS/
NETEXP (bienes+servicios), A253RC1Q027SBEA/A255RC1Q027SBEA
(bienes; servicios = residuo etiquetado total menos bienes),
EXPGSC1/IMPGSC1 (real encadenado), GDP/GDPC1/USREC, más SPY
trimestral. La balanza y el pass-through ya mandaron en la
LX (ola 15) y los términos de intercambio en la CIV; aquí
manda la apertura bruta (X+M)/PIB y su composición
bienes/servicios: cuánto comercio hay, no cuánto se gana o
pierde neto. Buckets de apertura (rezago 1 trimestre) ->
PIB real +4t, SPY +4t y recesión (solapado).
Uso: macro/trade_openness_gdp.py [--refresh]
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
from common.fred_wave29 import load_fred29, SOURCE as FRED_SOURCE

BUCKETS = [("Apertura <18% PIB", -np.inf, 18), ("18–24%", 18, 24),
           ("24–28%", 24, 28), ("Apertura >28% PIB", 28, np.inf)]


def bucket_of(openness_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= openness_pct < hi or (hi == np.inf
                                       and openness_pct >= lo):
            return name
    return BUCKETS[0][0]


def openness_pct(exports_busd: float, imports_busd: float,
                 gdp_busd: float) -> float:
    """Apertura bruta = (exportaciones + importaciones) / PIB (%)."""
    return round((exports_busd + imports_busd) / gdp_busd * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    exp, imp, net = (quarterly(fred["EXPGS"]), quarterly(fred["IMPGS"]),
                     quarterly(fred["NETEXP"]))
    exp_g, imp_g = (quarterly(fred["A253RC1Q027SBEA"]),
                    quarterly(fred["A255RC1Q027SBEA"]))
    exp_r, imp_r = quarterly(fred["EXPGSC1"]), quarterly(fred["IMPGSC1"])
    gdp, gdpc1 = quarterly(fred["GDP"]), quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    exp_s, imp_s = exp / gdp * 100, imp / gdp * 100
    openness = exp_s + imp_s
    exp_g_s, imp_g_s = exp_g / gdp * 100, imp_g / gdp * 100
    exp_sv_s, imp_sv_s = exp_s - exp_g_s, imp_s - imp_g_s
    net_s = net / gdp * 100
    goods_bal_s, serv_bal_s = exp_g_s - imp_g_s, exp_sv_s - imp_sv_s
    exp_r_yoy = exp_r.pct_change(4) * 100
    imp_r_yoy = imp_r.pct_change(4) * 100

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": openness.shift(1), "gdp": gdp_fwd4,
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "gdp", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "openness_median_pct": round(float(seg["x"].median()), 2),
            "gdp_fwd4_median_pct": round(float(seg["gdp"].median()), 2),
            "spy_quarters": int(seg["spy"].notna().sum()),
            "spy_fwd4_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": round(float(seg["rec"].mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("1947-01-01", "1969-12-31", "1947–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2019-12-31", "1990–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = openness[lo:hi].dropna()
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "openness_median_pct": round(float(seg.median()), 2),
            "openness_end_pct": round(float(seg.iloc[-1]), 2),
            "exp_median_pct": round(float(exp_s[lo:hi].median()), 2),
            "imp_median_pct": round(float(imp_s[lo:hi].median()), 2),
            "net_median_pct": round(float(net_s[lo:hi].median()), 2)})

    last = exp.dropna().index[-1]
    cur = {
        "asof": str(last.date()),
        "exp_share_pct": round(float(exp_s.loc[last]), 2),
        "exp_percentile": pctile(exp_s, float(exp_s.loc[last])),
        "imp_share_pct": round(float(imp_s.loc[last]), 2),
        "imp_percentile": pctile(imp_s, float(imp_s.loc[last])),
        "openness_pct": openness_pct(float(exp.loc[last]),
                                     float(imp.loc[last]),
                                     float(gdp.loc[last])),
        "openness_percentile": pctile(openness, float(openness.loc[last])),
        "openness_max_pct": round(float(openness.max()), 2),
        "openness_max_date": str(openness.idxmax().date()),
        "openness_min_pct": round(float(openness.min()), 2),
        "openness_min_date": str(openness.idxmin().date()),
        "openness_median_pct": round(float(openness.median()), 2),
        "exp_goods_share_pct": round(float(exp_g_s.loc[last]), 2),
        "imp_goods_share_pct": round(float(imp_g_s.loc[last]), 2),
        "exp_services_share_pct": round(float(exp_sv_s.loc[last]), 2),
        "imp_services_share_pct": round(float(imp_sv_s.loc[last]), 2),
        "net_share_pct": round(float(net_s.loc[last]), 2),
        "goods_balance_share_pct": round(float(goods_bal_s.loc[last]), 2),
        "services_balance_share_pct": round(float(serv_bal_s.loc[last]), 2),
        "exp_real_yoy_pct": round(float(exp_r_yoy.loc[last]), 2),
        "imp_real_yoy_pct": round(float(imp_r_yoy.loc[last]), 2),
        "exp_yoy_pct": round(float(exp.pct_change(4).loc[last] * 100), 2),
        "imp_yoy_pct": round(float(imp.pct_change(4).loc[last] * 100), 2),
        "quarters": int(len(df)),
        "corr_openness_net": round(float(openness.corr(net_s)), 3),
        "corr_exp_imp_share": round(float(exp_s.corr(imp_s)), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(openness.loc[last])),
    }
    grid = []
    for v in (12, 16, 18, 21, 24, 26, 28, 31):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"openness_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"exports": exp_s, "imports": imp_s,
                          "openness": openness}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "EXPGS, IMPGS, NETEXP, A253RC1Q027SBEA, "
                           "A255RC1Q027SBEA, EXPGSC1, IMPGSC1, GDP, "
                           "GDPC1, USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "apertura bruta (X+M)/PIB y composición "
                         "bienes/servicios (servicios residuo "
                         "etiquetado); balanza ya en LX y términos "
                         "en CIV; buckets rezagados 1 trimestre, "
                         "forward solapado, SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "exports": col("exports"), "imports": col("imports"),
                   "openness": col("openness")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    ids = ["EXPGS", "IMPGS", "NETEXP", "A253RC1Q027SBEA",
           "A255RC1Q027SBEA", "EXPGSC1", "IMPGSC1", "GDP",
           "GDPC1", "USREC"]
    fred = load_fred29(ids, refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave29.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "tradeopenness_summary.json", out)
    write_js(ROOT / "docs" / "tradeopenness-data.js",
             "TRADEOPENNESS_DATA", out)
    c = out["current"]
    print(f"Apertura al {c['asof']}: exportaciones {c['exp_share_pct']}% PIB, "
          f"importaciones {c['imp_share_pct']}%, apertura {c['openness_pct']}% "
          f"(p{c['openness_percentile']}, máx {c['openness_max_pct']}% en "
          f"{c['openness_max_date']}), neto {c['net_share_pct']}% "
          f"(bienes {c['goods_balance_share_pct']}%, servicios "
          f"{c['services_balance_share_pct']}%); forward SPY "
          f"{c['corr_forward_spy']}; buckets SPY+4t "
          f"{[b['spy_fwd4_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
