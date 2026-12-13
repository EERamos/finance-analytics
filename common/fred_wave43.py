#!/usr/bin/env python3
"""Descarga/caché ola 43: FRED (CSV público sin clave, serie a serie).

Finanzas PCE detalle nominal ANUAL NSA (miles M):
DIFSRC1A027NBEA servicios financieros y seguros total,
DINSRC1A027NBEA seguros, DIMPRC1A027NBEA servicios
financieros prestados sin pago (imputados: instituciones
de depósito, sociedades de inversión reguladas y fondos
de pensiones) y DOFIRC1A027NBEA cargos, comisiones y
honorarios financieros, desde 1929 hasta 2025; identidad
total = seguros + imputados + cargos verificada 2025
(542,263 + 576,111 + 530,908 = 1.649,282). Pivote
declarado: el detalle trimestral no existe en FRED
(DINS/DIMP/DOFI con sufijo RC1Q027SBEA muertos,
verificados serie a serie 2026-12-13); solo el total
DIFS trimestral vive (ya en CLV como cuota del PCE).
PCE/PCES mensuales como denominadores (promedio anual
declarado). El subcomponente puro de depósito no se
finge: DIMP es imputado/depositario y otros sin pago.
Estructuras salud contra educación nominal ANUAL NSA
(miles M): W032RC1A027NBEA salud (dentro de comercial
y salud W001RC1A027NBEA) y W044RC1A027NBEA educativa
y vocacional (dentro de otras estructuras
W004RC1A027NBEA), B009RC1A027NBEA estructuras total,
desde 1929 hasta 2025. Detalle trimestral W032/W044
muerto en FRED (verificado serie a serie 2026-12-13);
oficina/alojamiento en CLXXXIV, manufactura/comercial
en CLXIV, energía/minería en CLXXVI.
Verificadas vivas serie a serie 2026-12-13.
Caché gitignored data/cache_fred_wave43.csv. Sin red
ni caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave43.csv"
SERIES = ["DIFSRC1A027NBEA", "DINSRC1A027NBEA",
          "DIMPRC1A027NBEA", "DOFIRC1A027NBEA",
          "PCE", "PCES",
          "W032RC1A027NBEA", "W044RC1A027NBEA",
          "W001RC1A027NBEA", "W004RC1A027NBEA",
          "B009RC1A027NBEA", "USREC"]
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


def load_fred43(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 43 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
