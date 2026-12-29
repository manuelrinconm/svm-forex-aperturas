# R18.1 — Dictamen del contraste primario (recibo WSL)
28-12-2026 Colombia. Evidencia: salida completa de consola pegada por Manuel tras la ejecución autorizada en Ubuntu. El resumen final se transcribe en [RECIBO_CONSOLA_FIX01.json](RECIBO_CONSOLA_FIX01.json) (no es el informe agregado original completo; no se ha reproducido independientemente el ajuste real desde este entorno). Código/protocolo congelados en commit 2817f9d0b7d9d8436aa5299f74d2c8ce5ce1340e; no se modifican parámetros, variables ni criterios después de ver resultados.

## Integridad y ejecución
ZIP SHA 1c321a9f01641716d53e3b4b88a7a399fe3660ac68f394b0d1d6b99edbb31f75: OK; 12 archivos del manifiesto: OK. Preparación autenticada: R18_1_PREP_FIX01_20261228_212258. 13/13 pruebas sintéticas en WSL (34.081 s). Nueve cortes reales 2016–24 informados, sin excepción; 2016 arranque, 2017–19 potencia previa, 2020–24 evaluación histórica reutilizada. B1/M/PLACEBO compartieron el soporte de ajuste en cada corte; B0/C11/B0_PRE2 también muestran tamaños coincidentes entre sí.
| Corte | B0/C11/B0_PRE2 | B1/M/PLACEBO |
|---|---:|---:|
|2016|12595|12361|
|2017|13895|13661|
|2018|15191|14957|
|2019|16487|16253|
|2020|17783|17549|
|2021|19082|18848|
|2022|20382|20148|
|2023|21664|21426|
|2024|22956|22718|

Cobertura F (numerador de factor finito sobre elegibilidad PRE, no condicionada a etiqueta): 2020 1302/1310, 2021 1300/1305, 2022 1300/1300, 2023 1296/1300, 2024 1302/1310. Total 6500/6525 (99,62%); TK 1301/1305, TK+LD 1302/1305, LD 1299/1305, LD+NY 1299/1305, NY 1299/1305. Cumple ambos gates. Comparación primaria en 6449 claves de archivo con fallbacks; 6447 con z propio y F (99,969% del archivo). Las coberturas sobre elegibles y sobre archivo no tienen el mismo denominador.

El código congelado exige igualdad exacta de predicciones en prefijos fijos cuando la rama emite; su finalización sin excepción respalda que no se detectó infracción de esas comprobaciones. El desglose de las comparaciones PASS frente a FALLBACK_OR_NOT_EMITTED en cada rama/año, versiones y hashes de salida permanece pendiente de leer del informe original. No certifica causalidad universal ni reloj físico.

## Potencia previa
3888 filas 2017–19, 10000 réplicas, alfa bilateral 0,05/3; MDE80=0,3883598051%, potencia simulada al 1% y 3%=100% de réplicas. Se imprimió antes del corte 2020. Es aproximación condicional a pronósticos fijos y transportabilidad de dependencia/varianza, no garantía de potencia futura ni prueba de ausencia universal de efecto.

## Contraste primario M vs B1 y sensibilidad
Reducción relativa de pinball media de cinco cuantiles, 1−PB(M)/PB(B1). Valores positivos favorecen M. %:
| Bloques | Estimación | IC95 nominal | IC98,333 ajustado |
|---|---:|---|---|
|4 semanas (primario)|−0,091009|[−0,201405; +0,022454]|[−0,227625; +0,046506]|
|2 semanas|−0,091009|[−0,214337; +0,035969]|[−0,239272; +0,062093]|
|8 semanas|−0,091009|[−0,195948; +0,016791]|[−0,218365; +0,039686]|

El límite superior primario ajustado +0,046506% es inferior al 1% práctico predeclarado. IC incluye cero: no se afirma deterioro estadísticamente significativo. No se confunde reducción de error con precisión de trading ni porcentaje de aciertos. 5/13 puertas positivas (cobertura anual y por fase, MAE, IS80 y ausencia de fase >3% peor); 8/13 negativas (mejora ≥1%, LI ajustado positivo, mejor B0, mejor B1 en soporte común, estabilidad ≥4/5 años, ≥3/5 fases, signo favorable con bloques, exclusión de año). substantial=false. **CLOSE_BELOW_PRACTICAL** conforme al protocolo. Cerrar F, no promover M, no retocar factor/ventanas ni seleccionar subgrupos a posteriori.

## Alcance y continuidad
La evidencia negativa se limita a la definición F de mediana de volatilidades normalizadas de los otros cinco pares, ventana causal de 60min y receta fija, aplicada a la amplitud R de fase completa. No prueba que toda relación entre mercados sea inútil. Mantener C122 R17 congelado. Queda pendiente el diagnóstico numérico B1 vs B0 (volatilidad propia), B0 vs R17 (cambio al corte PRE), pérdidas absolutas, calibración, alertas, placebo, sensibilidad PRE2, desgloses, auditoría de prefijos y huellas de salida. No inferir el signo de B1 vs B0 de los gates de M.
Informe local: /mnt/c/Estrategia SVM Quant/Datos/R18_1_resultados_FIX01_20261228_214306/informe_R18_1.json. Solicitar copia agregada de ese informe para documentar los diagnósticos faltantes; no precios ni resultados fila a fila. No se declara leído ni autenticado ese JSON completo. Revisión de métricas existentes no requiere repetir entrenamiento. Antes de R18.2: completar recepción y análisis del informe, revisar documento rector y solicitar autorización separada. Sin acceso a 2025–26 (reservados); no backtest ni dirección. Reloj EET civil, semántica M1 y latencia provisionales. 2020–24 es retrospectivo, no confirmatorio independiente.
