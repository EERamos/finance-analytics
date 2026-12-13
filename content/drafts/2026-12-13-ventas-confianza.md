# Borrador — Grupo de control/PCE y confianza empresarial (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones LXXXIX–XC del sitio,
  `macro/retail_control_pce.py`, `macro/business_confidence_proxy.py`,
  FRED al 2026-09 (ventas), 2026-10 (PCE) y 2026-11 (encuestas).
  Análisis/educación, no asesoramiento.

## Texto propuesto

El grupo de control de ventas minoristas crece +7,6% anualizado a
3 meses (+5,5% interanual) y el PCE real +2,5% interanual. Pero el
control coincide con el consumo, no lo adelanta: correlación 0,03
con el PCE real de los 3 meses siguientes. Donde sí ordena es en
recesión: 36% de cuota tras contracción del control contra 5% tras
crecimiento fuerte. Y ojo al titular: la gasolina +27% interanual
mueve el minorista total sin mover el control.

Sin NFIB en FRED (verificado: no hay serie), la fábrica encuestada
respira: Filadelfia +6,3 y Empire State +7,8. Históricamente ese
bucket dio producción industrial +2,2% anualizada a 6 meses y 12%
de cuota de recesión; el bucket de contracción, +0,2% y 59%. La
bolsa, en cambio, rindió más tras el pesimismo (+10% a 6 meses).

Código y datos, reproducibles: [enlace al sitio, secciones LXXXIX–XC]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/retailpce_summary.json` y
  `outputs/bizconf_summary.json`.
- PCE real = nominal/PCEPI (aprox.); proxy manufacturero declarado,
  no NFIB ni CEO; buckets rezagados y solapados.
