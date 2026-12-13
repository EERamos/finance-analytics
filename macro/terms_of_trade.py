#!/usr/bin/env python3
"""CIV. Términos de intercambio: precios de exportación/importación.

FRED mensual serie a serie: IQ (índice de precios de exportación,
BLS) e IR (precios de importación). IR ya se usó en la sección LX
(pass-through importación -> IPC y balanza); aquí la pregunta es
otra: el cociente IQ/IR (términos de intercambio: cuánto compra
una unidad exportada en importaciones) como ingreso real externo.
¿Mejora cuando el dólar cae, coincide con la balanza y ordena el
IPC forward o solo marca el ciclo de commodities? Interanuales,
buckets del cambio interanual de los términos rezagados 1 mes
(publicación) -> IPC +12m y su cambio, dólar amplio (DTWEXBGS)
+12m y recesión en 12m (solapado). Escenario: cambio supuesto de
los términos -> bucket. Sin deflactar nada más: índices de precios
de comercio, no volúmenes.
Uso: macro/terms_of_trade.py [--refresh]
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
from common.fred_wave24 import load_fred24, SOURCE as FRED_SOURCE

BUCKETS = [("Deterioro (<−3%)", -np.inf, -3),
           ("Suave (−3–0%)", -3, 0),
           ("Mejora (0–3%)", 0, 3),
           ("Mejora fuerte (>3%)", 3, np.inf)]


def bucket_of(tot_yoy_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= tot_yoy_pct < hi or (hi == np.inf
                                      and tot_yoy_pct >= lo):
            return name
    return BUCKETS[0][0]


def terms_of_trade(export_px: float, import_px: float) -> float:
    """Términos = exportación/importación x 100 (índice)."""
    return round(export_px / import_px * 100, 2)


def build(fred: pd.DataFrame) -> dict:
    exp = monthly(fred["IQ"])
    imp = monthly(fred["IR"])
    # huecos tempranos: calendario mensual para interanual de 12 meses
    idx = pd.date_range(max(exp.index[0], imp.index[0]),
                        min(exp.index[-1], imp.index[-1]), freq="ME")
    exp, imp = exp.reindex(idx), imp.reindex(idx)
    tot = exp / imp * 100
    exp_yoy = exp.pct_change(12) * 100
    imp_yoy = imp.pct_change(12) * 100
    tot_yoy = tot.pct_change(12) * 100
    cpi = monthly(fred["CPIAUCSL"]).reindex(
        pd.date_range(monthly(fred["CPIAUCSL"]).index[0],
                      monthly(fred["CPIAUCSL"]).index[-1], freq="ME"))
    cpi_yoy = cpi.pct_change(12) * 100
    dollar = fred["DTWEXBGS"].dropna().resample("ME").mean()
    dollar = dollar[dollar.index <= "2026-11-30"]
    dollar_yoy = dollar.pct_change(12) * 100
    balance = monthly(fred["BOPGSTB"]) / 1000.0  # miles M USD/mes
    usrec = monthly(fred["USREC"])

    cpi_fwd12 = cpi_yoy.shift(-12)
    cpi_chg12 = cpi_yoy.shift(-12) - cpi_yoy
    dollar_fwd12 = dollar_yoy.shift(-12)
    rec_fwd12 = usrec.shift(-1).rolling(12).max().shift(-11)
    df = pd.DataFrame({"tot": tot_yoy.shift(1), "cpi": cpi_fwd12,
                       "chg": cpi_chg12, "usd": dollar_fwd12,
                       "rec": rec_fwd12}).dropna(subset=["tot", "cpi",
                                                         "chg", "rec"])

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["tot"] >= lo) & (df["tot"] < hi)]
        usd = seg["usd"].dropna()
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "tot_median_pct": round(float(seg["tot"].median()), 2),
            "cpi_fwd12_median_pct": round(float(seg["cpi"].median()), 2),
            "cpi_chg12_median_pp": round(float(seg["chg"].median()), 2),
            "dollar_fwd12_median_pct": (
                round(float(usd.median()), 2) if len(usd) else None),
            "recession_share_pct": round(
                float(seg["rec"].mean()) * 100, 1)})

    common = pd.DataFrame({"tot": tot_yoy, "cpi": cpi_yoy,
                           "usd": dollar_yoy}).dropna(subset=["tot", "cpi"])
    lags = {k: float(common["tot"].corr(common["cpi"].shift(-k)))
            for k in range(-12, 13)}
    best_lag = max(lags, key=lambda k: lags[k])
    usd_common = common.dropna(subset=["usd"])
    bal12 = balance.rolling(12).sum()
    bal_common = pd.DataFrame({"tot": tot_yoy, "bal": bal12}).dropna()

    eras = []
    for lo, hi, label in [("1983-01-01", "1999-12-31", "1983–1999"),
                          ("2000-01-01", "2007-12-31", "2000–2007"),
                          ("2008-01-01", "2019-12-31", "2008–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = tot_yoy[lo:hi].dropna()
        if seg.empty:
            continue
        eras.append({
            "era": label, "months": int(len(seg)),
            "tot_median_pct": round(float(seg.median()), 2),
            "exp_median_pct": round(float(exp_yoy[lo:hi].median()), 2),
            "imp_median_pct": round(float(imp_yoy[lo:hi].median()), 2),
            "share_negative_pct": round(
                float((seg < 0).mean()) * 100, 1)})

    last = tot.dropna().index[-1]
    # oct-2025 sin dato en IQ/IR: el interanual válido llega a 2026-09
    yoy_last = tot_yoy.dropna().index[-1]
    cur = {
        "asof": str(last.date()),
        "export_px": round(float(exp.loc[last]), 1),
        "import_px": round(float(imp.loc[last]), 1),
        "tot_index": terms_of_trade(float(exp.loc[last]),
                                    float(imp.loc[last])),
        "tot_percentile": pctile(tot, float(tot.loc[last])),
        "yoy_asof": str(yoy_last.date()),
        "export_yoy_pct": round(float(exp_yoy.loc[yoy_last]), 2),
        "import_yoy_pct": round(float(imp_yoy.loc[yoy_last]), 2),
        "tot_yoy_pct": round(float(tot_yoy.loc[yoy_last]), 2),
        "tot_yoy_percentile": pctile(tot_yoy,
                                     float(tot_yoy.loc[yoy_last])),
        "gap_pp": round(float(exp_yoy.loc[yoy_last]
                              - imp_yoy.loc[yoy_last]), 2),
        "cpi_yoy_pct": round(float(cpi_yoy.dropna().iloc[-1]), 2),
        "cpi_asof": str(cpi_yoy.dropna().index[-1].date()),
        "dollar_yoy_pct": round(float(dollar_yoy.dropna().iloc[-1]), 2),
        "balance_12m_busd": round(float(bal12.dropna().iloc[-1]), 1),
        "balance_asof": str(bal12.dropna().index[-1].date()),
        "tot_max": round(float(tot.max()), 1),
        "tot_max_date": str(tot.idxmax().date()),
        "tot_min": round(float(tot.min()), 1),
        "tot_min_date": str(tot.idxmin().date()),
        "tot_yoy_max_pct": round(float(tot_yoy.max()), 2),
        "tot_yoy_max_date": str(tot_yoy.idxmax().date()),
        "tot_yoy_min_pct": round(float(tot_yoy.min()), 2),
        "tot_yoy_min_date": str(tot_yoy.idxmin().date()),
        "share_negative_pct": round(
            float((tot_yoy.dropna() < 0).mean()) * 100, 1),
        "months": int(len(df)),
        "corr_tot_cpi": round(float(common["tot"].corr(
            common["cpi"])), 3),
        "corr_tot_dollar": round(float(usd_common["tot"].corr(
            usd_common["usd"])), 3),
        "corr_tot_balance": round(float(bal_common["tot"].corr(
            bal_common["bal"])), 3),
        "corr_forward_cpi_chg": round(float(df["tot"].corr(
            df["chg"])), 3),
        "best_lag_months": int(best_lag),
        "best_lag_corr": round(lags[best_lag], 3),
        "bucket_now": bucket_of(float(tot_yoy.loc[yoy_last])),
    }
    grid = []
    for v in (-10, -5, -3, -1.5, 0, 1.5, 3, 5, 10):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"tot_yoy_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "cpi_fwd12_median_pct": b["cpi_fwd12_median_pct"],
                     "cpi_chg12_median_pp": b["cpi_chg12_median_pp"],
                     "dollar_fwd12_median_pct":
                         b["dollar_fwd12_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"exp": exp_yoy, "imp": imp_yoy,
                          "tot": tot_yoy}).dropna(how="all")
    chart = chart[chart.index >= "1983-01-01"]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "IQ, IR, BOPGSTB, DTWEXBGS, CPIAUCSL, USREC",
                 "cutoff": cur["asof"],
                 "note": "términos = IQ/IR x100; IR ya fue pass-"
                         "through en la sección LX; buckets rezagados "
                         "1 mes por publicación, forward solapado; "
                         "precios de comercio, no volúmenes"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "exp": col("exp"), "imp": col("imp"),
                   "tot": col("tot")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred24(["IQ", "IR", "BOPGSTB", "DTWEXBGS",
                        "CPIAUCSL", "USREC"], refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "termstrade_summary.json", out)
    write_js(ROOT / "docs" / "termstrade-data.js",
             "TERMSTRADE_DATA", out)
    c = out["current"]
    print(f"Términos al {c['asof']}: índice {c['tot_index']} "
          f"({c['tot_yoy_pct']}% i.a. al {c['yoy_asof']}, percentil "
          f"{c['tot_yoy_percentile']}), exportación "
          f"{c['export_yoy_pct']}% vs importación "
          f"{c['import_yoy_pct']}%; corr. con IPC {c['corr_tot_cpi']}, "
          f"con dólar {c['corr_tot_dollar']}, con balanza 12m "
          f"{c['corr_tot_balance']}; buckets IPC+12m "
          f"{[b['cpi_fwd12_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
