#!/usr/bin/env python3
"""CLIX. Detalle de bienes PCE: vehículos y alimentos.

FRED serie a serie trimestral SAAR nominal (miles M):
DMOTRC1Q027SBEA vehículos de motor y piezas (duradero),
DFXARC1Q027SBEA alimentos y bebidas fuera del hogar (no
duradero), vivos desde 1947 verificados 2026-12-13;
PCE/PCEDG/PCEND mensuales promediados al trimestre como
denominadores (declarado, desde 1959). Composición PCE ya
en CLI y detalle de servicios en CLV: aquí dentro de
bienes. Mensual de vehículos DMOTRC1M027SBEA devuelve
404 y el de alimentos vive pero no se usa: ambos
trimestrales por comparabilidad, cuotas del PCE, de bienes, de duraderos y de no
duraderos, resto de bienes como residuo calculado.
Buckets de cuota de vehículos en el PCE (rezago 1
trimestre) -> SPY +4t y recesión en 4t (solapado).
Uso: macro/pce_goods_detail.py [--refresh]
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
from common.fred_wave36 import load_fred36, SOURCE as FRED_SOURCE

BUCKETS = [("Vehículos <3% PCE", -np.inf, 3), ("3–4%", 3, 4),
           ("4–5%", 4, 5), ("Vehículos >5% PCE", 5, np.inf)]


def bucket_of(share_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= share_pct < hi or (hi == np.inf
                                    and share_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part: float, total: float) -> float:
    """Cuota nominal de un componente (%)."""
    return round(part / total * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    motor = quarterly(fred["DMOTRC1Q027SBEA"])
    food = quarterly(fred["DFXARC1Q027SBEA"])
    pce_q = monthly(fred["PCE"]).resample("QE").mean()
    dur_q = monthly(fred["PCEDG"]).resample("QE").mean()
    nondur_q = monthly(fred["PCEND"]).resample("QE").mean()
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    common = pd.DataFrame({"motor": motor, "food": food,
                           "pce": pce_q, "dur": dur_q,
                           "nondur": nondur_q}).dropna()
    counts = monthly(fred["PCE"]).resample("QE").count()
    common = common[counts.reindex(common.index) >= 3]
    common["goods"] = common["dur"] + common["nondur"]
    for c in ("motor", "food"):
        common[c + "_pce"] = common[c] / common["pce"] * 100
        common[c + "_goods"] = common[c] / common["goods"] * 100
    common["mf_pce"] = common["motor_pce"] + common["food_pce"]
    common["mf_goods"] = common["motor_goods"] + common["food_goods"]
    common["motor_dur"] = common["motor"] / common["dur"] * 100
    common["food_nondur"] = common["food"] / common["nondur"] * 100
    common["other_goods_share"] = (
        (common["goods"] - common["motor"] - common["food"])
        / common["goods"] * 100)

    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": common["motor_pce"].shift(1),
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "motor_median_pct": round(float(seg["x"].median()), 2),
            "spy_quarters": int(seg["spy"].notna().sum()),
            "spy_fwd4_median_pct": (round(float(seg["spy"].median()), 2)
                                    if seg["spy"].notna().any() else None),
            "recession_share_pct": round(float(seg["rec"].mean()) * 100, 1)})

    eras = []
    for lo, hi, label in [("1959-01-01", "1969-12-31", "1959–1969"),
                          ("1970-01-01", "1989-12-31", "1970–1989"),
                          ("1990-01-01", "2019-12-31", "1990–2019"),
                          ("2020-01-01", None, "2020–corte")]:
        seg = common[lo:hi]
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "motor_median_pct": round(float(seg["motor_pce"].median()), 2),
            "food_median_pct": round(float(seg["food_pce"].median()), 2),
            "mf_median_pct": round(float(seg["mf_pce"].median()), 2),
            "mf_goods_median_pct": round(float(seg["mf_goods"].median()), 2),
            "motor_dur_median_pct": round(float(seg["motor_dur"].median()), 2),
            "food_nondur_median_pct": round(float(seg["food_nondur"].median()), 2)})

    last = common.index[-1]
    yoy = lambda s: round(float((s.loc[last] / s.shift(4).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last.date()),
        "motor_bn": round(float(common.loc[last, "motor"]), 1),
        "food_bn": round(float(common.loc[last, "food"]), 1),
        "motor_pce_pct": share_pct(float(common.loc[last, "motor"]),
                                   float(common.loc[last, "pce"])),
        "food_pce_pct": share_pct(float(common.loc[last, "food"]),
                                  float(common.loc[last, "pce"])),
        "mf_pce_pct": round(float(common.loc[last, "mf_pce"]), 2),
        "motor_goods_pct": share_pct(float(common.loc[last, "motor"]),
                                     float(common.loc[last, "goods"])),
        "food_goods_pct": share_pct(float(common.loc[last, "food"]),
                                    float(common.loc[last, "goods"])),
        "mf_goods_pct": round(float(common.loc[last, "mf_goods"]), 2),
        "motor_dur_pct": round(float(common.loc[last, "motor_dur"]), 2),
        "food_nondur_pct": round(float(common.loc[last, "food_nondur"]), 2),
        "other_goods_share_pct": round(float(
            common.loc[last, "other_goods_share"]), 2),
        "motor_percentile": pctile(common["motor_pce"],
                                   float(common.loc[last, "motor_pce"])),
        "food_percentile": pctile(common["food_pce"],
                                  float(common.loc[last, "food_pce"])),
        "mf_percentile": pctile(common["mf_pce"],
                                float(common.loc[last, "mf_pce"])),
        "motor_yoy_pct": yoy(common["motor"]),
        "food_yoy_pct": yoy(common["food"]),
        "pce_yoy_pct": yoy(common["pce"]),
        "motor_max_pct": round(float(common["motor_pce"].max()), 2),
        "motor_max_date": str(common["motor_pce"].idxmax().date()),
        "food_max_pct": round(float(common["food_pce"].max()), 2),
        "food_max_date": str(common["food_pce"].idxmax().date()),
        "food_min_pct": round(float(common["food_pce"].min()), 2),
        "food_min_date": str(common["food_pce"].idxmin().date()),
        "mf_max_pct": round(float(common["mf_pce"].max()), 2),
        "mf_max_date": str(common["mf_pce"].idxmax().date()),
        "quarters": int(len(df)),
        "corr_motor_food": round(float(common["motor_pce"].corr(
            common["food_pce"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "motor_pce"])),
    }
    grid = []
    for v in (2.0, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"motor_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["motor_pce", "food_pce", "mf_pce"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DMOTRC1Q027SBEA, DFXARC1Q027SBEA, "
                           "PCE, PCEDG, PCEND, USREC; "
                           "SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "cuotas nominales trimestrales (precio "
                         "incluido); denominadores PCE/PCEDG/"
                         "PCEND mensuales promediados al "
                         "trimestre; composición PCE en CLI, "
                         "servicios en CLV; buckets rezago 1 "
                         "trimestre, forward solapado, SPY "
                         "desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "motor": col("motor_pce"),
                   "food": col("food_pce"), "mf": col("mf_pce")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred36(["DMOTRC1Q027SBEA", "DFXARC1Q027SBEA",
                        "PCE", "PCEDG", "PCEND", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave36.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pcegoods_summary.json", out)
    write_js(ROOT / "docs" / "pcegoods-data.js", "PCEGOODS_DATA", out)
    c = out["current"]
    print(f"Bienes PCE al {c['asof']}: vehículos {c['motor_pce_pct']}% "
          f"del PCE ({c['motor_dur_pct']}% de duraderos) + alimentos "
          f"{c['food_pce_pct']}% ({c['food_nondur_pct']}% de no "
          f"duraderos) = {c['mf_pce_pct']}% PCE / {c['mf_goods_pct']}% "
          f"bienes; i.a. vehículos {c['motor_yoy_pct']}% alimentos "
          f"{c['food_yoy_pct']}%; forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
