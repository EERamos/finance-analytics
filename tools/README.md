# Herramientas vivas
- Mercados: `.venv/bin/python tools/refresh_markets.py` refresca caché yfinance con fecha de corte.
Análisis, no recomendación de inversión.
- Earnings/correlaciones: `.venv/bin/python tools/build_herramientas.py` → docs/herramientas/earnings-semis.html, correlaciones.html.
- Termómetro de riesgo: `.venv/bin/python tools/build_termometro.py` → docs/herramientas/termometro-riesgo.html (+ data.js, outputs/termometro_riesgo.json). Promedio de percentiles VIX/spread HY (FRED BAMLH0A0HYM2)/USD-MXN/caída SPY; correr tras el cierre, sin cron.
