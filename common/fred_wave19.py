#!/usr/bin/env python3
"""Descarga/caché ola 19: FRED (CSV público sin clave, serie a serie).

Condiciones financieras semanales Chicago Fed: NFCI (índice, media 0,
positivo = más restrictivo que la media), ANFCI (ajustado por ciclo),
NFCICREDIT/NFCILEVERAGE/NFCIRISK (subíndices crédito/apalancamiento/
riesgo). Phillips salarial: ECIALLCIV trimestral (ECI coste laboral
total civil, índice; en FRED desde 2001), CES0500000003 mensual
(salario medio por hora, desde 2006-03), UNRATE, CPIAUCSL y USREC
(recesión NBER). Verificado 2026-12-13 serie a serie (ver AUDIT.md
ola 19). Caché gitignored data/cache_fred_wave19.csv. Sin red ni
caché falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave19.csv"
SERIES = ["NFCI", "ANFCI", "NFCICREDIT", "NFCILEVERAGE", "NFCIRISK",
          "ECIALLCIV", "CES0500000003", "UNRATE", "CPIAUCSL", "USREC"]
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
    return pd.read_csv(io.StringIO(_curl(BASE + series_id)),
                       index_col=0, parse_dates=True, na_values=["."])


def load_fred19(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 19 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
