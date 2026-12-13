#!/usr/bin/env python3
"""Descarga/caché ola 53: FRED (CSV público sin clave, serie a serie).

Residencias PCE precio contra volumen nominal/índices
ANUAL NSA: DNRSRC1A027NBEA residencias nominal,
DNRSRA3A086NBEA índice de cantidad y DNRSRG3A086NBEA
índice de precios (2017=100); DHSP hospitales y
DHPN hospitales+residencias de contraste,
DHLCRC1A027NBEA salud PCE, PCE/PCES mensuales,
1929→2025, vivos verificados serie a serie
2026-12-13. Hospitales precio/volumen en CCXIX y
médicos en CCXXIII: aquí residencias, declarado;
detalle trimestral inexistente en FRED. Estructuras
educación contra manufactura nominal ANUAL NSA:
W044RC1A027NBEA educativa y vocacional (dentro de
otras W004RC1A027NBEA) y C307RC1A027NBEA
manufactura, B009RC1A027NBEA total y
W001RC1A027NBEA comercial y salud contexto, USREC.
Educación ya fue contra salud (CLXXXVIII) y oficina
(CLXXXIV); manufactura contra comercial, minería,
energía, alojamiento y salud (CCXXIV): el par
educación/manufactura es nuevo. Caché gitignored
data/cache_fred_wave53.csv. Sin red ni caché falla
en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave53.csv"
SERIES = ["DNRSRC1A027NBEA", "DNRSRA3A086NBEA",
          "DNRSRG3A086NBEA", "DHSPRC1A027NBEA",
          "DHSPRA3A086NBEA", "DHSPRG3A086NBEA",
          "DHPNRC1A027NBEA", "DHPNRA3A086NBEA",
          "DHPNRG3A086NBEA", "DHLCRC1A027NBEA",
          "PCE", "PCES",
          "W044RC1A027NBEA", "C307RC1A027NBEA",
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


def load_fred53(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 53 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
