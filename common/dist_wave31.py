#!/usr/bin/env python3
"""Distribuciones + precio sin ajustar ola 31 (yfinance).

Para BETZ/PEJ (apuestas deportivas/iGaming contra ocio y
entretenimiento amplio; XLY/QQQ/SPY contraste) y VUG/IVW
(crecimiento large cap CRSP contra S&P 500 Growth; IWF solo
contraste porque crecimiento Russell ya en XXIV, VTV valor
contraste, SPY amplio): cierre mensual sin ajustar y suma
mensual de distribuciones por acción, más último precio y suma
de distribuciones de los últimos 365 días (yield de
distribución TTM = suma TTM / último precio; NO es SEC yield).
Verificado 2026-12-13: BETZ desde 2020-06-04, PEJ desde
2005-06-23, XLY desde 1998-12-22, VUG/VTV desde 2004-01-30,
IVW/IWF desde 2000-05-26, SPY/QQQ historia larga, ajustado al
2026-12-11. LCA no existe en Yahoo (SPAC Landcadia que pasó a
GNOG) y BJK devuelve vacío: no se fingen, pivote a PEJ.
Caché gitignored data/cache_wave31_dist.csv y metadatos
data/cache_wave31_dist_meta.csv. Sin red ni caché falla en voz
alta; nunca se inventan datos.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_wave31_dist.csv"
META = ROOT / "data" / "cache_wave31_dist_meta.csv"
TICKERS = ["BETZ", "PEJ", "XLY", "QQQ", "SPY",
           "VUG", "IVW", "IWF", "VTV"]


def load_dist31(tickers: list[str], refresh: bool = False):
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
