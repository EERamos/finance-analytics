/* Simulador educativo de retiro en México. Matemática pura, sin datos personales.
   Reglas 2026 citadas en la página: LISR art. 151 fr. V y art. 185 (SAT),
   UMA 2026 (INEGI), tarifa anual 2026 (Anexo 8 RMF). No es asesoría. */
(function (root) {
  "use strict";
  // Tarifa anual 2026, art. 152 LISR (Anexo 8 RMF 2026, DOF 28-12-2025):
  // [límite inferior, cuota fija, % sobre excedente]
  var TARIFA_2026 = [
    [0.01, 0, 1.92], [10135.12, 194.59, 6.40], [86022.12, 5051.37, 10.88],
    [151176.20, 12140.13, 16.00], [175735.67, 16069.64, 17.92],
    [210403.70, 22282.14, 21.36], [424353.98, 67981.92, 23.52],
    [668840.15, 125485.07, 30.00], [1276925.99, 307910.81, 32.00],
    [1702567.98, 444116.23, 34.00], [5107703.93, 1601862.46, 35.00]
  ];
  function isrAnual(base, factorIndexacion) {
    if (!(base > 0)) return 0;
    var f = factorIndexacion || 1, tramo = TARIFA_2026[0];
    for (var i = 0; i < TARIFA_2026.length; i++) {
      if (base >= TARIFA_2026[i][0] * f) tramo = TARIFA_2026[i];
    }
    return tramo[1] * f + (base - tramo[0] * f) * tramo[2] / 100;
  }
  function simular(o) {
    var anios = Math.max(0, Math.min(60, Math.round(65 - o.edad)));
    var escenarios = [
      { id: "afore", nombre: "Afore voluntaria deducible", costo: o.costoAfore, via: "151" },
      { id: "ppr", nombre: o.viaPpr === "185" ? "PPR / cuenta art. 185" : "PPR art. 151", costo: o.costoPpr, via: o.viaPpr },
      { id: "cuenta", nombre: "Cuenta de inversión sin beneficio", costo: o.costoCuenta, via: "ninguna" }
    ];
    escenarios.forEach(function (e) {
      var saldo = o.saldoInicial, aportado = o.saldoInicial, beneficioTotal = 0,
          beneficioAnio1 = 0, deducibleAnio1 = 0, serieReal = [saldo], serieAportado = [aportado];
      var rMensual = Math.pow(1 + (o.rendimiento - e.costo) / 100, 1 / 12) - 1;
      for (var a = 0; a < anios; a++) {
        var ingreso = o.ingresoAnual * Math.pow(1 + o.crecIngreso / 100, a);
        var aportAnual = o.aportacionMensual * 12 * Math.pow(1 + o.crecAportacion / 100, a);
        var umaAnual = o.umaAnual * Math.pow(1 + o.inflacion / 100, a);
        var deducible = 0;
        if (e.via === "151") deducible = Math.min(aportAnual, 0.10 * ingreso, 5 * umaAnual);
        if (e.via === "185") deducible = Math.min(aportAnual, 152000); // tope fijo en pesos, sin indexar en el modelo
        // Beneficio: ISR que se deja de pagar ese año. Tarifa indexada con la
        // inflación supuesta; ingreso = base antes de esta deducción, sin otras.
        var factor = Math.pow(1 + o.inflacion / 100, a);
        var beneficio = deducible > 0 ? Math.max(0, isrAnual(ingreso, factor) - isrAnual(ingreso - deducible, factor)) : 0;
        if (a === 0) { beneficioAnio1 = beneficio; deducibleAnio1 = deducible; }
        beneficioTotal += beneficio;
        for (var m = 0; m < 12; m++) {
          saldo = saldo * (1 + rMensual) + aportAnual / 12;
        }
        aportado += aportAnual;
        if (o.reinvertirBeneficio && beneficio > 0) saldo += beneficio; // al cierre del año, sin segunda deducción
        serieReal.push(saldo / Math.pow(1 + o.inflacion / 100, a + 1));
        serieAportado.push(aportado / Math.pow(1 + o.inflacion / 100, a + 1));
      }
      var uma65 = o.umaAnual * Math.pow(1 + o.inflacion / 100, anios);
      var impuestoSalida = 0, exento = 0;
      if (e.via === "151") {           // una exhibición a los 65: exento 90 UMA anuales, excedente al 20% (retención aprox.)
        exento = Math.min(saldo, 90 * uma65);
        impuestoSalida = Math.max(0, saldo - exento) * 0.20;
      } else if (e.via === "185") {    // todo se acumula al retirar: tasa editable como aproximación
        impuestoSalida = saldo * o.tasaSalida185 / 100;
      } else {                          // ganancia sobre lo aportado, tasa editable según instrumento
        impuestoSalida = Math.max(0, saldo - aportado) * o.tasaGananciaCuenta / 100;
      }
      var neto = saldo - impuestoSalida;
      var deflactor = Math.pow(1 + o.inflacion / 100, anios);
      e.anios = anios; e.aportado = aportado; e.saldoNominal = saldo;
      e.impuestoSalida = impuestoSalida; e.exento = exento; e.netoNominal = neto;
      e.netoReal = neto / deflactor; e.saldoReal = saldo / deflactor;
      e.beneficioAnio1 = beneficioAnio1; e.deducibleAnio1 = deducibleAnio1;
      e.beneficioTotal = beneficioTotal; e.serieReal = serieReal; e.serieAportado = serieAportado;
      e.topeAnio1 = e.via === "151" ? Math.min(0.10 * o.ingresoAnual, 5 * o.umaAnual)
                   : e.via === "185" ? 152000 : 0;
    });
    return { anios: anios, escenarios: escenarios };
  }
  var api = { TARIFA_2026: TARIFA_2026, isrAnual: isrAnual, simular: simular };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.RetiroMX = api;
})(typeof window !== "undefined" ? window : globalThis);
