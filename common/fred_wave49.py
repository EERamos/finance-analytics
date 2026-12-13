#!/usr/bin/env python3
"""Descarga/caché ola 49: FRED (CSV público sin clave, serie a serie).

Educación PCE detalle nominal ANUAL NSA (miles M):
DTEDRC1A027NBEA educación total 1929→2025 (363,845
en 2025) dentro de otros servicios DOTSRC1A027NBEA
(1.734,046); detalle DHEDRC1A027NBEA educación
superior (209,494), DNEHRC1A027NBEA guardería,
primaria y secundaria (66,455) y DVEDRC1A027NBEA
escuelas comerciales y vocacionales (87,895),
identidad superior+guardería/primaria/secundaria+
vocacional = educación verificada 2025 (residuo
0,001 por redondeo). Títulos FRED/BEA verificados
serie a serie 2026-12-13. Pivote verificado: el
detalle trimestral DTED/DHED (sufijo RC1Q027SBEA)
devuelve HTML de error en FRED; anual declarado.
Educación ya salió como cuota en CLXXXXI: aquí
dentro del rubro. PCE/PCES mensuales como
denominadores (promedio anual declarado).
Estructuras minería contra manufactura nominal
ANUAL NSA (miles M): E318RC1A027NBEA exploración
minera, pozos y minas (94,774) y C307RC1A027NBEA
manufactura (213,786), total B009RC1A027NBEA
(957,385), 1929→2025. Minería ya fue contra energía
trimestral en CLXXVI y manufactura contra comercial
en CLXIV/CCVIII: el par minería/manufactura anual es
nuevo, declarado. Caché gitignored
data/cache_fred_wave49.csv. Sin red ni caché falla
en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave49.csv"
SERIES = ["DTEDRC1A027NBEA", "DHEDRC1A027NBEA",
          "DNEHRC1A027NBEA", "DVEDRC1A027NBEA",
          "DOTSRC1A027NBEA", "PCE", "PCES",
          "E318RC1A027NBEA", "C307RC1A027NBEA",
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


def load_fred49(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 49 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
