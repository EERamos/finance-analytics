#!/usr/bin/env python3
"""XXVI. Earnings yield vs rendimiento del bono: crítica del «Fed model».

Datos reales de Robert Shiller (ie_data.xls, econ.yale.edu): P, E, CAPE
y tipo largo GS10 mensuales. OJO: el archivo público consultado el
2026-12-13 termina en 2023-06 para E (CAPE hasta 2023-09); se declara
en el sitio y NO se rellena el earnings yield actual con ninguna cifra
inventada. Lo único actual es el rendimiento ^TNX (yfinance) y la
aritmética inversa: qué P/E igualaría ese rendimiento.
Gap = E/P − GS10 (y variante CAPE: 1/CAPE − GS10). Forward = retorno
real total (columna Real TR Price de Shiller) a 1/5/10 años, ventanas
solapadas: descriptivo, no una señal. La crítica: compara un retorno
real con crecimiento (acciones) contra un tipo nominal sin crecimiento
(bono); el gap «justo» depende de inflación y crecimiento esperados.
Requiere xlrd (requirements.txt) solo para leer el .xls de Shiller.
Uso: .venv/bin/python valuation/fed_model.py [--refresh]
"""
from __future__ import annotations
import argparse, sys, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE

SHILLER_URL = "http://www.econ.yale.edu/~shiller/data/ie_data.xls"
CACHE = ROOT / "data" / "cache_shiller.csv"


def load_shiller(refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        return pd.read_csv(CACHE, parse_dates=["date"])
    try:
        import xlrd
    except ImportError as e:  # falla en voz alta, nunca inventa
        raise RuntimeError("falta xlrd: ejecuta make setup") from e
    raw = urllib.request.urlopen(SHILLER_URL, timeout=60).read()
    wb = xlrd.open_workbook(file_contents=raw)
    sh = wb.sheet_by_name("Data")
    rows = []
    for r in range(8, sh.nrows):
        vals = [sh.cell_value(r, c) for c in (0, 1, 2, 3, 6, 9, 12)]
        if not isinstance(vals[0], (int, float)):
            continue
        ym = float(vals[0]); year, month = int(ym), int(round((ym - int(ym)) * 100))
        if not 1 <= month <= 12:
            continue
        num = lambda v: float(v) if isinstance(v, (int, float)) else np.nan  # noqa: E731
        rows.append({"date": pd.Timestamp(year, month, 1), "P": num(vals[1]),
                     "D": num(vals[2]), "E": num(vals[3]), "GS10": num(vals[4]),
                     "real_tr": num(vals[5]), "CAPE": num(vals[6])})
    df = pd.DataFrame(rows).sort_values("date")
    if df.empty or df["E"].notna().sum() < 1000:
        raise RuntimeError("descarga Shiller vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.to_csv(CACHE, index=False)
    return df


def quintile_forward(df: pd.DataFrame, gap: pd.Series, years: int) -> list:
    fwd = (df["real_tr"].shift(-12 * years) / df["real_tr"]) ** (1 / years) - 1
    both = pd.DataFrame({"gap": gap, "fwd": fwd * 100}).dropna()
    both["q"] = pd.qcut(both["gap"], 5, labels=False)
    out = []
    for q, g in both.groupby("q"):
        out.append({"quintile": int(q) + 1, "n": int(len(g)),
                    "gap_min_pp": round(float(g["gap"].min()), 2),
                    "gap_max_pp": round(float(g["gap"].max()), 2),
                    "fwd_real_ann_pct": round(float(g["fwd"].median()), 2)})
    return out


def build(df: pd.DataFrame, tnx_pct: float, tnx_cutoff: str) -> dict:
    df = df.copy()
    df["ey_pct"] = df["E"] / df["P"] * 100
    df["cape_yield_pct"] = 100 / df["CAPE"]
    df["gap_pp"] = df["ey_pct"] - df["GS10"]
    df["gap_cape_pp"] = df["cape_yield_pct"] - df["GS10"]
    full = df.dropna(subset=["gap_pp"])
    last = full.iloc[-1]
    eras = []
    for name, a, b in [("1871–1945", "1871", "1945"), ("1946–1981", "1946", "1981"),
                       ("1982–1999", "1982", "1999"), ("2000–2023", "2000", "2023")]:
        s = full[(full["date"].dt.year >= int(a)) & (full["date"].dt.year <= int(b))]
        eras.append({"era": name, "months": int(len(s)),
                     "gap_median_pp": round(float(s["gap_pp"].median()), 2),
                     "gap_positive_pct": round(float((s["gap_pp"] > 0).mean()) * 100, 1),
                     "ey_median_pct": round(float(s["ey_pct"].median()), 2),
                     "gs10_median_pct": round(float(s["GS10"].median()), 2)})
    corr = {}
    for years in (1, 5, 10):
        fwd = (df["real_tr"].shift(-12 * years) / df["real_tr"]) ** (1 / years) - 1
        both = pd.DataFrame({"gap": df["gap_pp"], "fwd": fwd}).dropna()
        corr[f"{years}y"] = {"n": int(len(both)),
                             "corr": round(float(both["gap"].corr(both["fwd"])), 3)}
    # serie anual (diciembre o último mes del año) para la web
    annual = df.groupby(df["date"].dt.year).tail(1)
    series = {"years": [int(y) for y in annual["date"].dt.year],
              "ey_pct": [None if pd.isna(v) else round(float(v), 2) for v in annual["ey_pct"]],
              "gs10_pct": [None if pd.isna(v) else round(float(v), 2) for v in annual["GS10"]],
              "gap_pp": [None if pd.isna(v) else round(float(v), 2) for v in annual["gap_pp"]],
              "cape_yield_pct": [None if pd.isna(v) else round(float(v), 2)
                                 for v in annual["cape_yield_pct"]]}
    gap = full["gap_pp"]
    return {
        "meta": {"source": "Robert Shiller, ie_data.xls (econ.yale.edu), "
                           "mensual P/E/CAPE/GS10; ^TNX yfinance para el "
                           "rendimiento actual",
                 "shiller_first": str(full["date"].iloc[0].date()),
                 "shiller_last_ey": str(last["date"].date()),
                 "months": int(len(full)), "tnx_cutoff": tnx_cutoff,
                 "note": "El archivo Shiller termina en 2023-06 (E); no hay "
                         "earnings yield actual verificado en el repo."},
        "last_shiller": {"date": str(last["date"].date()),
                         "ey_pct": round(float(last["ey_pct"]), 2),
                         "gs10_pct": round(float(last["GS10"]), 2),
                         "gap_pp": round(float(last["gap_pp"]), 2),
                         "pe": round(float(last["P"] / last["E"]), 1)},
        "gap_stats": {"median_pp": round(float(gap.median()), 2),
                      "mean_pp": round(float(gap.mean()), 2),
                      "positive_pct": round(float((gap > 0).mean()) * 100, 1),
                      "p10_pp": round(float(gap.quantile(0.10)), 2),
                      "p90_pp": round(float(gap.quantile(0.90)), 2),
                      "min_pp": round(float(gap.min()), 2),
                      "min_date": str(full.loc[gap.idxmin(), "date"].date()),
                      "max_pp": round(float(gap.max()), 2),
                      "max_date": str(full.loc[gap.idxmax(), "date"].date())},
        "eras": eras, "forward_corr": corr,
        "quintiles_10y": quintile_forward(df, df["gap_pp"], 10),
        "quintiles_1y": quintile_forward(df, df["gap_pp"], 1),
        "current_bond": {"tnx_pct": round(tnx_pct, 3),
                         "implied_pe_to_match": round(100 / tnx_pct, 1),
                         "ey_needed_pct": round(tnx_pct, 2)},
        "series": series,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    df = load_shiller(refresh=args.refresh)
    tnx = load(["^TNX"], refresh=args.refresh, cache_name="cache_wave7.csv")["^TNX"].dropna()
    payload = build(df, float(tnx.iloc[-1]), str(tnx.index[-1].date()))
    write_js(ROOT / "docs/fedmodel-data.js", "FEDMODEL_DATA", payload)
    write_json(ROOT / "outputs/fedmodel_summary.json",
               {k: v for k, v in payload.items() if k != "series"})
    print("Shiller", payload["meta"]["shiller_first"], "->",
          payload["meta"]["shiller_last_ey"], payload["meta"]["months"], "meses")
    print("último gap", payload["last_shiller"], "mediana histórica",
          payload["gap_stats"]["median_pp"], "pp")
    print("TNX actual", payload["current_bond"])


if __name__ == "__main__":
    main()
