#!/usr/bin/env python3
"""Descarga/caché ola 51: FRED (CSV público sin clave, serie a serie).

Hospitales PCE precio contra volumen nominal/índices
ANUAL NSA: DHSPRC1A027NBEA hospitales nominal
(1.612,004 miles M en 2025), DHSPRA3A086NBEA índice de
cantidad (125,800, 2017=100) y DHSPRG3A086NBEA índice de
precios (125,297); DHPNRC1A027NBEA hospitales+residencias
nominal (1.879,430) con DHPNRA3A086NBEA/DHPNRG3A086NBEA,
DPHYRC1A027NBEA médicos nominal con
DPHYRA3A086NBEA/DPHYRG3A086NBEA y DHLCRC1A027NBEA salud
PCE, PCE/PCES mensuales, 1929→2025, vivos verificados
serie a serie 2026-12-13. Hospitales contra médicos
nominal ya en CLXXI: aquí la descomposición precio/
volumen, declarada; el detalle trimestral sigue sin
existir en FRED (CLXXI). Estructuras alojamiento contra
manufactura nominal ANUAL NSA: W045RC1A027NBEA
alojamiento (dentro de otras W004RC1A027NBEA) y
C307RC1A027NBEA manufactura, B009RC1A027NBEA total y
W001RC1A027NBEA comercial y salud contexto, USREC.
Pivote verificado: comercial contra manufactura ya salió
en CLXIV (trimestral) y CCVIII (anual), así que el par
es alojamiento contra manufactura anual; alojamiento ya
fue contra oficina (CLXXXIV) y contra salud
(CLXXXXVI), manufactura contra energía (CCXVI),
minería (CCXII) y comercial: el par directo es nuevo.
Detalle trimestral de alojamiento inexistente en FRED
(CLXXXXVI). Caché gitignored data/cache_fred_wave51.csv.
Sin red ni caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave51.csv"
SERIES = ["DHSPRC1A027NBEA", "DHSPRA3A086NBEA",
          "DHSPRG3A086NBEA", "DHPNRC1A027NBEA",
          "DHPNRA3A086NBEA", "DHPNRG3A086NBEA",
          "DPHYRC1A027NBEA", "DPHYRA3A086NBEA",
          "DPHYRG3A086NBEA", "DHLCRC1A027NBEA",
          "PCE", "PCES",
          "W045RC1A027NBEA", "C307RC1A027NBEA",
          "B009RC1A027NBEA", "W004RC1A027NBEA",
          "W001RC1A027NBEA", "USREC"]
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


def load_fred51(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 51 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
