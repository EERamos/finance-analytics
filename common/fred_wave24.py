#!/usr/bin/env python3
"""Descarga/caché ola 24: FRED (CSV público sin clave, serie a serie).

Términos de intercambio: IQ (índice de precios de exportación,
BLS) e IR (precios de importación; IR ya se usó en la sección LX
para pass-through al IPC, aquí manda el cociente IQ/IR), balanza
BOPGSTB, dólar amplio DTWEXBGS, CPIAUCSL y USREC. Autos:
TOTALSA (ventas totales de vehículos, SAAR millones), ALTSALES
(ligeros), IPG3361T3S (producción industrial de vehículos de
motor y partes), UMCSENT (sentimiento Michigan, contraste con el
consumidor), MRTSSM441USS (ventas de concesionarios, nominal),
CUSR0000SETA01/02 (IPC vehículos nuevos/usados) e INDPRO.
Verificado 2026-12-13 serie a serie (ver AUDIT.md ola 24):
EIUIQ/IRFUEL/MVPT devuelven HTML de error (no existen con ese id
en FRED): no se finge ninguno. Oct-2025 falta en IQ/IR y varias
series (hueco de publicación): el interanual válido de términos
llega a 2026-09.
Caché gitignored data/cache_fred_wave24.csv. Sin red ni caché
falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave24.csv"
SERIES = ["IQ", "IR", "BOPGSTB", "DTWEXBGS", "CPIAUCSL", "USREC",
          "TOTALSA", "ALTSALES", "IPG3361T3S", "UMCSENT",
          "MRTSSM441USS", "CUSR0000SETA01", "CUSR0000SETA02",
          "INDPRO"]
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


def load_fred24(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 24 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
