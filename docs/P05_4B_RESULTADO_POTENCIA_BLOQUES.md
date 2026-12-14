# P05.4B — Resultado y puerta de decisión

Ejecución https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49354336359, commit 7429eee504acd4333b92c4eff3dbe9450dc17a76, job 151883933521: éxito. Cinco pruebas automatizadas aprobadas. Se descargó el artefacto del piloto y se verificó SHA256 de predicciones. Sin reentrenamiento. Resultados íntegros extraídos del log y publicados en [JSON](../research/predictiva/p05/potencia_bloques_resultado.json), commit 7eefe2168b5a11a225ccb0f8f36b6c0c3f8be1d4.

## Resultados

Contrastes que alcanzan potencia simulada >=80%:

| Plaza | Objetivo | L=5 | L=10 | L=20 |
|---|---|---:|---:|---:|
| Tokio | Magnitud | 1/4 | 1/4 | 1/4 |
| Londres | Magnitud | 0/4 | 0/4 | 0/4 |
| Nueva York | Magnitud | 2/4 | 2/4 | 2/4 |
| Tokio | Forma | 10/10 | 10/10 | 8/10 |
| Londres | Forma | 10/10 | 10/10 | 10/10 |
| Nueva York | Forma | 10/10 | 10/10 | 10/10 |
| Total | | 33/42 | 33/42 | 31/42 |

HAC9 anterior 33/42; simulación confirma patrón. El diseño no garantiza potencia de magnitud para ninguna plaza frente a todas las referencias. En Londres, aun cuando la mejora descriptiva interna M1 vs B3 fue 4.24%, potencia simulada L10 de ese contraste 29.05%, y frente a B0 4.505%. Potencia depende de la alternativa fijada (mejora adicional sobre margen); no es probabilidad de acierto ni medición de beneficio comercial. Para forma, los 30 diferenciales internos medios después del margen fueron negativos; la potencia elevada no implica que exista efecto favorable. Sensibilidad L20 reduce a 8/10 en Tokio.

## Decisión

P05.4B completada. P05.5 permanece bloqueada para una evaluación con pretensión confirmatoria bajo la puerta original; tampoco ejecutar una evaluación externa exploratoria sin ratificar su alcance tras este resultado. No flexibilizar margen, familia o plazas a posteriori. Proponer revisión metodológica independiente Astra para decidir entre (a) evaluación 2020–24 explícitamente exploratoria, preservando controles y reportando insuficiencia; (b) rediseño preregistrado, con justificación de objetivos/referencias y nuevo cálculo de potencia; (c) desistir de candidatos actuales y explorar otros insumos en protocolo separado. No abrir reserva para remediar potencia.

Limitaciones: dos años internos, configuración fija lambda=.01, estacionariedad local por bloques; años sintéticos seleccionados de dos fuentes equiprobables, no observaciones adicionales. Intervalos Wilson sólo cuantifican ruido Monte Carlo condicional al umbral. No prueban representatividad. 2020–24 ya explorados descriptivamente en P04, no son holdout genuino. No se evaluaron errores externos en esta ejecución; 2025–26 intacto. Latencia y contraste estival pendientes. Decisiones técnicas (longitud principal, muestras independientes nulo/alternativa, semilla y muestreo de años fuente) registradas antes de simular. No operaciones ni backtesting.
