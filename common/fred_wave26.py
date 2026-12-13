#!/usr/bin/env python3
"""Descarga/caché ola 26: FRED (CSV público sin clave, serie a serie).

Inventarios y PIB: CBI (cambio en inventarios privados nominal,
miles M SAAR trimestral), CBIC1 (real encadenado), A014RE1Q156NBEA
(contribución al crecimiento real del PIB, pp), GDPC1 (PIB real),
INDPRO, USREC e ISRATIO/BUSINV solo como contraste (el ratio
inventarios/ventas ya mandó en la sección LXXV, ola 18; aquí manda
el flujo y su contribución al PIB). Duraderos: PCEDG/PCE/PCEND/PCES
(nominal SAAR mensual desde 1959), PCEPI (precios PCE), PCEC96 y
PCEDGC96 (real encadenado, desde 2007 en FRED) y DGDSRA3M086SBEA
(índice de precios de duraderos). PCEDG ya se sumó como bienes en
la LXXXIX; aquí manda su cuota del PCE. Verificado 2026-12-13
serie a serie (ver AUDIT.md ola 26): DPCERO3M086SBEA devuelve HTML
de error (no existe con ese id): no se finge.
Caché gitignored data/cache_fred_wave26.csv. Sin red ni caché
falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave26.csv"
SERIES = ["CBI", "CBIC1", "A014RE1Q156NBEA", "GDPC1", "INDPRO",
          "USREC", "ISRATIO", "BUSINV", "PCEDG", "PCE", "PCEND",
          "PCES", "PCEPI", "PCEC96", "PCEDGC96", "DGDSRA3M086SBEA"]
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


def load_fred26(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 26 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
