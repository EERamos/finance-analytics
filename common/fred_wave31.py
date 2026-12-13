#!/usr/bin/env python3
"""Descarga/caché ola 31: FRED (CSV público sin clave, serie a serie).

Impuestos federales trimestral SAAR miles M: W006RC1Q027SBEA
(impuestos corrientes totales), A074RC1Q027SBEA (personales),
W007RC1Q027SBEA (producción e importaciones), B234RC1Q027SBEA
(excise, desde 1959), B235RC1Q027SBEA (aduanas, desde 1959),
B075RC1Q027SBEA (corporativo), W008RC1Q027SBEA (resto del mundo,
desde 1959), W780RC1Q027SBEA (contribuciones seguridad social),
FGRECPT (ingresos corrientes totales). Flujos de gobierno ya en
CXXIX e impuestos E/L en CXXXIV; aquí manda la composición
federal. Identidad verificada 2026-12-13 serie a serie:
personales+producción+corporativo+resto = total (3839,72);
excise+aduanas deja residuo pequeño de producción etiquetado.
Volúmenes de comercio BEA (índice cantidad encadenado
2017=100, media 2017=100 verificada): B020RA3Q086SBEA/
B253RA3Q086SBEA/B646RA3Q086SBEA (exportaciones total/bienes/
servicios) y B021RA3Q086SBEA/B255RA3Q086SBEA/B656RA3Q086SBEA
(importaciones total/bienes/servicios). Apertura ya en CXXX y
precios en CXXXV; aquí volúmenes reales bienes contra
servicios. GDP/GDPC1/USREC. Caché gitignored
data/cache_fred_wave31.csv. Sin red ni caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave31.csv"
SERIES = ["W006RC1Q027SBEA", "A074RC1Q027SBEA", "W007RC1Q027SBEA",
          "B234RC1Q027SBEA", "B235RC1Q027SBEA", "B075RC1Q027SBEA",
          "W008RC1Q027SBEA", "W780RC1Q027SBEA", "FGRECPT",
          "B020RA3Q086SBEA", "B253RA3Q086SBEA", "B646RA3Q086SBEA",
          "B021RA3Q086SBEA", "B255RA3Q086SBEA", "B656RA3Q086SBEA",
          "GDP", "GDPC1", "USREC"]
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


def load_fred31(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 31 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
