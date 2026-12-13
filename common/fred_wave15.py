#!/usr/bin/env python3
"""Descarga/caché ola 15: FRED (CSV público sin clave, serie a serie).

Fiscal: FYFSGDA188S (superávit/déficit federal % PIB, anual),
GFDEGDQ188S (deuda federal total % PIB, trimestral), FYFRGDA188S
(ingresos federales % PIB, anual) y A091RC1Q027SBEA (pagos de
intereses federales, trimestral SAAR, miles de millones USD) con
FGRECPT (ingresos corrientes federales, trimestral SAAR) para el
proxy intereses/ingresos. Comercio: BOPGSTB (balanza de bienes y
servicios, mensual, millones USD), BOPTEXP/BOPTIMP (exportaciones/
importaciones), IR (índice de precios de importación), CPIAUCSL
(IPC) y GDP (PIB nominal trimestral SAAR). Correlación bono-acción
reutiliza CPIAUCSL. Verificado 2026-12-13 serie a serie (ver
AUDIT.md ola 15); el CSV multi-serie agota el timeout (olas 11-14):
una petición por serie. Caché gitignored data/cache_fred_wave15.csv.
Sin red ni caché falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave15.csv"
SERIES = ["FYFSGDA188S", "GFDEGDQ188S", "FYFRGDA188S",
          "A091RC1Q027SBEA", "FGRECPT", "BOPGSTB", "BOPTEXP",
          "BOPTIMP", "IR", "CPIAUCSL", "GDP"]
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


def load_fred15(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 15 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
