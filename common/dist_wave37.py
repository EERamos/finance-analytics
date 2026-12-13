#!/usr/bin/env python3
"""Distribuciones + precio sin ajustar ola 37 (yfinance).

Para KRE/IAT (bancos regionales SPDR contra iShares; SPY/XLF
contraste; duplicado comprobado: ninguno aparecía en el
repo; seguros en CLXI, fintech en CLVII) y SDY/DVY
(dividend aristocrats de alto yield contra select dividend;
SPY contraste; VIG/DGRO ya en CVII y SCHD ya usado: pivote
declarado a SDY contra DVY, ninguno titular antes).
Cierre mensual sin ajustar y suma mensual de distribuciones,
último precio y suma 365 días (yield TTM; NO SEC).
Verificado vivos 2026-12-13: KRE desde 2006-06-22 (80
distribuciones), IAT desde 2006-05-05 (83), SDY desde
2005-11-15 (83), DVY desde 2003-11-07 (92), ajustado al
2026-12-11. Comisiones netExpenseRatio Yahoo 2026-12-13:
KRE 0,35%, IAT 0,37%, SDY 0,35%, DVY 0,38% (declaradas en
scripts, no en caché). Caché gitignored
data/cache_wave37_dist.csv y metadatos. Sin red ni caché
falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_wave37_dist.csv"
META = ROOT / "data" / "cache_wave37_dist_meta.csv"
TICKERS = ["KRE", "IAT", "SPY", "XLF", "SDY", "DVY"]


def load_dist37(tickers: list[str], refresh: bool = False):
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
