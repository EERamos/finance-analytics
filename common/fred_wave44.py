#!/usr/bin/env python3
"""Descarga/caché ola 44: FRED (CSV público sin clave, serie a serie).

Otros servicios PCE detalle nominal ANUAL NSA (miles M):
DOTSRC1A027NBEA otros servicios total, DCOMRC1A027NBEA
comunicación, DTEDRC1A027NBEA servicios de educación y
DPRSRC1A027NBEA servicios profesionales y otros, desde
1929 hasta 2025; el resto (cuidado personal/ropa,
servicios sociales y religiosos, mantenimiento del hogar,
viajes netos al extranjero y demás) es residuo calculado
total − comunicación − educación − profesionales,
declarado, no una serie FRED única. Pivote declarado: el
detalle trimestral se verifica serie a serie; si no existe
en FRED se declara muerto en script/sitio/README.
PCE/PCES mensuales como denominadores (promedio anual
declarado).
Estructuras energía contra comunicación nominal ANUAL NSA
(miles M): W028RC1A027NBEA energía (power) y
C314RC1A027NBEA comunicación, padre W003RC1A027NBEA
energía y comunicaciones (identidad energía +
comunicación = padre), B009RC1A027NBEA estructuras total,
desde 1929 hasta 2025. El padre trimestral ya está en
CLXXVI contra minería; aquí dentro del par, anual.
Detalle trimestral W028/C314 muerto en FRED (verificado
serie a serie 2026-12-13).
Verificadas vivas serie a serie 2026-12-13.
Caché gitignored data/cache_fred_wave44.csv. Sin red
ni caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave44.csv"
SERIES = ["DOTSRC1A027NBEA", "DCOMRC1A027NBEA",
          "DTEDRC1A027NBEA", "DPRSRC1A027NBEA",
          "PCE", "PCES",
          "W028RC1A027NBEA", "C314RC1A027NBEA",
          "W003RC1A027NBEA", "B009RC1A027NBEA", "USREC"]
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


def load_fred44(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 44 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
