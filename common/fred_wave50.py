#!/usr/bin/env python3
"""Descarga/caché ola 50: FRED (CSV público sin clave, serie a serie).

Seguro neto de salud PCE nominal ANUAL NSA (miles M):
DHINRC1A027NBEA total 1929→2025 (283,828 en 2025);
detalle desde 1959 DMINRC1A027NBEA atención médica y
hospitalización (242,375), DPWCRC1A027NBEA compensación
laboral (workers' compensation, 36,593) y
DIINRC1A027NBEA pérdida de ingresos (4,860), identidad
médica+compensación+pérdida = total verificada 2025
(residuo 0,000). Denominadores DHLCRC1A027NBEA salud
PCE y DINSRC1A027NBEA seguros PCE, PCE/PCES mensuales.
Títulos FRED/BEA verificados serie a serie 2026-12-13.
Pivote verificado: el detalle trimestral DHIN
(RC1Q027SBEA) devuelve HTML de error en FRED; anual
declarado. Salud por dentro ya en CLXXI (hospitales/
médicos, seguro neto dentro del resto) y seguros en
CLXXXVII: aquí dentro del seguro neto de salud.
Estructuras energía contra manufactura trimestral SAAR
nominal (miles M): W003RC1Q027SBEA energía y
comunicaciones (195,1 en 2026-Q3) y C307RC1Q027SBEA
manufactura (167,3), total B009RC1Q027SBEA (975,3) con
W001 comercial, E318 minería y W004 otras como contexto
(los cinco suman el total), 1958→2026-Q3, GDP/GDPC1/
USREC. Energía contra minería ya en CLXXVI,
manufactura/comercial en CLXIV/CCVIII y minería/
manufactura anual en CCXII: el par directo energía/
manufactura trimestral es nuevo, declarado. Caché
gitignored data/cache_fred_wave50.csv. Sin red ni caché
falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave50.csv"
SERIES = ["DHINRC1A027NBEA", "DMINRC1A027NBEA",
          "DPWCRC1A027NBEA", "DIINRC1A027NBEA",
          "DHLCRC1A027NBEA", "DINSRC1A027NBEA",
          "PCE", "PCES",
          "W003RC1Q027SBEA", "C307RC1Q027SBEA",
          "B009RC1Q027SBEA", "W001RC1Q027SBEA",
          "E318RC1Q027SBEA", "W004RC1Q027SBEA",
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


def load_fred50(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 50 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
