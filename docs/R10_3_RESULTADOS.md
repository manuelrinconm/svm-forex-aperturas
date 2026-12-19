# R10.3 — Resultado de referencia del reparto con escala fija

19 diciembre 2026. [Protocolo congelado](R10_3_PROTOCOLO.md), commit cff55b2e45585836b1d3562772e30bbf39ed5a47. 6449 fases 2020–24, walk-forward expansivo. Etiquetas y MITAD verificadas contra R10.2. P50(R) de D1 C122 RAW idéntico para los cuatro métodos coherentes. No se usan etiquetas 2025–26, V3.1 no cambia. Réplica Ubuntu registrada en apéndice.

| Modelo | MAE conjunto | MAE U | MAE D | RMSE conjunto | MAE suma | MAE S | MAE S ponderado por R |
|---|---:|---:|---:|---:|---:|---:|---:|
| ATR_FIJO | 10.0329 | 10.0008 | 10.0650 | 15.5277 | 10.3529 | — | — |
| ATR_MOVIL | 10.0611 | 10.0344 | 10.0879 | 15.5084 | 10.2179 | — | — |
| HGB_C122 independiente | 10.0401 | 9.9907 | 10.0895 | 15.6571 | 10.2931 | — | — |
| MITAD | 10.0248 | 9.9797 | 10.0699 | 15.2607 | 9.6626 | .2755 | .2885 |
| REPARTO_CAL | 10.0459 | 10.0022 | 10.0895 | 15.2541 | 9.6626 | .2762 | .2884 |
| REPARTO_C11 | 10.1054 | 10.0456 | 10.1651 | 15.3560 | 9.6626 | .2781 | .2904 |
| REPARTO_C122 | 10.1292 | 10.0688 | 10.1895 | 15.4176 | 9.6626 | .2778 | .2921 |

MAE/RMSE de precios en pips, S en fracción. MAE suma idéntico por construcción (no indicador de habilidad de reparto). MITAD no pronostica dirección ni representa una estimación calibrada de distribución conjunta. 

Delta de MAE emparejado, IC95% nominales por bloques en cuatro semanas:

| Modelo vs referencia | MAE conjunto [IC] | MAE U [IC] | MAE D [IC] |
|---|---|---|---|
| REPARTO_CAL vs MITAD | +.0210 [-.0267,.0693] | +.0225 [-.0239,.0751] | +.0196 [-.0471,.0768] |
| REPARTO_C11 vs MITAD | +.0806 [.0213,.1392] | +.0659 [-.0055,.1364] | +.0952 [.0349,.1568] |
| REPARTO_C122 vs MITAD | +.1043 [.0545,.1545] | +.0891 [.0341,.1450] | +.1196 [.0648,.1743] |
| REPARTO_C122 vs REPARTO_CAL | +.0833 [.0288,.1413] | +.0666 [.0167,.1176] | +.1000 [.0315,.1750] |
| REPARTO_C122 vs REPARTO_C11 | +.0238 [-.0372,.0870] | +.0232 [-.0494,.1013] | +.0244 [-.0420,.0927] |
| REPARTO_C122 vs HGB_C122 independiente | +.0891 [.0431,.1309] | +.0782 [.0150,.1415] | +.0999 [.0363,.1587] |
| REPARTO_C122 vs ATR_FIJO | +.0962 [.0398,.1577] | +.0680 [.0018,.1368] | +.1244 [.0362,.2183] |

Gate CAL FAIL (mejora conjunta no demostrada), C11/C122 FAIL (deterioro conjunto nominal y al menos un lado). C122 empeora ~1.04% MAE conjunto respecto a MITAD. La coherencia matemática no garantiza habilidad predictiva. No se demuestra predictibilidad adicional de repartos con esas variables/objetivo; no implica imposibilidad para otros objetivos. Se mantiene MITAD como control de escala y ATR_FIJO como referencia simple. 

Próximo R10.4: evaluar explícitamente probabilidad del lado dominante (U>D), conservar empates como categoría no direccionable y tratarlos explícitamente en el reporte. Usar referencias por fase, modelos sencillos y un contraste dirigido, sin búsquedas masivas. R10.5 puede estudiar distribuciones marginales y dependencia conjunta, que no requieren que las medianas permitan seleccionar el lado dominante. Adversidad desde entrada y orden siguen siendo experimentos distintos (R09.8 pendiente). No hay validación prospectiva.

Reproducción: predecir_reparto.py SHA256 9a0405bd35363554670782c9831b691f3bda52a78f326b0143de96aaedc0bd43; entradas R10.1 excursiones.csv, R09-D1 predicciones.csv, R10.2 predicciones.csv y R09.1 muestras/contexto; salida resultados_R10_3. Entorno referencia sklearn 1.8.0, numpy 2.3.5, pandas 2.2.3. Réplica Ubuntu registrada en apéndice.

## Réplica Ubuntu
19 diciembre 2026. Registro de consola: paridad R10.2 PASS, 6449 fases, tres gates FAIL. MAE conjunto MITAD 10.0248, CAL 10.0459, C11 10.1074, C122 10.1336; MAE U/D C122 10.0769/10.1903 frente a MITAD 9.9787/10.0709. Delta conjunto C122 vs MITAD +.1088 [.0656,.1565], U +.0982 [.0541,.1464], D +.1194 [.0660,.1760]; C11 vs MITAD +.0826 [.0218,.1422]; CAL +.0211 [-.0264,.0694]. Se reproduce la decisión sin cotejo fila a fila. No promover reparto aprendido. R10.4 siguiente.
