#!/usr/bin/env python3
"""CXXV. Inversión empresarial: equipo, estructuras e IP / PIB.

FRED serie a serie trimestral SAAR desde 1947: PNFI (inversión
fija no residencial), Y033RC1Q027SBEA (equipo),
B009RC1Q027SBEA (estructuras), Y001RC1Q027SBEA (propiedad
intelectual; los tres suman PNFI), Y033RE1Q156NBEA (equipo %
PIB publicado, contraste), Y033RX1Q020SBEA (equipo real
encadenado desde 2007), GDP/GDPC1/USREC, más SPY trimestral.
Pedidos core de capex ya mandaron en la XCIX (encuesta de
pedidos); aquí manda el gasto realizado en cuentas nacionales
como cuota del PIB y su composición. Y032RC1Q027SBEA devuelve
HTML de error y PNFIC96 está discontinuada en 2017
(verificado 2026-12-13): no se fingen. Buckets de cuota de
equipo (rezago 1 trimestre) -> PIB real +4t, SPY +4t y
recesión (solapado).
Uso: macro/business_investment_equipment.py [--refresh]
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
from common.fred_wave28 import load_fred28, SOURCE as FRED_SOURCE

BUCKETS = [("Equipo <5% PIB", -np.inf, 5), ("5–6%", 5, 6),
           ("6–7%", 6, 7), ("Equipo >7% PIB", 7, np.inf)]


def bucket_of(equip_share_pct: float) -> str:
    for name, lo, hi in BUCKETS:
        if lo <= equip_share_pct < hi or (hi == np.inf
                                          and equip_share_pct >= lo):
            return name
    return BUCKETS[0][0]


def share_pct(part_busd: float, gdp_busd: float) -> float:
    """Cuota de un componente de inversión en el PIB (%)."""
    return round(part_busd / gdp_busd * 100, 2)


def quarterly(s: pd.Series) -> pd.Series:
    s = s.dropna().copy()
    s.index = s.index.to_period("Q").to_timestamp("Q")
    return s[~s.index.duplicated(keep="last")].sort_index()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    pnfi = quarterly(fred["PNFI"])
    equip = quarterly(fred["Y033RC1Q027SBEA"])
    struct = quarterly(fred["B009RC1Q027SBEA"])
    ip = quarterly(fred["Y001RC1Q027SBEA"])
    equip_pub = quarterly(fred["Y033RE1Q156NBEA"])
    equip_real = quarterly(fred["Y033RX1Q020SBEA"])
    gdp, gdpc1 = quarterly(fred["GDP"]), quarterly(fred["GDPC1"])
    usrec = monthly(fred["USREC"])
    spy_q = prices["SPY"].dropna().resample("QE").last().dropna()
    spy_q = spy_q[spy_q.index <= "2026-09-30"]

    pnfi_share = pnfi / gdp * 100
    equip_share = equip / gdp * 100
    struct_share = struct / gdp * 100
    ip_share = ip / gdp * 100
    equip_mix = equip / pnfi * 100
    struct_mix = struct / pnfi * 100
    ip_mix = ip / pnfi * 100
    equip_yoy = equip.pct_change(4) * 100
    pnfi_yoy = pnfi.pct_change(4) * 100
    ip_yoy = ip.pct_change(4) * 100
    struct_yoy = struct.pct_change(4) * 100
    equip_real_yoy = equip_real.pct_change(4) * 100
    # contribución aprox. del equipo al crecimiento nominal del PIB (pp)
    equip_contrib = (equip - equip.shift(4)) / gdp.shift(4) * 100

    gdp_fwd4 = (gdpc1.shift(-4) / gdpc1 - 1) * 100
    spy_fwd4 = (spy_q.shift(-4) / spy_q - 1) * 100
    rec_q = usrec.resample("QE").max()
    rec_fwd4 = rec_q.shift(-1).rolling(4).max().shift(-3)
    df = pd.DataFrame({"x": equip_share.shift(1), "gdp": gdp_fwd4,
                       "spy": spy_fwd4, "rec": rec_fwd4}).dropna(
                           subset=["x", "gdp", "rec"])
    buckets = []
    for name, lo, hi in BUCKETS:
        seg = df[(df["x"] >= lo) & (df["x"] < hi)]
        buckets.append({
            "bucket": name, "quarters": int(len(seg)),
            "equip_median_pct": round(float(seg["x"].median()), 2),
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
        seg = equip_share[lo:hi].dropna()
        eras.append({
            "era": label, "quarters": int(len(seg)),
            "equip_median_pct": round(float(seg.median()), 2),
            "equip_end_pct": round(float(seg.iloc[-1]), 2),
            "pnfi_median_pct": round(float(pnfi_share[lo:hi].median()), 2),
            "ip_median_pct": round(float(ip_share[lo:hi].median()), 2),
            "struct_median_pct": round(
                float(struct_share[lo:hi].median()), 2)})

    last = pnfi.dropna().index[-1]
    cur = {
        "asof": str(last.date()),
        "pnfi_busd": round(float(pnfi.loc[last]), 1),
        "pnfi_share_pct": round(float(pnfi_share.loc[last]), 2),
        "pnfi_percentile": pctile(pnfi_share, float(pnfi_share.loc[last])),
        "equip_share_pct": share_pct(float(equip.loc[last]),
                                     float(gdp.loc[last])),
        "equip_share_pub_pct": round(float(equip_pub.loc[last]), 2),
        "equip_percentile": pctile(equip_share,
                                   float(equip_share.loc[last])),
        "equip_max_pct": round(float(equip_share.max()), 2),
        "equip_max_date": str(equip_share.idxmax().date()),
        "equip_min_pct": round(float(equip_share.min()), 2),
        "equip_min_date": str(equip_share.idxmin().date()),
        "struct_share_pct": round(float(struct_share.loc[last]), 2),
        "ip_share_pct": round(float(ip_share.loc[last]), 2),
        "ip_percentile": pctile(ip_share, float(ip_share.loc[last])),
        "equip_mix_pct": round(float(equip_mix.loc[last]), 2),
        "struct_mix_pct": round(float(struct_mix.loc[last]), 2),
        "ip_mix_pct": round(float(ip_mix.loc[last]), 2),
        "equip_yoy_pct": round(float(equip_yoy.loc[last]), 2),
        "pnfi_yoy_pct": round(float(pnfi_yoy.loc[last]), 2),
        "ip_yoy_pct": round(float(ip_yoy.loc[last]), 2),
        "struct_yoy_pct": round(float(struct_yoy.loc[last]), 2),
        "equip_real_yoy_pct": round(float(equip_real_yoy.loc[last]), 2),
        "equip_contrib_pp": round(float(equip_contrib.loc[last]), 2),
        "quarters": int(len(df)),
        "corr_equip_ip_share": round(float(
            equip_share.corr(ip_share)), 3),
        "corr_forward_spy": round(float(df["x"].corr(df["spy"])), 3),
        "corr_forward_gdp": round(float(df["x"].corr(df["gdp"])), 3),
        "spy_quarters": int(df["spy"].notna().sum()),
        "bucket_now": bucket_of(float(equip_share.loc[last])),
    }
    grid = []
    for v in (4, 5, 5.5, 6, 6.5, 7, 8):
        b = next(x for x in buckets if x["bucket"] == bucket_of(v))
        grid.append({"equip_share_pct": v, "bucket": b["bucket"],
                     "quarters": b["quarters"],
                     "gdp_fwd4_median_pct": b["gdp_fwd4_median_pct"],
                     "spy_fwd4_median_pct": b["spy_fwd4_median_pct"],
                     "recession_share_pct": b["recession_share_pct"]})
    chart = pd.DataFrame({"equip": equip_share, "struct": struct_share,
                          "ip": ip_share}).dropna(how="all")
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in chart[name]]
    return {
        "meta": {"source": FRED_SOURCE + "; " + SOURCE,
                 "series": "PNFI, Y033RC1Q027SBEA, B009RC1Q027SBEA, "
                           "Y001RC1Q027SBEA, Y033RE1Q156NBEA, "
                           "Y033RX1Q020SBEA, GDP, GDPC1, USREC; "
                           "SPY trimestral",
                 "cutoff": cur["asof"],
                 "note": "gasto realizado en cuentas nacionales como "
                         "% del PIB nominal (pedidos core ya en "
                         "XCIX); equipo+estructuras+IP = PNFI; "
                         "Y032RC1Q027SBEA no existe con ese id y "
                         "PNFIC96 discontinuada en 2017; buckets "
                         "rezagados 1 trimestre, forward solapado, "
                         "SPY submuestra desde 1993"},
        "current": cur, "buckets": buckets, "eras": eras,
        "scenario_grid": grid,
        "series": {"dates": [str(x.date()) for x in chart.index],
                   "equip": col("equip"), "struct": col("struct"),
                   "ip": col("ip")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    ids = ["PNFI", "Y033RC1Q027SBEA", "B009RC1Q027SBEA",
           "Y001RC1Q027SBEA", "Y033RE1Q156NBEA", "Y033RX1Q020SBEA",
           "GDP", "GDPC1", "USREC"]
    fred = load_fred28(ids, refresh=args.refresh)
    prices = load(["SPY"], refresh=args.refresh,
                  cache_name="cache_wave28.csv")
    out = build(fred, prices)
    write_json(ROOT / "outputs" / "bizinvest_summary.json", out)
    write_js(ROOT / "docs" / "bizinvest-data.js", "BIZINVEST_DATA", out)
    c = out["current"]
    print(f"Inversión empresarial al {c['asof']}: PNFI "
          f"{c['pnfi_share_pct']}% del PIB (p{c['pnfi_percentile']}), "
          f"equipo {c['equip_share_pct']}% (p{c['equip_percentile']}, "
          f"máx {c['equip_max_pct']}% en {c['equip_max_date']}), "
          f"estructuras {c['struct_share_pct']}%, IP "
          f"{c['ip_share_pct']}% (p{c['ip_percentile']}); mezcla "
          f"{c['equip_mix_pct']}/{c['struct_mix_pct']}/{c['ip_mix_pct']}; "
          f"forward SPY {c['corr_forward_spy']}; buckets SPY+4t "
          f"{[b['spy_fwd4_median_pct'] for b in out['buckets']]}")


if __name__ == "__main__":
    main()
