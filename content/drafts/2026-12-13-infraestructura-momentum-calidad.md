# Borrador — PAVE/IGF y MTUM vs QUAL (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones XCVI–XCVII del sitio,
  `strategies/infrastructure_rates.py`,
  `strategies/momentum_quality_live.py`, yfinance/FRED al
  2026-11 (mensual). Análisis/educación, no asesoramiento.

## Texto propuesto

¿Infraestructura como activo defensivo? PAVE rindió 14,7% anual
desde 2017 contra 14,2% de SPY, pero con vol 22,7%, beta a SPY
1,25 y drawdown mensual −31%: acción cíclica. Su beta a tipos
cambió de signo (+0,3%/pp completa, −1,9 rodante, −4,0 en
2023–corte). IGF, global, rindió 7,8% con yield 3,0%; en bloque
largo desde 2007, 4,7% anual y drawdown −53%: con GFC, la foto
defensiva se rompe.

¿Momentum y calidad se complementan? MTUM 13,8% anual contra
QUAL 13,3% desde 2013, SPY 13,5% en medio. Pero corr. 0,82 y
betas a SPY ~1,0 los dos: misma beta, distinto nombre. MTUM
captura 0,87 en bajada contra 0,98 en subida; QUAL, simétrico.
Mezclar reparte el nombre, no el riesgo.

Código y datos, reproducibles: [enlace al sitio, secciones XCVI–XCVII]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/infra_summary.json` y
  `outputs/momqual_summary.json`.
- Beta descriptiva sin alfa; yield de distribución TTM, no SEC;
  PAVE/MTUM/QUAL sin GFC en muestra.
