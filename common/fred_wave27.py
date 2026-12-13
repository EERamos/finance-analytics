#!/usr/bin/env python3
"""Descarga/caché ola 27: FRED (CSV público sin clave, serie a serie).

Ingreso personal: PI/DSPI (personal/disponible, miles M SAAR
mensual desde 1959), DSPIC96 (real encadenado), W209RC1
(compensación recibida), A576RC1 (salarios), PCTR (transferencias
corrientes recibidas), W055RC1 (impuestos personales), PCEPI,
POPTHM (población, miles, mensual) y USREC. DSPI/DSPIC96 ya
escalaron deuda (LIV), crédito (LXIX), asequibilidad (LXVI) y
ahorro (LXXIV); aquí manda la composición del ingreso y la cuña
fiscal. Patrimonio Z.1 trimestral NSA (millones USD): TNWBSHNO
(patrimonio neto hogares+sin ánimo de lucro, desde 1945),
TFAABSHNO (activos financieros), TABSHNO (activos totales),
OEHRENWBSHNO (equity inmobiliario de propietarios) y HOEREPHRE
(equity como % del inmobiliario), más DSPI/GDP/PCEC96/USREC de
escala y forward. Deuda/morosidad de hogares ya en LIV; aquí
manda el stock de riqueza y el efecto riqueza. Verificado
2026-12-13 serie a serie (ver AUDIT.md ola 27): A067RP1M027SBEA
(real per cápita mensual con ese id) y los BOGZ1FL154090005 /
BOGZ1FL154090005Q / BOGZ1FL154190005Q / BOGZ1FL155035005Q /
BOGZ1FL155035065Q devuelven HTML de error: no se fingen; el real
per cápita se deriva de DSPIC96/POPTHM y se etiqueta derivado.
Caché gitignored data/cache_fred_wave27.csv. Sin red ni caché
falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave27.csv"
SERIES = ["PI", "DSPI", "DSPIC96", "W209RC1", "A576RC1", "PCTR",
          "W055RC1", "PCEPI", "POPTHM", "USREC", "TNWBSHNO",
          "TFAABSHNO", "TABSHNO", "OEHRENWBSHNO", "HOEREPHRE",
          "GDP", "PCEC96"]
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


def load_fred27(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 27 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
