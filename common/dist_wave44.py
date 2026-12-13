#!/usr/bin/env python3
"""Distribuciones + precio sin ajustar ola 44 (yfinance).

Para FXI/MCHI (China large-cap iShares contra MSCI China
iShares; SPY/EEM contraste, EEM ya contraste en CXVII y
FXI solo contraste en CLXXXIX: declarado, MCHI nuevo) y
DGRW/DGRO (calidad y crecimiento de dividendo WisdomTree
contra crecimiento de dividendo iShares; SPY/VIG/SCHD
contraste, DGRO ya titular en CVII contra VIG con SCHD
contraste: declarado, DGRW nuevo). Cierre mensual sin
ajustar y suma mensual de distribuciones, último precio
y suma 365 días (yield TTM; NO SEC), todo truncado al
corte 2026-12-11. Verificado vivos 2026-12-13: FXI desde
2004-10-08 (40 distribuciones), MCHI desde 2011-03-31
(31), DGRW desde 2013-05-22 (162), DGRO desde 2014-06-12
(49), ajustado al 2026-12-11. Comisiones netExpenseRatio
Yahoo 2026-12-13: FXI 0,74%, MCHI 0,59%, DGRW 0,28%,
DGRO 0,08% (declaradas en scripts, no en caché). Caché
gitignored data/cache_wave44_dist.csv y metadatos. Sin
red ni caché falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_wave44_dist.csv"
META = ROOT / "data" / "cache_wave44_dist_meta.csv"
CUTOFF = "2026-12-11"
TICKERS = ["FXI", "MCHI", "SPY", "EEM",
           "DGRW", "DGRO", "VIG", "SCHD"]


def load_dist44(tickers: list[str], refresh: bool = False):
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
