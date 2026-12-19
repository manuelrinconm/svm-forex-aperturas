# R09-D2 — Calibración temporal y réplica Ubuntu

19 diciembre 2026. Se ejecutó el [protocolo congelado antes de evaluación](R09_D2_PROTOCOLO.md), commit c20334d5fd577ebdad996edc8b4e3a460e7a25e0, sobre predicciones de referencia D1. Réplica Ubuntu completada posteriormente (ver sección final). 2020 inicialización (1299); 2021–2024 evaluación (5150) en común. No se consultaron etiquetas 2025–26. No reentrenamiento de HGB ni cambio de V3.1.

## Resultados de referencia

| Modelo | Método | Pinball | Error medio calibración | Cobertura 80 | Ancho 80 | IS80 | Cobertura 50 | IS50 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ATR_MOVIL | RAW | 3.6057 | .0039 | .7889 | 30.5586 | 49.9231 | .4986 | 32.5141 |
| C11 | RAW | 3.5032 | .0047 | .7979 | 29.5319 | 47.7306 | .5066 | 31.7604 |
| C11 | Q_GLOBAL500 | 3.4956 | .0013 | .7977 | 30.0622 | 47.7311 | .4971 | 31.6801 |
| C11 | Q_FASE252 | 3.4797 | .0068 | .7889 | 29.7092 | 47.5025 | .4948 | 31.5274 |
| C11 | CQR_GLOBAL500 | 3.5052 | .0068 | .8089 | 30.0173 | 47.7944 | .5136 | 31.7749 |
| C122 | RAW | 3.4600 | .0080 | .7852 | 27.2544 | 47.8921 | .4903 | 31.2000 |
| C122 | Q_GLOBAL500 | 3.4641 | .0016 | .7986 | 29.8737 | 47.9029 | .4940 | 31.2525 |
| C122 | Q_FASE252 | **3.4267** | .0033 | .7944 | 29.2970 | **47.0584** | .4967 | **30.9954** |
| C122 | CQR_GLOBAL500 | 3.4609 | .0128 | .8058 | 28.5588 | 47.8937 | .5082 | 31.2180 |

Error calibración = media de diferencias absolutas entre nivel nominal y frecuencia observada R ≤ cuantil. Comparación de CQR restringida a intervalos; los cuantiles resultantes se tabulan como diagnóstico. Menor pinball/IS es mejor. Ancho en pips. Los números RAW difieren del resumen D1 porque aquí se excluye 2020.

Para C122 Q_FASE252 vs C122 RAW, mejora de pinball −.0333 (IC nominal 95% [−.0573, −.0092]), IS80 −.8337 [−1.4707, −.2133], IS50 −.2046 [−.3931, −.0136]. Pinball de C11 Q_FASE252 −.0235 [−.0528, +.0051] no concluyente. C122 Q_GLOBAL500 mejora calibración marginal, pero pinball +.0041 [−.0064,+.0142] e IS80 +.0108 [−.3559,+.3580]. CQR ensancha por construcción y no presenta una mejora clara de IS80 en C122. 

## Desglose C122 Q_FASE252

| Grupo | Pinball RAW | Pinball corregido | Cobertura 80 RAW | Cobertura 80 corregida |
|---|---:|---:|---:|---:|
| 2021 | 2.7682 | 2.7708 | 80.69% | 81.38% |
| 2022 | 4.7137 | 4.6705 | 74.70% | 76.53% |
| 2023 | 3.5174 | 3.4398 | 78.48% | 80.42% |
| 2024 | 2.8830 | 2.8673 | 80.09% | 79.32% |
| TK | 2.8686 | 2.8641 | 80.81% | 79.36% |
| TK+LD | 2.5728 | 2.5836 | 77.87% | 78.16% |
| LD | 2.8089 | 2.8227 | 81.65% | 80.00% |
| LD+NY | 5.7067 | 5.5603 | 74.98% | 79.37% |
| NY | 3.3639 | 3.3224 | 77.28% | 80.29% |
| ATR bajo | 3.1205 | 3.0426 | 79.17% | 80.94% |
| ATR medio | 3.0560 | 3.0689 | 81.01% | 81.51% |
| ATR alto | 4.3355 | 4.3365 | 75.47% | 75.33% |

Frecuencias por debajo o igual de P10, P25, P50, P75, P90 para C122 calibrado por fase: 10.16%, 25.50%, 50.43%, 75.17%, 89.59%.

## Dictamen provisional

C122 Q_FASE252 satisface el criterio de mejora agregada frente a su RAW, con leve ampliación de intervalo (27.25 a 29.30 pips, aproximadamente +7.5%) y mejor IS. Frente al ATR móvil, intervalo todavía más estrecho (30.56 pips) y menor pinball. La mejora no es uniforme: 2021, TK+LD, LD y ATR medio/alto no mejoran pinball; actividad alta continúa bajo cubierta. Q_GLOBAL500 tiene menor error marginal global, pero peores pérdidas propiamente dichas que Q_FASE252. Conservar RAW y C11 como controles. No declarar robustez prospectiva: 2021–24 ya son desarrollo y los intervalos de confianza no corrigen multiplicidad ni selección.

Custodia: orden y cierres de fuentes verificados; 500 antecedentes globales, 252 por fase en todas las evaluaciones; ningún fallback. 18 cruces de cuantiles C122 Q_FASE252 y 7 en C11 fueron reordenados. Prueba de prefijo PASS: aumentar etiquetas desde la primera fase 2023 en 1000 pips no altera predicciones de calibración hasta dicha apertura incluida. Script de réplica entregado calibrar_distribucion.py, SHA256 f0fcd5c9084616751f2f0db37b3ec367d7bdc14aadd06a146eee938ff1731df1, usa resultados_R09_D1/predicciones.csv y escribe resultados_R09_D2. Entorno de referencia NumPy 2.3.5/pandas 2.2.3. No requiere PyTorch ni nuevas librerías. La réplica Ubuntu se registra en el apéndice siguiente; resta el cotejo de CSV individuales por grupo y por fase. No cambia el estudio pendiente de adversidad R09.8.

## Réplica Ubuntu — 19 diciembre 2026

Registro de consola suministrado por el propietario: 2020 arranque, 5150 fases 2021–24, prueba de prefijo causal PASS y finalización normal. Sin etiquetas 2025–26. Se reproducen magnitudes y conclusiones con pequeñas diferencias atribuibles potencialmente al entorno y a predicciones D1 ligeramente distintas, no se ha aislado su causa. No hay verificación fila a fila de los CSV de Ubuntu.

| Modelo | Método | Pinball | Error calibración | Cobertura 80 | Ancho 80 | IS80 | Cobertura 50 | IS50 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ATR_MOVIL | RAW | 3.6057 | .0039 | .7889 | 30.5586 | 49.9231 | .4986 | 32.5141 |
| C11 | RAW | 3.5043 | .0054 | .8014 | 29.5305 | 47.7908 | .5085 | 31.7795 |
| C11 | Q_GLOBAL500 | 3.4969 | .0018 | .8004 | 29.9687 | 47.7362 | .4948 | 31.7126 |
| C11 | Q_FASE252 | 3.4796 | .0062 | .7905 | 29.7011 | 47.5517 | .4911 | 31.5346 |
| C11 | CQR_GLOBAL500 | 3.5060 | .0073 | .8095 | 29.9808 | 47.8454 | .5148 | 31.7921 |
| C122 | RAW | 3.4596 | .0083 | .7816 | 27.1972 | 47.9217 | .4936 | 31.2284 |
| C122 | Q_GLOBAL500 | 3.4648 | .0007 | .7984 | 29.8145 | 47.9591 | .4986 | 31.2861 |
| C122 | Q_FASE252 | **3.4270** | .0032 | .7951 | 29.3793 | **47.0245** | .4938 | **31.0145** |
| C122 | CQR_GLOBAL500 | 3.4601 | .0116 | .8045 | 28.4212 | 47.9077 | .5085 | 31.2436 |

Contrastes contra RAW del mismo modelo, diferencias de pérdida e IC nominal95% por bloques (registro Ubuntu):

| Modelo | Método | Pinball [IC] | IS80 [IC] | IS50 [IC] |
|---|---|---|---|---|
| C11 | Q_GLOBAL500 | -.0074 [-.0267,.0107] | -.0546 [-.2990,.1975] | -.0669 [-.2811,.1177] |
| C11 | Q_FASE252 | -.0247 [-.0546,.0044] | -.2391 [-.7305,.2767] | -.2449 [-.5281,.0260] |
| C11 | CQR_GLOBAL500 | +.0017 [.0008,.0027] | +.0545 [.0173,.0937] | +.0126 [.0032,.0224] |
| C122 | Q_GLOBAL500 | +.0052 [-.0041,.0140] | +.0374 [-.2808,.3407] | +.0577 [-.0093,.1246] |
| C122 | Q_FASE252 | -.0327 [-.0569,-.0087] | -.8972 [-1.5268,-.3027] | -.2140 [-.4102,-.0166] |
| C122 | CQR_GLOBAL500 | +.0005 [-.0023,.0032] | -.0140 [-.1146,.0833] | +.0152 [-.0097,.0398] |

C122 Q_FASE252 conserva la ventaja respecto a su versión original en las tres pérdidas; cobertura central 80 sube de 78.16 a 79.51%, error de calibración de 0.83 a 0.32 puntos porcentuales, y ancho 80 sube 8.02%. Frente a ATR_MOVIL, pinball aproximadamente 4.96% menor y ancho 3.86% menor (comparación descriptiva, sin IC emparejado nuevo vs ATR). Q_GLOBAL500 obtiene mejor calibración marginal pero no mejora las pérdidas de C122. Las métricas por fase/año/régimen de Ubuntu no están en el registro recibido, por lo que no se afirma concordancia de esos desgloses.

**Candidato de desarrollo:** C122 Q_FASE252, no superioridad universal o validación prospectiva. R09-D2 completa su réplica de consola. Próximo ensayo recomendado, R09-D3: una única prueba acotada de calibración por fase y actividad previa, con respaldo parcial a la distribución por fase cuando hay pocos datos, para abordar la cobertura baja en actividad alta observada en referencia. Prerregistrar regla y ventanas, conservar controles y cerrar la búsqueda de calibración si no hay mejora robusta. Después estudiar excursiones bilaterales desde la apertura. R09.8 de adversidad sigue pendiente. No modificar V3.1 ni reutilizar 2025–26 como reserva ciega.
