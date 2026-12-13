# Borrador — Sentimiento y deuda de margen (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones XLIII–XLIV del sitio,
  `macro/consumer_sentiment.py`, `macro/margin_debt.py`,
  FRED UMCSENT al 2026-10 y FINRA margin statistics al 2026-11.
  Análisis/educación, no asesoramiento.

## Texto propuesto

Sentimiento Michigan: 48.0, percentil 0.3 desde 1978, 15 meses
seguidos bajo 60. Y el paro en 4.0%. El consumidor está en modo
recesión sin recesión laboral.

Históricamente ese pesimismo fue contrarian: con sentimiento
<60, SPY rindió después +20.0% mediano a 12 meses (24 meses,
solapados) frente a +11.7% con sentimiento >100. Muestra
extrema corta: no es una ley.

Deuda de margen FINRA: $1,361 mil millones, +12.1% i.a. pero
−9.4% desde el máximo de junio de 2026. Nominal sin escalar:
el «récord» crece con el mercado.

Cuando el margen crecía ≥20% i.a., SPY +12m mediano fue
+10.5%; cuando el margen caía, +16.1%. El apalancamiento sigue
al mercado (corr. i.a. 0.80), no lo lidera.

Código y datos, reproducibles: [enlace al sitio, secciones
XLIII–XLIV]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/sentiment_summary.json` y
  `outputs/margin_summary.json`.
- Forward solapado, régimen rezagado un mes; FINRA publica con
  ~3 semanas de rezago y el saldo es nominal sin deflactar.
