#!/usr/bin/env python3
"""Descarga/caché ola 41: FRED (CSV público sin clave, serie a serie).

Transporte PCE detalle nominal ANUAL (miles M, NSA):
DMVSRC1A027NBEA servicios de vehículo de motor,
DVMRRC1A027NBEA mantenimiento y reparación,
DOVSRC1A027NBEA otros servicios de vehículo,
DPUBRC1A027NBEA transporte público, DAITRC1A027NBEA
aéreo, DGRDRC1A027NBEA terrestre y DTRSRC1A027NBEA
transporte total, desde 1929 hasta 2025. Pivote
declarado: el detalle trimestral no existe en FRED
(DMVS/DVMR/DOVS/DPUB con sufijo RC1Q027SBEA muertos,
verificados serie a serie 2026-12-13); solo el total
DTRS tiene trimestral (ya en CLXIII). PCE/PCES
mensuales como denominadores (promedio anual
declarado). Agua = público − aéreo − terrestre
(residuo calculado declarado).
IP originals nominal trimestral SAAR: Y020RC1Q027SBEA
originals de entretenimiento/literarios/artísticos
(directo, antes residuo en CLXVIII), B985RC1Q027SBEA
software, Y006RC1Q027SBEA I+D, Y001RC1Q027SBEA IP
total, GDP/GDPC1/USREC. Software/I+D ya en CLXVIII:
aquí originals directo y composición completa.
Verificadas vivas serie a serie 2026-12-13 (transporte
anual 2025, IP trimestral 2026-07-01).
Caché gitignored data/cache_fred_wave41.csv. Sin red
ni caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave41.csv"
SERIES = ["DMVSRC1A027NBEA", "DVMRRC1A027NBEA",
          "DOVSRC1A027NBEA", "DPUBRC1A027NBEA",
          "DAITRC1A027NBEA", "DGRDRC1A027NBEA",
          "DTRSRC1A027NBEA", "PCE", "PCES",
          "Y020RC1Q027SBEA", "B985RC1Q027SBEA",
          "Y006RC1Q027SBEA", "Y001RC1Q027SBEA",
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


def load_fred41(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 41 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
