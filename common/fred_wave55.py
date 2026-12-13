#!/usr/bin/env python3
"""Descarga/caché ola 55: FRED (CSV público sin clave, serie a serie).

Electricidad PCE precio contra volumen nominal/índices
ANUAL NSA: DELCRC1A027NBEA electricidad nominal,
DELCRA3A086NBEA índice de cantidad y DELCRG3A086NBEA
índice de precios (2017=100); DDEN dental y DPHY
médicos de contraste, DUTLRC1A027NBEA suministros
del hogar (utilities), PCE/PCES mensuales, 1929→2025,
vivos verificados serie a serie 2026-12-13 (DELC
269,938 en 2025). Hospitales precio/volumen en
CCXIX, médicos en CCXXIII, residencias en CCXXVII y
dental en CCXXXI: aquí electricidad, declarado;
detalle trimestral no usado, anual declarado.
Estructuras educación contra energía nominal ANUAL
NSA: W044RC1A027NBEA educativa y vocacional (dentro
de otras W004RC1A027NBEA) y W028RC1A027NBEA energía
(power, dentro de W003RC1A027NBEA energía y
comunicación), B009RC1A027NBEA total, USREC.
Educación ya fue contra salud (CLXXXVIII), oficina,
manufactura y comercial (CCXXXII); energía contra
comunicación (CLXXXXII), minería y manufactura: el
par educación/energía es nuevo. Caché gitignored
data/cache_fred_wave55.csv. Sin red ni caché falla
en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave55.csv"
SERIES = ["DELCRC1A027NBEA", "DELCRA3A086NBEA",
          "DELCRG3A086NBEA", "DDENRC1A027NBEA",
          "DDENRA3A086NBEA", "DDENRG3A086NBEA",
          "DPHYRC1A027NBEA", "DPHYRA3A086NBEA",
          "DPHYRG3A086NBEA", "DUTLRC1A027NBEA",
          "PCE", "PCES",
          "W044RC1A027NBEA", "W028RC1A027NBEA",
          "W003RC1A027NBEA", "W004RC1A027NBEA",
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


def load_fred55(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 55 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
