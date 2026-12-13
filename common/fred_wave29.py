#!/usr/bin/env python3
"""Descarga/caché ola 29: FRED (CSV público sin clave, serie a serie).

Gobierno trimestral SAAR miles M desde 1947: FGRECPT (ingresos
corrientes federales), FGEXPND (gasto corriente federal),
W006RC1Q027SBEA (ingresos fiscales corrientes federales),
W023RC1Q027SBEA (ingresos corrientes estatales/locales),
SLEXPND (gasto corriente estatal/local), GCE/FGCE/SLCE
(consumo público total/federal/estatal-local) y
FYFRGDA188S/FYONGDA188S (ingresos/outlays federales % PIB,
año fiscal, contraste). Deuda/déficit ya mandaron en la LIX
(ola 15); aquí mandan los flujos brutos como cuota del PIB,
federal contra estatal/local. Comercio: EXPGS/IMPGS/NETEXP
(bienes+servicios), A253RC1Q027SBEA/A255RC1Q027SBEA (bienes;
servicios = residuo etiquetado), EXPGSC1/IMPGSC1 (real
encadenado), GDP/GDPC1/USREC. Balanza ya en LX y términos en
CIV; aquí manda la apertura bruta (X+M)/PIB. Verificado
2026-12-13 serie a serie: SLRECPT, W068RC1Q027SBEA,
A823RC1Q027SBEA, W021RC1Q027SBEA y W019RC1Q027SBEA devuelven
HTML de error (no existen con ese id): no se fingen; estatal/
local usa W023RC1Q027SBEA/SLEXPND. Caché gitignored
data/cache_fred_wave29.csv. Sin red ni caché falla en voz
alta; nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave29.csv"
SERIES = ["FGRECPT", "FGEXPND", "W006RC1Q027SBEA",
          "W023RC1Q027SBEA", "SLEXPND", "GCE", "FGCE", "SLCE",
          "FYFRGDA188S", "FYONGDA188S", "EXPGS", "IMPGS",
          "NETEXP", "A253RC1Q027SBEA", "A255RC1Q027SBEA",
          "EXPGSC1", "IMPGSC1", "GDP", "GDPC1", "USREC"]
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


def load_fred29(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 29 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
