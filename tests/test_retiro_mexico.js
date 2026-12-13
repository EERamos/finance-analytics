"use strict";
const assert = require("assert");
const R = require("../docs/herramientas/retiro-mexico.js");

// Tarifa 2026: en el límite inferior de un tramo, ISR = cuota fija del tramo.
assert.ok(Math.abs(R.isrAnual(424353.98) - 67981.92) < 0.01);
assert.strictEqual(R.isrAnual(0), 0);
assert.ok(R.isrAnual(720000) > R.isrAnual(660000));

const base = { edad: 35, ingresoAnual: 720000, aportacionMensual: 5000, saldoInicial: 0,
  rendimiento: 8, inflacion: 4, crecAportacion: 3, crecIngreso: 3, viaPpr: "151",
  reinvertirBeneficio: true, costoAfore: 0.6, costoPpr: 1.2, costoCuenta: 0.2,
  umaAnual: 42794.64, tasaSalida185: 20, tasaGananciaCuenta: 10 };
const r = R.simular(base);
assert.strictEqual(r.anios, 30);
const [afore, ppr, cuenta] = r.escenarios;
// Tope año 1: menor entre 10% de 720k (=72k) y 5 UMA (=213,973.20)
assert.strictEqual(afore.topeAnio1, 72000);
assert.strictEqual(afore.deducibleAnio1, 60000); // 5,000 x 12, todo deducible
assert.ok(afore.beneficioAnio1 > 10000 && afore.beneficioAnio1 < 25000, afore.beneficioAnio1);
assert.strictEqual(cuenta.beneficioAnio1, 0);
// Mismo beneficio fiscal Afore/PPR por el 151; gana el de menor costo.
assert.ok(Math.abs(afore.beneficioTotal - ppr.beneficioTotal) < 0.01);
assert.ok(afore.netoReal > ppr.netoReal);
assert.ok(afore.netoReal > cuenta.netoReal);
assert.ok(afore.netoNominal > afore.netoReal); // inflación positiva
assert.strictEqual(afore.serieReal.length, 31);

// Ingreso alto: manda el tope de 5 UMA.
const alto = R.simular({ ...base, ingresoAnual: 4000000, aportacionMensual: 30000 });
assert.ok(Math.abs(alto.escenarios[0].topeAnio1 - 213973.20) < 0.01);
assert.ok(Math.abs(alto.escenarios[0].deducibleAnio1 - 213973.20) < 0.01);

// Vía 185: tope fijo 152,000 e impuesto a la salida sobre todo el saldo.
const r185 = R.simular({ ...base, viaPpr: "185", aportacionMensual: 20000 });
assert.strictEqual(r185.escenarios[1].topeAnio1, 152000);
assert.ok(r185.escenarios[1].impuestoSalida > 0);

// Sin reinvertir, el beneficio no entra al saldo.
const sin = R.simular({ ...base, reinvertirBeneficio: false });
assert.ok(sin.escenarios[0].saldoNominal < afore.saldoNominal);

console.log("test_retiro_mexico: OK");
console.log(JSON.stringify(r.escenarios.map(e => ({
  nombre: e.nombre, beneficioAnio1: Math.round(e.beneficioAnio1),
  beneficioTotal: Math.round(e.beneficioTotal), aportado: Math.round(e.aportado),
  netoNominal: Math.round(e.netoNominal), netoReal: Math.round(e.netoReal),
  impuestoSalida: Math.round(e.impuestoSalida) })), null, 1));
