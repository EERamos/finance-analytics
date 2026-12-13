#!/usr/bin/env python3
"""Termómetro de riesgo diario: un número 0-100, con la fórmula a la vista.

Componentes (todos en dirección "más alto = más miedo"):
  1. VIX (^VIX, Yahoo Finance): el miedo del mercado.
  2. Spread high yield (FRED BAMLH0A0HYM2, ICE BofA US High Yield OAS):
     cuánto extra pagan los bonos riesgosos vs. los del gobierno de EE.UU.
  3. USD/MXN (MXN=X, Yahoo Finance): cuántos pesos cuesta un dólar.
  4. Caída del SPY desde su máximo de la ventana (Yahoo Finance, ajustado).

Fórmula transparente: cada componente se convierte a percentil (0-100)
contra su propia historia — VIX, peso y caída contra los últimos 10 años;
el spread contra lo que FRED sirve gratis (~3 años, limitación declarada
en la página). El índice es el promedio simple de los 4 percentiles.
Zonas didácticas por terciles: 0-33 calma, 34-66 tensión, 67-100 miedo.

El historial de la gráfica se calcula punto en el tiempo: el percentil de
cada día usa solo datos hasta ese día (sin mirar el futuro) y el índice
empieza cuando el spread ya tiene al menos 252 observaciones.

Uso: .venv/bin/python tools/build_termometro.py
Salidas: docs/herramientas/termometro-riesgo.html,
         docs/herramientas/termometro-riesgo-data.js,
         outputs/termometro_riesgo.json
Caché regenerable (gitignored): data/cache_termometro.csv
Análisis educativo, no recomendación de inversión.
"""
from __future__ import annotations

import io
import json
import shutil
import subprocess
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs" / "herramientas"
CACHE = ROOT / "data" / "cache_termometro.csv"
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=BAMLH0A0HYM2"
VENTANA_ANIOS = 10          # VIX, USD/MXN y caída SPY
MIN_OBS_SPREAD = 252        # ~1 año antes de publicar índice histórico

COMPONENTES = [
    # clave, nombre simple, qué es en palabras simples, formato del valor hoy
    ("vix", "VIX · el miedo del mercado",
     "Cuánto movimiento espera el mercado en el S&P 500 en el próximo mes. "
     "Sube cuando la gente paga por protegerse: es el termómetro clásico del miedo.",
     "{:.2f}"),
    ("spread", "Spread · el extra de los bonos riesgosos",
     "Cuánto más pagan, en puntos porcentuales al año, los bonos de empresas "
     "riesgosas frente a los bonos del gobierno de EE.UU. Si ese extra crece, "
     "los inversionistas están cobrando más por el riesgo de que no les paguen.",
     "{:.2f} pts"),
    ("mxn", "Peso · cuántos pesos cuesta un dólar",
     "El tipo de cambio USD/MXN. Cuando el dólar se encarece, el peso se debilita; "
     "suele pasar cuando el dinero busca refugio fuera de mercados emergentes.",
     "${:.2f}"),
    ("caida", "SPY · qué tan lejos está de su máximo",
     "Cuánto ha caído el SPY (el fondo que sigue al S&P 500) desde su precio "
     "máximo de la ventana. Cerca de 0% = en máximos; una caída grande = ya hubo golpe.",
     "{:.2f}%"),
]


def zona(indice: float) -> str:
    if indice <= 33:
        return "calma"
    if indice <= 66:
        return "tensión"
    return "miedo"


def descargar() -> pd.DataFrame:
    """Series crudas alineadas por fecha. Falla en voz alta sin red ni caché."""
    try:
        import yfinance as yf

        px = yf.download(["^VIX", "SPY", "MXN=X"], period="12y",
                         auto_adjust=True, progress=False)["Close"]
        px = px.rename(columns={"^VIX": "vix", "SPY": "spy", "MXN=X": "mxn"})
        if shutil.which("curl"):
            texto = subprocess.run(
                ["curl", "-sL", "--fail", "--max-time", "60", FRED_URL],
                capture_output=True, text=True, timeout=70, check=True).stdout
        else:
            with urllib.request.urlopen(FRED_URL, timeout=60) as resp:
                texto = resp.read().decode("utf-8")
        spread = pd.read_csv(io.StringIO(texto), index_col=0, parse_dates=True,
                             na_values=["."])
        spread.columns = ["spread"]
        df = px.join(spread, how="outer").sort_index()
        df = df.apply(pd.to_numeric, errors="coerce")
        if df[["vix", "spy", "mxn", "spread"]].notna().sum().min() < 300:
            raise RuntimeError("descarga incompleta")
        CACHE.parent.mkdir(exist_ok=True)
        df.to_csv(CACHE)
        return df
    except Exception as exc:  # sin red: caché previa o error, nunca inventar
        if CACHE.exists():
            print(f"AVISO: descarga falló ({exc}); uso caché {CACHE.name}")
            return pd.read_csv(CACHE, index_col=0, parse_dates=True)
        raise


def percentil(serie: pd.Series, fecha: pd.Timestamp,
              ventana_anios: int | None) -> tuple[float, int, pd.Timestamp]:
    """Percentil del valor en `fecha` contra su historia hasta esa fecha.

    ventana_anios=None usa toda la historia disponible hasta la fecha.
    Devuelve (percentil 0-100, n observaciones, inicio de la ventana).
    """
    hasta = serie.loc[:fecha].dropna()
    if ventana_anios is not None:
        desde = fecha - pd.DateOffset(years=ventana_anios)
        hasta = hasta.loc[hasta.index > desde]
    actual = float(hasta.iloc[-1])
    pct = 100.0 * float((hasta <= actual).mean())
    return pct, len(hasta), hasta.index[0]


def main() -> None:
    df = descargar()
    # Calendario bursátil: días con VIX y SPY. Peso y spread se arrastran
    # (forward-fill) al último dato publicado; su fecha real se estampa.
    cal = df[df["vix"].notna() & df["spy"].notna()].index
    corte = cal[-1]
    relleno = df.reindex(df.index.union(cal)).sort_index().ffill()
    series = {
        "vix": relleno["vix"].loc[cal],
        "spread": relleno["spread"].loc[cal],
        "mxn": relleno["mxn"].loc[cal],
        # Caída desde el máximo de la ventana de descarga (12 años; el
        # percentil luego se limita a 10). En positivo: 0 = en máximos.
        "caida": (1 - relleno["spy"].loc[cal]
                  / relleno["spy"].loc[cal].cummax()) * 100,
    }
    fecha_dato = {k: df[k if k != "caida" else "spy"].loc[:corte].dropna().index[-1]
                  for k in series}
    if (corte - fecha_dato["spread"]).days > 7:
        raise RuntimeError(f"spread demasiado viejo: {fecha_dato['spread'].date()}")

    ventanas = {"vix": VENTANA_ANIOS, "spread": None,
                "mxn": VENTANA_ANIOS, "caida": VENTANA_ANIOS}
    hoy = {}
    for clave, *_ in COMPONENTES:
        pct, n, inicio = percentil(series[clave], corte, ventanas[clave])
        hoy[clave] = {"valor": round(float(series[clave].loc[corte]), 4),
                      "percentil": round(pct, 1), "n_obs": n,
                      "ventana_inicio": str(inicio.date()),
                      "fecha_dato": str(fecha_dato[clave].date())}
    indice = round(float(np.mean([h["percentil"] for h in hoy.values()])), 1)

    # Historial punto en el tiempo (sin futuro): desde que el spread tiene
    # MIN_OBS_SPREAD observaciones, para que su percentil no sea ruido.
    spread_obs = series["spread"].notna().cumsum()
    fechas_hist = [f for f in cal if spread_obs.loc[f] >= MIN_OBS_SPREAD]
    historia = []
    for f in fechas_hist:
        pcts = {k: round(percentil(series[k], f, ventanas[k])[0], 1)
                for k, *_ in COMPONENTES}
        historia.append({"fecha": str(f.date()),
                         "indice": round(float(np.mean(list(pcts.values()))), 1),
                         **pcts})

    payload = {
        "corte": str(corte.date()),
        "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "indice": indice,
        "zona": zona(indice),
        "formula": ("promedio simple de 4 percentiles (0-100); VIX, USD/MXN y "
                    "caída SPY vs. últimos 10 años; spread high yield vs. "
                    "historia FRED disponible (~3 años)"),
        "zonas": {"calma": "0-33", "tensión": "34-66", "miedo": "67-100"},
        "componentes": hoy,
        "fuentes": {
            "vix_spy_mxn": "Yahoo Finance vía yfinance (^VIX, SPY ajustado, MXN=X)",
            "spread": "FRED BAMLH0A0HYM2 (ICE BofA US High Yield Index OAS)",
        },
        "historia": historia,
    }
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "termometro-riesgo-data.js").write_text(
        "window.TERMOMETRO = " + json.dumps(payload, ensure_ascii=False) + ";\n")
    (ROOT / "outputs").mkdir(exist_ok=True)
    (ROOT / "outputs" / "termometro_riesgo.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=1) + "\n")
    (DOCS / "termometro-riesgo.html").write_text(pagina(payload))
    print(f"corte {payload['corte']} · índice {indice} ({payload['zona']}) · "
          + " · ".join(f"{k} {v['valor']} p{v['percentil']}"
                       for k, v in hoy.items())
          + f" · historia {historia[0]['fecha']}→{historia[-1]['fecha']} "
            f"({len(historia)} días)")


def pagina(p: dict) -> str:
    filas = ""
    for clave, nombre, que_es, fmt in COMPONENTES:
        h = p["componentes"][clave]
        ventana = (f"últimos {VENTANA_ANIOS} años" if clave != "spread"
                   else "historia FRED disponible")
        filas += (
            f"<tr><td><b>{nombre}</b><span class='sub'>{que_es}</span></td>"
            f"<td>{fmt.format(h['valor'])}<span class='sub'>dato del "
            f"{h['fecha_dato']}</span></td>"
            f"<td><b>{h['percentil']:.1f}</b><span class='sub'>de 100</span></td>"
            f"<td>{ventana}<span class='sub'>{h['ventana_inicio']} → "
            f"{p['corte']} · {h['n_obs']:,} días</span></td></tr>\n")
    suma = " + ".join(f"{p['componentes'][k]['percentil']:.1f}"
                       for k, *_ in COMPONENTES)
    lectura = {
        "calma": "Los cuatro termómetros están, en promedio, en la parte baja "
                 "de su historia reciente. Calma no significa que nada pueda "
                 "pasar: significa que hoy el mercado no está cobrando caro "
                 "por el riesgo.",
        "tensión": "Hay nerviosismo, pero no pánico: en promedio los cuatro "
                   "termómetros están en la zona media de su historia. "
                   "Conviene mirar cuál componente empuja más, en la tabla.",
        "miedo": "Los termómetros están en la parte alta de su historia: el "
                 "mercado está cobrando caro por protegerse y por prestar a "
                 "empresas riesgosas. Miedo alto no dice qué sigue; dice "
                 "cuánto miedo ya hay en los precios.",
    }[p["zona"]]
    html = PLANTILLA
    for token, valor in {
        "__INDICE__": f"{p['indice']:.0f}", "__INDICE1__": f"{p['indice']:.1f}", "__ZONA__": p["zona"],
        "__CORTE__": p["corte"], "__FILAS__": filas, "__SUMA__": suma,
        "__LECTURA__": lectura,
        "__HIST_DESDE__": p["historia"][0]["fecha"],
        "__SPREAD_DESDE__": p["componentes"]["spread"]["ventana_inicio"],
        "__VIX__": f"{p['componentes']['vix']['valor']:.2f}",
        "__MXN__": f"{p['componentes']['mxn']['valor']:.2f}",
    }.items():
        html = html.replace(token, valor)
    return html


PLANTILLA = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Termómetro de riesgo diario | Finance Analytics</title>
<meta name="description" content="Un número de 0 a 100 para ver si el mercado está en calma, tensión o miedo: VIX, spread de bonos riesgosos, peso y caída del SPY, cada uno comparado con su propia historia. Fórmula transparente, datos reales, corte estampado.">
<link rel="canonical" href="https://eeramos.github.io/finance-analytics/herramientas/termometro-riesgo.html">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_MX">
<meta property="og:title" content="Termómetro de riesgo: ¿calma, tensión o miedo?">
<meta property="og:description" content="VIX, bonos riesgosos, peso y SPY en un solo número 0-100, con la fórmula a la vista.">
<meta property="og:url" content="https://eeramos.github.io/finance-analytics/herramientas/termometro-riesgo.html">
<meta name="theme-color" content="#14532d">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%2314532d'/%3E%3Cpath d='M5 24 L13 14 L18 18 L27 7' stroke='%23f3eee1' stroke-width='3' fill='none'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,700;9..144,900&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&family=IBM+Plex+Mono:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../style.css">
<style>
.gauge{margin:34px 0 6px}
.gauge-bar{position:relative;height:34px;border:1.5px solid var(--ink);
 background:linear-gradient(90deg,#b9cdb4 0 33%,#e8d9a8 33% 67%,#dfae9d 67% 100%)}
.gauge-marker{position:absolute;top:-9px;bottom:-9px;width:4px;background:var(--ink);
 transform:translateX(-50%)}
.gauge-labels{display:flex;justify-content:space-between;font-family:var(--mono);
 font-size:13px;text-transform:uppercase;letter-spacing:.06em;margin-top:8px}
.gauge-labels b{color:var(--green)}
</style>
</head>
<body>
<header class="masthead">
<div class="mast-row"><p class="mast-name">Finance Analytics</p>
<p class="mast-meta">Herramientas</p></div>
<nav class="mast-nav" aria-label="Secciones"><a href="../index.html">Inicio</a>
<a href="termometro-riesgo.html" aria-current="page">Termómetro de riesgo</a>
<a href="interes-compuesto.html">Interés compuesto</a>
<a href="retiro-mexico.html">Retiro en México</a></nav></header>

<main id="contenido">
<section class="hero">
<p class="folio">Herramientas · Riesgo de mercado, en simple</p>
<h1>Termómetro de riesgo: <em>__ZONA__.</em></h1>
<p class="lede">Un solo número, de 0 a 100, para responder <strong>¿el mercado
está en calma, en tensión o con miedo?</strong> Junta cuatro termómetros que
cualquiera puede revisar: el VIX (el miedo del mercado, hoy en __VIX__), el
extra que pagan los bonos riesgosos, el precio del dólar en pesos (hoy
$__MXN__) y qué tan lejos está el SPY de su máximo. Cada uno se compara con
su propia historia y el índice es el promedio. Sin caja negra: la fórmula
está abajo, con los números de hoy.</p>
<dl class="big-numbers">
<div><dd>__INDICE__</dd><dt>índice de riesgo (0-100)</dt></div>
<div><dd>__ZONA__</dd><dt>zona de hoy</dt></div>
<div><dd>__CORTE__</dd><dt>fecha de corte</dt></div>
<div><dd>4</dd><dt>termómetros, mismo peso</dt></div>
</dl>
<div class="gauge" role="img" aria-label="Índice __INDICE__ de 100, zona de __ZONA__. Calma de 0 a 33, tensión de 34 a 66, miedo de 67 a 100.">
<div class="gauge-bar"><div class="gauge-marker" style="left:__INDICE1__%"></div></div>
<div class="gauge-labels"><span>0 · calma</span><span>tensión</span><span>miedo · 100</span></div>
</div>
<p class="section-intro" style="margin-top:18px">__LECTURA__</p>
</section>

<section class="section" id="componentes">
<h2><span class="h2-num">I.</span> Los cuatro termómetros</h2>
<p class="section-intro">El <b>percentil</b> dice dónde está hoy cada
termómetro frente a su historia: un percentil de 80 significa que hoy está
más alto (más miedo) que el 80% de los días de su ventana. No es una
probabilidad de que algo pase; es una foto de qué tan extremo está hoy.</p>
<div class="table-scroll"><table>
<caption>Componentes al corte __CORTE__. La fecha de cada dato va en su renglón: el spread de FRED se publica con un día de rezago.</caption>
<thead><tr><th>Termómetro</th><th>Hoy</th><th>Percentil</th><th>Se compara contra</th></tr></thead>
<tbody>
__FILAS__</tbody></table></div>
</section>

<section class="section" id="historia">
<h2><span class="h2-num">II.</span> Cómo se ha movido</h2>
<p class="section-intro">El mismo índice, calculado día por día desde
__HIST_DESDE__ usando solo la información que existía en cada fecha (nada de
mirar el futuro). Empieza ahí y no antes porque el spread necesita al menos
un año de historia para que su percentil signifique algo. Pasa el dedo o el
cursor sobre la gráfica para ver cada día.</p>
<figure class="chart-block">
<figcaption>Índice de riesgo diario <span class="fig-note">(fondo verde: calma 0-33 · amarillo: tensión 34-66 · terracota: miedo 67-100)</span></figcaption>
<div class="chart-wrap"><canvas id="grafica" role="img" aria-label="Gráfica del índice de riesgo diario, de 0 a 100, con zonas de calma, tensión y miedo"></canvas></div>
</figure>
<p class="readout mono" id="lectura" aria-live="polite"></p>
</section>

<section class="section" id="formula">
<h2><span class="h2-num">III.</span> La fórmula, sin caja negra</h2>
<p class="mono" style="font-size:17px;border-top:3px solid var(--ink);border-bottom:1px solid var(--hair);padding:16px 0">
Índice = (percentil VIX + percentil spread + percentil peso + percentil caída SPY) / 4<br>
Hoy: (__SUMA__) / 4 = __INDICE1__ → zona de __ZONA__</p>
<div class="cols two">
<div><h3>Las ventanas, declaradas</h3>
<p>El VIX, el peso y la caída del SPY se comparan contra sus últimos
<b>10 años</b> de días de mercado. El spread se compara contra la historia
que FRED sirve gratis, que empieza el __SPREAD_DESDE__ (unos 3 años): es la
limitación más importante del índice, porque ese tramo no incluye crisis
como la de 2020. Por eso el percentil del spread puede verse más extremo
que si tuviera 10 años de historia.</p>
<p>Las zonas son terciles didácticos (0-33 calma, 34-66 tensión, 67-100
miedo), elegidos por simples, no porque el mercado cambie de comportamiento
exactamente en esos bordes.</p></div>
<div><h3>Lo que el termómetro no hace</h3>
<p>No predice: mide el miedo que <i>ya</i> está en los precios. Un índice
alto ha coincidido muchas veces con buenos momentos para comprar y también
con caídas que siguieron; un índice bajo no garantiza tranquilidad mañana.
El peso, además, se mueve por razones locales (tasas, política, remesas) y
no solo por miedo global, y la caída del SPY mira hacia atrás: en máximos
vale 0 aunque el riesgo venga en camino.</p>
<p>Se actualiza corriendo <span class="mono">tools/build_termometro.py</span>
después del cierre; la fecha de corte de arriba dice qué tan fresco es.</p></div>
</div>
<p class="source">Fuentes: Yahoo Finance vía yfinance (^VIX, SPY con precios
ajustados, MXN=X) y FRED, serie BAMLH0A0HYM2 (ICE BofA US High Yield Index
OAS). Corte __CORTE__; cada componente estampa la fecha de su dato.</p>
<p class="disclaimer"><strong>Esto es educación, no asesoría.</strong> El
termómetro describe el ambiente del mercado; no dice qué comprar ni vender,
y ningún nivel del índice garantiza lo que sigue.</p>
</section>
</main>
<footer><p class="foot-name">Finance Analytics</p>
<nav><a href="../index.html">Inicio</a><a href="interes-compuesto.html">Interés compuesto</a><a href="retiro-mexico.html">Retiro en México</a></nav>
<p class="foot-note">Análisis y educación, no asesoramiento. Eduardo Ramos, CFA.</p></footer>

<script src="termometro-riesgo-data.js"></script>
<script>
(function(){
"use strict";
var datos = window.TERMOMETRO, hist = datos.historia;
var cv = document.getElementById("grafica"), ctx = cv.getContext("2d");
var lectura = document.getElementById("lectura");
var activo = hist.length - 1;
function zona(v){ return v <= 33 ? "calma" : (v <= 66 ? "tensión" : "miedo"); }
function pintar(){
  var r = cv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
  cv.width = r.width * dpr; cv.height = r.height * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  var W = r.width, H = r.height, izq = 36, der = 8, arr = 10, aba = 26;
  var x = function(i){ return izq + (W - izq - der) * i / (hist.length - 1); };
  var y = function(v){ return arr + (H - arr - aba) * (1 - v / 100); };
  ctx.clearRect(0, 0, W, H);
  // zonas de fondo
  ctx.fillStyle = "rgba(140,47,27,.13)"; ctx.fillRect(izq, y(100), W-izq-der, y(67)-y(100));
  ctx.fillStyle = "rgba(180,140,40,.15)"; ctx.fillRect(izq, y(67), W-izq-der, y(33)-y(67));
  ctx.fillStyle = "rgba(20,83,45,.12)"; ctx.fillRect(izq, y(33), W-izq-der, y(0)-y(33));
  ctx.font = "12px 'IBM Plex Mono', monospace"; ctx.fillStyle = "#3d4238";
  [0, 33, 67, 100].forEach(function(v){
    ctx.fillText(String(v), 4, y(v) + 4);
    ctx.strokeStyle = "rgba(25,29,23,.25)"; ctx.beginPath();
    ctx.moveTo(izq, y(v)); ctx.lineTo(W - der, y(v)); ctx.stroke();
  });
  // años en el eje x
  var anio = "";
  hist.forEach(function(p, i){
    if (p.fecha.slice(0, 4) !== anio) {
      anio = p.fecha.slice(0, 4);
      ctx.fillStyle = "#3d4238"; ctx.fillText(anio, x(i), H - 6);
    }
  });
  // línea del índice
  ctx.strokeStyle = "#191d17"; ctx.lineWidth = 2; ctx.beginPath();
  hist.forEach(function(p, i){ i ? ctx.lineTo(x(i), y(p.indice)) : ctx.moveTo(x(i), y(p.indice)); });
  ctx.stroke();
  // punto activo
  ctx.fillStyle = "#8c2f1b"; ctx.beginPath();
  ctx.arc(x(activo), y(hist[activo].indice), 5, 0, 7); ctx.fill();
  var p = hist[activo];
  lectura.textContent = p.fecha + " · índice " + Math.round(p.indice) +
    " (" + zona(p.indice) + ") · percentiles: VIX " + Math.round(p.vix) +
    ", spread " + Math.round(p.spread) + ", peso " + Math.round(p.mxn) +
    ", caída SPY " + Math.round(p.caida);
}
function mover(ev){
  var r = cv.getBoundingClientRect();
  var t = (ev.clientX - r.left - 36) / (r.width - 44);
  activo = Math.max(0, Math.min(hist.length - 1, Math.round(t * (hist.length - 1))));
  pintar();
}
cv.addEventListener("pointermove", mover);
cv.addEventListener("pointerdown", mover);
window.addEventListener("resize", pintar);
pintar();
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
