# Borrador — Condiciones NFCI y Phillips salarial (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones LXXIX–LXXX del sitio,
  `macro/financial_conditions.py`, `macro/wage_phillips.py`,
  FRED al 2026-12-04 (NFCI) y 2026-11 (paro/salario).
  Análisis/educación, no asesoramiento.

## Texto propuesto

Condiciones financieras flojas: NFCI en −0,42 (percentil 47 desde
1971). Como señal de bolsa es débil (correlación −0,04 con SPY a
12 meses y el bucket muy restrictivo rebota porque el castigo ya
ocurrió), pero ordena la recesión: con NFCI >0,5 hubo recesión en
el año siguiente el 68% de los meses, contra 7% con NFCI <−0,5.

Phillips salarial: paro 4,0%, ECI +3,4% interanual, salario medio
+3,0% contra IPC +3,7%. La pendiente del ECI es estable antes y
después de 2020 (−0,22 → −0,25, con intercepto más alto); la del
salario medio se rompió (−0,16 → +0,19), en gran parte composición.

Código y datos, reproducibles: [enlace al sitio, secciones LXXIX–LXXX]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/nfci_summary.json` y
  `outputs/phillips_summary.json`.
- Buckets NFCI solapados y con solo 30 meses restrictivos en la era
  SPY; Phillips descriptiva, no causal; ECI interanual desde 2002.
