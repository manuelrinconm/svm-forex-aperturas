# R17-C122 — resultado del experimento ampliado (21-12-2026)

Fuente: salida de Ubuntu remitida por Manuel (21-12-2026 hora Colombia; [registro privado de consola](https://chatgpt.com/library?file_id=libfile_6d0dcf475ec88191b4ea0483c3891000&account_id=personal), SHA256 de copia recibida `f2fa8e0df4c4fdb2cdf21413188887a40b9ca1439000940b8a26b1322506d264`). No se han recibido archivos NPZ de salida ni predicciones OOF para auditoría independiente; resultados reportados por la ejecución local. Protocolo previo [R17_C122_PROTOCOLO_AMPLIACION.md](R17_C122_PROTOCOLO_AMPLIACION.md) commit a1f74832df893e9c5de28a485acb40573acfa3fd. SHA de scripts y referencia OK; numpy 2.3.5, pandas 2.2.3, sklearn 1.8.0. Datos 2006–24; holdout_accessed=false.

## Preparación

24.262 fases elegibles, 122 características. 12.600 fases adicionales 2006–15. Cotejo de 11.237/11.237 fases archivadas y amplitudes idénticas; 11.154 ATR coincidentes (99,26%) y 1.319.319/1.370.914 celdas coincidentes (96,24%). Diferencias compatibles con ampliación del contexto, distinta cobertura histórica (p. ej. 2022 1282 vs 1257 fases completas) y cambio de fuente; no atribuirlas todas a una sola causa. Control y candidato comparten exactamente los mismos datos/features de panel, por lo que aislamos efecto de incorporar etiquetas antiguas en esta comparación. Dataset SHA256 `afdd0ba68cd5ae25b25b2d52278f658c5065a1dc3360af4cc09c6210f20b32f2`. El informe del usuario no contiene el nombre timestamp de la carpeta RUN: localizar bajo /mnt/c/Estrategia SVM Quant/Datos/R17_C122_*/dataset e identificar por SHA, no suponer.

## Evaluación retrospectiva común (6449 fases, 2020–24)

| Modelo | Pinball (pips) | MAE P50 (pips) | Cobertura P10–P90 | Ancho medio (pips) |
|---|---:|---:|---:|---:|
| RAW archivado (descriptivo) | 3.538243 | 9.662628 | 78.1982% | 27.710786 |
| C122_2016 reestimado | 3.525374 | 9.641650 | 78.0896% | 27.768996 |
| C122_2006 reestimado | 3.486826 | 9.561957 | 81.7491% | 30.156886 |

Reducción primaria vs control 1.093448% (IC95% bootstrap [0.630350%, 1.543958%]); vs RAW archivado 1.453196% descriptiva. Cinco años favorables: 2020 2.273879%; 2021 0.322539%; 2022 1.388558%; 2023 0.577493%; 2024 0.428933%. Gates: efecto >=1% PASS; LI>0 PASS; >=4/5 años PASS (5/5); desviación de 80% no empeora >2 pp PASS (1.9104 pp control, 1.7491 pp candidato). El intervalo aumenta 2.3879 pips de ancho, no atribuir cobertura extra a intervalos más estrechos. Cobertura por cuantil candidato: 7.8307%, 21.6313%, 47.8989%, 74.1820%, 89.5798%; no calibración perfecta.

Entrenamiento 2016 vs 2006 por año OOF: 2020 5188/17788, 2021 6487/19087, 2022 7787/20387, 2023 9069/21669, 2024 10361/22961. Universo evaluado común fijo cada año; incremento de 12600 ejemplos. 

**Dictamen EXPLORATORY_PASS:** preferir C122_2006 como candidato de amplitud para la siguiente línea retrospectiva de imágenes; conservar referencias y modelo original congelados. Mejora modesta y consistente, no evidencia de dirección, alcance limpio, rentabilidad ni validación prospectiva. 2025–26 excluidos (ya examinados en otras etapas), timezone provisional A4P. No hay modelo final serializado en esta ejecución: son predicciones OOF anuales; no afirmar pesos productivos entrenados. Mantener HIST_TRAY pausado. Siguiente paso R17.3-B0E: inventario de imágenes preapertura 15×15 y etiquetas observadas por objetivo con adversidad <=20% hasta primer hit; no ajustar todavía ni usar resultado futuro como filtro de entrada. C122 no suministra etiquetas de dirección.
