#!/usr/bin/env python3
"""Descarga/caché ola 22: FRED (CSV público sin clave, serie a serie).

Rotación laboral JOLTS: JTSHIL/JTSLDL (contrataciones y despidos,
miles de personas) y JTSHIR/JTSLDR/JTSJOL/JTSQUR (tasas de
contratación, despido y renuncias y nivel de vacantes), mensuales
desde 2000-12; UNRATE/PAYEMS/USREC de contraste. Amplitud de
inflación: CPIAUCSL/CPILFESL y ocho componentes del IPC
(CPIFABSL alimentos y bebidas, CPIENGSL energía, CPIHOSSL vivienda,
CPIMEDSL medicina, CPITRNSL transporte, CPIAPPSL vestido,
CPIRECSL recreación y CPIEDUSL educación/comunicación, estos dos
desde 1993) más PCETRIM12M159SFRBDAL (PCE trimmed mean Dallas Fed),
MEDCPIM158SFRBCLE (IPC mediano Cleveland Fed),
CORESTICKM159SFRBATL (IPC sticky Atlanta Fed) y PCEPILFE.
Verificado 2026-12-13 serie a serie (ver AUDIT.md ola 22):
CPICOMSL no existe en FRED (devuelve HTML de error), así que el
componente de comunicación no se finge; los ocho componentes se
solapan (energía vive dentro de transporte/vivienda) y la amplitud
es un proxy sin ponderar, declarado. DGS10 para betas a tipos.
Caché gitignored data/cache_fred_wave22.csv. Sin red ni caché falla
en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave22.csv"
SERIES = ["JTSHIL", "JTSLDL", "JTSHIR", "JTSLDR", "JTSJOL", "JTSQUR",
          "UNRATE", "PAYEMS", "USREC", "CPIAUCSL", "CPILFESL",
          "CPIFABSL", "CPIENGSL", "CPIHOSSL", "CPIMEDSL", "CPITRNSL",
          "CPIAPPSL", "CPIRECSL", "CPIEDUSL",
          "PCETRIM12M159SFRBDAL", "MEDCPIM158SFRBCLE",
          "CORESTICKM159SFRBATL", "PCEPILFE", "DGS10"]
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


def load_fred22(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 22 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
