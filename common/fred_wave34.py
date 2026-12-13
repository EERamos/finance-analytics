#!/usr/bin/env python3
"""Descarga/caché ola 34: FRED (CSV público sin clave, serie a serie).

Composición del PCE nominal mensual SAAR (miles M): PCE (total),
PCEDG (bienes duraderos), PCEND (no duraderos), PCES (servicios),
desde 1959. Duraderos solos ya en CXV y ventas/control en
LXXXIX; aquí las tres cuotas que suman el consumo.
Contribuciones a la inversión (pp SAAR trimestral BEA):
A007RY2Q224SBEA (inversión fija), A008RY2Q224SBEA (no
residencial), A009RY2Q224SBEA (estructuras no residenciales),
A011RY2Q224SBEA (residencial), A014RY2Q224SBEA (cambio de
inventarios privados), A015RY2Q224SBEA (inventarios no
agrícolas, dentro del anterior), A006RY2Q224SBEA (inversión
total I, identidad fija+inventarios), A191RL1Q225SBEA (PIB
real %). GDPC1/USREC. Inventarios/PIB ya en CXIV y doméstico
C/I/G en CXLVIII; aquí el detalle dentro de I.
Pivotes verificados 2026-12-13 serie a serie: A010RY2Q224SBEA
(equipo) muere en 2013-01 y A012/A013RY2Q224SBEA devuelven
error: no se fingen; equipo+propiedad intelectual se declara
residuo calculado no residencial menos estructuras.
Caché gitignored data/cache_fred_wave34.csv. Sin red ni caché
falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave34.csv"
SERIES = ["PCE", "PCEDG", "PCEND", "PCES",
          "A007RY2Q224SBEA", "A008RY2Q224SBEA",
          "A009RY2Q224SBEA", "A011RY2Q224SBEA",
          "A014RY2Q224SBEA", "A015RY2Q224SBEA",
          "A006RY2Q224SBEA", "A191RL1Q225SBEA",
          "GDPC1", "USREC"]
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


def load_fred34(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 34 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
