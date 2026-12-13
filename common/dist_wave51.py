#!/usr/bin/env python3
"""Distribuciones + precio sin ajustar ola 51 (yfinance).

Para EWT/FLTW (Taiwán iShares MSCI contra Taiwán
Franklin FTSE, mismo país sin cubrir, SPY contraste) y
RDVY/VYM (dividendo creciente First Trust Rising
Dividend Achievers contra alto dividendo Vanguard;
SPY/SCHD contraste declarado, VYM ya titular en
CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII: duplicado
declarado, el par RDVY/VYM es nuevo y RDVY es nuevo).
Verificado vivos 2026-12-13: EWT desde 2000-06-23
(24 distribuciones), FLTW desde 2017-12-18 (16), RDVY
desde 2014-01-07 (51), VYM desde 2006-11-16 (80), SCHD
desde 2011-10-20 (61), EWJ desde 1996-03-18 (50,
contraste regional, titular en CCI), ajustado al 2026-12-11.
Comisiones netExpenseRatio Yahoo 2026-12-13: EWT
0,59%, FLTW 0,19%, RDVY 0,47%, VYM 0,04% (declaradas
en scripts, no en caché). Cierre mensual sin ajustar y
suma mensual de distribuciones, último precio y suma
365 días (yield TTM; NO SEC), todo truncado al corte
2026-12-11. Caché gitignored data/cache_wave51_dist.csv
y metadatos. Sin red ni caché falla en voz alta; nunca
se inventan datos.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_wave51_dist.csv"
META = ROOT / "data" / "cache_wave51_dist_meta.csv"
CUTOFF = "2026-12-11"
TICKERS = ["EWT", "FLTW", "SPY", "EWJ",
           "RDVY", "VYM", "SCHD"]


def load_dist51(tickers: list[str], refresh: bool = False):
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
        if hist is None or hist.empty:
            raise RuntimeError(f"sin historia: {t}")
        close = hist["Close"].copy()
        close.index = pd.to_datetime(close.index).tz_localize(None)
        close = close[close.index <= CUTOFF]
        if div is None or len(div) == 0:
            d = pd.Series(dtype=float, index=pd.DatetimeIndex([]))
        else:
            d = div.copy()
            d.index = pd.to_datetime(d.index).tz_localize(None)
            d = d[d.index <= CUTOFF]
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
