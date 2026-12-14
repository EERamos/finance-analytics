// Tests de las herramientas personales nuevas (docs/herramientas/).
// Extrae el bloque /*CALC-BEGIN*/.../*CALC-END*/ de cada página: el código
// probado es exactamente el que se publica. Uso: node tools/test_herramientas_nuevas.mjs
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
const root = join(dirname(fileURLToPath(import.meta.url)), "..");
function loadCalc(page, names) {
  const html = readFileSync(join(root, "docs/herramientas", page), "utf8");
  const m = html.match(/\/\*CALC-BEGIN\*\/([\s\S]*?)\/\*CALC-END\*\//);
  if (!m) throw new Error(`sin bloque CALC en ${page}`);
  for (const s of ["Copiar enlace", "educación, no asesoría", "URLSearchParams"])
    if (!html.includes(s)) throw new Error(`${page}: falta "${s}"`);
  return new Function(`${m[1]}; return { ${names.join(",")} };`)();
}
let ok = 0, fail = 0;
const eq = (n, got, want, tol = 1) => {
  const good = Math.abs(got - want) <= tol;
  console.log(`${good ? "ok  " : "FAIL"} ${n}: ${got} (esperado ~${want})`);
  good ? ok++ : fail++;
};

// Aguinaldo: 30000, 15 días, año completo, UMA 117.31, tasa 16%
let r = loadCalc("aguinaldo.html", ["calcAguinaldo"]).calcAguinaldo(30000, 15, 12, 117.31, 16, 50, 30);
eq("aguinaldo bruto", r.bruto, 15000); eq("aguinaldo exento 30 UMA", r.exento, 3519.3, 0.01);
eq("aguinaldo ISR", r.isr, 1836.9); eq("aguinaldo neto", r.neto, 13163.1);
eq("aguinaldo reparto suma neto", r.ahorro + r.deuda + r.gasto, r.neto, 0.01);
r = loadCalc("aguinaldo.html", ["calcAguinaldo"]).calcAguinaldo(30000, 15, 6, 117.31, 16, 50, 30);
eq("aguinaldo proporcional 6 meses", r.bruto, 7500);

// ISR sueldo neto: 35000, IMSS 2.5%
r = loadCalc("isr-sueldo-neto.html", ["calcSueldoNeto", "isrAnual2026"]).calcSueldoNeto(35000, 2.5, 0, 0);
eq("ISR mensual estimado 35k", r.isr, 5587.7, 2); eq("neto 35k", r.neto, 28537.3, 2);
eq("tasa efectiva < marginal", r.tasaEfectiva < 21.36 ? 1 : 0, 1, 0);
const isr = loadCalc("isr-sueldo-neto.html", ["isrAnual2026"]);
eq("ISR anual en límite inferior", isr.isrAnual2026(210403.70), 22282.14, 0.01);

// Pensión Ley 97: 1.2M, 25 años, 3%
r = loadCalc("pension-ley97-uma.html", ["calcPension97"]).calcPension97(1200000, 1200, 875, 3566.22, 3, 25);
eq("mensualidad pensión", r.mensualidad, 5669, 5); eq("pensión en UMA", r.enUma, 1.59, 0.01);
eq("semanas faltantes 0", r.faltan, 0, 0);
r = loadCalc("pension-ley97-uma.html", ["calcPension97"]).calcPension97(1200000, 800, 875, 3566.22, 3, 25);
eq("semanas faltantes 75", r.faltan, 75, 0);

// Crédito automotriz: 450k, 20%, 60m, 14%
r = loadCalc("credito-automotriz.html", ["calcAuto"]).calcAuto(450000, 20, 60, 14, 18000, 1);
eq("auto monto", r.monto, 360000); eq("auto mensualidad", r.pago, 8376.57, 0.01);
eq("auto intereses", r.intereses, 142594.22, 0.01); eq("auto costo total > precio", r.costoTotal > 450000 ? 1 : 0, 1, 0);

// Crédito personal CAT: 50k, 24m, 36%, comisión 3%, seguro 100
r = loadCalc("credito-personal-cat.html", ["calcPersonal"]).calcPersonal(50000, 24, 36, 3, 100);
eq("personal mensualidad", r.pago, 3052, 3); eq("personal CAT > tasa nominal", r.cat > 36 ? 1 : 0, 1, 0);
eq("personal CAT ~52.9%", r.cat, 52.9, 0.5); eq("personal recibido", r.recibido, 48500);

// Ahorro meta: 200k, 40k, 24m, 8%
r = loadCalc("ahorro-meta-fecha.html", ["calcMeta"]).calcMeta(200000, 40000, 24, 8);
eq("meta aportación mensual", r.aport, 5933, 5);
eq("meta aportado + rendimiento = meta", r.aportado + r.rendimiento, 200000, 0.01);
r = loadCalc("ahorro-meta-fecha.html", ["calcMeta"]).calcMeta(200000, 40000, 24, 0);
eq("meta sin rendimiento", r.aport, 160000 / 24, 0.01);

// Inflación canasta personal (ejemplo de la página)
r = loadCalc("inflacion-canasta-personal.html", ["calcCanasta"]).calcCanasta(8000, 6, 12000, 4, 4000, 5, 3000, 7, 5000, 3.5);
eq("canasta total", r.total, 32000); eq("inflación personal", r.inflacion, 4.83, 0.01);
eq("canasta en 5 años", r.en5, 40556.85, 0.01);

// Remesas: 500 USD, ref 18.50, comisión 5, margen 2%
r = loadCalc("remesas-usd.html", ["calcRemesa"]).calcRemesa(500, 18.5, 5, 2, 0);
eq("remesa reciben", r.reciben, 8974.35, 0.5); eq("remesa costo %", r.costoPct, 3.0, 0.05);
eq("remesa tipo efectivo", r.tipoEfectivo, 17.95, 0.01);
r = loadCalc("remesas-usd.html", ["calcRemesa"]).calcRemesa(500, 18.5, 0, 0, 0);
eq("remesa sin costo = referencia", r.reciben, 9250, 0.01);

console.log(`\n${ok} ok, ${fail} fallos`);
process.exit(fail ? 1 : 0);
