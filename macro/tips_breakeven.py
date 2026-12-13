#!/usr/bin/env python3
"""XXXI. TIPS, rendimiento real y breakeven de inflación (5a y 10a).

Fuentes reales:
- FRED (Federal Reserve Bank of St. Louis), CSV público sin clave:
  DFII10/DFII5 (rendimiento real TIPS a vencimiento constante),
  DGS10/DGS5 (nominal), T10YIE/T5YIE (breakeven = nominal - real),
  CPIAUCSL (IPC, índice). URL: fredgraph.csv?id=... (ver FRED_URL).
  Caché gitignored data/cache_fred_wave8.csv.
- yfinance ajustado: TIP (TIPS 0-10a+) vs IEF (Tesoro nominal 7-10a)
  como proxies cotizados; duraciones no idénticas, declarado.

El breakeven NO es la inflación esperada pura: mezcla expectativa,
prima de riesgo de inflación y liquidez. Se contrasta contra la
inflación realizada a 10 años (IPC) de forma ex post y solapada.
El simulador de escenarios es aritmética etiquetada: exceso aprox.
del TIPS sobre el nominal ≈ inflación realizada - breakeven, sin
efecto precio por cambio de tipos reales.
Uso: .venv/bin/python macro/tips_breakeven.py [--refresh]
"""
from __future__ import annotations
import argparse, io, sys, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.finance_stats import equity_stats, weekly, window_return

FRED_IDS = ["DFII10", "DGS10", "T10YIE", "DFII5", "DGS5", "T5YIE", "CPIAUCSL"]
# Dos peticiones: mezclar series diarias con CPI mensual en una sola
# hace que FRED devuelva un ZIP en vez de CSV (comprobado 2026-12-13).
FRED_URL = ("https://fred.stlouisfed.org/graph/fredgraph.csv?id="
            + ",".join(FRED_IDS[:-1]))
FRED_CPI_URL = ("https://fred.stlouisfed.org/graph/fredgraph.csv?"
                "id=CPIAUCSL&cosd=1993-01-01")
FRED_CACHE = ROOT / "data" / "cache_fred_wave8.csv"
FRED_SOURCE = ("FRED (Federal Reserve Bank of St. Louis), series "
               "DFII10/DGS10/T10YIE/DFII5/DGS5/T5YIE/CPIAUCSL vía "
               "fredgraph.csv (consultado 2026-12-13)")


def load_fred(refresh: bool = False) -> pd.DataFrame:
    if FRED_CACHE.exists() and not refresh:
        df = pd.read_csv(FRED_CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in FRED_IDS):
            return df[FRED_IDS]
    frames = []
    for url in (FRED_URL, FRED_CPI_URL):
        # FRED frena (timeout >45 s) a urllib con UA de navegador o
        # genérico y responde en ~13 s a curl: comprobado 2026-12-13.
        # Se usa curl si existe; si no, urllib tal cual.
        import shutil, subprocess
        if shutil.which("curl"):
            text = subprocess.run(
                ["curl", "-sL", "--fail", "--max-time", "120", url],
                capture_output=True, text=True, timeout=130,
                check=True).stdout
        else:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=120) as resp:
                text = resp.read().decode("utf-8")
        frames.append(pd.read_csv(io.StringIO(text), index_col=0,
                                  parse_dates=True, na_values=["."]))
    df = frames[0].join(frames[1], how="outer")
    df = df.apply(pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in FRED_IDS):
        raise RuntimeError("descarga FRED vacía o incompleta")
    FRED_CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(FRED_CACHE)
    return df[FRED_IDS]


def series_stats(s: pd.Series) -> dict:
    s = s.dropna()
    cur = float(s.iloc[-1])
    return {"start": str(s.index[0].date()), "end": str(s.index[-1].date()),
            "obs": int(len(s)), "current_pct": round(cur, 3),
            "median_pct": round(float(s.median()), 3),
            "mean_pct": round(float(s.mean()), 3),
            "min_pct": round(float(s.min()), 3),
            "min_date": str(s.idxmin().date()),
            "max_pct": round(float(s.max()), 3),
            "max_date": str(s.idxmax().date()),
            "percentile": round(float((s <= cur).mean()) * 100, 1),
            "pct_negative": round(float((s < 0).mean()) * 100, 1)}


def breakeven_exact(nominal_pct: float, real_pct: float) -> float:
    """Breakeven Fisher exacto: (1+nominal)/(1+real) - 1, en %."""
    return ((1 + nominal_pct / 100) / (1 + real_pct / 100) - 1) * 100


def scenario_grid(breakeven_pct: float) -> list:
    """Exceso aprox. TIPS - nominal por inflación realizada (pp/año)."""
    return [{"inflation_pct": round(x, 1),
             "excess_pp_per_year": round(x - breakeven_pct, 3)}
            for x in np.arange(0, 6.01, 0.5)]


def realized_vs_breakeven(fred: pd.DataFrame) -> dict:
    """Inflación IPC realizada a 10a vs breakeven 10a de hace 10 años.

    Mensual: CPI de fin de mes; breakeven = media mensual de T10YIE
    120 meses antes. Ventanas solapadas: descriptivo, no test formal.
    """
    cpi = fred["CPIAUCSL"].dropna()
    cpi_m = cpi.resample("ME").last().dropna()
    realized = ((cpi_m / cpi_m.shift(120)) ** (1 / 10) - 1) * 100
    be_m = fred["T10YIE"].resample("ME").mean()
    be_then = be_m.shift(120)
    both = pd.concat([realized.rename("realized"),
                      be_then.rename("breakeven_then")], axis=1,
                     sort=True).dropna()
    err = both["realized"] - both["breakeven_then"]
    return {
        "months": int(len(both)),
        "first_end": str(both.index[0].date()),
        "last_end": str(both.index[-1].date()),
        "mean_realized_pct": round(float(both["realized"].mean()), 3),
        "mean_breakeven_then_pct": round(float(both["breakeven_then"].mean()), 3),
        "mean_error_pp": round(float(err.mean()), 3),
        "mae_pp": round(float(err.abs().mean()), 3),
        "median_error_pp": round(float(err.median()), 3),
        "pct_realized_above_be": round(float((err > 0).mean()) * 100, 1),
        "corr": round(float(both["realized"].corr(both["breakeven_then"])), 3),
        "last_realized_pct": round(float(both["realized"].iloc[-1]), 3),
        "last_breakeven_then_pct": round(float(both["breakeven_then"].iloc[-1]), 3),
    }


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    # fecha común nominal/real/breakeven 10a (FRED puede traer el
    # breakeven un día por delante de sus patas: no se mezcla)
    core = fred[["DFII10", "DGS10", "T10YIE"]].dropna()
    asof = core.index[-1]
    nominal = float(core["DGS10"].iloc[-1])
    real = float(core["DFII10"].iloc[-1])
    be10 = float(core["T10YIE"].iloc[-1])
    core5 = fred[["DFII5", "DGS5", "T5YIE"]].dropna()
    identity_err = float((core["DGS10"] - core["DFII10"]
                          - core["T10YIE"]).abs().max())
    stats = {c: series_stats(fred[c]) for c in
             ["DFII10", "DGS10", "T10YIE", "DFII5", "T5YIE"]}
    # eras del breakeven 10a
    be = fred["T10YIE"].dropna()
    eras = []
    for label, a, b in [("2003–2007", "2003-01-01", "2007-12-31"),
                        ("2008–2019", "2008-01-01", "2019-12-31"),
                        ("2020–2021", "2020-01-01", "2021-12-31"),
                        ("2022–corte", "2022-01-01", str(asof.date()))]:
        x = be.loc[a:b]
        eras.append({"era": label, "median_pct": round(float(x.median()), 3),
                     "min_pct": round(float(x.min()), 3),
                     "max_pct": round(float(x.max()), 3),
                     "obs": int(len(x))})
    # TIP vs IEF cotizados
    px = prices[["TIP", "IEF", "SPY"]].dropna()
    eq = px / px.iloc[0]
    rets = px.pct_change().dropna()
    solo = []
    for t in ("TIP", "IEF", "SPY"):
        r = {"ticker": t,
             "inception_in_data": str(prices[t].first_valid_index().date()),
             **equity_stats(eq[t])}
        if t != "SPY":
            r["corr_vs_spy"] = round(float(rets[t].corr(rets["SPY"])), 3)
        solo.append(r)
    windows = []
    for name, a, b in [("GFC 2007–2009", "2007-10-09", "2009-03-09"),
                       ("COVID 2020", "2020-02-19", "2020-03-23"),
                       ("Inflación 2021–2022", "2020-12-31", "2022-12-30"),
                       ("Bear 2022", "2022-01-03", "2022-10-14")]:
        windows.append({"window": name, "start": a, "end": b,
                        **{t: window_return(px[t], a, b)
                           for t in ("TIP", "IEF", "SPY")}})
    # serie mensual para la web (medias mensuales)
    monthly = fred[["DGS10", "DFII10", "T10YIE"]].resample("ME").mean()
    monthly = monthly.loc[:asof].dropna(how="all")
    series = {"dates": [str(d.date()) for d in monthly.index],
              "nominal10": [None if pd.isna(v) else round(float(v), 3)
                            for v in monthly["DGS10"]],
              "real10": [None if pd.isna(v) else round(float(v), 3)
                         for v in monthly["DFII10"]],
              "breakeven10": [None if pd.isna(v) else round(float(v), 3)
                              for v in monthly["T10YIE"]]}
    dates_w, _ = weekly(eq["TIP"])
    etf_series = {"dates": dates_w, "tip": weekly(eq["TIP"])[1],
                  "ief": weekly(eq["IEF"])[1]}
    return {
        "meta": {"source": FRED_SOURCE + " + " + SOURCE,
                 "fred_url": FRED_URL, "asof": str(asof.date()),
                 "etf_start": str(px.index[0].date()),
                 "etf_cutoff": str(px.index[-1].date()),
                 "identity_max_err_pp": round(identity_err, 4),
                 "note": "Breakeven = nominal - real (FRED); mezcla "
                         "expectativa, prima de riesgo y liquidez."},
        "current": {"nominal10_pct": round(nominal, 3),
                    "real10_pct": round(real, 3),
                    "breakeven10_pct": round(be10, 3),
                    "breakeven10_exact_pct": round(
                        breakeven_exact(nominal, real), 3),
                    "nominal5_pct": round(float(core5["DGS5"].iloc[-1]), 3),
                    "real5_pct": round(float(core5["DFII5"].iloc[-1]), 3),
                    "breakeven5_pct": round(float(core5["T5YIE"].iloc[-1]), 3),
                    "asof5": str(core5.index[-1].date())},
        "stats": stats, "eras": eras,
        "realized_vs_breakeven": realized_vs_breakeven(fred),
        "scenario_grid": scenario_grid(be10),
        "solo": solo, "windows": windows,
        "corr_tip_ief": round(float(rets["TIP"].corr(rets["IEF"])), 3),
        "series": series, "etf_series": etf_series,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred(refresh=args.refresh)
    prices = load(["TIP", "IEF", "SPY"], refresh=args.refresh,
                  cache_name="cache_wave8.csv")
    payload = build(fred, prices)
    write_js(ROOT / "docs/tips-data.js", "TIPS_DATA", payload)
    write_json(ROOT / "outputs/tips_summary.json",
               {k: v for k, v in payload.items()
                if k not in ("series", "etf_series")})
    c = payload["current"]
    print("al", payload["meta"]["asof"], "nominal10", c["nominal10_pct"],
          "real10", c["real10_pct"], "breakeven10", c["breakeven10_pct"])
    rvb = payload["realized_vs_breakeven"]
    print("realizada vs BE (10a): error medio", rvb["mean_error_pp"],
          "pp MAE", rvb["mae_pp"], "meses", rvb["months"])


if __name__ == "__main__":
    main()
