# Borrador — Intereses ya pesan más que defensa y las netas restan 3,2 pp (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CXLIII–CXLIV del sitio,
  `macro/federal_expenditure_composition.py`,
  `macro/net_exports_contribution.py`, FRED serie a serie.
  Análisis/educación, no asesoramiento.

## Texto propuesto

¿En qué se va el gasto federal de EE. UU.? Al 2026-09, 23,9%
del PIB (percentil 92 desde 1947). Por función: salud
(Medicare+Medicaid) 31,0% del gasto, Seguridad Social 21,0%,
intereses 16,8% y defensa 15,6%. Intereses ya pesan 1,2 pp
más que defensa; en 1947–1969 defensa era el 63,6% mediano.

¿Y el sector exterior? Las exportaciones netas restaron
−3,21 pp (percentil 1,3) a un PIB real de +4,3% SAAR: sin
exterior, +7,51 pp. Mediana histórica −0,11 pp y positivas
solo el 43,1% de trimestres. Contribución, no señal:
forward SPY −0,007.

Código y datos, reproducibles: [enlace al sitio, secciones CXLIII–CXLIV]

Análisis y educación, no asesoramiento de inversión.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/fedexp_summary.json`
  y `outputs/netexports_summary.json`.
- Defensa es consumo+inversión (FDEFX) y salud incluye la
  parte estatal de Medicaid: proxies declarados, no suman
  100 (84,3% asignado aproximado). Flujos ya en CXXIX,
  impuestos en CXXXIX; apertura CXXX, precios CXXXV,
  volúmenes CXL. Bienes/servicios no existen con código RY
  en FRED: solo total.
