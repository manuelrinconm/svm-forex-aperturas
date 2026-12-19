# R09-D3 — Resultado de referencia y decisión de calibración

19 de diciembre de 2026. [Protocolo](R09_D3_PROTOCOLO.md), congelado antes de evaluar en commit 1d0d8850bab86d892834f8d9cc2c7215d9524f14. 5150 fases 2021–24, 2020 arranque. Modelo original sin reentrenamiento. Sin etiquetas 2025–26. Réplica Ubuntu completada (apéndice). 

| Modelo | Método | Pinball | Error calibración | Cobertura 80 | Ancho 80 | IS80 | Cobertura 50 | IS50 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ATR_MOVIL | RAW | 3.6057 | .0039 | .7889 | 30.5586 | 49.9231 | .4986 | 32.5141 |
| C122 | RAW | 3.4600 | .0080 | .7852 | 27.2544 | 47.8921 | .4903 | 31.2000 |
| C122 | Q_GLOBAL500 | 3.4641 | .0016 | .7986 | 29.8737 | 47.9029 | .4940 | 31.2525 |
| C122 | Q_FASE252 | 3.4267 | .0033 | .7944 | 29.2970 | 47.0584 | .4967 | 30.9954 |
| C122 | Q_FASE_REG252 | 3.4213 | .0048 | .7918 | 29.1966 | 46.9017 | .4895 | 30.9540 |

Actividad alta: 1504 fases.

| Método C122 | Pinball | Error calibración | Cobertura 80 | Ancho 80 | IS80 |
|---|---:|---:|---:|---:|---:|
| RAW | 4.3355 | .0182 | .7547 | 33.3446 | 60.3317 |
| Q_GLOBAL500 | 4.3386 | .0182 | .7739 | 38.6771 | 60.0698 |
| Q_FASE252 | 4.3365 | .0159 | .7533 | 35.6749 | 60.4076 |
| Q_FASE_REG252 | 4.3308 | .0116 | .7653 | 36.3723 | 60.1888 |

Contraste candidato menos Q_FASE252; IC 95% nominales por bloques semanales de 4 semanas, 5000:

| Población | Métrica | Diferencia | IC |
|---|---|---:|---|
| Global | Pinball | -.0054 | [-.0106,-.0004] |
| Global | IS80 | -.1567 | [-.2938,-.0193] |
| Global | IS50 | -.0414 | [-.0889,.0078] |
| Alta | Pinball | -.0057 | [-.0156,.0044] |
| Alta | IS80 | -.2188 | [-.5491,.1237] |
| Alta | IS50 | -.0177 | [-.0924,.0572] |

Gate congelado: acercar cobertura alta a 80 (PASS), mejora robusta de IS80 alta con extremo superior IC <=0 (FAIL), sin deterioro global claro (PASS). ADOPTAR=FALSE. La mejora global agregada es pequeña y no resuelve el objetivo específico; la cobertura global y el error marginal global empeoran moderadamente. Cobertura de actividad alta +1.20 puntos, todavía 76.53% y no 80%, con mayor ancho. No confundir falta de evidencia robusta con prueba de inexistencia de mejora.

Pinball anual Q_FASE252 vs Q_FASE_REG252: 2021 2.7708/2.7621, 2022 4.6705/4.6682, 2023 3.4398/3.4368, 2024 2.8673/2.8598. Por actividad baja (2424), cobertura 80 80.94/79.99%, IS80 41.4449/41.4679; por actividad media (1222), cobertura 81.51/80.85%, IS80 41.7637/41.3270. La regla volvió a fase sin actividad en 148 casos por n<20; 14 cruces de cuantiles se reordenaron. Mediana de antecedentes del subconjunto alta 68, baja 134, media 64; peso medio aproximado .4113, .5150 y .3910 respectivamente. Prueba de prefijo causal PASS y reconstrucción de Q_FASE252 D2 paridad PASS.

## Decisión provisional

Mantener C122 Q_FASE252 según el criterio preespecificado; no cambiarlo usando otros cortes. Cerrar la búsqueda exploratoria de calibración; réplica Ubuntu registrada en el apéndice. No es una confirmación prospectiva. Los años 2025–26 ya fueron consultados por R08, no constituyen reserva nueva. El siguiente frente será U=H−O y D=O−L de las cinco fases completas, predecir ambas magnitudes sin escoger retrospectivamente el lado dominante en la entrada. R=U+D no autoriza sumar cuantiles marginales ni determina el primer alcance ni la adversidad. R09.8 original pendiente; V3.1 sin cambios.

Reproducción: calibrar_regimen.py, SHA256 96bbe1ddd14ed865b302cdc48f4f16f6683c0bf95b5aad1230543012a9736358, utiliza resultados_R09_D1/predicciones.csv y resultados_R09_D2/predicciones_calibradas.csv; escribe resultados_R09_D3. Candidato no requiere entrenar modelo ni instalar bibliotecas. Réplica pendiente, resultados de referencia del entorno NumPy 2.3.5/pandas 2.2.3.

## Réplica Ubuntu y cierre exploratorio — 19 diciembre 2026

Registro terminal aportado por el propietario: paridad D2 y prefijo causal PASS, 5150 fases, 2025–26 no evaluados. 

| Métrica | Q_FASE252 | Q_FASE_REG252 |
|---|---:|---:|
| Pinball global | 3.4270 | 3.4217 |
| Error calibración global | .0032 | .0057 |
| Cobertura 80 global | .7951 | .7905 |
| Ancho 80 global | 29.3793 | 29.1739 |
| IS80 global | 47.0245 | 46.8699 |
| Pinball actividad alta (1504) | 4.3251 | 4.3206 |
| Cobertura 80 actividad alta | .7566 | .7600 |
| Ancho 80 actividad alta | 35.9607 | 36.2448 |
| IS80 actividad alta | 59.8971 | 59.7011 |

Diferencias contra Q_FASE252: pinball global −.0053 [−.0108,.0001], IS80 global −.1546 [−.2837,−.0279], IS50 global −.0441 [−.0960,.0079]; actividad alta pinball −.0045 [−.0147,.0061], IS80 −.1960 [−.5000,.1240], IS50 −.0313 [−.1176,.0585]. Criterio congelado: PASS/FAIL/PASS, ADOPTAR=FALSE coincide con referencia. No se cotejaron CSV fila a fila. Por ello se cierra la búsqueda exploratoria de amplitud total D1–D3, conservando C122 Q_FASE252 como candidato, no como modelo prospectivamente confirmado. R10.1 caracteriza U y D. Sin cambiar V3.1 ni descartar R09.8 de adversidad.
