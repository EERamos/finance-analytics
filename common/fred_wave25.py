#!/usr/bin/env python3
"""Descarga/caché ola 25: FRED (CSV público sin clave, serie a serie).

Construcción: TTLCONS (gasto total en construcción, SAAR $m),
PRRESCONS (privado residencial), PNRESCONS (privado no
residencial), PRFI (inversión residencial real, trimestral) y
GDPC1 (PIB real) para la cuota residencial del PIB, USCONS
(empleo en construcción), MORTGAGE30US (semanal), HOUST (inicios;
ya mandó en la sección XLII, aquí contraste), INDPRO y USREC.
Comercio electrónico: ECOMPCTSA (cuota del e-commerce en ventas
minoristas, trimestral SA), ECOMSA (ventas e-commerce trimestral
SA), RSAFS (ventas minoristas totales mensuales) y MRTSSM454USS
(minoristas sin tienda, mensual, proxy de alta frecuencia).
Verificado 2026-12-13 serie a serie (ver AUDIT.md ola 25):
ECOMPCT devuelve HTML de error (no existe con ese id en FRED;
la cuota SA es ECOMPCTSA desde 1999-10): no se finge.
Caché gitignored data/cache_fred_wave25.csv. Sin red ni caché
falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave25.csv"
SERIES = ["TTLCONS", "PRRESCONS", "PNRESCONS", "PRFI", "GDPC1",
          "USCONS", "MORTGAGE30US", "USREC", "HOUST", "INDPRO",
          "ECOMPCTSA", "ECOMSA", "RSAFS", "MRTSSM454USS"]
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


def load_fred25(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 25 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
