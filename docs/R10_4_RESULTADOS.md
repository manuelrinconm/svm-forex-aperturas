# R10.4 — Resultado de referencia: probabilidad del lado dominante

19 diciembre 2026. Protocolo congelado [R10.4](R10_4_PROTOCOLO.md), commit 7ff9047ce795b79b6791451810bc1395b97542f3. 6449 pronósticos de apertura 2020–24. 11 empates (1,2,3,3,2 por año), 6438 no empates evaluados. Entrenamiento sin empates 4775/6073/7371/8625/9914 casos. U>D etiqueta alcista; no es signo del cierre ni orden/adversidad. 2025–26 no evaluados. Réplica Ubuntu completada; ver adenda.

| Modelo | Brier | Logloss | AUC media anual | Exactitud | Prob. alcista media |
|---|---:|---:|---:|---:|---:|
| MONEDA | .2500 | .6931 | .5000 | .5043 | .5000 |
| CAL | .2496 | .6924 | .5182 | .5203 | .5062 |
| LOG_C11 | .2498 | .6928 | .5198 | .5126 | .5064 |
| LOG_C122 | .2535 | .7033 | .5090 | .5067 | .5051 |
| HGB_C122 | .2532 | .6997 | .5102 | .5090 | .5033 |

Prevalencia alcista .5043 condicional a no empate. MONEDA es pronóstico constante .5; exactitud aplica desempate de pronóstico a alcista, no es resultado de generar lanzamientos aleatorios.
  
| Modelo vs referencia | Delta Brier | IC95% nominal |
|---|---:|---|
| LOG_C11 vs CAL | +.0002 | [-.0004,.0008] |
| LOG_C11 vs MONEDA | -.0002 | [-.0008,.0005] |
| LOG_C122 vs CAL | +.0039 | [.0020,.0061] |
| LOG_C122 vs MONEDA | +.0035 | [.0017,.0057] |
| HGB_C122 vs CAL | +.0035 | [.0022,.0049] |
| HGB_C122 vs MONEDA | +.0032 | [.0017,.0047] |

Bootstrap pareado por bloques circulares de 4 semanas dentro de año; 5000, seed67. Todos los gates FAIL: AUC media >.5 pero sin mejora robusta Brier sobre ambas referencias. C122 incluso empeora Brier. CAL tiene mayor exactitud descriptiva (52.03%), no se estableció mejora robusta de CAL sobre MONEDA. No declarar imposibilidad de predicción ni superioridad de un modelo; no hay evidencia de predicción direccional útil incremental con estos candidatos. R10.2 y R10.3 ya mostraron falta de mejora en regresión bilateral y reparto. 

Siguiente R10.5: distribuir probabilísticamente U y D, con un modelo conjunto de referencia simétrico que preserve dependencia histórica entre escala y reparto, comparar cuantiles marginales vs referencia ATR. No asumir independencia entre extremos ni sumar cuantiles marginales para producir cuantil de R. Mantener V3.1 y R09.8 adversidad pendientes. No usar dirección futura al emitir. 

Reproducción: predecir_dominancia.py SHA256 daed7402b2fe5ae1547f1a4692c8d036ddfbeb41b6476deef50ccd278982a087; entradas R09.1 muestras/contexto y R10.1 etiquetas, salida resultados_R10_4. Entorno NumPy 2.3.5/pandas 2.2.3/sklearn 1.8.0. No requiere PyTorch. Réplica de usuario completada.

## Réplica Ubuntu (19 diciembre 2026)
Log aportado por Manuel: 6449 emisiones, 6438 evaluables, mismos 11 empates, folds y tres gates FAIL. CAL/LOG_C11 coinciden a cuatro decimales en métricas principales. LOG_C122 exactitud .5068; HGB_C122 pmean .5048, Brier .2532, logloss .6998, AUC .5089, exactitud .5062. HGB vs CAL delta .0036 [.0022,.0050], vs moneda .0032 [.0017,.0047]. Pequeñas diferencias numéricas entre versiones, no identidad bit a bit; conclusión replicada. Aviso de deprecación C en sklearn 1.10 sin fallo del ajuste. 2025–26 no evaluados según log.
