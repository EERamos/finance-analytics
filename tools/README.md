# Herramientas vivas
- SOXL semanal: `.venv/bin/python tools/soxl_weekly_check.py` → `outputs/soxl_weekly_check.json` + `docs/herramientas/soxl-senal.html`. Reglas: SMH (proxy semis) > MM200, semis más arriba de su MM200 que SPY de la suya, movimiento diario medio SOXL 21 sesiones <5%; salida si SMH<MM200, movimiento >10% o SMH −10% en 5 sesiones. Sin cron: correr manual al cierre semanal hasta que Eduardo apruebe horario.
- Mercados: `.venv/bin/python tools/refresh_markets.py` refresca caché yfinance con fecha de corte y re-corre el checker.
- GBM: `.venv/bin/python tools/gbm_dashboard.py` → snapshot 2026-11-11, sin acceso en vivo a la cuenta.
Análisis, no recomendación de inversión.
