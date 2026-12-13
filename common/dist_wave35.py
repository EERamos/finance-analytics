#!/usr/bin/env python3
"""Distribuciones + precio sin ajustar ola 35 (yfinance).

Para FINX/IPAY (fintech Global X contra pagos digitales
Amplify; QQQ/SPY/XLF contraste, IPAY propio desde 2015 sin
truncar el común) e IJH/VO (mid cap S&P contra Morningstar/
Vanguard; SPY contraste large, MDY S&P MidCap 400 contraste,
IJH propio desde 2000; IJH ya fue contraste en CXXVII, VO
nuevo). Cierre mensual sin ajustar y suma mensual de
distribuciones, último precio y suma 365 días (yield TTM;
NO SEC). Verificado vivos 2026-12-13: FINX desde 2016-09-13
(11 distribuciones), IPAY desde 2015-07-16 (10), IJH desde
2000-05-26 (108), VO desde 2004-01-30 (65), MDY desde
1995-05-04, ajustado al 2026-12-11. Comisiones
netExpenseRatio Yahoo 2026-12-13: FINX 0,68%, IPAY 0,75%,
IJH 0,05%, VO 0,03% (declaradas en scripts, no en caché).
Caché gitignored data/cache_wave35_dist.csv y metadatos.
Sin red ni caché falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_wave35_dist.csv"
META = ROOT / "data" / "cache_wave35_dist_meta.csv"
TICKERS = ["FINX", "IPAY", "QQQ", "SPY", "XLF",
           "IJH", "VO", "MDY"]


def load_dist35(tickers: list[str], refresh: bool = False):
    """Devuelve (mensual DataFrame, meta DataFrame indexado por ticker)."""
    if CACHE.exists() and META.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        meta = pd.read_csv(META, index_col=0)
        if all(f"{t}_close_unadj" in df.columns and t in meta.index
               for t in tickers):
            return df, meta
    import yfinance as yf
    cols, rows = {}, {}
    for t in TICKERS:
        tk = yf.Ticker(t)
        hist = tk.history(period="max", auto_adjust=False)
        div = tk.dividends
        if hist.empty:
            raise RuntimeError(f"sin historia: {t}")
        close = hist["Close"].copy()
        close.index = pd.to_datetime(close.index).tz_localize(None)
        if div is None or len(div) == 0:
            d = pd.Series(dtype=float, index=pd.DatetimeIndex([]))
        else:
            d = div.copy()
            d.index = pd.to_datetime(d.index).tz_localize(None)
        cols[f"{t}_close_unadj"] = close.resample("ME").last()
        cols[f"{t}_dist"] = (d.resample("ME").sum() if len(d)
                             else pd.Series(dtype=float))
        last12 = d[d.index > close.index[-1] - pd.Timedelta(days=365)]
        rows[t] = {
            "first_date": str(close.index[0].date()),
            "last_date": str(close.index[-1].date()),
            "last_close_unadj": float(close.iloc[-1]),
            "dist_count": int(len(d)),
            "dist_ttm": float(last12.sum()),
            "dist_ttm_yield_pct": round(
                float(last12.sum()) / float(close.iloc[-1]) * 100, 2),
        }
    df = pd.DataFrame(cols).sort_index()
    meta = pd.DataFrame(rows).T
    CACHE.parent.mkdir(exist_ok=True)
    df.to_csv(CACHE)
    meta.to_csv(META)
    return df, meta
