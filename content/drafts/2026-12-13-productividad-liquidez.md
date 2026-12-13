# Borrador — Productividad y liquidez (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones LXIV–LXV del sitio,
  `macro/productivity_unit_labor.py`, `macro/money_liquidity.py`,
  FRED al 2026Q3 (productividad), 2026-10 (M2) y 2026-12-09
  (balance Fed). Análisis/educación, no asesoramiento.

## Texto propuesto

La productividad es el antiinflacionario sin coste: +2,39%
interanual en 2026Q3, con coste laboral unitario +1,77% y
compensación real +0,73%. Desde 1947 la productividad se
multiplicó por 5,5 y la compensación real por 3,2 (ratio 58,5;
en 1973 era 94,4) — con la letra pequeña de que cada serie usa
su deflactor. Y el coste unitario coincide con el IPC
(corr. 0,81 contemporánea), no lo adelanta.

Liquidez: M2 +5,89% interanual, balance de la Fed 6,74 billones
USD (−24,6% bajo su pico) y repo inverso casi vacío. ¿Adelanta
a la bolsa? No: correlación de M2 con SPY a 12 meses −0,02
contemporánea y −0,08 forward. La liquidez llega cuando la
crisis ya golpeó; en bucket QT el SPY +12m mediano fue +16,8%.

Código y datos, reproducibles: [enlace al sitio, secciones LXIV–LXV]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/productivity_summary.json` y
  `outputs/liquidity_summary.json`.
- Brecha con deflactores distintos; M2 redefinida en 2020;
  buckets forward solapados, no causalidad.
