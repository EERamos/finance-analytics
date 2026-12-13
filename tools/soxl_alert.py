#!/usr/bin/env python3
"""Alerta semanal SOXL: corre el checker, compara con el estado anterior
y emite un mensaje listo para WhatsApp. NO envía nada por sí mismo y NO
crea cron: el horario lo aprueba Eduardo por separado.
Uso: .venv/bin/python tools/soxl_alert.py [--siempre]
Salida: outputs/soxl_alert.json + texto en stdout.
Análisis educativo, no recomendación de inversión."""
from __future__ import annotations
import argparse, json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "outputs/soxl_alert_state.json"

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--siempre", action="store_true",
                    help="emitir resumen aunque no cambie el estado")
    a = ap.parse_args()
    r = subprocess.run([sys.executable, str(ROOT / "tools/soxl_weekly_check.py")],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("ERROR corriendo checker:\n", r.stderr[-2000:]); return 1
    d = json.loads((ROOT / "outputs/soxl_weekly_check.json").read_text())
    prev = json.loads(STATE.read_text()) if STATE.exists() else None
    cambio = prev is None or prev.get("estado") != d["estado_segun_reglas"]
    STATE.write_text(json.dumps({"estado": d["estado_segun_reglas"],
                                 "corte": d["corte"]}, ensure_ascii=False))
    if not cambio and not a.siempre:
        msg = f"Sin cambio: la regla sigue en {d['estado_segun_reglas']} (corte {d['corte']})."
    else:
        titular = ("⚠️ CAMBIO DE SEÑAL SOXL" if cambio and prev
                   else "SOXL, revisión semanal")
        msg = (f"{titular}\nEstado según tus 3 reglas: *{d['estado_segun_reglas']}* "
               f"(corte {d['corte']})\n"
               f"SOXL ${d['precios']['SOXL']} · SMH {d['distancia_mm200_pct']['SMH']}% "
               f"vs MM200 · SPY {d['distancia_mm200_pct']['SPY']}% vs MM200\n"
               f"Movimiento diario medio SOXL: {d['soxl_mov_diario_medio_21s_pct']}% "
               f"(entrada <5%, salida >10%)\n"
               f"Detalle: https://eeramos.github.io/finance-analytics/herramientas/soxl-senal.html\n"
               f"Análisis, no recomendación.")
    out = {"cambio": cambio, "estado": d["estado_segun_reglas"],
           "corte": d["corte"], "mensaje": msg}
    (ROOT / "outputs/soxl_alert.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False))
    print(msg)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
