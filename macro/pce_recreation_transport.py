#!/usr/bin/env python3
"""CLXIII. Recreación y transporte dentro de servicios PCE.

FRED serie a serie trimestral SAAR nominal (miles M):
DRCARC1Q027SBEA recreación y DTRSRC1Q027SBEA transporte,
vivos desde 1959 verificados 2026-12-13; PCE/PCES
mensuales promediados al trimestre como denominadores
(declarado). Salud/vivienda/financieros ya en CLV y
composición PCE en CLI: aquí recreación/transporte como
cuota del PCE y de servicios, resto de servicios residuo.
Buckets de cuota de recreación en el PCE (rezago 1
trimestre) -> SPY +4t y recesión en 4t (solapado).
Uso: macro/pce_recreation_transport.py [--refresh]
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
from common.fred_wave37 import load_fred37, SOURCE as FRED_SOURCE

BUCKETS = [("Recreación <3% PCE", -np.inf, 3), ("3–3,5%", 3, 3.5),
           ("3,5–4%", 3.5, 4), ("Recreación >4% PCE", 4, np.inf)]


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
    rec = quarterly(fred["DRCARC1Q027SBEA"])
    trans = quarterly(fred["DTRSRC1Q027SBEA"])
    pce_q = monthly(fred["PCE"]).resample("QE").mean()
    serv_q = monthly(fred["PCES"]).resample("QE").mean()
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    common = pd.DataFrame({"rec": rec, "trans": trans,
                           "pce": pce_q, "serv": serv_q}).dropna()
    counts = monthly(fred["PCE"]).resample("QE").count()
    common = common[counts.reindex(common.index) >= 3]
    for c in ("rec", "trans"):
        common[c + "_pce"] = common[c] / common["pce"] * 100
        common[c + "_serv"] = common[c] / common["serv"] * 100
    common["rt_pce"] = common["rec_pce"] + common["trans_pce"]
    common["rt_serv"] = common["rec_serv"] + common["trans_serv"]
    common["rec_serv"] = common["rec"] / common["serv"] * 100
    common["trans_serv"] = common["trans"] / common["serv"] * 100
    common["other_serv_share"] = (
        (common["serv"] - common["rec"] - common["trans"])
        / common["serv"] * 100)

    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": common["rec_pce"].shift(1),
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "rec_median_pct": round(float(seg["x"].median()), 2),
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
            "rec_median_pct": round(float(seg["rec_pce"].median()), 2),
            "trans_median_pct": round(float(seg["trans_pce"].median()), 2),
            "rt_median_pct": round(float(seg["rt_pce"].median()), 2),
            "rt_serv_median_pct": round(float(seg["rt_serv"].median()), 2),
            "rec_serv_median_pct": round(float(seg["rec_serv"].median()), 2),
            "trans_serv_median_pct": round(float(seg["trans_serv"].median()), 2)})

    last = common.index[-1]
    yoy = lambda s: round(float((s.loc[last] / s.shift(4).loc[last] - 1) * 100), 2)
    cur = {
        "asof": str(last.date()),
        "rec_bn": round(float(common.loc[last, "rec"]), 1),
        "trans_bn": round(float(common.loc[last, "trans"]), 1),
        "rec_pce_pct": share_pct(float(common.loc[last, "rec"]),
                                   float(common.loc[last, "pce"])),
        "trans_pce_pct": share_pct(float(common.loc[last, "trans"]),
                                  float(common.loc[last, "pce"])),
        "rt_pce_pct": round(float(common.loc[last, "rt_pce"]), 2),
        "rec_serv_pct": share_pct(float(common.loc[last, "rec"]),
                                     float(common.loc[last, "serv"])),
        "trans_serv_pct": share_pct(float(common.loc[last, "trans"]),
                                    float(common.loc[last, "serv"])),
        "rt_serv_pct": round(float(common.loc[last, "rt_serv"]), 2),
        "rec_serv_pct": round(float(common.loc[last, "rec_serv"]), 2),
        "trans_serv_pct": round(float(common.loc[last, "trans_serv"]), 2),
        "other_serv_share_pct": round(float(
            common.loc[last, "other_serv_share"]), 2),
        "rec_percentile": pctile(common["rec_pce"],
                                   float(common.loc[last, "rec_pce"])),
        "trans_percentile": pctile(common["trans_pce"],
                                  float(common.loc[last, "trans_pce"])),
        "rt_percentile": pctile(common["rt_pce"],
                                float(common.loc[last, "rt_pce"])),
        "rec_yoy_pct": yoy(common["rec"]),
        "trans_yoy_pct": yoy(common["trans"]),
        "pce_yoy_pct": yoy(common["pce"]),
        "rec_max_pct": round(float(common["rec_pce"].max()), 2),
        "rec_max_date": str(common["rec_pce"].idxmax().date()),
        "trans_max_pct": round(float(common["trans_pce"].max()), 2),
        "trans_max_date": str(common["trans_pce"].idxmax().date()),
        "trans_min_pct": round(float(common["trans_pce"].min()), 2),
        "trans_min_date": str(common["trans_pce"].idxmin().date()),
        "rt_max_pct": round(float(common["rt_pce"].max()), 2),
        "rt_max_date": str(common["rt_pce"].idxmax().date()),
        "quarters": int(len(df)),
        "corr_rec_trans": round(float(common["rec_pce"].corr(
            common["trans_pce"])), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(common.loc[last, "rec_pce"])),
    }
    grid = []
    for v in (2.5, 3.0, 3.25, 3.5, 3.75, 4.0, 4.5):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"rec_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = common[["rec_pce", "trans_pce", "rt_pce"]]
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "DRCARC1Q027SBEA, DTRSRC1Q027SBEA, "
                           "PCE, PCES, USREC; "
                           "SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "cuotas nominales trimestrales (precio "
                         "incluido); denominadores PCE/PCES "
                         "mensuales promediados al "
                         "trimestre; composición PCE en CLI, "
                         "salud/vivienda en CLV; buckets rezago 1 "
                         "trimestre, forward solapado, SPY "
                         "desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "rec": col("rec_pce"),
                   "trans": col("trans_pce"), "rt": col("rt_pce")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred37(["DRCARC1Q027SBEA", "DTRSRC1Q027SBEA",
                        "PCE", "PCES", "USREC"],
                       refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave37.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "pcerec_summary.json", out)
    write_js(ROOT / "docs" / "pcerec-data.js", "PCEREC_DATA", out)
    c = out["current"]
    print(f"Recreación/transporte PCE al {c['asof']}: recreación {c['rec_pce_pct']}% "
          f"del PCE ({c['rec_serv_pct']}% de servicios) + transporte "
          f"{c['trans_pce_pct']}% ({c['trans_serv_pct']}% de "
          f"servicios) = {c['rt_pce_pct']}% PCE / {c['rt_serv_pct']}% "
          f"servicios; i.a. recreación {c['rec_yoy_pct']}% transporte "
          f"{c['trans_yoy_pct']}%; forward SPY {c['corr_forward_spy']}")


if __name__ == "__main__":
    main()
