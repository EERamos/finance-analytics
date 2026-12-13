#!/usr/bin/env python3
"""CXX. Patrimonio neto de los hogares (Z.1) y efecto riqueza.

FRED serie a serie trimestral NSA (millones USD, fin de periodo):
TNWBSHNO (patrimonio neto hogares + sin ánimo de lucro, desde
1945), TFAABSHNO (activos financieros), TABSHNO (activos
totales; pasivos derivados = totales − patrimonio), OEHRENWBSHNO
(equity inmobiliario de propietarios) y HOEREPHRE (equity como
% del inmobiliario), más DSPI (media trimestral, miles M SAAR),
GDP (nominal SAAR), PCEC96 (PCE real mensual, media trimestral,
desde 2007) y USREC, más SPY yfinance trimestral sin trimestre
parcial. Deuda, servicio y morosidad ya mandaron en la LIV; aquí
manda el stock: patrimonio/ingreso disponible, patrimonio/PIB,
composición financiera contra inmobiliaria y si un año de
riqueza creciente adelanta consumo (efecto riqueza) o solo marca
bolsa ya subida. Buckets del cambio interanual del patrimonio
(rezago 1 trimestre por publicación Z.1) -> PCE real +4t (solo
desde 2007, submuestra declarada), SPY +4t (desde 1993) y
recesión en 4t, historia completa, solapado. Los id
BOGZ1FL154090005(Q) y afines devuelven HTML de error en FRED
(verificado 2026-12-13): se usan los id TNWBSHNO/TFAABSHNO/
TABSHNO/OEHRENWBSHNO vigentes. Escenario: cambio supuesto.
Uso: macro/household_net_worth.py [--refresh]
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
from common.fred_wave27 import load_fred27, SOURCE as FRED_SOURCE

BUCKETS = [("Destrucción (<0%)", -np.inf, 0),
           ("Crecimiento (0–5%)", 0, 5),
           ("Fuerte (5–10%)", 5, 10),
           ("Euforia (>10%)", 10, np.inf)]


def bucket_of(wealth_yoy_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= wealth_yoy_pct < hi or (hi == np.inf
                                         and wealth_yoy_pct >= lo):
            return name
    return BUCKETS[0][0]


def ratio_pct(stock_musd: float, flow_busd_saar: float) -> float:
    """Stock (millones USD) como % de un flujo SAAR (miles M)."""
    return round(stock_musd / (flow_busd_saar * 1000) * 100, 1)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    nw = quarterly(fred["TNWBSHNO"])             # millones USD NSA
    fin = quarterly(fred["TFAABSHNO"])
    assets = quarterly(fred["TABSHNO"])
    equity_re = quarterly(fred["OEHRENWBSHNO"])
    equity_pct = quarterly(fred["HOEREPHRE"])    # % del inmobiliario
    dspi_q = monthly(fred["DSPI"]).resample("QE").mean()
    gdp = quarterly(fred["GDP"])                 # miles M SAAR
    pce_real_q = monthly(fred["PCEC96"]).resample("QE").mean()
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]   # sin trimestre parcial

    nw_dspi = nw / (dspi_q * 1000) * 100
    nw_gdp = nw / (gdp * 1000) * 100
    fin_share = fin / assets * 100
    equity_share_nw = equity_re / nw * 100
    liab = assets - nw                           # derivado, etiquetado
    liab_assets = liab / assets * 100
    nw_yoy = nw.pct_change(4) * 100
    nw_qoq = nw.pct_change(1) * 100

    pce_fwd4 = (pce_real_q.shift(-4) / pce_real_q - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": nw_yoy.shift(1), "pce": pce_fwd4,
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "rec"])

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "wealth_median_pct": round(float(seg["x"].median()), 2),
            "pce_quarters": int(seg["pce"].notna().sum()),
            "pce_fwd4_median_pct": round(
                float(seg["pce"].median()), 2),
            "spy_quarters": int(seg["spy"].notna().sum()),
            "spy_fwd4_median_pct": round(
                float(seg["spy"].median()), 2),
            "recession_share_pct": round(
                float(seg["rec"].mean()) * 100, 1)})

    common = pd.DataFrame({
        "nw_yoy": nw_yoy,
        "pce_yoy": pce_real_q.pct_change(4) * 100,
        "nw_dspi": nw_dspi}).dropna(subset=["nw_yoy"])
    eras = []
    for lo, hi, label in [("1945-01-01", "1969-12-31", "1945–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2019-12-31", "1990–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = nw_dspi[lo:hi].dropna()
        if seg.empty:
            continue
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "nw_dspi_median_pct": round(float(seg.median()), 1),
            "nw_dspi_end_pct": round(float(seg.iloc[-1]), 1),
            "nw_yoy_median_pct": round(
                float(nw_yoy[lo:hi].median()), 2),
            "fin_share_median_pct": round(
                float(fin_share[lo:hi].median()), 1)})

    last = nw.index[-1]
    peak = nw.idxmax()
    cur = {
        "asof": str(last.date()),
        "nw_trn": round(float(nw.loc[last]) / 1e6, 2),
        "nw_qoq_pct": round(float(nw_qoq.loc[last]), 2),
        "nw_yoy_pct": round(float(nw_yoy.loc[last]), 2),
        "nw_peak_trn": round(float(nw.max()) / 1e6, 2),
        "nw_peak_date": str(peak.date()),
        "nw_dspi_pct": ratio_pct(float(nw.loc[last]),
                                 float(dspi_q.loc[last])),
        "nw_dspi_percentile": pctile(nw_dspi, float(nw_dspi.loc[last])),
        "nw_dspi_max_pct": round(float(nw_dspi.max()), 1),
        "nw_dspi_max_date": str(nw_dspi.idxmax().date()),
        "nw_dspi_median_pct": round(float(nw_dspi.median()), 1),
        "nw_gdp_pct": ratio_pct(float(nw.loc[last]),
                                float(gdp.loc[last])),
        "fin_trn": round(float(fin.loc[last]) / 1e6, 2),
        "fin_share_pct": round(float(fin_share.loc[last]), 1),
        "assets_trn": round(float(assets.loc[last]) / 1e6, 2),
        "liab_trn": round(float(liab.loc[last]) / 1e6, 2),
        "liab_assets_pct": round(float(liab_assets.loc[last]), 1),
        "equity_re_trn": round(float(equity_re.loc[last]) / 1e6, 2),
        "equity_share_nw_pct": round(
            float(equity_share_nw.loc[last]), 1),
        "equity_pct_re": round(float(equity_pct.loc[last]), 1),
        "equity_pct_max": round(float(equity_pct.max()), 1),
        "equity_pct_min": round(float(equity_pct.min()), 1),
        "equity_pct_min_date": str(equity_pct.idxmin().date()),
        "quarters": int(len(df)),
        "corr_wealth_pce_yoy": round(
            float(common["nw_yoy"].corr(common["pce_yoy"])), 3),
        "corr_forward_pce": round(float(df["x"].corr(df["pce"])), 3),
        "pce_quarters": int(df["pce"].notna().sum()),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(nw_yoy.loc[last])),
    }
    grid = []
    for v in (-15, -10, -5, 0, 2.5, 5, 7.5, 10, 15, 20):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"wealth_yoy_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "pce_fwd4_median_pct": b["pce_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"nw_dspi": nw_dspi,
                          "nw_gdp": nw_gdp}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 1)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "TNWBSHNO, TFAABSHNO, TABSHNO, "
                           "OEHRENWBSHNO, HOEREPHRE, DSPI, GDP, "
                           "PCEC96, USREC; SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "stock Z.1 NSA fin de periodo (millones "
                         "USD) sobre flujos SAAR; pasivos "
                         "derivados activos − patrimonio; deuda/"
                         "morosidad ya en LIV, aquí stock y "
                         "efecto riqueza; buckets rezagados 1 "
                         "trimestre, forward solapado, PCE real "
                         "submuestra desde 2007 y SPY desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "nw_dspi": col("nw_dspi"), "nw_gdp": col("nw_gdp")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred27(["TNWBSHNO", "TFAABSHNO", "TABSHNO",
                        "OEHRENWBSHNO", "HOEREPHRE", "DSPI", "GDP",
                        "PCEC96", "USREC"], refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave27.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "networth_summary.json", out)
    write_js(ROOT / "docs" / "networth-data.js", "NETWORTH_DATA", out)
    c = out["current"]
    print(f"Patrimonio neto al {c['asof']}: {c['nw_trn']} billones USD "
          f"({c['nw_qoq_pct']}% trimestral, {c['nw_yoy_pct']}% i.a.; "
          f"pico {c['nw_peak_trn']} en {c['nw_peak_date']}), "
          f"{c['nw_dspi_pct']}% del ingreso disponible "
          f"(p{c['nw_dspi_percentile']}, máx {c['nw_dspi_max_pct']}% "
          f"en {c['nw_dspi_max_date']}), {c['nw_gdp_pct']}% del PIB; "
          f"financieros {c['fin_share_pct']}% de activos, equity "
          f"inmobiliario {c['equity_pct_re']}%; forward PCE "
          f"{c['corr_forward_pce']}, SPY {c['corr_forward_spy']}; "
          f"buckets PCE+4t "
          f"{[b['pce_fwd4_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
