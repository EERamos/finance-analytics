#!/usr/bin/env python3
"""Descarga/caché ola 48: FRED (CSV público sin clave, serie a serie).

Comunicación PCE detalle nominal ANUAL NSA (miles M):
DCOMRC1A027NBEA comunicación total 1929→2025
(319,939 en 2025) dentro de otros servicios
DOTSRC1A027NBEA (1.734,046); detalle
DTCSRC1A027NBEA servicios de telecomunicación
(187,533), DPSSRC1A027NBEA servicios postales y de
entrega (15,798) y DINTRC1A027NBEA acceso a internet
(116,608, desde 1987 con 0,000: la BEA lo contabiliza
desde 1987), identidad telecom+postal+internet =
comunicación verificada 2025 (187,533+15,798+116,608
= 319,939). Títulos FRED/BEA verificados serie a
serie 2026-12-13. Pivote verificado: el detalle
trimestral DTCS/DPSS/DINT/DCOM (sufijo RC1Q027SBEA)
devuelve HTML de error en FRED; anual declarado.
Comunicación ya salió como cuota en CLXXXXI: aquí
dentro del rubro. PCE/PCES mensuales como
denominadores (promedio anual declarado).
Estructuras manufactura contra comercial nominal
ANUAL NSA (miles M): C307RC1A027NBEA manufactura
(213,786) y W001RC1A027NBEA comercial y salud
(296,993), total B009RC1A027NBEA (957,385),
1929→2025. Duplicado verificado y declarado: el par
trimestral ya salió en CLXIV desde 1958 (C307/W001
trimestral vivo en FRED, verificado 2026-12-13);
aquí anual desde 1929 para la vista larga completa.
Caché gitignored data/cache_fred_wave48.csv. Sin red
ni caché falla en voz alta.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave48.csv"
SERIES = ["DCOMRC1A027NBEA", "DTCSRC1A027NBEA",
          "DPSSRC1A027NBEA", "DINTRC1A027NBEA",
          "DOTSRC1A027NBEA", "PCE", "PCES",
          "C307RC1A027NBEA", "W001RC1A027NBEA",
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


def load_fred48(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 48 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
