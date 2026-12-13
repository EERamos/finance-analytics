# Borrador — Momentum sectorial (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: sección XVI del sitio, `strategies/sector_momentum.py`,
  datos yfinance, corte 2026-12-11. Análisis/educación, no asesoramiento.

## Texto propuesto

Comprar cada mes los 3 sectores que mejor lo han hecho en 12 meses
(saltando el último) suena a estrategia. Lo backtesteé 2000→2026 con
costes:

• Momentum top 3: 8.77× · CAGR 8.37% · drawdown −41.4%
• SPY buy & hold: 7.68× · CAGR 7.84% · drawdown −50.8%
• Los 11 sectores equiponderados, casi sin rotar: 8.99× · CAGR 8.48%

El comparador aburrido gana. ¿Por qué? El momentum mueve 5.4× el
capital al año; a coste cero su CAGR sería 8.96%, pero a 10 pb por
operación el peaje se come la ventaja, y a 25 pb cae a 7.50%.

La señal existe en bruto. El turnover cobra.

Código, rejilla de fragilidad y ranking actual, reproducibles:
[enlace al sitio, sección XVI]

Análisis y educación, no asesoramiento de inversión. Rentabilidad
pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/momentum_summary.json`.
- Si prefieres LinkedIn, el mismo texto funciona sin partir; en X
  habría que trocearlo en 3-4 posts (puedo prepararlo si apruebas).
