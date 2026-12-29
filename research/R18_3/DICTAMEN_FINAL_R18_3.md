# R18.3 — Dictamen final con informe completo
Registro 2026-12-29 (Colombia). **NO_PROMOTE_UNDERPOWERED**. Mantener C122 R17 congelado y B0 PRE como referencia, sin adoptar QRF. Complementa [dictamen primario](DICTAMEN_PRIMARIO_R18_3.md).

## Evidencia
- Original agregado [informe_R18_3.json](https://chatgpt.com/library?file_id=libfile_454d886f44588191b533ddea20b35f70&account_id=personal), SHA256 recalculado `4613c9fed7801874e6fb62581b93e1973083dc1a08d68dcd9c8fd1fdf65ba31c`.
- WSL: `/mnt/c/Estrategia SVM Quant/Datos/R18_3_resultados_20261228_225703/informe_R18_3.json`. Script SHA256 recalculado `904b5f767ab9a2dd62c7e0e5e077b54c4627c483b50647992d83517991e4f265`. PDF rector SHA256 recalculado `c53be5cae35d3fed71e833aaa0ea83768ff75055e5f62df6557e7079d4ef9438`, pp.13–15,17.
- Coinciden los valores agregados B0 y C11 de R18.1/2 con el informe R18.3. PRE, OOF B0 e informe R18.1 tienen las huellas declaradas en protocolo. Predicciones SHA declarada `fcfaccc42df478fbc46cd9204486e88dfdee77d6702db67a34124f8f1b440731`; pérdida SHA declarada `5b6311f40b9c798ab8b83b92d8da3393d047db33a9b47de4c140d15a5b67d3eb`. No se recibieron los NPZ ni filas de pérdidas/predicciones: no se verifican sus bytes ni se recalculan bootstrap o ajustes aquí.
- Según informe: 18/18 prefijos PASS, 18 ajustes de 300 árboles, hojas 60 y 150, seed67, max_features .5, sklearn 1.8.0. QRF60 elegido los cinco años por Brier interno previo. 1817,71 s. Fuente 2006–2024, no holdout, no datos 2025–26 abiertos en R18.3. 6449 archivo/común, 25 adicionales observadas por separado, 51 elegibles sin etiqueta; 6525 elegibles, todos LOCAL252. Revisión de bytes posterior declarada. Reloj EET civil EU provisional, M1 inicio supuesto, latencia cero supuesta.

## Métricas sobre 6449 fases históricas
R = máximo high menos mínimo low fase completa, pips, no recorrido desde apertura ni alcance limpio. Menor pérdida es mejor.
|Modelo|Brier medio 4 umbrales|CRPS|Pinball|MAE P50|RMSE P50|Cob80 %|Ancho80|IS80|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|QRF|.10569584|6.99240|3.463528|9.56371|15.96768|83.858|31.89318|46.91097|
|B0_DIST|.10606304|7.03262|3.480012|9.55516|15.82456|79.439|29.40065|47.46688|
|ATR_DIST|.11125243|7.42142|3.677942|10.03997|16.52161|—|—|—|
|FREQ252|.14549122|9.04741|4.473773|12.39598|19.31337|—|—|—|
|B0 RAW|—|—|3.486450|9.58834|16.09129|81.563|29.97157|47.52467|

QRF vs B0_DIST Brier +0,346214%, CRPS +0,571968% de reducción descriptiva. QRF vs RAW MAE +0,257% de reducción, ancho aumenta; no afirmar mejora puntual sustancial ni intervalos más estrechos. RMSE de la media QRF 15,40722 vs B0_DIST 15,52398 (distinto de RMSE de mediana). RAW no tiene distribución completa en este contraste.

|R≥pips|Brier B0_DIST|Brier QRF|Reducción relativa QRF %|
|---|---:|---:|---:|
|10|.01649782|.01650131|−0.02114|
|20|.13304362|.13342741|−0.28847|
|30|.15693470|.15544573|+0.94879|
|40|.11777603|.11740891|+0.31171|

Sin cruces de probabilidades. Cobertura QRF 83,858% (cola inferior 7,350%, superior 8,792%); B0_DIST 79,439% (10,048% / 10,513%). La sobrecobertura y ensanchamiento QRF no equivalen a mayor calibración. No seleccionar umbral ni fase a posteriori.

## Selección diagnóstica de rangos, criterio fijo P50≥g
|g|Eventos reales|B0 seleccionadas / aciertos|B0 precisión / sensibilidad %|QRF seleccionadas / aciertos|QRF precisión / sensibilidad %|
|---|---:|---:|---:|---:|---:|
|10|6322|6434 / 6316|98.17 / 99.91|6439 / 6317|98.11 / 99.92|
|20|4660|4805 / 4095|85.22 / 87.88|4934 / 4172|84.56 / 89.53|
|30|2693|2310 / 1768|76.54 / 65.65|2303 / 1766|76.68 / 65.58|
|40|1499|869 / 648|74.57 / 43.23|909 / 671|73.82 / 44.76|

B0_DIST a 40: 749/1074 = 69,74% precisión, 49,97% sensibilidad. Frecuencia base 1499/6449=23,24%. Las tasas de aviso difieren; no hay inferencia comparativa ni garantía futura. P50≥g no es necesariamente idéntico a probabilidad de excedencia ≥0,5 con masas discretas. Para 10 pips la tasa base ya es 98,03%.

## Contraste congelado
IC98,333% ajustados de reducción Brier: 4 semanas [−0,361912%; +1,043773%], 2 [−0,412141%; +1,104965%], 8 [−0,310680%; +0,995498%]. Potencia aproximada condicional a pronósticos y selección interna (3883 observaciones 2017–19 tras embargo): 72,99% al 1%; MDE80 1,095602%. No se demuestra superioridad ni ausencia de efecto práctico: el límite superior principal supera 1%. No promover ni afinar.
Reducción anual %: 2020 +0,48492; 2021 +0,98737; 2022 −0,52362; 2023 +0,80137; 2024 −0,14465. Fases TK +1,42124; TK+LD −0,97398; LD −0,03843; LD+NY −0,94463; NY +2,00467. Favorable 3/5 años y 2/5 fases. 9/13 gates, fallan reducción ≥1%, LI ajustado positivo, 4/5 años y 3/5 fases. Sin cambio de criterio. El desglose completo y tablas de fiabilidad por bins se preservan en el JSON original. 
