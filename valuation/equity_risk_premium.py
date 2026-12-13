#!/usr/bin/env python3
"""XLVI. Prima de riesgo de la renta variable: CAPE y Gordon.

Histórico real Shiller (caché de la ola 7, verificado 2026-12-13 que
el archivo público sigue terminando en 2023-09 para CAPE y 2023-06
para E/D: NO se finge un CAPE actual). 1/CAPE y D/P contra retorno
real total forward a 10 años por quintil (solapado, descriptivo).
Actual: rendimiento por distribución de SPY (distribuciones TTM
yfinance / cierre sin ajustar) + crecimiento supuesto g (Gordon,
aritmética etiquetada: E[R] ≈ D/P + g) menos rendimiento nominal
10a FRED DGS10 = prima implícita; DFII10 da el real y el breakeven
implícito. Sin buyback yield: no hay fuente gratuita verificada en
el repo; g por acción lo absorbe solo si se supone. Escenario: g.
Uso: .venv/bin/python valuation/equity_risk_premium.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "valuation"))
from common.market_data import write_js, write_json, SOURCE
from common.fred_wave11 import pctile
from common.fred_wave12 import load_fred12, SOURCE as FRED_SOURCE
from fed_model import load_shiller

PAYOUT_CACHE = ROOT / "data" / "cache_spy_payout.csv"


def gordon_erp(div_yield_pct: float, growth_pct: float,
               bond_yield_pct: float) -> float:
    """Prima implícita Gordon: D/P + g − rendimiento del bono."""
    return round(div_yield_pct + growth_pct - bond_yield_pct, 3)


def required_growth(div_yield_pct: float, bond_yield_pct: float,
                    erp_pct: float = 0.0) -> float:
    """g que iguala bono + prima objetivo, dado D/P."""
    return round(bond_yield_pct + erp_pct - div_yield_pct, 3)


def load_spy_payout(refresh: bool = False) -> dict:
    """Distribuciones SPY TTM y cierre sin ajustar (yfinance).

    Caché gitignored de una fila; sin red ni caché falla en voz alta.
    """
    if PAYOUT_CACHE.exists() and not refresh:
        r = pd.read_csv(PAYOUT_CACHE).iloc[0]
        return {k: (str(r[k]) if k.endswith("_date") or k == "cutoff"
                    else float(r[k])) for k in r.index}
    import yfinance as yf
    t = yf.Ticker("SPY")
    divs = t.dividends
    hist = t.history(period="1mo", auto_adjust=False)
    if divs.empty or hist.empty:
        raise RuntimeError("yfinance SPY distribuciones/precio vacío")
    cutoff = hist.index[-1].tz_localize(None).normalize()
    price = float(hist["Close"].iloc[-1])
    d = divs.copy()
    d.index = d.index.tz_localize(None).normalize()
    ttm = d[(d.index > cutoff - pd.Timedelta(days=365))
            & (d.index <= cutoff)]
    if len(ttm) < 4:
        raise RuntimeError("SPY: menos de 4 distribuciones en TTM")
    out = {"cutoff": str(cutoff.date()), "price_unadj": round(price, 2),
           "ttm_distributions": round(float(ttm.sum()), 3),
           "ttm_count": float(len(ttm)),
           "last_dist_date": str(ttm.index[-1].date()),
           "div_yield_pct": round(float(ttm.sum()) / price * 100, 3)}
    PAYOUT_CACHE.parent.mkdir(exist_ok=True)
    pd.DataFrame([out]).to_csv(PAYOUT_CACHE, index=False)
    return out


def build(shiller: pd.DataFrame, fred: pd.DataFrame, payout: dict) -> dict:
    df = shiller.copy()
    df["cape_yield_pct"] = 100 / df["CAPE"]
    df["div_yield_pct"] = df["D"] / df["P"] * 100
    df["ey_pct"] = df["E"] / df["P"] * 100
    cape = df.dropna(subset=["CAPE"])
    last_cape = cape.iloc[-1]
    last_div = df.dropna(subset=["div_yield_pct"]).iloc[-1]
    # forward real 10a por quintil de 1/CAPE (solapado)
    fwd10 = (df["real_tr"].shift(-120) / df["real_tr"]) ** 0.1 - 1
    both = pd.DataFrame({"cy": df["cape_yield_pct"],
                         "fwd": fwd10 * 100}).dropna()
    both["q"] = pd.qcut(both["cy"], 5, labels=False)
    quintiles = []
    for q, g in both.groupby("q"):
        quintiles.append({
            "quintile": int(q) + 1, "n_months": int(len(g)),
            "cape_yield_min_pct": round(float(g["cy"].min()), 2),
            "cape_yield_max_pct": round(float(g["cy"].max()), 2),
            "fwd_real_10y_median_pct": round(float(g["fwd"].median()), 2),
            "fwd_real_10y_mean_pct": round(float(g["fwd"].mean()), 2)})
    dgs10, dfii10 = fred["DGS10"].dropna(), fred["DFII10"].dropna()
    common = pd.DataFrame({"nom": dgs10, "real": dfii10}).dropna()
    nom, real = float(common["nom"].iloc[-1]), float(common["real"].iloc[-1])
    dy = float(payout["div_yield_pct"])
    grid = [{"growth_pct": round(float(g), 1),
             "expected_nominal_pct": round(dy + float(g), 3),
             "erp_vs_10y_pp": gordon_erp(dy, float(g), round(nom, 3))}
            for g in np.arange(0, 8.01, 1.0)]
    eras = []
    for name, a, b in [("1871–1945", 1871, 1945), ("1946–1981", 1946, 1981),
                       ("1982–1999", 1982, 1999), ("2000–2023", 2000, 2023)]:
        seg = df[(df["date"].dt.year >= a) & (df["date"].dt.year <= b)]
        eras.append({"era": name,
                     "cape_median": round(float(seg["CAPE"].median()), 1),
                     "div_yield_median_pct": round(
                         float(seg["div_yield_pct"].median()), 2),
                     "ey_median_pct": round(float(seg["ey_pct"].median()), 2)})
    cur = {
        "spy_cutoff": payout["cutoff"],
        "spy_price_unadj": payout["price_unadj"],
        "spy_ttm_distributions": payout["ttm_distributions"],
        "spy_div_yield_pct": round(dy, 3),
        "dgs10_pct": round(nom, 2), "dfii10_real_pct": round(real, 2),
        "breakeven_pp": round(nom - real, 2),
        "bond_asof": str(common.index[-1].date()),
        "required_g_to_match_bond_pct": required_growth(dy, round(nom, 3)),
        "required_g_for_erp3_pct": required_growth(dy, round(nom, 3), 3.0),
        "erp_at_g4_pp": gordon_erp(dy, 4.0, round(nom, 3)),
        "erp_at_g5_pp": gordon_erp(dy, 5.0, round(nom, 3)),
        "last_cape": round(float(last_cape["CAPE"]), 1),
        "last_cape_date": str(last_cape["date"].date()),
        "last_cape_yield_pct": round(float(last_cape["cape_yield_pct"]), 2),
        "cape_percentile": pctile(cape["CAPE"], float(last_cape["CAPE"])),
        "cape_median": round(float(cape["CAPE"].median()), 1),
        "cape_max": round(float(cape["CAPE"].max()), 1),
        "cape_max_date": str(cape.loc[cape["CAPE"].idxmax(), "date"].date()),
        "last_shiller_div_yield_pct": round(
            float(last_div["div_yield_pct"]), 2),
        "last_shiller_div_date": str(last_div["date"].date()),
        "div_yield_median_pct": round(
            float(df["div_yield_pct"].median()), 2),
    }
    annual = df.groupby(df["date"].dt.year).tail(1)
    def col(name):
        return [None if pd.isna(v) else round(float(v), 2)
                for v in annual[name]]
    return {
        "meta": {"source": "Robert Shiller ie_data.xls (econ.yale.edu, "
                           "caché ola 7; termina 2023-09 CAPE) + "
                           + SOURCE + " (distribuciones SPY) + "
                           + FRED_SOURCE,
                 "cutoff": payout["cutoff"],
                 "note": "Sin CAPE actual verificado: el Gordon actual "
                         "usa D/P de SPY y g supuesto; sin buyback "
                         "yield (sin fuente gratuita verificada)"},
        "current": cur, "eras": eras,
        "forward_10y_by_cape_yield_quintile": quintiles,
        "stats": {"corr_cape_yield_vs_fwd_real_10y": round(
                      float(both["cy"].corr(both["fwd"])), 3),
                  "n_months_fwd": int(len(both)),
                  "pct_months_cape_above_30": round(
                      float((cape["CAPE"] > 30).mean()) * 100, 1)},
        "scenario_grid": grid,
        "series": {"years": [int(y) for y in annual["date"].dt.year],
                   "cape": col("CAPE"),
                   "div_yield_pct": col("div_yield_pct"),
                   "cape_yield_pct": col("cape_yield_pct")},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    out = build(load_shiller(refresh=False),
                load_fred12(["DGS10", "DFII10"], refresh=args.refresh),
                load_spy_payout(refresh=args.refresh))
    write_json(ROOT / "outputs" / "erp_summary.json", out)
    write_js(ROOT / "docs" / "erp-data.js", "ERP_DATA", out)
    c = out["current"]
    print(f"SPY D/P {c['spy_div_yield_pct']}% ({c['spy_cutoff']}) "
          f"10a {c['dgs10_pct']}% real {c['dfii10_real_pct']}% "
          f"g* bono {c['required_g_to_match_bond_pct']}% "
          f"CAPE {c['last_cape']} ({c['last_cape_date']})")


if __name__ == "__main__":
    main()
