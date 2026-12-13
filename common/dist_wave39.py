#!/usr/bin/env python3
"""Distribuciones + precio sin ajustar ola 39 (yfinance).

Para REM/MORT (REIT hipotecarios iShares contra VanEck;
SPY/VNQ contraste, VNQ ya titular en XXIX; duplicado
comprobado: REM/MORT no aparecían en el repo, KCE ya
titular en CLXIX: pivote desde gestores de activos) y
COWZ/CALF (cash cows large contra small cap Pacer;
SPY/IJR contraste, IJR ya en CLIV; SPLV en CII, USMV
en CII y SPHQ en CXXXII: pivote declarado desde baja
volatilidad/calidad, ninguno titular antes). Cierre
mensual sin ajustar y suma mensual de distribuciones,
último precio y suma 365 días (yield TTM; NO SEC).
Verificado vivos 2026-12-13: REM desde 2007-05-04
(79 distribuciones), MORT desde 2011-08-17 (60),
COWZ desde 2016-12-22 (39), CALF desde 2017-06-19
(35), ajustado al 2026-12-11. Comisiones
netExpenseRatio Yahoo 2026-12-13: REM 0,48%, MORT
0,43%, COWZ 0,49%, CALF 0,59% (declaradas en scripts,
no en caché). Caché gitignored
data/cache_wave39_dist.csv y metadatos. Sin red ni
caché falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_wave39_dist.csv"
META = ROOT / "data" / "cache_wave39_dist_meta.csv"
TICKERS = ["REM", "MORT", "SPY", "VNQ", "COWZ", "CALF", "IJR"]


def load_dist39(tickers: list[str], refresh: bool = False):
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
