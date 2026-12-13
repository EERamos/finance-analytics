#!/usr/bin/env python3
"""Descarga/caché ola 35: FRED (CSV público sin clave, serie a serie).

Detalle trimestral de servicios PCE nominal SAAR (miles M):
DHLCRC1Q027SBEA (salud), DHUTRC1Q027SBEA (vivienda y
suministros), DIFSRC1Q027SBEA (servicios financieros y
seguros), desde 1959; PCE/PCES mensuales como denominadores
(promedio trimestral SAAR declarado). Composición PCE ya en
CLI: aquí dentro de servicios. Inversión nominal trimestral:
PRFI (residencial privada, miles M SAAR), PNFI (no
residencial), GDP nominal, GDPC1/USREC. PNFI/PIB ya en CXXV
y PRFI en CIX (mezclado con GDPC1): aquí ambas nominales
contra GDP, identidad fija = residencial + no residencial.
Pivotes verificados 2026-12-13 serie a serie: los códigos
mensuales DHLCRC1M027SBEA/DHUTRC1M027SBEA y DHSGRC1Q027SBEA
(vivienda sola) devuelven error en FRED, igual que
A011RC1Q027SBEA/A007RC1Q027SBEA: no se fingen; salud/
vivienda van trimestrales y residencial es PRFI nominal.
Caché gitignored data/cache_fred_wave35.csv. Sin red ni caché
falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave35.csv"
SERIES = ["DHLCRC1Q027SBEA", "DHUTRC1Q027SBEA",
          "DIFSRC1Q027SBEA", "PCE", "PCES",
          "PRFI", "PNFI", "GDP", "GDPC1", "USREC"]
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


def load_fred35(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 35 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
