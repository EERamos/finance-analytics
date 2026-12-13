#!/usr/bin/env python3
"""Distribuciones + precio sin ajustar ola 48 (yfinance).

Para EWU/FLGB (Reino Unido iShares MSCI contra Reino
Unido Franklin FTSE de baja comisión; SPY/EWUS
contraste) y DIV/VYM (SuperDividend EE. UU. Global X
contra alto dividendo Vanguard; SPY/SCHD contraste
declarado, VYM ya titular en CLXXXXVIII/CCII/CCVI:
duplicado declarado, el par DIV/VYM es nuevo y DIV es
nuevo). Pivote verificado 2026-12-13: HEWU (Reino
Unido con libra cubierta) está muerto en Yahoo (sin
historia) y el fondo se liquidó en 2023 (último día
de cotización 2023-10-30, liquidación hacia
2023-11-02); DBGB, la otra alternativa cubierta del
Reino Unido, también está muerto en Yahoo y se
liquidó en 2019 (último día 2019-04-30). Sin fondo
cubierto vivo, el par pasa a EWU contra FLGB, mismo
país sin cubrir con comisión 0,50% contra 0,09%,
declarado en script/sitio/README, con EWUS
(small-cap Reino Unido) contraste en el común.
Cierre mensual sin ajustar y suma mensual de
distribuciones, último precio y suma 365 días (yield
TTM; NO SEC), todo truncado al corte 2026-12-11.
Verificado vivos 2026-12-13: EWU desde 1996-03-18
(56 distribuciones), FLGB desde 2017-11-06 (18),
EWUS desde 2012-01-26 (28), DIV desde 2013-03-12
(163, mensual), VYM desde 2006-11-16 (80), SCHD
desde 2011-10-20 (61), ajustado al 2026-12-11.
Comisiones netExpenseRatio Yahoo 2026-12-13: EWU
0,50%, FLGB 0,09%, DIV 0,45%, VYM 0,04% (declaradas
en scripts, no en caché). Caché gitignored
data/cache_wave48_dist.csv y metadatos. Sin red ni
caché falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_wave48_dist.csv"
META = ROOT / "data" / "cache_wave48_dist_meta.csv"
CUTOFF = "2026-12-11"
TICKERS = ["EWU", "FLGB", "SPY", "EWUS",
           "DIV", "VYM", "SCHD"]


def load_dist48(tickers: list[str], refresh: bool = False):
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
