#!/usr/bin/env python3
"""Descarga/caché ola 47: FRED (CSV público sin clave, serie a serie).

PCE profesional y otros nominal ANUAL NSA (miles M):
DPRSRC1A027NBEA total 1929→2025 dentro de otros
servicios DOTSRC1A027NBEA; detalle DGALRC1A027NBEA
servicios legales y DPRORC1A027NBEA contabilidad y
otros servicios empresariales, ambos 1959→2025
(verificados vivos serie a serie 2026-12-13; títulos
FRED/BEA). El resto (total − legal − contabilidad) es
residuo calculado y declarado, no una serie FRED.
Pivote verificado 2026-12-13: el detalle trimestral
DGAL/DPRO/DPRS (sufijo RC1Q027SBEA) devuelve HTML de
error en FRED: anual declarado. PCE/PCES mensuales
como denominadores (promedio anual declarado).
Estructuras comercial y salud contra otras nominal
ANUAL NSA (miles M): W001RC1A027NBEA comercial y salud
y W004RC1A027NBEA otras estructuras, total
B009RC1A027NBEA, 1929→2025. El par trimestral de los
padres sí vive en FRED desde 1958 (contexto en
CLXXVI); aquí anual desde 1929 para el par completo,
declarado. Comercial ya salió como contexto en
CLXIV/CLXXVI y otras como padre de alojamiento/
educación en CLXXXIV/CLXXXVIII: el par directo
comercial/otras es nuevo. Caché gitignored
data/cache_fred_wave47.csv. Sin red ni caché falla en
voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave47.csv"
SERIES = ["DPRSRC1A027NBEA", "DGALRC1A027NBEA",
          "DPRORC1A027NBEA", "DOTSRC1A027NBEA",
          "PCE", "PCES",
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


def load_fred47(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 47 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
