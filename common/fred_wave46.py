#!/usr/bin/env python3
"""Descarga/caché ola 46: FRED (CSV público sin clave, serie a serie).

PCE servicios sociales y religiosos nominal ANUAL NSA
(miles M): DSOCRC1A027NBEA agregado 1929→2025 dentro de
otros servicios DOTSRC1A027NBEA; detalle trimestral
DSOC muerto en FRED (verificado serie a serie
2026-12-13, devuelve HTML de error): anual declarado.
El reparto religioso contra bienestar NO existe como
serie PCE en FRED (solo el agregado DSOC); el detalle
que sí vive es el NPISH por tipo de organización,
anual 1959→2025: religiosas bruta DREORC1A027NBEA e
ingresos DRELRC1A027NBEA, servicios sociales bruta
DSSGRC1A027NBEA e ingresos DSSRRC1A027NBEA (final =
bruta − ingresos, calculado y declarado; clasificación
distinta de DSOC, no sumable con él). PCE/PCES
mensuales como denominadores (promedio anual
declarado). Estructuras oficina contra salud nominal
ANUAL NSA (miles M): W031RC1A027NBEA oficina y
W032RC1A027NBEA salud, ambas dentro de comercial y
salud W001RC1A027NBEA, total B009RC1A027NBEA,
1929→2025. Detalle trimestral W031/W032 muerto en
FRED (verificado en olas 42/45): anual declarado.
Oficina ya salió contra alojamiento en CLXXXIV y salud
contra educación en CLXXXVIII y contra alojamiento en
CLXXXXVI: el par oficina/salud es nuevo, declarado.
Caché gitignored data/cache_fred_wave46.csv. Sin red
ni caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave46.csv"
SERIES = ["DSOCRC1A027NBEA", "DOTSRC1A027NBEA",
          "DREORC1A027NBEA", "DRELRC1A027NBEA",
          "DSSGRC1A027NBEA", "DSSRRC1A027NBEA",
          "PCE", "PCES",
          "W031RC1A027NBEA", "W032RC1A027NBEA",
          "W001RC1A027NBEA", "B009RC1A027NBEA", "USREC"]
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


def load_fred46(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 46 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
