#!/usr/bin/env python3
"""Descarga/caché ola 42: FRED (CSV público sin clave, serie a serie).

Recreación PCE bienes contra servicios nominal trimestral
SAAR (miles M): DREQRC1Q027SBEA bienes recreativos y
vehículos (duraderos) y DRCARC1Q027SBEA servicios de
recreación, desde 1959 hasta 2026-07-01; PCE/PCEDG/PCES (PCED muerto en FRED, verificado 2026-12-13)
mensuales como denominadores (promedio trimestral
declarado), GDP/GDPC1/USREC. Servicios ya en CLXIII
como cuota del PCE: aquí bienes+servicios = recreación
total calculada y su composición interna.
Estructuras oficina contra alojamiento nominal ANUAL
NSA (miles M): W031RC1A027NBEA oficina (dentro de
comercial y salud W001RC1A027NBEA) y W045RC1A027NBEA
alojamiento (dentro de otras estructuras
W004RC1A027NBEA), B009RC1A027NBEA estructuras total,
desde 1929 hasta 2025. Pivote declarado: el detalle
trimestral no existe en FRED (W031/W045 con sufijo
RC1Q027SBEA muertos, verificados serie a serie
2026-12-13); manufactura/comercial trimestral en
CLXIV y energía/minería en CLXXVI.
Verificadas vivas serie a serie 2026-12-13.
Caché gitignored data/cache_fred_wave42.csv. Sin red
ni caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave42.csv"
SERIES = ["DREQRC1Q027SBEA", "DRCARC1Q027SBEA",
          "PCE", "PCEDG", "PCES", "GDP", "GDPC1", "USREC",
          "W031RC1A027NBEA", "W045RC1A027NBEA",
          "W001RC1A027NBEA", "W004RC1A027NBEA",
          "B009RC1A027NBEA"]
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


def load_fred42(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 42 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
