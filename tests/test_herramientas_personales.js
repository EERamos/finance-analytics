"use strict";
/* Pruebas sobre la lógica REAL de las 8 herramientas personales:
   extrae el bloque CALC-BEGIN..CALC-END de cada página HTML y lo evalúa. */
const assert = require("assert");
const fs = require("fs");
const path = require("path");
const DIR = path.join(__dirname, "..", "docs", "herramientas");
function load(file, names) {
  const html = fs.readFileSync(path.join(DIR, file), "utf8");
  const m = html.match(/\/\*CALC-BEGIN\*\/([\s\S]*?)\/\*CALC-END\*\//);
  assert.ok(m, file + " sin bloque CALC");
  const fn = new Function(m[1] + "; return {" + names.map(n => n + ":" + n).join(",") + "};");
  return fn();
}
let n = 0;
function ok(cond, msg) { assert.ok(cond, msg); n++; }
function cerca(a, b, tol, msg) { ok(Math.abs(a - b) <= tol, msg + " (" + a + " vs " + b + ")"); }

// 1. PPR simple
const { calcPPR } = load("ppr-simple.html", ["calcPPR"]);
let r = calcPPR(5000, 25, 8, 720000, 30);
cerca(r.deducible, 60000, 0.01, "PPR deducible bajo tope");
cerca(r.tope, 72000, 0.01, "PPR tope 10% ingreso");
cerca(r.devolucionAnual, 18000, 0.01, "PPR devolución 30% supuesto");
cerca(r.aportado, 1500000, 0.01, "PPR aportado");
ok(r.saldo > r.aportado, "PPR saldo > aportado con rendimiento positivo");
r = calcPPR(30000, 10, 0, 4000000, 35); // ingreso alto: manda 5 UMA 2026
cerca(r.tope, 213973.20, 0.01, "PPR tope 5 UMA");
cerca(r.deducible, 213973.20, 0.01, "PPR deducible topado");
ok(r.noDeducible > 0, "PPR excedente no deducible");
cerca(r.saldo, 3600000, 0.01, "PPR rendimiento 0: saldo = aportado");

// 2. Capital de retiro
const { calcCapital } = load("capital-retiro.html", ["calcCapital"]);
r = calcCapital(40000, 4, 500000, 25, 6);
cerca(r.capital, 12000000, 0.01, "Capital 25x gasto anual");
cerca(r.multiplo, 25, 0.001, "Múltiplo regla 4%");
ok(r.aportNecesaria > 14000 && r.aportNecesaria < 15000, "Aportación necesaria ~14.6k");
cerca(calcCapital(40000, 3, 0, 25, 6).capital, 16000000, 0.01, "Regla 3% exige más");
r = calcCapital(10000, 4, 5000000, 10, 0); // ya alcanza
cerca(r.faltante, 0, 0.01, "Sin faltante si ya alcanza");
cerca(r.aportNecesaria, 0, 0.01, "Sin aportación si ya alcanza");

// 3. Fondo de emergencia
const { calcFondo } = load("fondo-emergencia.html", ["calcFondo"]);
r = calcFondo(25000, 6, 40000, 5000);
cerca(r.meta, 150000, 0.01, "Fondo meta 6 meses");
assert.strictEqual(r.mesesParaLlegar, 22); n++;
cerca(r.mesesCubiertosHoy, 1.6, 0.001, "Fondo cobertura hoy");
assert.strictEqual(calcFondo(25000, 3, 100000, 0).mesesParaLlegar, 0); n++;
assert.strictEqual(calcFondo(25000, 6, 0, 0).mesesParaLlegar, Infinity); n++;

// 4. Rentar vs comprar
const { calcRentarComprar } = load("rentar-vs-comprar.html", ["calcRentarComprar"]);
r = calcRentarComprar(18000, 3000000, 20, 10.5, 20, 10, 4, 4, 7, 5, 1);
cerca(r.pago, 23961.12, 1, "Mensualidad hipotecaria ejemplo");
ok(r.patrimonioComprar > r.patrimonioRentar, "Ejemplo: comprar gana a 10 años");
assert.strictEqual(r.equilibrio, 7); n++;
assert.strictEqual(r.serie.length, 10); n++;
const corto = calcRentarComprar(18000, 3000000, 20, 10.5, 20, 2, 4, 4, 7, 5, 1);
ok(corto.patrimonioRentar > corto.patrimonioComprar, "A 2 años rentar gana (costos de compra)");

// 5. Tarjeta pago mínimo
const { calcTarjeta } = load("tarjeta-pago-minimo.html", ["calcTarjeta", "simulaTarjeta"]);
r = calcTarjeta(30000, 55, 6, 200, 3000);
assert.strictEqual(r.minimo.meses, 187); n++;
assert.strictEqual(r.fijo.meses, 14); n++;
ok(r.ahorroIntereses > 70000, "Pago fijo ahorra >70k de intereses");
cerca(r.primerMinimo, 1800, 0.01, "Primer mínimo 6% de 30k");
ok(calcTarjeta(30000, 60, 5, 200, 3000).minimo.nunca, "Mínimo = interés: nunca baja");
cerca(calcTarjeta(10000, 0, 10, 100, 1000).fijo.intereses, 0, 0.01, "Tasa 0: sin intereses");

// 6. CETES vs inflación (supuestos)
const { calcCetes } = load("cetes-vs-inflacion.html", ["calcCetes"]);
r = calcCetes(100000, 9, 4, 5, 0);
cerca(r.nominal, 153862.40, 1, "CETES nominal supuesto");
cerca(r.real, 126463.67, 1, "CETES real en pesos de hoy");
cerca(r.rendimientoRealPct, 4.8077, 0.001, "Rendimiento real (1.09/1.04-1)");
ok(r.colchonReal < 100000, "Colchón pierde poder de compra");
cerca(calcCetes(100000, 4, 4, 5, 0).real, 100000, 0.01, "Tasa = inflación: real plano");
ok(calcCetes(100000, 9, 4, 5, 20).nominal < r.nominal, "Impuesto supuesto reduce nominal");

// 7. Presupuesto 50/30/20
const { calcPresupuesto } = load("presupuesto-503020.html", ["calcPresupuesto"]);
r = calcPresupuesto(50000, 28000, 15000, 7000);
cerca(r.filas[0].pct, 56, 0.001, "Necesidades 56%");
cerca(r.filas[2].diferencia, -3000, 0.01, "Ahorro 3k abajo de meta");
cerca(r.sinAsignar, 0, 0.01, "Todo asignado");
cerca(calcPresupuesto(50000, 25000, 15000, 10000).filas[1].diferencia, 0, 0.01, "En meta exacta");
ok(calcPresupuesto(50000, 30000, 20000, 5000).sinAsignar < 0, "Sobreasignado se detecta");

// 8. GMM deducible/coaseguro
const { calcGMM } = load("gmm-deducible-coaseguro.html", ["calcGMM"]);
r = calcGMM(300000, 5000000, 25000, 10, 50000);
cerca(r.tuTotal, 52500, 0.01, "GMM ejemplo: 25k + 10% de 275k");
cerca(r.aseguradora, 247500, 0.01, "GMM aseguradora ejemplo");
cerca(calcGMM(20000, 5000000, 25000, 10, 50000).tuTotal, 20000, 0.01, "Bajo deducible pagas todo");
r = calcGMM(2000000, 5000000, 25000, 10, 50000); // pega con tope
cerca(r.coaseguro, 50000, 0.01, "Tope de coaseguro manda");
cerca(r.tuTotal, 75000, 0.01, "Deducible + tope");
r = calcGMM(6000000, 5000000, 25000, 10, 50000); // rebasa suma asegurada
ok(r.excedenteSuma > 0 && r.tuTotal > 75000, "Excedente sobre suma asegurada lo pagas tú");

console.log("test_herramientas_personales: OK (" + n + " aserciones, 8 herramientas)");
