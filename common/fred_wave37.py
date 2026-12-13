#!/usr/bin/env python3
"""Descarga/caché ola 37: FRED (CSV público sin clave, serie a serie).

Detalle trimestral de servicios PCE nominal SAAR (miles M):
DRCARC1Q027SBEA (recreación) y DTRSRC1Q027SBEA (transporte),
vivos desde 1959 verificados 2026-12-13 serie a serie;
PCE/PCES mensuales como denominadores (promedio trimestral
SAAR declarado). Salud/vivienda/financieros ya en CLV y
composición PCE en CLI: aquí recreación/transporte.
Estructuras no residenciales nominal trimestral:
C307RC1Q027SBEA (manufactura, desde 1958),
W001RC1Q027SBEA (comercial y salud), B009RC1Q027SBEA
(estructuras total), PNFI, GDP/GDPC1/USREC. Equipo/IP en
CLX y cuotas del PIB en CXXV: aquí dentro de estructuras
(manufactura vs comercial, resto residuo). Caché
gitignored data/cache_fred_wave37.csv. Sin red ni caché
falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave37.csv"
SERIES = ["DRCARC1Q027SBEA", "DTRSRC1Q027SBEA",
          "PCE", "PCES",
          "C307RC1Q027SBEA", "W001RC1Q027SBEA",
          "B009RC1Q027SBEA", "PNFI", "GDP", "GDPC1", "USREC"]
BASE = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="
SOURCE = ("FRED (Federal Reserve Bank of St. Louis) vía fredgraph.csv, "
          "serie a serie (consultado 2026-12-13)")


def _curl(url: str) -> str:
    if shutil.which("curl"):
        return subprocess.run(
            ["curl", "-sL", "--fail", "--max-time", "120", url],
            capture_output=True, timeout=130, check=True).stdout.decode()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read().decode()


def _fetch(series_id: str) -> pd.DataFrame:
    df = pd.read_csv(io.StringIO(_curl(BASE + series_id)),
                     index_col=0, parse_dates=True, na_values=["."])
    if series_id not in df.columns:
        raise RuntimeError(f"FRED sin serie {series_id}")
    return df


def load_fred37(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 37 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
