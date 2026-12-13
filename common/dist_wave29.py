#!/usr/bin/env python3
"""Distribuciones + precio sin ajustar ola 29 (yfinance).

Para UFO/ARKX (espacial; ROKT espacial indexado y QQQ/SPY de
contraste, sin sección previa de espacio: defensa ITA/XAR ya
en CI) y QUAL/SPHQ (calidad large cap MSCI contra S&P 500
Quality; MTUM solo contraste porque MTUM vs QUAL ya mandó en
la XCVII, JQUA en bloque propio, SPY amplio): cierre mensual
sin ajustar y suma mensual de distribuciones por acción, más
último precio y suma de distribuciones de los últimos 365
días (yield de distribución TTM = suma TTM / último precio;
NO es SEC yield). Verificado 2026-12-13: UFO desde
2019-04-11, ARKX desde 2021-03-30 (sin distribuciones),
ROKT desde 2018-10-23, QUAL desde 2013-07-18, SPHQ desde
2005-12-06, MTUM desde 2013-04-18, JQUA desde 2017-11-09,
SPY/QQQ con historia larga, ajustado al 2026-12-11. Caché
gitignored data/cache_wave29_dist.csv y metadatos
data/cache_wave29_dist_meta.csv. Sin red ni caché falla en
voz alta; nunca se inventan datos.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_wave29_dist.csv"
META = ROOT / "data" / "cache_wave29_dist_meta.csv"
TICKERS = ["UFO", "ARKX", "ROKT", "QQQ", "SPY",
           "QUAL", "SPHQ", "MTUM", "JQUA"]


def load_dist29(tickers: list[str], refresh: bool = False):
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
            d = pd.Series(dtype=float,
                          index=pd.DatetimeIndex([]))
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
