#!/usr/bin/env python3
"""Distribuciones + precio sin ajustar ola 47 (yfinance).

Para EWG/HEZU (Alemania iShares sin cobertura contra
eurozona iShares con euro cubierto; SPY/EZU contraste)
y SPYD/VYM (alto dividendo S&P 500 SPDR contra alto
dividendo Vanguard; SPY/SCHD contraste declarado, VYM
ya titular en CLXXXXVIII/CCII: duplicado declarado, el
par SPYD/VYM es nuevo y SPYD es nuevo). Pivote
verificado 2026-12-13: HEWG (Alemania con euro
cubierto) está muerto en Yahoo (sin historia) y el
fondo se liquidó en agosto de 2024 (dejó de cotizar el
2024-08-12); DBGR y DXGE, las otras alternativas
cubiertas de Alemania, también están muertos en
Yahoo. Por eso el par cubierto pasa a HEZU (eurozona,
no solo Alemania), declarado en script/sitio/README.
Cierre mensual sin ajustar y suma mensual de
distribuciones, último precio y suma 365 días (yield
TTM; NO SEC), todo truncado al corte 2026-12-11.
Verificado vivos 2026-12-13: EWG desde 1996-03-18
(42 distribuciones), HEZU desde 2014-09-23 (27), EZU
desde 2000-07-31 (48), SPYD desde 2015-10-22 (43),
VYM desde 2006-11-16 (80), ajustado al 2026-12-11.
Comisiones netExpenseRatio Yahoo 2026-12-13: EWG
0,49%, HEZU 0,53%, SPYD 0,07%, VYM 0,04% (declaradas
en scripts, no en caché). Caché gitignored
data/cache_wave47_dist.csv y metadatos. Sin red ni
caché falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_wave47_dist.csv"
META = ROOT / "data" / "cache_wave47_dist_meta.csv"
CUTOFF = "2026-12-11"
TICKERS = ["EWG", "HEZU", "SPY", "EZU",
           "SPYD", "VYM", "SCHD"]


def load_dist47(tickers: list[str], refresh: bool = False):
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
