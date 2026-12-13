#!/usr/bin/env python3
"""Descarga/caché ola 40: FRED (CSV público sin clave, serie a serie).

Vivienda PCE detalle nominal ANUAL (miles M, NSA):
DHSGRC1A027NBEA vivienda, DUTLRC1A027NBEA suministros
del hogar (utilities), DTENRC1A027NBEA alquiler de
inquilino, DOWNRC1A027NBEA alquiler imputado del
propietario, DELCRC1A027NBEA electricidad y
DHUTRC1A027NBEA vivienda+suministros total, desde 1929
hasta 2025. Pivote declarado: el detalle trimestral no
existe en FRED (DHSG/DUTL/DTEN/DOWN/DELC con sufijo
RC1Q027SBEA muertos, verificados serie a serie
2026-12-13); solo el total DHUT tiene trimestral (ya
en CLV). PCE/PCES mensuales como denominadores
(promedio anual declarado).
Estructuras no residenciales nominal trimestral SAAR:
W003RC1Q027SBEA energía y comunicaciones,
E318RC1Q027SBEA exploración minera, pozos y minas,
W004RC1Q027SBEA otras estructuras, W001RC1Q027SBEA
comercial y salud, C307RC1Q027SBEA manufactura,
B009RC1Q027SBEA estructuras total (los cinco
componentes suman el total), GDP/GDPC1/USREC.
Manufactura/comercial ya en CLXIV: aquí energía contra
minería. Verificadas vivas serie a serie 2026-12-13
(vivienda anual 2025, estructuras 2026-07-01).
Caché gitignored data/cache_fred_wave40.csv. Sin red
ni caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave40.csv"
SERIES = ["DHSGRC1A027NBEA", "DUTLRC1A027NBEA",
          "DTENRC1A027NBEA", "DOWNRC1A027NBEA",
          "DELCRC1A027NBEA", "DHUTRC1A027NBEA",
          "PCE", "PCES",
          "W003RC1Q027SBEA", "E318RC1Q027SBEA",
          "W004RC1Q027SBEA", "W001RC1Q027SBEA",
          "C307RC1Q027SBEA", "B009RC1Q027SBEA",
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


def load_fred40(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 40 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
