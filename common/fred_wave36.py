#!/usr/bin/env python3
"""Descarga/caché ola 36: FRED (CSV público sin clave, serie a serie).

Detalle trimestral de bienes PCE nominal SAAR (miles M):
DMOTRC1Q027SBEA (vehículos de motor y piezas, duradero) y
DFXARC1Q027SBEA (alimentos y bebidas fuera del hogar, no
duradero), vivos desde 1947 verificados 2026-12-13 serie a
serie; PCE/PCEDG/PCEND mensuales como denominadores
(promedio trimestral SAAR declarado, desde 1959).
Composición PCE ya en CLI y detalle de servicios en CLV:
aquí dentro de bienes. Código mensual de vehículos
DMOTRC1M027SBEA devuelve 404 en FRED y el de alimentos
DFXARC1M027SBEA vive pero no se usa: ambos trimestrales
para comparabilidad (verificado 2026-12-13). Inversión no residencial nominal
trimestral: Y033RC1Q027SBEA (equipo), Y001RC1Q027SBEA
(propiedad intelectual), B009RC1Q027SBEA (estructuras),
PNFI, GDP/GDPC1/USREC desde 1947. Equipo/IP/estructuras
como cuota del PIB ya en CXXV: aquí composición interna
de PNFI y de equipo+IP (pivote declarado, no duplicado).
Caché gitignored data/cache_fred_wave36.csv. Sin red ni
caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave36.csv"
SERIES = ["DMOTRC1Q027SBEA", "DFXARC1Q027SBEA",
          "PCE", "PCEDG", "PCEND",
          "Y033RC1Q027SBEA", "Y001RC1Q027SBEA",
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


def load_fred36(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 36 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
