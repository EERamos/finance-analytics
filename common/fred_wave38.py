#!/usr/bin/env python3
"""Descarga/caché ola 38: FRED (CSV público sin clave, serie a serie).

Comida PCE nominal trimestral SAAR (miles M):
DFSARC1Q027SBEA (servicios de comida y alojamiento,
desde 1959; incluye alojamiento, declarado: la
subserie pura de restaurantes no existe en FRED con
ese código, verificados DFSER/DFSMR/DMEAR muertos
2026-12-13) y DFXARC1Q027SBEA (alimentos y bebidas
para consumo en casa, desde 1947; ya en CLIX como
detalle de bienes, aquí contra servicios); PCE/PCES/
PCEND mensuales como denominadores (promedio
trimestral SAAR declarado). IP detalle nominal
trimestral: B985RC1Q027SBEA (software, desde 1959),
Y006RC1Q027SBEA (I+D, desde 1947), Y001RC1Q027SBEA
(IP total), GDP/GDPC1/USREC. Equipo/IP en CLX y cuotas
del PIB en CXXV: aquí dentro de IP (software vs I+D,
resto originals residuo). Verificadas vivas serie a
serie 2026-12-13 (último 2026-07-01 trimestral).
Caché gitignored data/cache_fred_wave38.csv. Sin red
ni caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave38.csv"
SERIES = ["DFSARC1Q027SBEA", "DFXARC1Q027SBEA",
          "PCE", "PCES", "PCEND",
          "B985RC1Q027SBEA", "Y006RC1Q027SBEA",
          "Y001RC1Q027SBEA", "GDP", "GDPC1", "USREC"]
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


def load_fred38(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 38 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
