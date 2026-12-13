#!/usr/bin/env python3
"""Distribuciones + precio sin ajustar ola 34 (yfinance).

Para BLOK/BKCH (blockchain Amplify contra Global X; QQQ/SPY
contraste, BITQ cripto-industria vivo desde 2021-05 en bloque
propio sin truncar el común) e IJR/VB (small cap S&P contra
Morningstar/Vanguard; SPY contraste large, IWM Russell 2000
contraste ya en XXIV/XLVII): cierre mensual sin ajustar y suma
mensual de distribuciones por acción, más último precio y
suma de distribuciones de los últimos 365 días (yield de
distribución TTM; NO es SEC yield). Verificado vivos
2026-12-13: BLOK desde 2018-01-25 (8 distribuciones), BKCH
desde 2021-07-14 (9), BITQ desde 2021-05-12 (3), IJR desde
2000-05-26, VB desde 2004-01-30, IWM desde 2000-05-26,
ajustado al 2026-12-11. Comisiones netExpenseRatio Yahoo
verificadas 2026-12-13: BLOK 0,70%, BKCH 0,50%, BITQ 0,85%,
IJR 0,06%, VB 0,03% (declaradas en los scripts, no en caché).
Caché gitignored data/cache_wave34_dist.csv y metadatos
data/cache_wave34_dist_meta.csv. Sin red ni caché falla en
voz alta; nunca se inventan datos.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_wave34_dist.csv"
META = ROOT / "data" / "cache_wave34_dist_meta.csv"
TICKERS = ["BLOK", "BKCH", "BITQ", "QQQ", "SPY",
           "IJR", "VB", "IWM"]


def load_dist34(tickers: list[str], refresh: bool = False):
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
