#!/usr/bin/env python3
"""XXXIII. Efectivo y letras del Tesoro: rendimiento real histórico.

Fuentes reales:
- FRED: TB3MS (letra 3m, mercado secundario, media mensual, desde
  1934), DTB3 (diaria, desde 1954), CPIAUCSL (IPC). El rendimiento
  real ex post mensual = TB3MS - inflación IPC interanual; es
  aproximado (la letra de hoy contra la inflación de los últimos
  12 meses, no la de los próximos 3). Poder adquisitivo: capital
  en letras devengando TB3MS/12 al mes, deflactado por IPC.
- yfinance ajustado: BIL (letras 1-3m, desde 2007) y SHY (1-3a)
  como proxies cotizados del efectivo; BIL cobra comisión.
Sin impuestos: el interés de letras tributa; el real tras
impuestos es peor que el mostrado. Escenario = aritmética
etiquetada (real ≈ nominal - inflación, Fisher exacto también).
Uso: .venv/bin/python macro/cash_real_yields.py [--refresh]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.market_data import load, write_js, write_json, SOURCE
from common.finance_stats import equity_stats, weekly, window_return
from common.fred_data import load_fred, series_stats, SOURCE as FRED_SOURCE

FRED_IDS = ["DTB3", "TB3MS", "CPIAUCSL"]
ERAS = [("1954–1969", "1954-01-01", "1969-12-31"),
        ("1970–1982 inflación", "1970-01-01", "1982-12-31"),
        ("1983–2007", "1983-01-01", "2007-12-31"),
        ("2008–2021 tipos cero", "2008-01-01", "2021-12-31"),
        ("2022–corte", "2022-01-01", "2100-01-01")]


def fisher_real(nominal_pct: float, inflation_pct: float) -> float:
    """Real exacto: (1+nominal)/(1+inflación) - 1, en %."""
    return ((1 + nominal_pct / 100) / (1 + inflation_pct / 100) - 1) * 100


def scenario_grid(nominal_pct: float) -> list:
    return [{"inflation_pct": round(x, 1),
             "real_simple_pp": round(nominal_pct - x, 3),
             "real_fisher_pct": round(fisher_real(nominal_pct, x), 3)}
            for x in np.arange(0, 8.01, 0.5)]


def real_cash_index(tb3ms: pd.Series, cpi: pd.Series) -> pd.Series:
    """Poder adquisitivo de 1 en letras: devengo mensual TB3MS/12
    (tipo del mes anterior, sin look-ahead) deflactado por IPC."""
    df = pd.concat([tb3ms.rename("rate"), cpi.rename("cpi")],
                   axis=1).dropna()
    nominal = (1 + df["rate"].shift(1) / 100 / 12).cumprod()
    real = nominal / (df["cpi"] / df["cpi"].iloc[0])
    return real.dropna()


def build(fred: pd.DataFrame, prices: pd.DataFrame) -> dict:
    tb = fred["TB3MS"].dropna()
    cpi = fred["CPIAUCSL"].dropna()
    dtb3 = fred["DTB3"].dropna()
    infl_yoy = (cpi / cpi.shift(12) - 1) * 100
    monthly = pd.concat([tb.rename("nominal"), infl_yoy.rename("infl")],
                        axis=1).dropna()
    monthly["real"] = monthly["nominal"] - monthly["infl"]
    monthly["real_fisher"] = [fisher_real(n, i) for n, i in
                              zip(monthly["nominal"], monthly["infl"])]
    asof_m = monthly.index[-1]
    current = {
        "asof_month": str(asof_m.date()),
        "nominal_monthly_pct": round(float(monthly["nominal"].iloc[-1]), 3),
        "inflation_yoy_pct": round(float(monthly["infl"].iloc[-1]), 3),
        "real_simple_pp": round(float(monthly["real"].iloc[-1]), 3),
        "real_fisher_pct": round(float(monthly["real_fisher"].iloc[-1]), 3),
        "dtb3_daily_pct": round(float(dtb3.iloc[-1]), 3),
        "dtb3_date": str(dtb3.index[-1].date()),
    }
    stats = {"nominal": series_stats(monthly["nominal"]),
             "inflation": series_stats(monthly["infl"]),
             "real": series_stats(monthly["real"])}
    eras = []
    for label, a, b in ERAS:
        x = monthly.loc[a:b]
        if x.empty:
            continue
        eras.append({"era": label, "months": int(len(x)),
                     "nominal_mean_pct": round(float(x["nominal"].mean()), 2),
                     "inflation_mean_pct": round(float(x["infl"].mean()), 2),
                     "real_mean_pp": round(float(x["real"].mean()), 2),
                     "pct_months_negative_real": round(
                         float((x["real"] < 0).mean()) * 100, 1)})
    # poder adquisitivo desde varios inicios
    real_idx = real_cash_index(tb, cpi)
    purchasing = []
    for start in ("1954-01-01", "1970-01-01", "1980-01-01",
                  "2000-01-01", "2010-01-01", "2020-01-01"):
        x = real_idx.loc[start:]
        if len(x) < 13:
            continue
        years = (x.index[-1] - x.index[0]).days / 365.25
        mult = float(x.iloc[-1] / x.iloc[0])
        dd = x / x.cummax() - 1
        purchasing.append({
            "start": str(x.index[0].date()), "end": str(x.index[-1].date()),
            "real_multiple": round(mult, 3),
            "real_cagr_pct": round((mult ** (1 / years) - 1) * 100, 2),
            "worst_real_dd_pct": round(float(dd.min()) * 100, 1),
            "worst_real_dd_date": str(dd.idxmin().date())})
    # retornos reales rodantes a 10 años del efectivo
    roll10 = ((real_idx / real_idx.shift(120)) ** (1 / 10) - 1) * 100
    roll10 = roll10.dropna()
    rolling10 = {"months": int(len(roll10)),
                 "median_pct": round(float(roll10.median()), 2),
                 "min_pct": round(float(roll10.min()), 2),
                 "min_end": str(roll10.idxmin().date()),
                 "max_pct": round(float(roll10.max()), 2),
                 "max_end": str(roll10.idxmax().date()),
                 "pct_negative": round(float((roll10 < 0).mean()) * 100, 1),
                 "current_pct": round(float(roll10.iloc[-1]), 2)}
    # racha negativa real más larga (meses seguidos real < 0)
    neg = (monthly["real"] < 0).astype(int)
    groups = (neg != neg.shift()).cumsum()
    streaks = neg.groupby(groups).agg(["sum", "size"])
    longest = int(streaks.loc[streaks["sum"] == streaks["size"], "size"].max())
    # proxies cotizados BIL/SHY vs SPY en su común
    px = prices[["BIL", "SHY", "SPY"]].dropna()
    eq = px / px.iloc[0]
    solo = [{"ticker": t,
             "inception_in_data": str(prices[t].first_valid_index().date()),
             **equity_stats(eq[t])} for t in ("BIL", "SHY", "SPY")]
    windows = []
    for name, a, b in [("GFC 2007–2009", "2007-10-09", "2009-03-09"),
                       ("COVID 2020", "2020-02-19", "2020-03-23"),
                       ("Bear 2022", "2022-01-03", "2022-10-14"),
                       ("2022–corte", "2022-01-03", str(px.index[-1].date()))]:
        windows.append({"window": name, "start": a, "end": b,
                        **{t: window_return(px[t], a, b)
                           for t in ("BIL", "SHY", "SPY")}})
    series_m = monthly.loc["1954-01-01":]
    series = {"dates": [str(d.date()) for d in series_m.index],
              "nominal": [round(float(v), 3) for v in series_m["nominal"]],
              "inflation": [round(float(v), 3) for v in series_m["infl"]],
              "real": [round(float(v), 3) for v in series_m["real"]]}
    pp = real_idx.loc["1954-01-01":]
    pp_series = {"dates": [str(d.date()) for d in pp.index],
                 "real_index": [round(float(v / pp.iloc[0]), 4) for v in pp]}
    return {
        "meta": {"source": FRED_SOURCE + " (TB3MS/DTB3/CPIAUCSL) + " + SOURCE,
                 "asof_month": current["asof_month"],
                 "etf_start": str(px.index[0].date()),
                 "etf_cutoff": str(px.index[-1].date()),
                 "note": "Real ex post = letra 3m menos inflación IPC "
                         "interanual (aproximado). Sin impuestos."},
        "current": current, "stats": stats, "eras": eras,
        "purchasing_power": purchasing, "rolling10y_real": rolling10,
        "longest_negative_streak_months": longest,
        "scenario_grid": scenario_grid(current["dtb3_daily_pct"]),
        "solo": solo, "windows": windows,
        "series": series, "pp_series": pp_series,
    }


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    fred = load_fred(FRED_IDS, refresh=args.refresh)
    prices = load(["BIL", "SHY", "SPY"], refresh=args.refresh,
                  cache_name="cache_wave9.csv")
    payload = build(fred, prices)
    write_js(ROOT / "docs/cash-data.js", "CASH_DATA", payload)
    write_json(ROOT / "outputs/cash_summary.json",
               {k: v for k, v in payload.items()
                if k not in ("series", "pp_series")})
    c = payload["current"]
    print("al", c["asof_month"], "nominal", c["nominal_monthly_pct"],
          "inflación", c["inflation_yoy_pct"], "real", c["real_simple_pp"],
          "DTB3", c["dtb3_daily_pct"], c["dtb3_date"])


if __name__ == "__main__":
    main()
