#!/usr/bin/env python3
"""Distribuciones + precio sin ajustar ola 32 (yfinance).

Para NERD/HERO (videojuegos/esports Roundhill contra Global X;
ESPO VanEck contraste, QQQ/SPY amplio) y VTI/ITOT (mercado
total EE. UU. Vanguard contra iShares; SPY contraste, SCHB
bloque propio sin truncar el común): cierre mensual sin
ajustar y suma mensual de distribuciones por acción, más
último precio y suma de distribuciones de los últimos 365
días (yield de distribución TTM; NO es SEC yield).
Verificado 2026-12-13: NERD desde 2019-06-04 (7
distribuciones), HERO desde 2019-10-31 (14), ESPO desde
2018-10-17 (8), VTI desde 2001-06-15, ITOT desde
2004-01-23, SCHB desde 2009-11-03, SPY/QQQ historia larga,
ajustado al 2026-12-11. Comisiones netExpenseRatio Yahoo
verificadas 2026-12-13: NERD 0,50%, HERO 0,50%, ESPO 0,55%,
VTI 0,03%, ITOT 0,03% (declaradas en los scripts, no en
caché). Caché gitignored data/cache_wave32_dist.csv y
metadatos data/cache_wave32_dist_meta.csv. Sin red ni caché
falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_wave32_dist.csv"
META = ROOT / "data" / "cache_wave32_dist_meta.csv"
TICKERS = ["NERD", "HERO", "ESPO", "QQQ", "SPY",
           "VTI", "ITOT", "SCHB"]


def load_dist32(tickers: list[str], refresh: bool = False):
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
