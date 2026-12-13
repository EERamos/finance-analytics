#!/usr/bin/env python3
"""Descarga/caché ola 45: FRED (CSV público sin clave, serie a serie).

PCE sin fines de lucro (NPISH) nominal ANUAL NSA (miles M):
DNPIRC1A027NBEA consumo final NPISH 1929→2025,
DNPERC1A027NBEA producción bruta de instituciones sin
fines de lucro y DNPSRC1A027NBEA ingresos por ventas de
bienes y servicios, detalle anual 1959→2025 (identidad
bruta − ingresos = final). Verificado serie a serie
2026-12-13: el detalle trimestral SÍ existe en FRED
(DNPIRC/DNPERC/DNPSRC sufijo RC1Q027SBEA, 1959→2026T3);
se usa el anual para la identidad y la cuota larga, y se
declara, no se afirma que falte el trimestral. PCE/PCES
mensuales como denominadores (promedio anual declarado).
Estructuras alojamiento contra salud nominal ANUAL NSA
(miles M): W045RC1A027NBEA alojamiento (dentro de otras
estructuras W004RC1A027NBEA) y W032RC1A027NBEA salud
(dentro de comercial y salud W001RC1A027NBEA),
B009RC1A027NBEA estructuras total, 1929→2025. Detalle
trimestral W045/W032 muerto en FRED (verificado serie a
serie 2026-12-13): anual declarado. Alojamiento ya salió
contra oficina en CLXXXIV y salud contra educación en
CLXXXVIII: el par alojamiento/salud es nuevo, declarado.
Caché gitignored data/cache_fred_wave45.csv. Sin red
ni caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave45.csv"
SERIES = ["DNPIRC1A027NBEA", "DNPERC1A027NBEA",
          "DNPSRC1A027NBEA", "DNPIRC1Q027SBEA",
          "PCE", "PCES",
          "W045RC1A027NBEA", "W032RC1A027NBEA",
          "W004RC1A027NBEA", "W001RC1A027NBEA",
          "B009RC1A027NBEA", "USREC"]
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


def load_fred45(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 45 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
