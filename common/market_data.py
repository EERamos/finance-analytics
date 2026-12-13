#!/usr/bin/env python3
"""Descarga/caché compartida de la ola 5 (yfinance, precios ajustados).

Caché gitignored `data/cache_wave5.csv`. Sin --refresh se reutiliza la
caché si contiene todos los tickers pedidos; si no hay caché ni red,
falla en voz alta (nunca se inventan datos).
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_wave5.csv"
SOURCE = "yfinance (Yahoo Finance), precios ajustados (auto_adjust=True)"


def load(tickers: list[str], refresh: bool = False,
         cache_name: str = "cache_wave5.csv") -> pd.DataFrame:
    cache = ROOT / "data" / cache_name
    if cache.exists() and not refresh:
        df = pd.read_csv(cache, index_col=0, parse_dates=True)
        if all(t in df.columns and df[t].notna().any() for t in tickers):
            return df[tickers]
    import yfinance as yf
    raw = yf.download(tickers, period="max", auto_adjust=True,
                      progress=False, threads=True)
    close = raw["Close"] if "Close" in raw else raw
    if isinstance(close, pd.Series):
        close = close.to_frame(tickers[0])
    close = close.dropna(how="all")
    if close.empty or any(close[t].notna().sum() == 0 for t in tickers):
        raise RuntimeError(f"descarga vacía o incompleta: {tickers}")
    # fusionar con caché previa para no perder tickers de otros scripts
    if cache.exists():
        old = pd.read_csv(cache, index_col=0, parse_dates=True)
        close = close.combine_first(old)
        for t in old.columns:
            if t not in close.columns:
                close[t] = old[t]
    cache.parent.mkdir(exist_ok=True)
    close.sort_index().to_csv(cache)
    return close[tickers]


def write_js(path: Path, var: str, payload: dict) -> None:
    import json
    path.write_text(f"window.{var} = " +
                    json.dumps(payload, ensure_ascii=False) + ";\n")


def write_json(path: Path, payload: dict) -> None:
    import json
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n")
