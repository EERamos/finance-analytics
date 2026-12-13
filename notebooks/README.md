# Notebooks

Los scripts de `strategies/`, `risk/`, `macro/` y `valuation/` son la
fuente canónica: cada uno regenera su `docs/*-data.js` y su
`outputs/*_summary.json` y se valida en `tests/`. Los notebooks de
esta carpeta son solo para explorar esos outputs sin tocar las cifras
publicadas.

- `factores_y_escalera.ipynb` — ola 7 (XXIV–XXV): factores y escalera/prima realizada.
- `fed_model_y_secuencia.ipynb` — ola 7 (XXVI–XXVII): Fed model y secuencia/glidepaths.
  Ambos sin outputs guardados; sus celdas se ejecutan en `tests/test_wave7.py`.
- `estacionalidad_y_diversificadores.ipynb` — ola 8 (XXVIII–XXIX):
  estacionalidad y REITs/commodities en un 60/40.
- `hibridos_y_tips.ipynb` — ola 8 (XXX–XXXI): convertibles/preferentes
  y TIPS/breakeven (FRED). Ambos sin outputs guardados; sus celdas se
  ejecutan en `tests/test_wave8.py`.
- `internacional_y_efectivo.ipynb` — ola 9 (XXXII–XXXIII):
  internacional/emergentes y efectivo en términos reales (FRED).
- `covered_call_y_credito.ipynb` — ola 9 (XXXIV–XXXV): JEPI/QYLD
  y spreads de crédito (FRED). Ambos sin outputs guardados; sus
  celdas se ejecutan en `tests/test_wave9.py`.
- `inflacion_y_dolar.ipynb` — ola 10 (XXXVI–XXXVII): regímenes
  de inflación (FRED IPC) y de dólar DXY.
- `prima_vol_y_convexidad.ipynb` — ola 10 (XXXVIII–XXXIX): prima de
  volatilidad VIX vs realizada y convexidad/inmunización (modelo).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave10.py`.
- `recesion_y_vivienda.ipynb` — ola 11 (XLI–XLII): desempleo/Sahm y
  vivienda (FRED).
- `sentimiento_y_margen.ipynb` — ola 11 (XLIII–XLIV): sentimiento
  Michigan y deuda de margen FINRA. Ambos sin outputs guardados;
  sus celdas se ejecutan en `tests/test_wave11.py`.
- `prima_plazo_y_riesgo.ipynb` — ola 12 (XLV–XLVI): prima por plazo
  ACM/curva y prima de riesgo CAPE/Gordon (FRED/Shiller).
- `small_value_y_petroleo.ipynb` — ola 12 (XLVII–XLVIII): small-cap/
  value en vivo y shock petrolero WTI/XLE. Ambos sin outputs
  guardados; sus celdas se ejecutan en `tests/test_wave12.py`.
- `amplitud_laboral_y_sloos.ipynb` / `equiponderado_y_cobre_oro.ipynb`
  — ola 13 (XLIX–LII). `balance_hogar_y_manufactura.ipynb` /
  `carry_mxn_y_colas.ipynb` — ola 14 (LIV–LVII).
- `fiscal_y_comercio.ipynb` — ola 15 (LIX–LX): sostenibilidad fiscal
  y comercio/pass-through (FRED).
- `energia_limpia_y_correlacion.ipynb` — ola 15 (LXI–LXII): XLE vs
  ICLN/TAN y correlación bono-acción por régimen. Ambos sin outputs
  guardados; sus celdas se ejecutan en `tests/test_wave15.py`.
- `productividad_y_liquidez.ipynb` — ola 16 (LXIV–LXV):
  productividad/coste laboral y M2/balance de la Fed (FRED).
- `asequibilidad_y_rendimientos.ipynb` — ola 16 (LXVI–LXVII):
  precio/ingreso y alquiler/OER, rendimientos DE/JP cubiertos.
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave16.py`.
- `credito_consumo_y_beneficios.ipynb` — ola 17 (LXIX–LXX):
  crédito revolving/no revolving y cuota de beneficio (FRED).
- `deuda_emergente_y_bitcoin.ipynb` — ola 17 (LXXI–LXXII):
  EMB vs EMLC y beta al dólar; BTC vol/correlación/recuperación.
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave17.py`.
- `ahorro_e_inventarios.ipynb` — ola 18 (LXXIV–LXXV):
  tasa de ahorro/excedente e inventarios/ventas (FRED).
- `municipales_y_high_yield.ipynb` — ola 18 (LXXVI–LXXVII):
  MUB vs AGG con tramo supuesto; HYG vs LQD descompuesto.
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave18.py`.
- `condiciones_y_phillips.ipynb` — ola 19 (LXXIX–LXXX):
  NFCI/ANFCI contra SPY forward y recesión; ECI/AHE contra paro.
- `mineras_y_schd.ipynb` — ola 19 (LXXXI–LXXXII):
  GDX vs GLD (beta y decaimiento); SCHD vs SPY/VIG por régimen.
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave19.py`.
- `pib_y_michigan.ipynb` — ola 20 (LXXXIV–LXXXV):
  PIB/GDPNow y regímenes contra SPY; Michigan contra IPC realizado.
- `bancos_tecnologia_y_letras.ipynb` — ola 20 (LXXXVI–LXXXVII):
  XLF/XLK ante Δ10a; cuota de letras Z.1 y escalera SHY/IEF/TLT.
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave20.py`.
- `ventas_pce_y_confianza.ipynb` — ola 21 (LXXXIX–XC):
  grupo de control contra PCE por régimen; Filadelfia/Empire
  State como proxy sin NFIB en FRED.
- `utilities_y_dividendo_internacional.ipynb` — ola 21
  (XCI–XCII): XLU beta a Δ10a por era; VYMI vs VXUS yield/precio.
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave21.py`.
- `jolts_y_amplitud_inflacion.ipynb` — ola 22 (XCIV–XCV):
  contratación contra despidos JOLTS; amplitud de componentes
  del IPC con trimmed mean.
- `infraestructura_y_momentum_calidad.ipynb` — ola 22
  (XCVI–XCVII): PAVE/IGF beta a Δ10a por era; MTUM vs QUAL
  captura y mezcla. Ambos sin outputs guardados; sus celdas se
  ejecutan en `tests/test_wave22.py`.
- `capex_y_pipeline_ppi.ipynb` — ola 23 (XCIX–C):
  pedidos core NEWORDER/ANDEVS contra SPY forward; pipeline
  PPI commodities/demanda final hacia el IPC.
- `defensa_y_baja_volatilidad.ipynb` — ola 23 (CI–CII):
  ITA/XAR beta a Δ10a y captura; USMV/SPLV vol, beta y mezcla.
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave23.py`.
- `terminos_y_autos.ipynb` — ola 24 (CIV–CV):
  términos de intercambio IQ/IR; ventas/producción de autos
  contra sentimiento.
- `semiconductores_y_dgro.ipynb` — ola 24 (CVI–CVII):
  SMH/SOXX beta/captura y regresión diaria de SOXL; DGRO vs
  VIG crecimiento de distribución. Ambos sin outputs
  guardados; sus celdas se ejecutan en `tests/test_wave24.py`.
- `construccion_y_ecommerce.ipynb` — ola 25 (CIX–CX):
  gasto residencial contra inicios/empleo; cuota e-commerce
  en pp contra el denominador minorista.
- `ciberseguridad_y_calidad_internacional.ipynb` — ola 25
  (CXI–CXII): CIBR/HACK contra IGV/QQQ; IQLT/VIGI contra VEA,
  distinto del VYMI de la XCII. Ambos sin outputs guardados;
  sus celdas se ejecutan en `tests/test_wave25.py`.
- `inventarios_pib_y_duraderos.ipynb` — ola 26 (CXIV–CXV):
  inventarios como flujo/contribución al PIB (ratio ya en LXXV);
  cuota de duraderos en el PCE (bienes ya en LXXXIX).
- `nube_y_calidad_emergente.ipynb` — ola 26 (CXVI–CXVII):
  SKYY/WCLD contra IGV/QQQ/CIBR; QEMM/DGRE contra EEM, distinto
  de EMLC (LXXI) y VYMI (XCII). Ambos sin outputs guardados;
  sus celdas se ejecutan en `tests/test_wave26.py`.
- `ingreso_personal_y_patrimonio.ipynb` — ola 27 (CXIX–CXX):
  composición del ingreso/cuña fiscal (ahorro ya en LXXIV);
  patrimonio neto Z.1 y efecto riqueza (deuda ya en LIV).
- `robotica_y_small_calidad.ipynb` — ola 27 (CXXI–CXXII):
  ROBO/BOTZ contra IGV/QQQ (nube ya en CXVI, IRBO no existe);
  DGRS/XSHD contra IWM (small/value ya en XLVII). Ambos sin
  outputs guardados; sus celdas se ejecutan en
  `tests/test_wave27.py`.
- `margen_e_inversion_empresarial.ipynb` — ola 28 (CXXIV–CXXV):
  margen no financiero sobre valor añadido (cuota GDI ya en
  LXX); equipo/estructuras/IP sobre PIB (pedidos ya en XCIX).
- `genomica_y_midcap_calidad.ipynb` — ola 28 (CXXVI–CXXVII):
  ARKG/IDNA contra XBI/IBB; XMHQ/DON contra IJH con GFC
  (small calidad ya en CXXII). Ambos sin outputs guardados;
  sus celdas se ejecutan en `tests/test_wave28.py`.
- `gobierno_y_apertura_comercial.ipynb` — ola 29
  (CXXIX–CXXX): flujos públicos sobre PIB (deuda/déficit ya
  en LIX); apertura bruta bienes/servicios (balanza ya en LX).
- `espacio_y_calidad_large.ipynb` — ola 29 (CXXXI–CXXXII):
  UFO/ARKX contra ROKT (defensa ya en CI); QUAL/SPHQ con
  MTUM solo contraste (MTUM vs QUAL ya en XCVII). Ambos sin
  outputs guardados; sus celdas se ejecutan en
  `tests/test_wave29.py`.
- `impuestos_y_precios_comercio.ipynb` — ola 30
  (CXXXIV–CXXXV): composición fiscal estatal/local (flujos ya
  en CXXIX); precios BEA bienes contra servicios (apertura ya
  en CXXX, términos BLS en CIV).
- `cannabis_y_valor_large.ipynb` — ola 30 (CXXXVI–CXXXVII):
  MSOS/YOLO contra MJ; VTV/IVE con IWD solo contraste (valor
  Russell ya en XXIV/XLVII). Ambos sin outputs guardados; sus
  celdas se ejecutan en `tests/test_wave30.py`.
- `impuestos_federales_y_volumenes_comercio.ipynb` — ola 31
  (CXXXIX–CXL): composición fiscal federal (flujos ya en
  CXXIX, E/L en CXXXIV); volúmenes reales BEA bienes contra
  servicios (apertura ya en CXXX, precios en CXXXV).
- `apuestas_y_crecimiento_large.ipynb` — ola 31
  (CXLI–CXLII): BETZ/PEJ contra XLY (LCA/BJK muertos en
  Yahoo); VUG/IVW con IWF solo contraste (crecimiento
  Russell ya en XXIV). Ambos sin outputs guardados; sus
  celdas se ejecutan en `tests/test_wave31.py`.
- `gasto_federal_y_exportaciones_netas.ipynb` — ola 32
  (CXLIII–CXLIV): gasto federal por función (flujos ya en
  CXXIX, impuestos en CXXXIX); contribución neta al PIB
  (apertura CXXX, precios CXXXV, volúmenes CXL).
- `esports_y_mercado_total.ipynb` — ola 32 (CXLV–CXLVI):
  NERD/HERO contra ESPO; VTI/ITOT contra SPY con GFC.
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave32.py`.
- `gasto_estatal_y_contribuciones_domesticas.ipynb` — ola 33
  (CXLVII–CXLVIII): gasto E/L por función (flujos ya en
  CXXIX, impuestos E/L en CXXXIV); contribuciones C/I/G
  (netas ya en CXLIV).
- `cuantica_y_mercado_extendido.ipynb` — ola 33 (CXLIX–CL):
  QTUM/QQQ con WQTM vivo en bloque corto propio; VXF/SPTM
  con GFC (mercado total ya en CXLVI).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave33.py`.
- `composicion_pce_e_inventarios_fija.ipynb` — ola 34
  (CLI–CLII): composición PCE (duraderos ya en CXV);
  inventarios/fija (inventarios/PIB ya en CXIV).
- `blockchain_y_smallcap.ipynb` — ola 34 (CLIII–CLIV):
  BLOK/BKCH con BITQ vivo en bloque propio; IJR/VB con GFC.
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave34.py`.
- `servicios_pce_e_inversion_residencial.ipynb` — ola 35
  (CLV–CLVI): detalle servicios PCE salud/vivienda
  (composición ya en CLI); residencial contra no
  residencial nominal/PIB (PNFI ya en CXXV).
- `fintech_y_midcap.ipynb` — ola 35 (CLVII–CLVIII):
  FINX/IPAY con XLF contraste; IJH/VO con GFC (IJH
  contraste en CXXVII, VO nuevo).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave35.py`.
- `bienes_pce_y_equipo_ip.ipynb` — ola 36
  (CLIX–CLX): detalle bienes PCE vehículos/alimentos
  (composición ya en CLI, servicios en CLV); equipo
  contra IP dentro de PNFI (cuotas del PIB en CXXV).
- `seguros_y_largecap.ipynb` — ola 36 (CLXI–CLXII):
  KIE/IAK con XLF contraste; IVV/VOO con SPY contraste.
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave36.py`.
- `recreacion_transporte_y_estructuras.ipynb` — ola 37
  (CLXIII–CLXIV): recreación/transporte PCE (salud/vivienda
  en CLV, bienes en CLIX); estructuras manufactura contra
  comercial con resto residuo (equipo/IP en CLX).
- `bancos_regionales_y_aristocratas.ipynb` — ola 37
  (CLXV–CLXVI): KRE/IAT con XLF contraste; SDY/DVY con SPY
  contraste (VIG/DGRO en CVII, SCHD ya usado).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave37.py`.
- `comida_pce_y_ip.ipynb` — ola 38 (CLXVII–CLXVIII):
  comida fuera (servicios+alojamiento) contra en casa
  PCE (en casa ya en CLIX); IP software contra I+D con
  originals residuo (equipo/IP en CLX).
- `mercados_capitales_y_alto_dividendo.ipynb` — ola 38
  (CLXIX–CLXX): KCE/IAI con XLF contraste; SPHD/HDV con
  SPY contraste (PFF ya en ola 8, SPLV en CII: pivote).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave38.py`.
- `salud_pce_y_equipo_detalle.ipynb` — ola 39
  (CLXXI–CLXXII): salud PCE hospitales contra médicos
  anual (detalle trimestral inexistente en FRED, pivote
  declarado; total en CLV); equipo transporte contra
  industrial con información/otro (equipo/IP en CLX).
- `reit_hipotecarios_y_cash_cows.ipynb` — ola 39
  (CLXXIII–CLXXIV): REM/MORT con VNQ contraste (KCE ya
  en CLXIX: pivote); COWZ/CALF con IJR contraste
  (SPLV/USMV en CII, SPHQ en CXXXII: pivote).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave39.py`.
- `vivienda_pce_y_estructuras_energia.ipynb` — ola 40
  (CLXXV–CLXXVI): vivienda PCE propietario imputado
  contra inquilino y suministros anual (detalle
  trimestral inexistente en FRED, pivote declarado;
  total en CLV); estructuras energía+comunicaciones
  contra minería (manufactura/comercial en CLXIV).
- `madera_y_shareholder_yield.ipynb` — ola 40
  (CLXXVII–CLXXVIII): WOOD/CUT con XLB contraste
  (ninguno en el repo); SYLD/FYLD con EFA contraste
  (PKW ya titular en XX y TTAC muerto en Yahoo:
  pivote declarado).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave40.py`.
- `transporte_pce_y_ip_originals.ipynb` — ola 41
  (CLXXIX–CLXXX): transporte PCE vehículo contra
  público anual (detalle trimestral inexistente en
  FRED, pivote declarado; total en CLXIII); IP
  originals directo Y020 (en CLXVIII era residuo).
- `agua_y_momentum_cuantitativo.ipynb` — ola 41
  (CLXXXI–CLXXXII): PHO/FIW con XLU contraste
  (ninguno en el repo); QMOM/SPMO con MTUM contraste
  (MTUM ya titular en XCVII y VMOT muerto en Yahoo:
  pivote declarado).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave41.py`.
- `recreacion_pce_y_estructuras_oficina.ipynb` — ola 42
  (CLXXXIII–CLXXXIV): recreación PCE bienes contra
  servicios con total calculado (servicios/PCE ya en
  CLXIII); estructuras oficina contra alojamiento
  anual (detalle trimestral inexistente en FRED,
  pivote declarado).
- `energia_limpia_y_multifactor.ipynb` — ola 42
  (CLXXXV–CLXXXVI): PBW/QCLN con ICLN contraste en
  bloque propio (TAN/ICLN ya en LXI: pivote
  declarado); GSLC/LRGF con QUAL contraste (QUAL ya
  titular en XCVII/CXXXII: pivote declarado).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave42.py`.
- `finanzas_pce_y_estructuras_salud_educacion.ipynb` — ola 43
  (CLXXXVII–CLXXXVIII): finanzas PCE seguros contra
  imputados/depositario y otros sin pago y cargos anual
  (detalle trimestral inexistente en FRED, pivote
  declarado; total en CLV); estructuras salud contra
  educación anual (oficina/alojamiento en CLXXXIV).
- `china_internet_y_foso_ancho.ipynb` — ola 43
  (CLXXXIX–CLXXXX): KWEB/CQQQ con FXI contraste
  (ninguno en el repo); MOAT/MOTI con QUAL contraste
  en el común y COWZ en bloque propio (QUAL ya en
  XCVII/CXXXII y COWZ en CLXXIV: declarado).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave43.py`.
- `otros_servicios_pce_y_estructuras_energia_comunicacion.ipynb` — ola 44
  (CLXXXXI–CLXXXXII): otros servicios PCE educación contra
  comunicación anual (detalle trimestral inexistente en
  FRED, pivote declarado; resto residuo calculado);
  estructuras energía contra comunicación anual (padre
  trimestral en CLXXVI).
- `china_amplia_y_dividendo_calidad.ipynb` — ola 44
  (CLXXXXIII–CLXXXXIV): FXI/MCHI con EEM contraste (FXI
  solo contraste en CLXXXIX, EEM en CXVII: declarado);
  DGRW/DGRO con VIG/SCHD contraste (DGRO ya titular en
  CVII: declarado).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave44.py`.
- `npish_pce_y_estructuras_alojamiento_salud.ipynb` — ola 45
  (CLXXXXV–CLXXXXVI): PCE sin fines de lucro bruta contra
  ingresos anual (el trimestral sí existe en FRED:
  declarado); estructuras alojamiento contra salud anual
  (alojamiento en CLXXXIV, salud en CLXXXVIII).
- `india_y_vig_vym.ipynb` — ola 45
  (CLXXXXVII–CLXXXXVIII): INDA/INDY con EEM contraste
  (nuevos, EEM en CXVII); VIG/VYM con SCHD contraste
  desde 2011 (VIG titular en CVII: declarado).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave45.py`.
- `social_religioso_pce_y_estructuras_oficina_salud.ipynb` — ola 46
  (CLXXXXIX–CC): PCE social/religioso anual con detalle NPISH
  religioso contra servicios sociales (trimestral y reparto
  PCE inexistentes en FRED: pivote declarado); estructuras
  oficina contra salud anual (oficina en CLXXXIV, salud en
  CLXXXVIII/CLXXXXVI).
- `japon_ewj_dxj_y_hdv_vym.ipynb` — ola 46
  (CCI–CCII): EWJ/DXJ con EFA contraste (nuevos, EFA en
  XXXII); HDV/VYM con SCHD contraste desde 2011 (HDV
  titular en CLXX, VYM en CLXXXXVIII: declarado).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave46.py`.
- `profesional_pce_y_estructuras_comercial_otras.ipynb` — ola 47
  (CCIII–CCIV): profesional PCE legal contra contabilidad
  anual (trimestral inexistente en FRED, resto residuo);
  estructuras comercial contra otras anual desde 1929.
- `alemania_ewg_hezu_y_spyd_vym.ipynb` — ola 47
  (CCV–CCVI): EWG/HEZU con EZU contraste (HEWG muerto y
  liquidado en 2024: pivote eurozona); SPYD/VYM con SCHD
  contraste desde 2011 (SPYD nuevo, VYM en CLXXXXVIII/CCII).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave47.py`.
- `comunicacion_pce_y_estructuras_manufactura_comercial.ipynb` — ola 48
  (CCVII–CCVIII): comunicación PCE telecom contra internet
  y postal anual (trimestral inexistente en FRED,
  internet desde 1987); manufactura/comercial anual
  desde 1929 (trimestral ya en CLXIV).
- `reino_unido_ewu_flgb_y_div_vym.ipynb` — ola 48
  (CCIX–CCX): EWU/FLGB con EWUS contraste (HEWU muerto
  y liquidado en 2023: pivote mismo país); DIV/VYM con
  SCHD contraste desde 2011 (DIV nuevo, VYM en
  CLXXXXVIII/CCII/CCVI).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave48.py`.
- `educacion_pce_y_estructuras_mineria_manufactura.ipynb` — ola 49
  (CCXI–CCXII): educación PCE superior contra vocacional y
  guardería/primaria/secundaria anual (trimestral inexistente
  en FRED); minería/manufactura anual desde 1929 (minería
  contra energía en CLXXVI).
- `australia_ewa_flau_y_pey_vym.ipynb` — ola 49
  (CCXIII–CCXIV): EWA/FLAU con FLAX contraste regional
  (FLAX es Asia ex Japan: pivote Australia); PEY/VYM con
  SCHD contraste desde 2011 y GFC en el común (PEY nuevo,
  VYM en CLXXXXVIII/CCII/CCVI/CCX).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave49.py`.
- `seguro_salud_pce_y_estructuras_energia_manufactura.ipynb` — ola 50
  (CCXV–CCXVI): seguro neto de salud PCE médica contra
  compensación laboral y pérdida de ingresos anual
  (trimestral inexistente en FRED, detalle desde 1959);
  energía/manufactura trimestral desde 1958 (energía
  contra minería en CLXXVI).
- `canada_ewc_flca_y_fvd_vym.ipynb` — ola 50
  (CCXVII–CCXVIII): EWC/FLCA con BBCA contraste
  (FLCN no es Canadá: pivote FLCA); FVD/VYM con
  SCHD contraste desde 2011 y GFC en el común (FVD nuevo,
  VYM en CLXXXXVIII/CCII/CCVI/CCX/CCXIV).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave50.py`.
- `hospitales_pce_y_estructuras_alojamiento_manufactura.ipynb` — ola 51
  (CCXIX–CCXX): hospitales PCE precio contra volumen
  anual desde 1929 (nominal en CLXXI); alojamiento/
  manufactura anual (comercial/manufactura en
  CLXIV/CCVIII: pivote declarado).
- `taiwan_ewt_fltw_y_rdvy_vym.ipynb` — ola 51
  (CCXXI–CCXXII): EWT/FLTW con EWJ contraste regional
  (EWJ titular en CCI); RDVY/VYM con SCHD contraste
  desde 2011 y sin GFC en el común (RDVY nuevo, VYM en
  CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave51.py`.
- `medicos_pce_y_estructuras_salud_manufactura.ipynb` — ola 52
  (CCXXIII–CCXXIV): médicos PCE precio contra volumen
  anual desde 1929 (hospitales en CCXIX); salud/
  manufactura anual, par nuevo declarado.
- `mexico_eww_flmx_y_regl_vym.ipynb` — ola 52
  (CCXXV–CCXXVI): EWW/FLMX con EWM contraste (EWM es
  Malasia: pivote verificado); REGL/VYM con SCHD
  contraste desde 2011 y sin GFC en el común (REGL
  nuevo, VYM en CLXXXXVIII/CCII/CCVI/CCX/CCXIV/
  CCXVIII/CCXXII).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave52.py`.
- `residencias_pce_y_estructuras_educacion_manufactura.ipynb` — ola 53
  (CCXXVII–CCXXVIII): residencias PCE precio contra volumen
  anual desde 1929 (hospitales en CCXIX, médicos en
  CCXXIII); educación/manufactura anual, par nuevo
  declarado.
- `singapur_ews_asea_y_smdv_vym.ipynb` — ola 53
  (CCXXIX–CCXXX): EWS/ASEA con contraste regional (FLSG
  no existe: pivote verificado); SMDV/VYM con SCHD
  contraste desde 2011 y sin GFC en el común (SMDV
  nuevo, VYM en CLXXXXVIII/CCII/CCVI/CCX/CCXIV/
  CCXVIII/CCXXII/CCXXVI).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave53.py`.
- `dental_pce_y_estructuras_educacion_comercial.ipynb` — ola 54
  (CCXXXI–CCXXXII): dental PCE precio contra volumen
  anual desde 1929 (hospitales en CCXIX, médicos en
  CCXXIII, residencias en CCXXVII);
  educación/comercial anual, par nuevo declarado.
- `tailandia_thd_asea_y_sdog_vym.ipynb` — ola 54
  (CCXXXIII–CCXXXIV): THD/ASEA con contraste regional
  (ASEA ya titular en CCXXIX); SDOG/VYM con SCHD
  contraste desde 2011 y sin GFC en el común (SDOG
  nuevo, VYM en CLXXXXVIII/CCII/CCVI/CCX/CCXIV/
  CCXVIII/CCXXII/CCXXVI/CCXXX).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave54.py`.
- `electricidad_pce_y_estructuras_educacion_energia.ipynb` — ola 55
  (CCXXXV–CCXXXVI): electricidad PCE precio contra volumen
  anual desde 1929 (hospitales en CCXIX, médicos en
  CCXXIII, residencias en CCXXVII, dental en CCXXXI);
  educación/energía anual, par nuevo declarado.
- `indonesia_eido_asea_y_dhs_vym.ipynb` — ola 55
  (CCXXXVII–CCXXXVIII): EIDO/ASEA con contraste regional
  (ASEA ya titular en CCXXIX/CCXXXIII; EWM Malasia
  contraste en CCXXV); DHS/VYM con SCHD contraste
  desde 2011 y con la GFC en el común (DHS nuevo,
  VYM en CLXXXXVIII/CCII/CCVI/CCX/CCXIV/CCXVIII/
  CCXXII/CCXXVI/CCXXX/CCXXXIV).
  Ambos sin outputs guardados; sus celdas se ejecutan en
  `tests/test_wave55.py`.
- `explorar_outputs.ipynb` — plantilla: carga los JSON de `outputs/`
  y tabula los titulares de la ola 6. Sin outputs guardados a
  propósito (nada de cifras pegadas que puedan quedar viejas).

Reproducir todo: `make setup && make data && make test` (ver
`../Makefile`, `../requirements.txt`, `../DATA_DICTIONARY.md`).
