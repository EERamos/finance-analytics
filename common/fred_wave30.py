#!/usr/bin/env python3
"""Descarga/caché ola 30: FRED (CSV público sin clave, serie a serie).

Impuestos estatales/locales trimestral SAAR miles M: W070RC1Q027SBEA
(impuestos corrientes totales), W071RC1Q027SBEA (personales),
W072RC1Q027SBEA (producción e importaciones), B248RC1Q027SBEA
(ventas, desde 1958), B249RC1Q027SBEA (propiedad, desde 1958),
W023RC1Q027SBEA/SLEXPND (ingresos/gasto estatal-local, contraste
CXXIX). Flujos de gobierno ya en CXXIX; aquí manda la composición
fiscal estatal/local. B250RC1Q027SBEA devuelve HTML de error
(verificado 2026-12-13): no se finge; corporativo y otros de
producción son residuos etiquetados. Precios de comercio BEA
(índice encadenado 2017=100): B020RG3Q086SBEA/B253RG3Q086SBEA/
B646RG3Q086SBEA (exportaciones total/bienes/servicios) y
B021RG3Q086SBEA/B255RG3Q086SBEA/B656RG3Q086SBEA (importaciones
total/bienes/servicios). Apertura ya en CXXX y términos BLS
IQ/IR en CIV; aquí bienes contra servicios en precios BEA.
A253RG3Q086SBEA/A255RG3Q086SBEA/D253RG3Q086SBEA/A020RG3Q086SBEA
y B647RG3Q086SBEA (no es importaciones de servicios: no cuadra
con la tabla 4.2.4) no se usan. GDP/GDPC1/USREC. Caché gitignored
data/cache_fred_wave30.csv. Sin red ni caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave30.csv"
SERIES = ["W070RC1Q027SBEA", "W071RC1Q027SBEA", "W072RC1Q027SBEA",
          "B248RC1Q027SBEA", "B249RC1Q027SBEA", "W023RC1Q027SBEA",
          "SLEXPND", "B020RG3Q086SBEA", "B253RG3Q086SBEA",
          "B646RG3Q086SBEA", "B021RG3Q086SBEA", "B255RG3Q086SBEA",
          "B656RG3Q086SBEA", "GDP", "GDPC1", "USREC"]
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


def load_fred30(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 30 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
