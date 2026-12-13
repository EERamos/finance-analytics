#!/usr/bin/env python3
"""Construye: dashboard personal, radar de earnings semiconductores y
mapa de correlaciones. Datos yfinance (Yahoo Finance), corte estampado.
Uso: .venv/bin/python tools/build_herramientas.py
Análisis educativo, no recomendación de inversión."""
from __future__ import annotations
import json
from datetime import date, datetime, timezone
from pathlib import Path
import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs/herramientas"; DOCS.mkdir(parents=True, exist_ok=True)
CSS = ("body{font-family:Georgia,serif;background:#f7f0e3;color:#1d1a16;"
       "max-width:820px;margin:auto;padding:24px}h1{font-size:2.1rem}"
       ".big{font-size:2.6rem;color:#b45f2f}table{width:100%;border-collapse:collapse}"
       "td,th{padding:9px;border-bottom:1px solid #d8c9ae;text-align:left}"
       "small{color:#6b5d4f}.card{background:#fff8ec;border:1px solid #d8c9ae;"
       "border-radius:12px;padding:16px;margin:14px 0}")
def page(title, body):
    return (f'<!doctype html><html lang="es"><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{title} · Eduardo Ramos, CFA</title><style>{CSS}</style>'
            f'<p>| Eduardo Ramos, CFA</p>{body}</html>')

# ---------- 1. Dashboard personal ----------
gbm = json.loads((ROOT / "outputs/gbm_snapshot.json").read_text())
soxl = json.loads((ROOT / "outputs/soxl_weekly_check.json").read_text())
rows = "".join(f"<tr><td><b>{p['ticker']}</b></td><td>${p['mxn']:,.2f}</td>"
               f"<td>{p['peso_pct']}%</td></tr>" for p in gbm["posiciones"])
body = f"""<h1>Mi tablero, en una página</h1>
<p><small>Página personal de seguimiento. Sin acceso en vivo a ninguna cuenta:
lo de GBM es la foto del {gbm['snapshot']} y lo de SOXL es la señal de la
regla con corte {soxl['corte']}. Nada aquí es saldo actual ni recomendación.</small></p>
<div class="card"><h2>GBM (foto {gbm['snapshot']})</h2>
<p class="big">${gbm['total_mxn']:,.0f} MXN</p><table>{rows}</table>
<p><small>{gbm['nota']}</small></p></div>
<div class="card"><h2>SOXL según tus 3 reglas</h2>
<p class="big">{soxl['estado_segun_reglas']}</p>
<p>SOXL ${soxl['precios']['SOXL']} · SMH {soxl['distancia_mm200_pct']['SMH']}%
vs su media de 200 días · movimiento diario medio
{soxl['soxl_mov_diario_medio_21s_pct']}%. Corte {soxl['corte']}.</p>
<p><a href="soxl-senal.html">Detalle de la señal</a> ·
<a href="correlaciones.html">Mapa de correlaciones</a> ·
<a href="earnings-semis.html">Radar de earnings</a></p></div>
<div class="card"><h2>Metas (por definir contigo)</h2>
<table><tr><th>Meta</th><th>Objetivo</th><th>Avance</th></tr>
<tr><td><i>Placeholder</i> — ej. fondo de emergencia</td><td>—</td><td>—</td></tr>
<tr><td><i>Placeholder</i> — ej. aportación mensual GBM</td><td>—</td><td>—</td></tr>
<tr><td><i>Placeholder</i> — ej. publicar 1 video/semana</td><td>—</td><td>—</td></tr></table>
<p><small>Espacios reservados, sin cifras inventadas. Dime tus metas y los lleno.</small></p></div>"""
(DOCS / "tablero.html").write_text(page("Mi tablero", body))

# ---------- 2. Radar de earnings semiconductores ----------
TICKERS = {"NVDA":"NVIDIA","AMD":"AMD","AVGO":"Broadcom","MU":"Micron",
           "TSM":"TSMC","ASML":"ASML","AMAT":"Applied Materials","LRCX":"Lam Research",
           "KLAC":"KLA","MRVL":"Marvell","ARM":"Arm","INTC":"Intel",
           "QCOM":"Qualcomm","TXN":"Texas Instruments"}
hoy = date.today(); eventos = []
for t, nombre in TICKERS.items():
    try:
        cal = yf.Ticker(t).calendar or {}
        fechas = cal.get("Earnings Date") or []
        fechas = [f for f in fechas if isinstance(f, date)]
        if not fechas: continue
        f = min(fechas, key=lambda x: abs((x - hoy).days))
        eventos.append({"ticker": t, "nombre": nombre, "fecha": f.isoformat(),
                        "eps_consenso": cal.get("Earnings Average"),
                        "ingresos_consenso_usd": cal.get("Revenue Average")})
    except Exception as e:
        print("sin datos", t, e)
eventos.sort(key=lambda e: e["fecha"])
(ROOT / "outputs/earnings_semis.json").write_text(json.dumps(
    {"generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
     "fuente": "Yahoo Finance vía yfinance (calendario de earnings; fechas estimadas por la fuente, pueden cambiar)",
     "eventos": eventos}, indent=2, ensure_ascii=False))
erows = "".join(
    f"<tr><td><b>{e['fecha']}</b></td><td>{e['ticker']} · {e['nombre']}</td>"
    f"<td>{('EPS cons. $%.2f' % e['eps_consenso']) if e['eps_consenso'] else '—'}</td>"
    f"<td>{('Ingresos cons. $%.1f mil M' % (e['ingresos_consenso_usd']/1e9)) if e['ingresos_consenso_usd'] else '—'}</td></tr>"
    for e in eventos)
body = f"""<h1>Radar de earnings: semiconductores</h1>
<p>Las próximas fechas que mueven a SOXL, en un solo lugar. Corte de consulta:
<b>{hoy.isoformat()}</b>. Las fechas son estimaciones de Yahoo Finance y pueden
moverse; confírmalas en la página de relación con inversionistas de cada empresa.</p>
<table><tr><th>Fecha est.</th><th>Empresa</th><th>EPS</th><th>Ingresos</th></tr>{erows}</table>
<div class="card"><h2>Plantilla de resumen (el mismo día)</h2>
<p><i>[Empresa] reportó: ingresos $X mil M vs $Y esperado; EPS $A vs $B.
Guía del próximo trimestre: … Lo que importa para semis/SOXL: …
Reacción del precio: …</i></p>
<p><small>Se llena con la cifra publicada, nunca con la esperada como si fuera real.</small></p></div>
<p><small>Fuente: Yahoo Finance vía yfinance. Análisis educativo, no recomendación.</small></p>"""
(DOCS / "earnings-semis.html").write_text(page("Radar de earnings semis", body))

# ---------- 3. Mapa de correlaciones ----------
SERIES = {"SPY":"S&P 500","TLT":"Bonos largos EE.UU.","XLP":"Consumo básico",
          "GLD":"Oro","MXN=X":"USD/MXN","BTC-USD":"Bitcoin"}
px = yf.download(list(SERIES), period="3y", auto_adjust=True, progress=False)["Close"]
px = px.dropna(how="all"); corte = str(px.index[-1].date())
ret = px.pct_change().dropna()
ventanas = {63: "3 meses", 126: "6 meses", 252: "1 año"}
corr_spy = {v: ret.tail(n).corr()["SPY"].round(2).to_dict()
            for n, v in ventanas.items()}
matriz = ret.tail(252).corr().round(2)
(ROOT / "outputs/correlaciones.json").write_text(json.dumps(
    {"corte": corte, "fuente": "Yahoo Finance vía yfinance, precios ajustados, retornos diarios",
     "correlacion_vs_spy": corr_spy,
     "matriz_1a": {c: matriz[c].to_dict() for c in matriz.columns}},
    indent=2, ensure_ascii=False))
def color(v):
    if v is None or pd.isna(v): return "#eee"
    return f"rgba(180,95,47,{abs(v):.2f})" if v >= 0 else f"rgba(43,110,110,{abs(v):.2f})"
head = "".join(f"<th>{t}</th>" for t in SERIES)
mrows = ""
for a in SERIES:
    celdas = "".join(f"<td style='background:{color(matriz.loc[a,b])}'>{matriz.loc[a,b]:.2f}</td>"
                     for b in SERIES)
    mrows += f"<tr><td><b>{a}</b><br><small>{SERIES[a]}</small></td>{celdas}</tr>"
vrows = "".join(
    f"<tr><td><b>{t}</b> {SERIES[t]}</td>" +
    "".join(f"<td>{corr_spy[v].get(t, float('nan')):.2f}</td>" for v in ventanas.values()) +
    "</tr>" for t in SERIES if t != "SPY")
body = f"""<h1>Mapa de correlaciones: qué cubre qué</h1>
<p>Correlación de retornos diarios contra el S&P 500, corte <b>{corte}</b>.
Cerca de 1 se mueve con la bolsa; cerca de 0 va por su lado; negativo tiende
a subir cuando la bolsa baja. La correlación cambia con el régimen: es una
foto, no una promesa de cobertura.</p>
<table><tr><th>Activo</th><th>3 meses</th><th>6 meses</th><th>1 año</th></tr>{vrows}</table>
<h2>Matriz completa, último año</h2>
<table><tr><th></th>{head}</tr>{mrows}</table>
<p><small>Fuente: Yahoo Finance vía yfinance, precios ajustados. USD/MXN sube
cuando el peso se deprecia. Análisis educativo, no recomendación de inversión.</small></p>"""
(DOCS / "correlaciones.html").write_text(page("Mapa de correlaciones", body))
print("OK tablero, earnings", len(eventos), "eventos, correlaciones corte", corte)
print(json.dumps(corr_spy, ensure_ascii=False))
