# Borrador — Inventarios que suman al PIB y duraderos en cuota baja (NO PUBLICAR sin aprobación de Eduardo)

- Estado: borrador listo para revisión. No publicado.
- Canal sugerido: X (hilo corto) o LinkedIn (mismo texto, un bloque).
- Fuente: secciones CXIV–CXV del sitio,
  `macro/inventory_gdp_contribution.py`,
  `macro/pce_durables_share.py`, FRED serie a serie.
  Análisis/educación, no asesoramiento.

## Texto propuesto

¿Acumular inventarios anuncia algo? Aportaron +0,1 pp al
crecimiento real del PIB (antes −0,3 pp; flujo nominal 26,2 miles
M SAAR). Es aritmética del PIB, no una señal: corr. 0,42 con el
crecimiento contemporáneo y solo 0,08 forward con SPY a 4
trimestres. Liquidar existencias, de hecho, precedió al PIB más
fuerte (+5,7% mediano a 4 trimestres): marca el golpe ya dado.

¿Y lo posponible? Los duraderos son el 10,8% del PCE, percentil
18 contra máximo 16,4% en 1986, con servicios ya en el 68,8%.
Crecen +4,0% real interanual aproximado. El desplome real
(<−5%) marcó recesión el 41% de las veces pero SPY rindió
+29,5% mediano a 12 meses; el boom (>5%), solo +0,3%. Ciclo
maduro no es lo mismo que bolsa mala inmediata.

Código y datos, reproducibles: [enlace al sitio, secciones CXIV–CXV]

Análisis y educación, no asesoramiento de inversión ni fiscal.
Rentabilidad pasada no garantiza rentabilidad futura.

## Notas para Eduardo

- Cifras verificadas contra `outputs/inventorygdp_summary.json`
  y `outputs/durables_summary.json`.
- Ratio inventarios/ventas ya en LXXV y bienes PCE en LXXXIX
  (pivotes a flujo/contribución y cuota). Buckets historia
  completa, SPY submuestra desde 1993; real de duraderos largo
  aproximado deflactando por su índice de precios.
  DPCERO3M086SBEA no existe con ese id en FRED.
