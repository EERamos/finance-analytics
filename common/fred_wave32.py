#!/usr/bin/env python3
"""Descarga/caché ola 32: FRED (CSV público sin clave, serie a serie).

Gasto federal por función (trimestral SAAR miles M): FGEXPND
(gasto corriente federal total), FDEFX (defensa consumo+
inversión; A824RC1Q027SBEA consumo defensa nominal NO existe
en FRED, HTML de error verificado 2026-12-13, no se finge),
W823RC1Q027SBEA (Seguridad Social), W824RC1Q027SBEA
(Medicare), W729RC1Q027SBEA (Medicaid, compartido federal/
estatal: salud = Medicare+Medicaid es cota alta del nivel
federal, declarado), A091RC1Q027SBEA (intereses),
B087RC1Q027SBEA (beneficios sociales federales a personas),
W014RC1Q027SBEA (transferencias corrientes federales).
Flujos ya en CXXIX e impuestos en CXXXIX; aquí composición
por función, proxies declarados que no suman 100.
Contribuciones al crecimiento real (pp SAAR): A019RY2Q224SBEA
(exportaciones netas), A020RY2Q224SBEA (exportaciones),
A021RY2Q224SBEA (importaciones, signo BEA), A191RL1Q225SBEA
(PIB real %), DPCERY2Q224SBEA (consumo), A006RY2Q224SBEA
(inversión), A822RY2Q224SBEA (gobierno). B253RY/B646RY/
B255RY/B656RY (bienes/servicios) NO existen con ese código
(HTML de error verificado): no se fingen, solo total.
Apertura ya en CXXX, precios CXXXV, volúmenes CXL.
GDP/GDPC1/USREC. Caché gitignored data/cache_fred_wave32.csv.
Sin red ni caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave32.csv"
SERIES = ["FGEXPND", "FDEFX", "W823RC1Q027SBEA",
          "W824RC1Q027SBEA", "W729RC1Q027SBEA",
          "A091RC1Q027SBEA", "B087RC1Q027SBEA",
          "W014RC1Q027SBEA", "A019RY2Q224SBEA",
          "A020RY2Q224SBEA", "A021RY2Q224SBEA",
          "A191RL1Q225SBEA", "DPCERY2Q224SBEA",
          "A006RY2Q224SBEA", "A822RY2Q224SBEA",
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


def load_fred32(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 32 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
