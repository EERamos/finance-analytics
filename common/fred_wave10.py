#!/usr/bin/env python3
"""Descarga/caché FRED ola 10 (CSV público sin clave, vía curl).

Diarias: curva nominal DGS2/5/10/30, curva real TIPS DFII5/10/30 y
dólar amplio DTWEXBGS. Mensual: CPIAUCSL (IPC). Peticiones separadas
por frecuencia: mezclarlas devuelve ZIP (comprobado olas 8-9).
Caché gitignored data/cache_fred_wave10.csv. Sin red ni caché falla
en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave10.csv"
DAILY = ["DGS2", "DGS5", "DGS10", "DGS30", "DFII5", "DFII10",
         "DFII30", "DTWEXBGS"]
MONTHLY = ["CPIAUCSL"]
ALL = DAILY + MONTHLY
BASE = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="
SOURCE = ("FRED (Federal Reserve Bank of St. Louis) vía fredgraph.csv "
          "(consultado 2026-12-13)")


def _fetch(url: str) -> pd.DataFrame:
    if shutil.which("curl"):
        text = subprocess.run(
            ["curl", "-sL", "--fail", "--max-time", "120", url],
            capture_output=True, text=True, timeout=130,
            check=True).stdout
    else:
        with urllib.request.urlopen(urllib.request.Request(url),
                                    timeout=120) as resp:
            text = resp.read().decode("utf-8")
    return pd.read_csv(io.StringIO(text), index_col=0, parse_dates=True,
                       na_values=["."])


def load_fred10(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(BASE + ",".join(DAILY) + "&cosd=1962-01-01"),
              _fetch(BASE + ",".join(MONTHLY) + "&cosd=1947-01-01")]
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in ALL):
        raise RuntimeError("descarga FRED ola 10 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
