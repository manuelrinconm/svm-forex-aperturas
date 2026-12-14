# P05.4 — Primer piloto interno ejecutado

Ejecución GitHub Actions https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49340549450, commit 3cec7304aa437cc262879110e04b4f5b7ba487d3, éxito. Resumen reproducido desde el registro de ejecución: [JSON](../research/predictiva/p05/piloto_interno_resumen.json), commit 9f778509eae5ff5350b1060bcd3927124f4b690e. Artefactos completos del piloto en Actions (retención 14 días); regenerables desde el commit, código y fuente P01 fijados. No se ha realizado comprobación byte a byte de los artefactos descargables; se registran sus huellas calculadas en ejecución.

## Resultados
162 ajustes de regresión de mediana (B3/M1/M2, 3 lambdas, 3 objetivos, 3 plazas, 2 años) sin fallos. Se produjeron 18696 filas evento-método/configuración, no aperturas independientes. Ajuste máximo 2018 y evaluación interna 2018–2019. No se calcularon predicciones ni errores externos 2020–2024.

Para magnitud, comparación piloto fijo lambda=.01, MAE medio de años internos, pips:
| Plaza | B3 actividad | M1 actividad + R | Reducción relativa |
|---|---:|---:|---:|
| Tokio | 2.3671 | 2.3810 | -0.59% |
| Londres | 4.6275 | 4.4314 | 4.24% |
| Nueva York | 3.6231 | 3.6303 | -0.20% |
La mejora descriptiva de Londres no certifica predictibilidad, ni justifica seleccionar esa plaza tras observar el resultado. En Tokio y NY M1 empeora frente a B3. Para forma M2 no supera en .005 a todas las referencias en ninguna plaza; no inferir imposibilidad general.

## Puerta de potencia
33/42 contrastes alcanzan potencia aproximada >=.8 con HAC9 y 1305 fechas de agenda externa por plaza: 3/12 para magnitud, 30/30 para forma. Para magnitud ninguna plaza satisface potencia en las cuatro referencias exigidas. Potencia calculada sobre dos años internos, configuración fija .01 y supuesto de mejora adicional definida por Astra; no es significancia ni probabilidad de acierto. No se han ejecutado aún simulación por bloques ni selección interna de lambda para pliegues externos. Soporte preliminar de datos cumple 21/21 plaza-años 2018–24 (cobertura mínima 99.23%, lunes Tokio por estrato mínimo 94.44%), no reemplaza soporte de pronósticos.

## Decisión
Mantener P05.5 bloqueado hasta revisar simulación de potencia, resultados internos y viabilidad del diseño. No cambiar márgenes, familia de 42 contrastes ni escoger plazas por sus resultados. Si potencia insuficiente persiste, decidir con el propietario y eventualmente Astra si realizar una evaluación externa explícitamente exploratoria e inconclusa o rediseñar/prerregistrar otro ensayo. Sin entrenamiento de producción, validación confirmatoria ni backtesting. Reloj y latencia operativa pendientes; reserva 2025–2026 intacta.
