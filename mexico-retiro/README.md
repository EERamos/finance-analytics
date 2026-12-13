# Retiro en México: simulador educativo

Página: `docs/herramientas/retiro-mexico.html` (+ `retiro-mexico.js`, matemática
pura reutilizable y testeable). Sin enlace desde el índice todavía: lo agrega
quien haga el push en lote.

## Reglas usadas (consultadas el 2026-12-13)

- **LISR art. 151 fr. V** (SAT, deducciones personales): aportaciones
  complementarias/voluntarias a la Afore y a PPR autorizado, deducibles si
  permanecen hasta los 65 años o invalidez/incapacidad. Tope: menor entre
  10% del ingreso acumulable y 5 UMA anuales. Tope compartido Afore+PPR y
  fuera del tope general de deducciones personales. CFDI D06.
  https://www.sat.gob.mx/minisitio/DeduccionesPersonales/aportaciones_complementarias.html
- **UMA 2026** (INEGI): $117.31 diaria, $3,566.22 mensual, $42,794.64 anual;
  5 UMA anuales = $213,973.20. https://www.inegi.org.mx/temas/uma/
- **LISR art. 185** (SAT): cuentas personales especiales para el ahorro,
  tope fijo $152,000/año, CFDI D09; al retirar, todo se acumula como ingreso
  (diferimiento, no exención).
  https://www.sat.gob.mx/minisitio/DeduccionesPersonales/cuentas_ahorro.html
- **Salida a los 65 (vía 151)**: una exhibición exenta hasta 90 UMA anuales
  ($3,851,517.60 con UMA 2026), excedente con retención provisional 20%;
  pagos periódicos con exención de pensiones art. 93 fr. IV (15 UMA diarias
  sumando pensiones). Retiro anticipado sin invalidez: ingreso acumulable
  con retención provisional 20%.
- **Siefores** (CONSAR/gob.mx): 10 generacionales por año de nacimiento,
  cada vez más conservadoras; el voluntario puede ir a una Siefore adicional
  con comisión distinta, normalmente mayor.
  https://www.gob.mx/consar/articulos/rendimientos-siefore-basica-y-adicional
- **Tarifa anual 2026** art. 152, Anexo 8 RMF 2026 (DOF 28-12-2025),
  transcrita en `retiro-mexico.js`.

## Modelo

Edad, ingreso, aportación mensual, saldo inicial, rendimiento, inflación,
crecimiento de aportación/ingreso, vía del PPR (151/185), reinversión del ISR
ahorrado, costos anuales por escenario, UMA y tasas de salida: todo editable.
Beneficio anual = ISR(ingreso) − ISR(ingreso − deducible) con tarifa indexada
por la inflación supuesta. Saldo neto a los 65 en pesos nominales y de hoy.
Educación, no asesoría fiscal ni de inversión; supuestos visibles en la página.

## Ejemplo (defaults de la página)

35 años, ingreso $720,000/año, $5,000/mes creciendo 3%, rendimiento 8%,
inflación 4%, costos 0.6% Afore / 1.2% PPR / 0.2% cuenta, ISR ahorrado
reinvertido: beneficio año 1 $17,427 (deducible $60,000, tope $72,000);
neto a los 65 en pesos de hoy: Afore $3,278,972, PPR $2,967,352,
cuenta libre $2,634,362. Aportado de bolsillo $2,854,525 nominal acumulado.

## Verificación

```bash
node --check docs/herramientas/retiro-mexico.js
node tests/test_retiro_mexico.js   # OK
```

Sin captura visual (sin navegador en la VM): sintaxis, tests de la matemática
y revisión de código. Pendiente ojo humano en desktop y móvil.
