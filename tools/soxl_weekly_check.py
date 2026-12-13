#!/usr/bin/env python3
"""Checker semanal SOXL 3 señales. Datos yfinance, SMH proxy semis.
Uso: .venv/bin/python tools/soxl_weekly_check.py [--no-refresh]
Salida: outputs/soxl_weekly_check.json + docs/herramientas/soxl-senal.html
Análisis, no recomendación de inversión."""
from __future__ import annotations
import argparse, json, sys
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"strategies"))
from soxl_timing import load_prices, indicators, weekly_signals  # noqa

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--no-refresh",action="store_true"); a=ap.parse_args()
    px,source=load_prices(refresh=not a.no_refresh)
    d=indicators(px); w=weekly_signals(d); last=w.iloc[-1]; date=str(w.index[-1].date())
    # estado según última señal de entrada/salida en la historia semanal
    state="en efectivo"
    for _,r in w.iterrows():
        if state=="en efectivo" and bool(r["entry"]): state="invertido (señal)"
        elif state!="en efectivo" and bool(r["exit"]): state="en efectivo"
    checks={
      "tendencia_smh_sobre_mm200": bool(last.SMH>last.smh_ma200),
      "semis_lideran_vs_spy": bool(last.smh_dist>last.spy_dist),
      "volatilidad_tranquila_menor_5pct": bool(last.soxl_absret21<0.05)}
    exits={"smh_bajo_mm200":bool(last.SMH<last.smh_ma200),
      "mov_diario_medio_mayor_10pct":bool(last.soxl_absret21>0.10),
      "smh_cae_mas_10pct_en_5_sesiones":bool(last.smh_ret5<-0.10)}
    out={"corte":date,"generado_utc":datetime.now(timezone.utc).isoformat(timespec="seconds"),
      "fuente":source,"proxy":"SMH como proxy del índice de semiconductores (no es el índice exacto de SOXL)",
      "precios":{"SOXL":round(float(last.SOXL),2),"SMH":round(float(last.SMH),2),"SPY":round(float(last.SPY),2)},
      "mm200":{"SMH":round(float(last.smh_ma200),2),"SPY":round(float(last.spy_ma200),2)},
      "distancia_mm200_pct":{"SMH":round(float(last.smh_dist*100),2),"SPY":round(float(last.spy_dist*100),2)},
      "soxl_mov_diario_medio_21s_pct":round(float(last.soxl_absret21*100),2),
      "smh_retorno_5_sesiones_pct":round(float(last.smh_ret5*100),2),
      "condiciones_entrada":checks,"senal_entrada":all(checks.values()),
      "condiciones_salida":exits,"senal_salida":any(exits.values()),"estado_segun_reglas":state,
      "aviso":"Análisis educativo con datos públicos; no es recomendación de inversión. Revisar al cierre semanal."}
    (ROOT/"outputs").mkdir(exist_ok=True)
    (ROOT/"outputs/soxl_weekly_check.json").write_text(json.dumps(out,indent=2,ensure_ascii=False))
    rows="".join(f"<tr><td>{k.replace('_',' ')}</td><td>{'✅' if v else '❌'}</td></tr>" for k,v in {**checks,**exits}.items())
    html=f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SOXL: señal semanal · Eduardo Ramos, CFA</title>
<style>body{{font-family:Georgia,serif;background:#f7f0e3;color:#1d1a16;max-width:760px;margin:auto;padding:24px}}h1{{font-size:2.2rem}}.big{{font-size:3rem;color:#b45f2f}}table{{width:100%;border-collapse:collapse}}td{{padding:10px;border-bottom:1px solid #d8c9ae}}small{{color:#6b5d4f}}</style>
<p>| Eduardo Ramos, CFA</p><h1>SOXL: ¿qué dice la regla hoy?</h1>
<p class="big">{state}</p><p>Corte: <b>{date}</b> · SOXL ${out['precios']['SOXL']} · SMH ${out['precios']['SMH']} · SPY ${out['precios']['SPY']}</p>
<p>SMH está {out['distancia_mm200_pct']['SMH']}% vs su media de 200 días; SPY, {out['distancia_mm200_pct']['SPY']}%. SOXL se mueve en promedio {out['soxl_mov_diario_medio_21s_pct']}% al día (21 sesiones).</p>
<table>{rows}</table>
<p><small>Fuente: {source}. {out['proxy']}. {out['aviso']}</small></p></html>"""
    p=ROOT/"docs/herramientas/soxl-senal.html"; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(html)
    print(json.dumps(out,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
