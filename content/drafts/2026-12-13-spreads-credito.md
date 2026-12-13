# Borrador — Spreads de crédito (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: sección XXXV del sitio, `macro/credit_spreads.py`,
  FRED (Moody's BAA10Y/AAA10Y + ICE BofA OAS) al 2026-12-10 +
  yfinance HYG/LQD/IEF. Análisis/educación, no asesoramiento.

## Texto propuesto

El spread es el precio del miedo a impagar, y hoy pagan poco por
él: Baa de Moody's en 1.56 pp sobre el Tesoro 10a — percentil 10
desde 1986 (mediana 2.13 pp, máximo 6.16 pp en diciembre de
2008). El OAS high yield ICE está en 3.76 pp.

Con LGD del 60%, el impago anual de equilibrio del HY es 6.27%:
por debajo el spread compensa, por encima no. Y eso sin efecto
precio si el spread se abre.

Cotizado desde 2007: HYG CAGR 4.71% con DD −34.2% y correlación
0.68 con SPY; en la GFC −32.9%. Meter 20% HYG en la pata de bonos
de un 60/40 subió el CAGR (7.76% → 8.03%) y empeoró el DD
(−34.0% → −40.6%): beta de bolsa con cupón.

Cuando el spread estuvo ancho (quintil alto), HYG rindió después
+11.6% mediano a 1 año contra +6.8% con spread estrecho. El
spread ancho paga porque el pánico ya ocurrió.

Código y datos, reproducibles: [enlace al sitio, sección XXXV]

Análisis y educación, no asesoramiento de inversión. Rentabilidad
pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/credit_summary.json`.
- El OAS ICE BofA en FRED solo trae ~3 años por licencia (desde
  2023-12-12); la historia larga es Moody's grado de inversión.
  Declarado en el sitio.
