#!/usr/bin/env python3
"""Descarga/caché ola 39: FRED (CSV público sin clave, serie a serie).

Salud PCE detalle nominal ANUAL (miles M, NSA):
DHSPRC1A027NBEA hospitales y DPHYRC1A027NBEA servicios
médicos (physician), DHPNRC1A027NBEA hospital+residencias,
DDENRC1A027NBEA dental y DHLCRC1A027NBEA salud total,
desde 1929 hasta 2025. Pivote declarado: el detalle
trimestral nominal/real/precio no existe en FRED
(DHSP/DPHY/DHPN/DDEN con sufijos RC1Q027SBEA,
RX1Q020SBEA, RG3Q086SBEA y RA3Q086SBEA muertos,
verificados serie a serie 2026-12-13); solo el total
de salud tiene trimestral (CLV). PCE/PCES mensuales
como denominadores (promedio anual declarado).
Equipo detalle nominal trimestral SAAR: A681RC1Q027SBEA
transporte, A680RC1Q027SBEA industrial, Y034RC1Q027SBEA
procesamiento de información, A862RC1Q027SBEA otro y
Y033RC1Q027SBEA equipo total (los cuatro suman el
total), GDP/GDPC1/USREC. Equipo/IP en CLX e IP por
dentro en CLXVIII: aquí dentro del equipo (transporte
contra industrial). Verificadas vivas serie a serie
2026-12-13 (salud anual 2025, equipo 2026-07-01).
Caché gitignored data/cache_fred_wave39.csv. Sin red
ni caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave39.csv"
SERIES = ["DHSPRC1A027NBEA", "DPHYRC1A027NBEA",
          "DHPNRC1A027NBEA", "DDENRC1A027NBEA",
          "DHLCRC1A027NBEA", "PCE", "PCES",
          "A681RC1Q027SBEA", "A680RC1Q027SBEA",
          "Y034RC1Q027SBEA", "A862RC1Q027SBEA",
          "Y033RC1Q027SBEA", "GDP", "GDPC1", "USREC"]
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


def load_fred39(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 39 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
