#!/usr/bin/env python3
"""Dashboard GBM desde snapshot conocido 2026-11-11 (sin acceso a cuenta).
Uso: .venv/bin/python tools/gbm_dashboard.py"""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
H=[("CSPXX N","iShares Core S&P 500",5649.90),("ISAC N","iShares MSCI ACWI",2263.72),
("EIMI N","iShares Core MSCI EM IMI",951.44),("NAFTRAC","ETF IPC México",790.24),
("FIBRAPL 14","Fibra Prologis",748.17),("FUNO 11","Fibra Uno",554.10),("Liquidez","Efectivo aprox.",154.0)]
total=sum(v for _,_,v in H)
data={"snapshot":"2026-11-11","cuenta":"GBM Trading EF42FD02 (snapshot compartido por Eduardo; sin acceso en vivo a la cuenta)",
"total_mxn":round(total,2),"posiciones":[{"ticker":t,"nombre":n,"mxn":v,"peso_pct":round(v/total*100,1)} for t,n,v in H],
"nota":"Foto del 11-nov-2026 (~$11,111 MXN, ganancia total ~$430, FUNO +24.47% la mejor). No es saldo actual."}
(ROOT/"outputs/gbm_snapshot.json").write_text(json.dumps(data,indent=2,ensure_ascii=False))
rows="".join(f"<tr><td><b>{p['ticker']}</b><br><small>{p['nombre']}</small></td><td>${p['mxn']:,.2f}</td><td>{p['peso_pct']}%</td><td><div style='background:#b45f2f;height:14px;width:{p['peso_pct']*1.6:.0f}px'></div></td></tr>" for p in data["posiciones"])
html=f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Portafolio GBM · Eduardo Ramos, CFA</title>
<style>body{{font-family:Georgia,serif;background:#f7f0e3;color:#1d1a16;max-width:820px;margin:auto;padding:24px}}table{{width:100%;border-collapse:collapse}}td{{padding:10px;border-bottom:1px solid #d8c9ae}}.big{{font-size:3rem;color:#b45f2f}}small{{color:#6b5d4f}}</style>
<p>| Eduardo Ramos, CFA</p><h1>Mi portafolio GBM, en una foto</h1><p class="big">${total:,.0f} MXN</p>
<p>Snapshot del <b>11 de noviembre de 2026</b>. No es el saldo de hoy: no tengo acceso en vivo a la cuenta. Ese día las seis posiciones iban en ganancia, unos $430 en total, y FUNO era la mejor con +24.47%. Sin tecnología directa; cerca de 23% llega indirecto por los ETF globales.</p>
<table>{rows}</table><p><small>{data['cuenta']}. Análisis, no recomendación.</small></p></html>"""
p=ROOT/"docs/herramientas/gbm.html"; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(html)
print(json.dumps(data,indent=2,ensure_ascii=False))
