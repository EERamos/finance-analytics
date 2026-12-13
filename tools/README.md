# Herramientas vivas
- SOXL semanal: `.venv/bin/python tools/soxl_weekly_check.py` → `outputs/soxl_weekly_check.json` + `docs/herramientas/soxl-senal.html`. Reglas: SMH (proxy semis) > MM200, semis más arriba de su MM200 que SPY de la suya, movimiento diario medio SOXL 21 sesiones <5%; salida si SMH<MM200, movimiento >10% o SMH −10% en 5 sesiones. Sin cron: correr manual al cierre semanal hasta que Eduardo apruebe horario.
- Mercados: `.venv/bin/python tools/refresh_markets.py` refresca caché yfinance con fecha de corte y re-corre el checker.
- GBM: `.venv/bin/python tools/gbm_dashboard.py` → snapshot 2026-11-11, sin acceso en vivo a la cuenta.
Análisis, no recomendación de inversión.
- Alerta SOXL: `.venv/bin/python tools/soxl_alert.py [--siempre]` corre el checker, compara estado anterior y emite mensaje listo para WhatsApp. Sin cron hasta aprobación de Eduardo. Horario propuesto: viernes 15:30 America/Mexico_City (tras cierre semanal EE.UU.).
- Tablero/earnings/correlaciones: `.venv/bin/python tools/build_herramientas.py` → docs/herramientas/tablero.html, earnings-semis.html, correlaciones.html.
- Termómetro de riesgo: `.venv/bin/python tools/build_termometro.py` → docs/herramientas/termometro-riesgo.html (+ data.js, outputs/termometro_riesgo.json). Promedio de percentiles VIX/spread HY (FRED BAMLH0A0HYM2)/USD-MXN/caída SPY; correr tras el cierre, sin cron.
