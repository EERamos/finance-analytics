#!/usr/bin/env python3
"""Descarga/caché ola 28: FRED (CSV público sin clave, serie a serie).

Margen corporativo no financiero trimestral SAAR miles M desde
1947: A455RC1Q027SBEA (valor añadido bruto no financiero),
A463RC1Q027SBEA (beneficios antes de impuestos con IVA/CCAdj),
W328RC1Q027SBEA (tras impuestos), A460RC1Q027SBEA
(compensación), B465RC1Q027SBEA (impuestos), B467RC1Q027SBEA
(dividendos netos), A466RD3Q052SBEA (beneficio por unidad real)
y A454RC1Q027SBEA (VA financiero, contraste). La cuota
CPATAX/GDI ya mandó en LXX (ola 17); aquí el denominador es el
valor añadido no financiero: margen, no cuota del ingreso.
Inversión empresarial: PNFI (no residencial), Y033RC1Q027SBEA
(equipo), B009RC1Q027SBEA (estructuras), Y001RC1Q027SBEA
(propiedad intelectual; equipo+estructuras+IP = PNFI),
Y033RE1Q156NBEA (equipo % PIB, contraste), Y033RX1Q020SBEA
(equipo real encadenado desde 2007), GDP/GDPC1/USREC y
CPATAX/GDI solo como contraste de la LXX. Verificado
2026-12-13 serie a serie: Y032RC1Q027SBEA devuelve HTML de
error y PNFIC96 está discontinuada en 2017: no se fingen ni
se usan. Caché gitignored data/cache_fred_wave28.csv. Sin red
ni caché falla en voz alta; nunca se inventan datos.
"""
from __future__ import annotations
import io, shutil, subprocess, urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache_fred_wave28.csv"
SERIES = ["A455RC1Q027SBEA", "A463RC1Q027SBEA",
          "W328RC1Q027SBEA", "A460RC1Q027SBEA", "B465RC1Q027SBEA",
          "B467RC1Q027SBEA", "A466RD3Q052SBEA", "A454RC1Q027SBEA",
          "PNFI", "Y033RC1Q027SBEA", "B009RC1Q027SBEA",
          "Y001RC1Q027SBEA", "Y033RE1Q156NBEA",
          "Y033RX1Q020SBEA", "GDP", "GDPC1", "USREC",
          "CPATAX", "GDI"]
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


def load_fred28(ids: list[str], refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        df = pd.read_csv(CACHE, index_col=0, parse_dates=True)
        if all(c in df.columns and df[c].notna().any() for c in ids):
            return df[ids]
    frames = [_fetch(s) for s in SERIES]  # serie a serie, nunca multi
    df = frames[0].join(frames[1:], how="outer").apply(
        pd.to_numeric, errors="coerce")
    if df.empty or any(df[c].notna().sum() == 0 for c in SERIES):
        raise RuntimeError("descarga FRED ola 28 vacía o incompleta")
    CACHE.parent.mkdir(exist_ok=True)
    df.sort_index().to_csv(CACHE)
    return df[ids]
