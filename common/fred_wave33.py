#!/usr/bin/env python3
"""Descarga/caché ola 33: FRED (CSV público sin clave, serie a serie).

Gasto estatal/local por función (trimestral SAAR miles M):
SLEXPND (gasto corriente estatal/local total), A991RC1Q027SBEA
(consumo estatal/local: servicios públicos, sobre todo nómina),
B109RC1Q027SBEA (beneficios sociales a personas),
W729RC1Q027SBEA (Medicaid, dentro de beneficios; financiado
en parte con transferencias federales), B111RC1Q027SBEA
(intereses), B251RC1Q027SBEA (compensación de empleados del
gobierno general estatal/local, dentro del consumo). Flujos
de gobierno ya en CXXIX, impuestos E/L en CXXXIV y gasto
federal por función en CXLIII; aquí la composición E/L.
B110RC1Q027SBEA devuelve HTML de error (verificado
2026-12-13): no se finge; el residuo consumo+beneficios+
intereses contra total (subsidios) se declara calculado.
Contribuciones domésticas al crecimiento real (pp SAAR):
DPCERY2Q224SBEA (consumo C), A006RY2Q224SBEA (inversión I),
A822RY2Q224SBEA (gobierno G), A019RY2Q224SBEA (exportaciones
netas, ya en CXLIV como contraste de identidad),
A191RL1Q225SBEA (PIB real %). GDP/GDPC1/USREC. Caché
gitignored data/cache_fred_wave33.csv. Sin red ni caché
falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave33.csv"
SERIES = ["SLEXPND", "A991RC1Q027SBEA", "B109RC1Q027SBEA",
          "W729RC1Q027SBEA", "B111RC1Q027SBEA",
          "B251RC1Q027SBEA", "DPCERY2Q224SBEA",
          "A006RY2Q224SBEA", "A822RY2Q224SBEA",
          "A019RY2Q224SBEA", "A191RL1Q225SBEA",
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


def load_fred33(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 33 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
