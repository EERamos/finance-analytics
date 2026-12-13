#!/usr/bin/env python3
"""LXXXIX. Ventas minoristas (grupo de control) contra consumo PCE.

FRED mensual serie a serie: RSXFS y componentes MRTSSM441/447/444/
722USS (millones USD, desde 1992) y PCE/PCEDG/PCEND/PCES/PCEPI
(desde 1959). Grupo de control = RSXFS − vehículos − gasolina −
materiales de construcción: la parte de las ventas que alimenta el
consumo de bienes del PIB, sin los componentes volátiles ni
restaurantes. PCE real aproximado = PCE nominal / PCEPI (índice
construido, declarado; no es la serie encadenada BEA). Regímenes
por crecimiento del control a 3 meses anualizado, rezagado 1 mes
por publicación: PCE real de los 3 meses siguientes y cuota de
recesión NBER en los 6 siguientes (solapado). El ahorro ya se
cubrió en la sección LXXIV y el crédito al consumo en la LXIX.
Escenario: crecimiento supuesto del control -> bucket histórico.
Uso: macro/retail_control_pce.py [--refresh]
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
from common.fred_wave21 import load_fred21, SOURCE as FRED_SOURCE

BUCKETS = [("Contracción (<0%)", -np.inf, 0), ("Débil (0–3%)", 0, 3),
           ("Normal (3–6%)", 3, 6), ("Fuerte (>6%)", 6, np.inf)]


def bucket_of(growth_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= growth_pct < hi or (hi == np.inf
                                     and growth_pct >= lo):
            return name
    return BUCKETS[0][0]


def control_group(retail: float, autos: float, gas: float,
                  building: float) -> float:
    """Grupo de control: minorista sin vehículos, gasolina ni obra."""
    return round(retail - autos - gas - building, 1)


def ann_growth(level: pd.Series, months: int) -> pd.Series:
    """Crecimiento anualizado a `months` meses, en %."""
    return ((level / level.shift(months)) ** (12 / months) - 1) * 100


def build(fred: pd.DataFrame) -> dict:
    rs = monthly(fred["RSXFS"])
    autos = monthly(fred["MRTSSM441USS"])
    gas = monthly(fred["MRTSSM447USS"])
    build_m = monthly(fred["MRTSSM444USS"])
    food = monthly(fred["MRTSSM722USS"])
    comp = pd.DataFrame({"rs": rs, "autos": autos, "gas": gas,
                         "building": build_m, "food": food}).dropna()
    control = comp["rs"] - comp["autos"] - comp["gas"] \
        - comp["building"]
    pce = monthly(fred["PCE"])
    pcepi = monthly(fred["PCEPI"])
    pce_real = pce / pcepi * 100
    goods = monthly(fred["PCEDG"]) + monthly(fred["PCEND"])
    services = monthly(fred["PCES"])
    usrec = monthly(fred["USREC"])

    ctrl_3m = ann_growth(control, 3)
    ctrl_yoy = (control.pct_change(12) * 100).dropna()
    pce_yoy = (pce.pct_change(12) * 100).dropna()
    pce_real_yoy = (pce_real.pct_change(12) * 100).dropna()
    pce_real_fwd3 = ann_growth(pce_real.shift(-3), 3)
    rec_fwd6 = usrec.shift(-1).rolling(6).max().shift(-5)
    df = pd.DataFrame({"ctrl3": ctrl_3m.shift(1),
                       "fwd": pce_real_fwd3,
                       "rec": rec_fwd6}).dropna()

    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["ctrl3"] >= lo) & (df["ctrl3"] < hi)]
        buckets.append({
            "bucket": name, "months": int(len(seg)),
            "ctrl3_median_pct": round(float(seg["ctrl3"].median()), 2),
            "pce_real_fwd3_median_pct": round(
                float(seg["fwd"].median()), 2),
            "pce_real_fwd3_mean_pct": round(
                float(seg["fwd"].mean()), 2),
            "recession_share_pct": round(
                float(seg["rec"].mean()) * 100, 1)})

    total_incl_food = comp["rs"] + comp["food"]
    components = []
    for label, s in [("Grupo de control", control),
                     ("Vehículos (441)", comp["autos"]),
                     ("Gasolina (447)", comp["gas"]),
                     ("Materiales obra (444)", comp["building"]),
                     ("Restaurantes (722)", comp["food"])]:
        components.append({
            "component": label,
            "level_bn": round(float(s.iloc[-1]) / 1000, 1),
            "share_pct": round(float(s.iloc[-1]
                                     / total_incl_food.iloc[-1])
                               * 100, 1),
            "yoy_pct": round(float(s.pct_change(12).iloc[-1]) * 100, 2),
            "mom_pct": round(float(s.pct_change().iloc[-1]) * 100, 2)})

    cur = {
        "asof": str(control.index[-1].date()),
        "control_bn": round(float(control.iloc[-1]) / 1000, 1),
        "control_mom_pct": round(
            float(control.pct_change().iloc[-1]) * 100, 2),
        "control_3m_ann_pct": round(float(ctrl_3m.iloc[-1]), 2),
        "control_yoy_pct": round(float(ctrl_yoy.iloc[-1]), 2),
        "control_yoy_percentile": pctile(ctrl_yoy,
                                         float(ctrl_yoy.iloc[-1])),
        "retail_yoy_pct": round(
            float(comp["rs"].pct_change(12).iloc[-1]) * 100, 2),
        "pce_asof": str(pce.index[-1].date()),
        "pce_yoy_pct": round(float(pce_yoy.iloc[-1]), 2),
        "pce_real_yoy_pct": round(float(pce_real_yoy.iloc[-1]), 2),
        "pce_price_yoy_pct": round(
            float(pcepi.pct_change(12).iloc[-1]) * 100, 2),
        "goods_share_pct": round(float(goods.iloc[-1] / pce.iloc[-1])
                                 * 100, 1),
        "services_share_pct": round(
            float(services.iloc[-1] / pce.iloc[-1]) * 100, 1),
        "goods_yoy_pct": round(
            float(goods.pct_change(12).iloc[-1]) * 100, 2),
        "services_yoy_pct": round(
            float(services.pct_change(12).iloc[-1]) * 100, 2),
        "months": int(len(df)),
        "corr_ctrl_pce_real_yoy": round(float(
            ctrl_yoy.corr(pce_real_yoy.reindex(ctrl_yoy.index))), 3),
        "corr_ctrl3_pce_fwd3": round(float(
            df["ctrl3"].corr(df["fwd"])), 3),
        "control_share_pct": components[0]["share_pct"],
    }
    grid = []
    for v in (-3, -1, 1, 2, 4, 5, 7, 9):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"growth_pct": v, "bucket": b["bucket"],
                     "months": b["months"],
                     "pce_real_fwd3_median_pct":
                         b["pce_real_fwd3_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"ctrl": ctrl_yoy, "pce": pce_yoy,
                          "real": pce_real_yoy}).dropna()
    chart = chart[chart.index >= "1993-01-01"]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE,
                 "series": "RSXFS, MRTSSM441/447/444/722USS, PCE, "
                           "PCEDG, PCEND, PCES, PCEPI, USREC",
                 "cutoff": cur["asof"],
                 "note": "grupo de control construido = RSXFS − "
                         "vehículos − gasolina − materiales; PCE "
                         "real = nominal/PCEPI (aprox., no serie "
                         "encadenada BEA); regímenes rezagados 1 mes "
                         "y forward solapado"},
        "current": cur, "buckets": buckets,
        "components": components, "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "ctrl": col("ctrl"), "pce": col("pce"),
                   "real": col("real")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred21(
        ["RSXFS", "MRTSSM441USS", "MRTSSM447USS", "MRTSSM444USS",
         "MRTSSM722USS", "PCE", "PCEDG", "PCEND", "PCES", "PCEPI",
         "USREC"], refresh=args.refresh)
    out = build(fred)
    write_json(ROOT / "outputs" / "retailpce_summary.json", out)
    write_js(ROOT / "docs" / "retailpce-data.js", "RETAILPCE_DATA", out)
    c = out["current"]
    print(f"Control {c['control_bn']} mil M USD al {c['asof']}: "
          f"{c['control_mom_pct']}% m/m, {c['control_3m_ann_pct']}% "
          f"3m anualizado, {c['control_yoy_pct']}% i.a.; PCE "
          f"{c['pce_yoy_pct']}% nominal / {c['pce_real_yoy_pct']}% "
          f"real aprox.; buckets "
          f"{[(b['bucket'], b['pce_real_fwd3_median_pct']) for b in out['buckets']]}")


if __name__ == "__main__":
    main()
