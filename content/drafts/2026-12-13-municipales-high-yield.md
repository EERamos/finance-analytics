# Borrador — Municipales y high yield (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones LXXVI–LXXVII del sitio,
  `strategies/municipal_bonds.py`, `risk/high_yield_vs_ig.py`,
  yfinance al 2026-11 y OAS FRED al 2026-12-10.
  Análisis/educación, no asesoramiento fiscal ni de inversión.

## Texto propuesto

El municipal no gana por retorno, gana (o no) por impuesto.
Desde 2007 MUB rindió 3,0% anual contra 2,9% de AGG, antes de
impuestos. Con yield de distribución de 3,4% vs 4,2%, el tramo
federal de equilibrio es 19%: por encima compensa el exento,
por debajo el gravable. Yield de distribución, no SEC/YTM, y
sin impuesto estatal: es foto, no constante.

High yield cobra cupón y devuelve precio: HYG carry realizado
+6,2% anual y precio −1,1% desde 2007 (CAGR 4,7%); LQD carry
+3,9% y precio +0,2% (CAGR 3,8%). La diferencia oculta es la
duración: beta a Tesoro 7–10a de 0,79 en LQD contra 0,13 en
HYG. El IG es duración con spread; el HY, bolsa con cupón
(correlación con SPY 0,73).

Código y datos, reproducibles: [enlace al sitio, secciones LXXVI–LXXVII]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/muni_summary.json`
  y `outputs/highyield_summary.json`.
- Tramo fiscal supuesto e ignora estatal/AMT/NIIT;
  descomposición carry/precio y beta a IEF son proxies
  etiquetados; OAS FRED descargable solo desde 2023-12.
