#!/usr/bin/env python3
"""CXIX. Ingreso personal: composición, cuña fiscal e ingreso real.

FRED serie a serie mensual desde 1959: PI/DSPI (miles M SAAR),
DSPIC96 (real encadenado), W209RC1 (compensación), A576RC1
(salarios), PCTR (transferencias), W055RC1 (impuestos), PCEPI,
POPTHM (población miles) y USREC, más SPY yfinance mensual sin
mes parcial. DSPI/DSPIC96 ya escalaron deuda (LIV), asequibilidad
(LXVI), crédito (LXIX) y ahorro (LXXIV, donde mandó la tasa);
aquí manda de dónde sale el ingreso: cuota salarial, cuota de
transferencias, residuo (propietarios/alquiler/activos menos
cotizaciones, etiquetado residuo, no una serie), cuña fiscal
impuestos/PI e ingreso real per cápita DERIVADO DSPIC96/POPTHM
(A067RP1M027SBEA devuelve HTML de error en FRED, verificado
2026-12-13: no se finge). Pregunta: ¿una cuota alta de
transferencias anuncia ingreso real débil o marca que el golpe
ya ocurrió? Buckets de cuota de transferencias (rezago 1 mes)
-> ingreso real +12m, SPY +12m y recesión en 12m (solapado).
Escenario: cuota supuesta -> bucket.
Uso: macro/personal_income_composition.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.fred_wave11 import monthly, pctile, spy_monthly
from common.fred_wave27 import load_fred27, SOURCE as FRED_SOURCE

BUCKETS = [("Transferencias <10%", -np.inf, 10),
           ("10–15%", 10, 15),
           ("15–20%", 15, 20),
           ("Transferencias >20%", 20, np.inf)]


def bucket_of(transfer_share_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= transfer_share_pct < hi or (hi == np.inf
                                             and transfer_share_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part_busd: float, total_busd: float) -> float:
    """Cuota de un componente en el ingreso personal (%)."""
    return round(part_busd / total_busd * 100, 2)


def real_per_capita(rdpi_bn_chained: float, pop_thousands: float) -> float:
    """Ingreso real per cápita derivado: miles M / miles de personas."""
    return round(rdpi_bn_chained * 1e9 / (pop_thousands * 1e3), 0)


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    def cal(s):
        return s.reindex(pd.date_range(s.index[0], s.index[-1],
                                       freq="ME"))
    pi = cal(monthly(fred["PI"]))                # miles M SAAR
    dspi = cal(monthly(fred["DSPI"]))
    rdpi = cal(monthly(fred["DSPIC96"]))         # miles M encadenados
    comp = cal(monthly(fred["W209RC1"]))
    wages = cal(monthly(fred["A576RC1"]))
    transfers = cal(monthly(fred["PCTR"]))
    taxes = cal(monthly(fred["W055RC1"]))
    pcepi = cal(monthly(fred["PCEPI"]))
    pop = cal(monthly(fred["POPTHM"]))           # miles de personas
    usrec = monthly(fred["USREC"])
    spy = spy_monthly(prices)

    wage_share = wages / pi * 100
    comp_share = comp / pi * 100
    transfer_share = transfers / pi * 100
    residual_share = 100 - comp_share - transfer_share
    tax_wedge = taxes / pi * 100
    dspi_share = dspi / pi * 100
    rpc = rdpi * 1e9 / (pop * 1e3)               # $ encadenados, derivado

    def yoy3(s):
        return s.rolling(3).mean().pct_change(12) * 100
    pi_yoy, dspi_yoy = yoy3(pi), yoy3(dspi)
    rdpi_yoy, rpc_yoy = yoy3(rdpi), yoy3(rpc)
    wage_yoy, transfer_yoy = yoy3(wages), yoy3(transfers)
    pcepi_yoy = pcepi.pct_change(12) * 100

    rdpi_fwd12 = (rdpi.shift(-12) / rdpi - 1) * 100
    spy_fwd12 = (spy.shift(-12) / spy - 1) * 100
    rec_fwd12 = usrec.shift(-1).rolling(12).max().shift(-11)
    df = pd.DataFrame({"x": transfer_share.shift(1), "rdpi": rdpi_fwd12,
                       "spy": spy_fwd12, "rec": rec_fwd12}).dropna(
                           subset=["x", "rdpi", "rec"])

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "share_median_pct": round(float(seg["x"].median()), 2),
            "rdpi_fwd12_median_pct": round(
                float(seg["rdpi"].median()), 2),
            "spy_months": int(seg["spy"].notna().sum()),
            "spy_fwd12_median_pct": (round(
                float(seg["spy"].median()), 2)
                if seg["spy"].notna().any() else None),
            "recession_share_pct": round(
                float(seg["rec"].mean()) * 100, 1)})

    common = pd.DataFrame({
        "share": transfer_share, "rdpi": rdpi_yoy,
        "wage": wage_share}).dropna(subset=["rdpi"])
    eras = []
    for lo, hi, label in [("1959-01-01", "1979-12-31", "1959–1979"),
                          ("1980-01-01", "1999-12-31", "1980–1999"),
                          ("2000-01-01", "2019-12-31", "2000–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = transfer_share[lo:hi].dropna()
        if seg.empty:
            continue
        eras.append({
            "era": label, "months": int(len(seg)),
            "transfer_median_pct": round(float(seg.median()), 2),
            "transfer_end_pct": round(float(seg.iloc[-1]), 2),
            "wage_median_pct": round(
                float(wage_share[lo:hi].median()), 2),
            "tax_median_pct": round(
                float(tax_wedge[lo:hi].median()), 2),
            "rpc_yoy_median_pct": round(
                float(rpc_yoy[lo:hi].median()), 2)})

    last = pi.dropna().index[-1]
    cur = {
        "asof": str(last.date()),
        "pi_busd": round(float(pi.loc[last]), 1),
        "dspi_busd": round(float(dspi.loc[last]), 1),
        "wage_share_pct": share_pct(float(wages.loc[last]),
                                    float(pi.loc[last])),
        "comp_share_pct": round(float(comp_share.loc[last]), 2),
        "transfer_share_pct": round(float(transfer_share.loc[last]), 2),
        "transfer_percentile": pctile(transfer_share,
                                      float(transfer_share.loc[last])),
        "transfer_max_pct": round(float(transfer_share.max()), 2),
        "transfer_max_date": str(transfer_share.idxmax().date()),
        "transfer_min_pct": round(float(transfer_share.min()), 2),
        "transfer_min_date": str(transfer_share.idxmin().date()),
        "residual_share_pct": round(float(residual_share.loc[last]), 2),
        "tax_wedge_pct": round(float(tax_wedge.loc[last]), 2),
        "tax_max_pct": round(float(tax_wedge.max()), 2),
        "tax_max_date": str(tax_wedge.idxmax().date()),
        "dspi_share_pct": round(float(dspi_share.loc[last]), 2),
        "pi_yoy_pct": round(float(pi_yoy.loc[last]), 2),
        "dspi_yoy_pct": round(float(dspi_yoy.loc[last]), 2),
        "rdpi_yoy_pct": round(float(rdpi_yoy.loc[last]), 2),
        "rpc_usd": real_per_capita(float(rdpi.loc[last]),
                                   float(pop.loc[last])),
        "rpc_yoy_pct": round(float(rpc_yoy.loc[last]), 2),
        "rpc_max_usd": round(float(rpc.max()), 0),
        "rpc_max_date": str(rpc.idxmax().date()),
        "wage_yoy_pct": round(float(wage_yoy.loc[last]), 2),
        "transfer_yoy_pct": round(float(transfer_yoy.loc[last]), 2),
        "pcepi_yoy_pct": round(float(pcepi_yoy.loc[last]), 2),
        "months": int(len(df)),
        "corr_transfer_rdpi_yoy": round(
            float(common["share"].corr(common["rdpi"])), 3),
        "corr_transfer_wage_share": round(
            float(common["share"].corr(common["wage"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_months": int(df["spy"].notna().sum()),
        "corr_forward_rdpi": round(float(df["x"].corr(df["rdpi"])), 3),
        "bucket_now": bucket_of(float(transfer_share.loc[last])),
    }
    grid = []
    for v in (5, 10, 12.5, 15, 17.5, 20, 25, 30):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"transfer_share_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "rdpi_fwd12_median_pct":
                         b["rdpi_fwd12_median_pct"],
                     "spy_fwd12_median_pct":
                         b["spy_fwd12_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"wage": wage_share,
                          "transfer": transfer_share,
                          "tax": tax_wedge}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "PI, DSPI, DSPIC96, W209RC1, A576RC1, "
                           "PCTR, W055RC1, PCEPI, POPTHM, USREC; "
                           "SPY mensual",
                 "cutoff": cur["asof"],
                 "note": "cuotas sobre PI nominal SAAR desde 1959; "
                         "residuo = 100 − compensación − "
                         "transferencias (etiquetado, no serie); "
                         "real per cápita derivado DSPIC96/POPTHM "
                         "(A067RP1M027SBEA no existe con ese id); "
                         "ahorro ya en LXXIV, aquí composición; "
                         "buckets rezagados 1 mes, forward "
                         "solapado, SPY submuestra desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "wage": col("wage"), "transfer": col("transfer"),
                   "tax": col("tax")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred27(["PI", "DSPI", "DSPIC96", "W209RC1", "A576RC1",
                        "PCTR", "W055RC1", "PCEPI", "POPTHM", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave27.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "personalincome_summary.json", out)
    write_js(ROOT / "docs" / "personalincome-data.js",
             "PERSONALINCOME_DATA", out)
    c = out["current"]
    print(f"Ingreso personal al {c['asof']}: PI {c['pi_busd']} miles M "
          f"SAAR, salarios {c['wage_share_pct']}% del PI, "
          f"transferencias {c['transfer_share_pct']}% "
          f"(p{c['transfer_percentile']}, máx {c['transfer_max_pct']}% "
          f"en {c['transfer_max_date']}), cuña fiscal "
          f"{c['tax_wedge_pct']}%, real {c['rdpi_yoy_pct']}% i.a., "
          f"real per cápita derivado {c['rpc_usd']} USD "
          f"({c['rpc_yoy_pct']}% i.a.); forward SPY "
          f"{c['corr_forward_spy']}; buckets SPY+12m "
          f"{[b['spy_fwd12_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
