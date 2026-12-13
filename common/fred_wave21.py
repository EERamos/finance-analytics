#!/usr/bin/env python3
"""Descarga/caché ola 21: FRED (CSV público sin clave, serie a serie).

Ventas minoristas: RSXFS (comercio minorista sin servicios de
alimentación) y componentes MRTSSM441USS (vehículos),
MRTSSM447USS (gasolina), MRTSSM444USS (materiales de construcción)
y MRTSSM722USS (servicios de alimentación), millones USD mensuales
desde 1992; grupo de control = RSXFS − vehículos − gasolina −
materiales (la definición que entra al PIB). Consumo: PCE nominal
y PCEDG/PCEND/PCES (duraderos/no duraderos/servicios, miles de
millones USD SAAR) y PCEPI (índice de precios PCE) desde 1959.
Confianza empresarial: GACDFSA066MSFRBPHI (Filadelfia, actividad
general, difusión, desde 1968) y GACDISA066MSFRBNY (Empire State,
desde 2001) como proxy ejecutivo/manufacturero; BSCICP03USM665S
(OCDE, confianza empresarial) solo como contexto: termina en
2024-01. Verificado 2026-12-13 serie a serie (ver AUDIT.md ola 21):
OPTIMISM, NFIB y SBOI no existen en FRED (devuelven HTML de error),
así que el optimismo NFIB no se finge. INDPRO/PAYEMS/USREC/
UMCSENT/DGS10 de contraste. Caché gitignored
data/cache_fred_wave21.csv. Sin red ni caché falla en voz alta;
nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave21.csv"
SERIES = ["RSXFS", "MRTSSM441USS", "MRTSSM447USS", "MRTSSM444USS",
          "MRTSSM722USS", "PCE", "PCEDG", "PCEND", "PCES", "PCEPI",
          "GACDFSA066MSFRBPHI", "GACDISA066MSFRBNY",
          "BSCICP03USM665S", "INDPRO", "PAYEMS", "USREC", "UMCSENT",
          "DGS10"]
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


def load_fred21(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 21 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
