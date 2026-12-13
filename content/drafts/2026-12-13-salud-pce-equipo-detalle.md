# Borrador — Hospitales mandan e información se come el capex (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CLXXI–CLXXII del sitio,
  `macro/pce_health_detail.py`,
  `macro/equipment_transport_industrial.py`, FRED serie
  a serie. Análisis/educación, no asesoramiento.

## Texto propuesto

Salud PCE por dentro, anual 2025 (el detalle
trimestral no existe en FRED, declarado): hospitales
45,17% de la salud, 65,76% de hospitales+médicos
(ratio 1,92×), contra médicos 23,51%. En 1929–1969
los médicos mandaban (40,03% mediano) y la salud era
5,88% del PCE; hoy 17,10%. Forward SPY 0,245:
composición, no señal.

¿Y el equipo por dentro? Información 45,75% del
equipo y +41,74% i.a. nominal; industrial 19,63%,
transporte 17,26% (−1,90% i.a.), otro 17,35%.
Transporte es 46,79% de transporte+industrial
(percentil 28 desde 1947). Forward SPY −0,096.

Código y datos, reproducibles: [enlace al sitio, secciones CLXXI–CLXXII]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/pcehealth_summary.json`
  y `outputs/equipdetail_summary.json`.
- FRED DHSP/DPHY anuales vivos y trimestrales muertos,
  A681/A680/Y034/A862/Y033 vivos, verificados serie a
  serie 2026-12-13. Total salud en CLV, equipo/IP en CLX.
