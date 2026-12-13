#!/usr/bin/env python3
"""Distribuciones + precio sin ajustar ola 40 (yfinance).

Para WOOD/CUT (madera global iShares contra Invesco;
SPY/XLB contraste, XLB materiales ya en la rotación
sectorial XVI; duplicado comprobado: WOOD/CUT no
aparecían en el repo) y SYLD/FYLD (shareholder yield
Cambria EE. UU. contra extranjero; SPY/EFA contraste).
Duplicado/pivote declarado: PKW recompra ya es titular
en la sección XX y TTAC no existe en Yahoo (404, sin
historia, verificado 2026-12-13), así que el par es
SYLD contra FYLD, ninguno titular antes. Cierre
mensual sin ajustar y suma mensual de distribuciones,
último precio y suma 365 días (yield TTM; NO SEC).
Verificado vivos 2026-12-13: WOOD desde 2008-06-25
(34 distribuciones), CUT desde 2007-11-09 (19),
SYLD desde 2013-05-14 (32), FYLD desde 2013-12-03
(45), ajustado al 2026-12-11. Comisiones
netExpenseRatio Yahoo 2026-12-13: WOOD 0,39%,
CUT 0,76%, SYLD 0,59%, FYLD 0,59% (declaradas en
scripts, no en caché). Caché gitignored
data/cache_wave40_dist.csv y metadatos. Sin red ni
caché falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_wave40_dist.csv"
META = ROOT / "data" / "cache_wave40_dist_meta.csv"
TICKERS = ["WOOD", "CUT", "SPY", "XLB", "SYLD", "FYLD", "EFA"]


def load_dist40(tickers: list[str], refresh: bool = False):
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
