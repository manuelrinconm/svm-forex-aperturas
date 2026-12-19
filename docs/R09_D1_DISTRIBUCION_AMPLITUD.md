# R09-D1 — Distribución condicional de amplitud de la fase

19 de diciembre de 2026 (Colombia). Réplica en Ubuntu completada por el propietario. Investigación retrospectiva de desarrollo, no confirmación prospectiva. Continúa la línea de magnitud de [R09.7](revision_r09_7/INFORME.md). R09-D1 no sustituye el R09.8 originalmente propuesto para adversidad, que sigue pendiente.

## Objetivo y protocolo

Variable objetivo R = máximo − mínimo, en pips de EUR/USD BID, desde la apertura hasta el fin de cada una de las cinco fases disjuntas, incluidos los traslapes. Se pronostican cuantiles condicionales P10, P25, P50, P75 y P90 antes de la apertura. No es una predicción del lado dominante, de la excursión desde la entrada ni de la adversidad; V3.1 y su definición quedan intactas. Reloj del proveedor pendiente de confirmación externa.

Conjunto R09.1, archivos muestras.csv y contexto.npz, 11.237 fases elegibles 2016–2024. Walk-forward expansivo, ajuste en años estrictamente anteriores, sin uso de etiquetas 2025–26:

| Evaluación | Ajuste | Fases evaluadas |
|---|---:|---:|
| 2020 | 4788 | 1299 |
| 2021 | 6087 | 1300 |
| 2022 | 7387 | 1257 |
| 2023 | 8644 | 1292 |
| 2024 | 9936 | 1301 |
| Total | — | 6449 |

CAL: cuantiles de R de entrenamiento por fase y duración. ATR_FIJO: cuantiles de R/ATR de entrenamiento por fase y duración, multiplicados por ATR de apertura. ATR_MOVIL: hasta 252 antecedentes elegibles del mismo grupo, añade las fases de evaluación únicamente una vez cerradas. HGB_C11 y HGB_C122: HistGradientBoostingRegressor por cuantil con objetivo R/ATR, ponderación por ATR del entrenamiento normalizado por su media, recuperación a pips. Parámetros comunes congelados: 80 iteraciones, learning_rate 0.06, max_leaf_nodes 15, min_samples_leaf 45, l2_regularization 2, early_stopping=False, semilla 67. Reordenamiento no decreciente y límite inferior cero de las predicciones. No se optimizan hiperparámetros en cada año de prueba. C122 incluye C11.

Programa de réplica entregado: entrenar_distribucion.py, SHA256 de la copia distribuida bd758f0f04f90ece40349308a547363bcf725a23e2ba0ef3c751f33597d01706 (no se verificó aún el hash de la copia Ubuntu). Ejecutado desde outputs/R09/R09_1_tensores con python -u entrenar_distribucion.py | tee entrenamiento_distribucion.log. El entorno del usuario reportó numpy 2.5.5, pandas 3.1.2, scikit-learn 1.10.0 y scipy 1.18.1. El entorno de referencia tenía scikit-learn 1.8.0. La advertencia de pandas por dt.weekday no detuvo la ejecución. No se han recibido todavía los CSV de Ubuntu ni su config.json, por lo que la réplica se acredita por el registro aportado, no por paridad fila a fila.

## Resultado de la réplica Ubuntu

| Modelo | n | Pinball medio ↓ | MAE P50 ↓ | Cobertura P10–P90 | Ancho P10–P90 (pips) | IS80 ↓ | Cobertura P25–P75 |
|---|---:|---:|---:|---:|---:|---:|---:|
| CAL | 6449 | 4.5060 | 12.3247 | 77.83% | 36.1916 | 62.0465 | 48.63% |
| ATR_FIJO | 6449 | 3.6686 | 10.0044 | 80.91% | 32.3073 | 50.6240 | 51.54% |
| ATR_MOVIL | 6449 | 3.6587 | 10.0019 | 79.33% | 31.5471 | 50.3528 | 49.90% |
| HGB_C11 | 6449 | 3.5926 | 9.8782 | 79.80% | 29.9912 | 48.7200 | 50.43% |
| HGB_C122 | 6449 | 3.5398 | 9.6631 | 77.87% | 27.7173 | 48.7461 | 49.19% |

Pinball: media de la pérdida por cuantil (cinco niveles) y fase, en pips, menor es mejor. IS80: puntuación de intervalo, que penaliza anchura y observaciones externas. No confundir cobertura de intervalo con porcentaje de aciertos de dirección.

Diferencia de pinball medio emparejada, modelo menos referencia. IC percentil nominal 95%, 5000 réplicas de bloques circulares de cuatro semanas por año.

| Modelo | Referencia | Diferencia | IC95% |
|---|---|---:|---|
| HGB_C11 | ATR_MOVIL | -0.0661 | [-0.1093, -0.0148] |
| HGB_C122 | ATR_MOVIL | -0.1189 | [-0.1560, -0.0780] |
| HGB_C122 | HGB_C11 | -0.0528 | [-0.0841, -0.0247] |
| ATR_MOVIL | ATR_FIJO | -0.0099 | [-0.0267, +0.0064] |
| HGB_C122 | ATR_FIJO | -0.1288 | [-0.1632, -0.0895] |

## Comparación con la primera ejecución

| Modelo | Pinball referencia | Pinball Ubuntu | Cobertura 80 referencia | Cobertura 80 Ubuntu |
|---|---:|---:|---:|---:|
| HGB_C11 | 3.5898 | 3.5926 | 79.55% | 79.80% |
| HGB_C122 | 3.5382 | 3.5398 | 78.20% | 77.87% |

Referencias CAL y ATR coinciden a precisión impresa. Las métricas HGB muestran diferencias pequeñas, posiblemente asociadas a versiones y entorno; la causa exacta no se aisló. Se reproduce la ventaja agregada, no se afirma identidad numérica.

En la primera ejecución, HGB_C122 redujo pinball frente a ATR_MOVIL en cada uno de los cinco años: 2020 (3.8484 vs 3.8685), 2021 (2.7682 vs 2.9026), 2022 (4.7137 vs 4.8635), 2023 (3.5174 vs 3.6562), 2024 (2.8830 vs 3.0429). El registro Ubuntu no incluye esas métricas anuales: falta recibir anual.csv para cotejarlas. En 2022 la cobertura 80 del C122 de referencia fue 74.70%; en LD+NY agregada 74.18%. Se trata de diagnósticos exploratorios, no de medidas confirmadas de Ubuntu.

## Conclusión y limitaciones

HGB_C122 reduce pinball frente al ATR móvil aproximadamente 3.25% y estrecha el intervalo central aproximadamente 12.14%. HGB_C11 mantiene cobertura 79.80% y tiene IS80 ligeramente menor que C122; no hay evidencia aquí de una diferencia concluyente de IS80 entre ellos. C122 ofrece mejor pinball, pero cobertura de 77.87% en un intervalo nominal del 80%, por lo que puede ser demasiado optimista acerca de la incertidumbre. No se declara ganador universal ni se descarta C11. Los IC se condicionan a los pronósticos ya ajustados y no incluyen incertidumbre de selección. Los años ya consultados son desarrollo; R08 ya examinó 2025–26 y no pueden considerarse reserva ciega nueva.

## Próximo experimento propuesto: R09-D2 — Calibración temporal

Comparar sobre 2021–2024 (mismas fases) los cinco cuantiles originales frente a una corrección temporal de residuos de cuantiles y una referencia de intervalos centrales calibrados. Utilizar únicamente pronósticos genuinamente fuera de muestra y sus resultados ya cerrados (2020 como arranque). Estudiar cobertura de cada cuantil, cobertura y ancho de intervalos 50/80, pinball e IS por año, tipo de fase y actividad previa; preservar orden de cuantiles y no negatividad. Separar calibración global y por grupos con respaldo suficiente, sin seleccionar parámetros usando el año que se evalúa. La dependencia temporal no permite prometer una garantía conformal finita bajo intercambio de observaciones. No ajustar con 2025–26. Congelar el protocolo antes de evaluar. Retener ambos candidatos si no hay mejora robusta. Esta línea deja pendiente R09.8 de adversidad, y no cambia la etiqueta V3.1 ni habilita trading.
