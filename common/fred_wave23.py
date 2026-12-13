#!/usr/bin/env python3
"""Descarga/caché ola 23: FRED (CSV público sin clave, serie a serie).

Pedidos de capital (capex proxy): NEWORDER (pedidos nuevos de
bienes de capital no defensa sin aviones, «core capex orders»),
ANDEVS (envíos del mismo agregado, lo que entra en el PIB) y
DGORDER (pedidos de duraderos totales, contraste con aviones y
defensa), millones USD SA desde 1992-02; INDPRO/USREC de
contraste. Pipeline PPI: PPIACO (todas las commodities, desde
1913), PPIFIS (demanda final, desde 2009-11) y PPIFES (demanda
final sin alimentos ni energía, desde 2010-04), CPIAUCSL/
CPILFESL. DGS10 diario para betas a tipos.
Verificado 2026-12-13 serie a serie (ver AUDIT.md ola 23):
DGORDER ya se usó como proxy en la sección LV y alquiler/OER
(CUSR0000SEHA/SEHC) en la LXVI, así que XCIX manda el core
capex (NEWORDER/ANDEVS) y C pivota al pipeline PPI;
WPUFD49104/WPUFD4 devuelven HTML de error (no existen con ese
id en FRED) y PPIFGS (finished goods) termina en 2015-12: no
se finge ninguno. Caché gitignored data/cache_fred_wave23.csv.
Sin red ni caché falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave23.csv"
SERIES = ["NEWORDER", "ANDEVS", "DGORDER", "INDPRO", "USREC",
          "PPIACO", "PPIFIS", "PPIFES", "CPIAUCSL", "CPILFESL",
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


def load_fred23(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 23 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
