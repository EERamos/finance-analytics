# Borrador — Seguros en mínimo y salud manda (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CLXXXVII–CLXXXVIII del sitio,
  `macro/pce_financial_detail.py`,
  `macro/structures_health_education.py`, FRED serie
  a serie. Análisis/educación, no asesoramiento.

## Texto propuesto

Finanzas PCE por dentro, anual 2025 (el detalle
trimestral no existe en FRED, declarado): seguros
32,88% del total, mínimo histórico (ratio 0,49×
sobre el resto, percentil 1 desde 1929), contra
imputados sin pago —depositario y otros— 34,93%
y cargos y comisiones 32,19%. El total es 7,90%
del PCE. Forward SPY 0,15: composición, no señal.

¿Y las estructuras por dentro, anual 2025? Salud
70,94% de salud+educación (ratio 2,44×, percentil
66 desde 1929) contra educación 29,06%; salud
+6,89% i.a. nominal y educación −0,99%.

Código y datos, reproducibles: [enlace al sitio, secciones CLXXXVII–CLXXXVIII]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/pcefin_summary.json`
  y `outputs/structhealthed_summary.json`.
- FRED DIFS/DINS/DIMP/DOFI anuales vivos e identidad
  exacta; DINS/DIMP/DOFI trimestrales muertos y
  W032/W044 anuales vivos con trimestrales muertos,
  verificados serie a serie 2026-12-13. Total
  financiero en CLV, oficina/alojamiento en CLXXXIV.
  DIMP no es depósito puro.
