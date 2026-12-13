#!/usr/bin/env python3
"""XXXIX. Convexidad, duración e inmunización (simulador etiquetado).

MODELO ilustrativo con rendimientos REALES de partida: curva nominal
del Tesoro EE. UU. (FRED DGS2/5/10/30) y curva real TIPS (DFII5/10/30)
en la última fecha común. Los bonos son hipotéticos (par, cupón
anual = rendimiento de su plazo; ceros cupón para inmunizar): no son
bonos cotizados concretos y se etiqueta como modelo en el sitio.
- Precio exacto vs aproximación duración vs duración+convexidad
  ante shocks paralelos −200..+200 pb (2a/10a/30a par).
- Inmunización clásica: pasivo único a 10 años (PV=100). Bullet =
  cero a 10a; barbell = ceros 2a+30a con igual PV y duración
  (Macaulay) que el pasivo. Shocks paralelos y giros (twist):
  el barbell tiene más convexidad — gana en paralelo grande, pero
  un giro puede romper la inmunización. Aritmética exacta.
Uso: .venv/bin/python macro/bond_convexity_immunization.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import write_js, write_json
from common.fred_wave10 import load_fred10, SOURCE as FRED_SOURCE

FRED_IDS = ["DGS2", "DGS5", "DGS10", "DGS30", "DFII5", "DFII10", "DFII30"]


def bond_price(face: float, coupon_pct: float, years: float,
               yield_pct: float, freq: int = 1) -> float:
    """Precio de bono con cupón anual (freq=1) o cero si coupon=0."""
    y = yield_pct / 100 / freq
    n = int(round(years * freq))
    c = face * coupon_pct / 100 / freq
    return float(sum(c / (1 + y) ** t for t in range(1, n + 1))
                 + face / (1 + y) ** n)


def macaulay_duration(face: float, coupon_pct: float, years: float,
                      yield_pct: float) -> float:
    y = yield_pct / 100
    n = int(round(years))
    c = face * coupon_pct / 100
    flows = [(t, c + (face if t == n else 0.0)) for t in range(1, n + 1)]
    pv = sum(cf / (1 + y) ** t for t, cf in flows)
    return float(sum(t * cf / (1 + y) ** t for t, cf in flows) / pv)


def modified_duration(face: float, coupon_pct: float, years: float,
                      yield_pct: float) -> float:
    return macaulay_duration(face, coupon_pct, years, yield_pct) \
        / (1 + yield_pct / 100)


def convexity(face: float, coupon_pct: float, years: float,
              yield_pct: float) -> float:
    """Convexidad (años²): (1/P)·d²P/dy², cupón anual."""
    y = yield_pct / 100
    n = int(round(years))
    c = face * coupon_pct / 100
    flows = [(t, c + (face if t == n else 0.0)) for t in range(1, n + 1)]
    pv = sum(cf / (1 + y) ** t for t, cf in flows)
    return float(sum(t * (t + 1) * cf / (1 + y) ** (t + 2)
                     for t, cf in flows) / pv)


def approx_change_pct(mod_dur: float, conv: float, shock_bp: float,
                      with_convexity: bool = True) -> float:
    dy = shock_bp / 10000
    chg = -mod_dur * dy
    if with_convexity:
        chg += 0.5 * conv * dy ** 2
    return chg * 100


def zero_pv(face: float, years: float, yield_pct: float) -> float:
    return face / (1 + yield_pct / 100) ** years


def immunization_weights(d_liab: float, d_short: float,
                         d_long: float) -> tuple[float, float]:
    """Pesos PV del barbell con duración = pasivo (dos ceros)."""
    w_long = (d_liab - d_short) / (d_long - d_short)
    return 1 - w_long, w_long


def build(fred: pd.DataFrame) -> dict:
    curve_df = fred[FRED_IDS].dropna()
    asof = curve_df.index[-1]
    y = {c: float(curve_df[c].iloc[-1]) for c in FRED_IDS}
    curve = {"asof": str(asof.date()),
             "nominal": [{"years": t, "yield_pct": round(y[f"DGS{t}"], 2)}
                         for t in (2, 5, 10, 30)],
             "real_tips": [{"years": t, "yield_pct": round(y[f"DFII{t}"], 2)}
                           for t in (5, 10, 30)],
             "breakeven_10y_pp": round(y["DGS10"] - y["DFII10"], 2)}
    bonds = []
    for t in (2, 10, 30):
        yld = y[f"DGS{t}"]
        md = modified_duration(100, yld, t, yld)
        cx = convexity(100, yld, t, yld)
        bonds.append({"years": t, "yield_pct": round(yld, 2),
                      "price_par": round(bond_price(100, yld, t, yld), 4),
                      "macaulay": round(macaulay_duration(100, yld, t, yld), 3),
                      "modified_duration": round(md, 3),
                      "convexity": round(cx, 2),
                      "dv01_per_100": round(md * 100 / 10000, 4)})
    shocks = list(range(-200, 201, 25))
    shock_grid = []
    for s in shocks:
        row = {"shock_bp": s}
        for b in bonds:
            t, yld = b["years"], b["yield_pct"]
            exact = (bond_price(100, yld, t, yld + s / 100) / 100 - 1) * 100
            row[f"exact_{t}y_pct"] = round(exact, 3)
            row[f"dur_{t}y_pct"] = round(approx_change_pct(
                b["modified_duration"], b["convexity"], s, False), 3)
            row[f"durconv_{t}y_pct"] = round(approx_change_pct(
                b["modified_duration"], b["convexity"], s, True), 3)
        shock_grid.append(row)
    # inmunización: pasivo cero 10a PV=100 al DGS10
    y2, y10, y30 = y["DGS2"], y["DGS10"], y["DGS30"]
    liab_face = 100 * (1 + y10 / 100) ** 10
    w_s, w_l = immunization_weights(10.0, 2.0, 30.0)
    # nominales de ceros con PV = w*100 a su propio rendimiento
    face_s = w_s * 100 * (1 + y2 / 100) ** 2
    face_l = w_l * 100 * (1 + y30 / 100) ** 30
    face_bullet = liab_face

    def surplus(shock_short_bp: float, shock_10_bp: float,
                shock_long_bp: float) -> dict:
        pv_liab = zero_pv(liab_face, 10, y10 + shock_10_bp / 100)
        pv_bullet = zero_pv(face_bullet, 10, y10 + shock_10_bp / 100)
        pv_barbell = (zero_pv(face_s, 2, y2 + shock_short_bp / 100)
                      + zero_pv(face_l, 30, y30 + shock_long_bp / 100))
        return {"pv_liability": round(pv_liab, 3),
                "surplus_bullet": round(pv_bullet - pv_liab, 3),
                "surplus_barbell": round(pv_barbell - pv_liab, 3),
                "pv_barbell": round(pv_barbell, 3)}
    parallel = [{"shock_bp": s, **surplus(s, s, s)} for s in shocks]
    twists = [
        {"name": "Paralelo +100 pb", **surplus(100, 100, 100)},
        {"name": "Paralelo −100 pb", **surplus(-100, -100, -100)},
        {"name": "Empinamiento: 2a −100, 10a 0, 30a +100",
         **surplus(-100, 0, 100)},
        {"name": "Aplanamiento: 2a +100, 10a 0, 30a −100",
         **surplus(100, 0, -100)},
        {"name": "Solo 30a +100 pb", **surplus(0, 0, 100)},
        {"name": "Solo 2a +100 pb", **surplus(100, 0, 0)},
    ]
    # convexidad barbell vs bullet (PV ponderada, ceros)
    conv_bullet = convexity(liab_face, 0, 10, y10)
    conv_barbell = (w_s * convexity(face_s, 0, 2, y2)
                    + w_l * convexity(face_l, 0, 30, y30))
    immun = {"liability_years": 10, "liability_pv": 100.0,
             "liability_face": round(liab_face, 2),
             "barbell_weight_short_pv_pct": round(w_s * 100, 2),
             "barbell_weight_long_pv_pct": round(w_l * 100, 2),
             "face_short_2y": round(face_s, 2),
             "face_long_30y": round(face_l, 2),
             "duration_liability": 10.0,
             "duration_barbell": round(w_s * 2 + w_l * 30, 6),
             "convexity_bullet": round(conv_bullet, 2),
             "convexity_barbell": round(conv_barbell, 2),
             "parallel_grid": parallel, "twists": twists}
    # serie histórica de la curva 10a nominal vs real (mensual)
    hist = fred[["DGS10", "DFII10"]].dropna().resample("ME").last().dropna()
    series = {"dates": [str(d.date()) for d in hist.index],
              "dgs10": [round(float(v), 2) for v in hist["DGS10"]],
              "dfii10": [round(float(v), 2) for v in hist["DFII10"]]}
    return {
        "meta": {"source": FRED_SOURCE + " (DGS2/5/10/30, DFII5/10/30)",
                 "asof": curve["asof"],
                 "note": "MODELO etiquetado: bonos hipotéticos par/cero "
                         "valorados a rendimientos reales FRED del corte; "
                         "cupón anual, sin impuestos ni costes. La "
                         "inmunización clásica exige rebalancear y solo "
                         "protege ante shocks paralelos pequeños."},
        "curve": curve, "bonds": bonds, "shock_grid": shock_grid,
        "immunization": immun, "series": series,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred10(FRED_IDS, refresh=args.refresh)
    payload = build(fred)
    write_js(ROOT / "docs/convexity-data.js", "CONVEXITY_DATA", payload)
    write_json(ROOT / "outputs/convexity_summary.json",
               {k: v for k, v in payload.items() if k != "series"})
    print(payload["curve"], payload["bonds"])


if __name__ == "__main__":
    main()
