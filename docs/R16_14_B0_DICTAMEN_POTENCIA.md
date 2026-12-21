# R16.14-B0 — Potencia conjunta del candidato GEOM_R50
**Diseño de muestra ejecutado; gate prospectivo sigue bloqueado.** 21-12-2026 Colombia. Protocolo de cálculo publicado antes de ejecución: GitHub 3fa58c869fde127d17b46e0002c78faeba16061b. Verificados los 25 hashes del manifiesto R16.14-A desde raíz del workspace. No reentrenamiento, precios nuevos ni etiquetas 2025+. Guía histórica svm-forex-quant consultada, continuidad científica en svm-forex-aperturas.
## Evidencia de entrada
6.449 fases distintas OOF 2020–24, 25.264 actualizaciones dependientes, 262 semanas calendario (incluidas dos semanas de borde parcial), 256 actualizaciones sin ambos objetivos pendientes (ningún objetivo elegible), excluidas de pérdidas pero registradas. N por horizonte 6445/6436/6406/5721. Familias 16; efectos y matriz de covarianza guardados. Pérdidas promediadas igual por fase/h. Reducciones reproducidas:
| minutos | diferencia vs neutral | Brier conjunto vs neutral | Brier conjunto vs DIST_ATR | diferencia vs DIST_ATR |
|---:|---:|---:|---:|---:|
|5|6.117%|2.628%|1.146%|0.014%|
|15|9.896%|4.233%|1.142%|-0.007%|
|30|14.559%|6.140%|1.219%|0.018%|
|60|20.147%|8.223%|1.353%|0.087%|

## Potencia aproximada conjunta
Máximo de semanas requeridas entre HAC Bartlett 4/8/13 semanas, normal multivariada 100.000 draws, Bonferroni bilateral 16, límites inferiores >0 y estimación >=1% para superioridad; NI límite >-0.5%. La geometría conserva los 16 ajustes, aunque es familia diagnóstica de 8. 
| Escenario | 80% semanas | 90% semanas | 90% años | peor potencia 2 años |
|---|---:|---:|---:|---:|
| Geometría, efectos históricos (sólo 8) |27|32|0.62|~100% simulado |
| 16, efectos históricos |400|822|15.81|54.78% |
| 16, Brier DIST_ATR 1.5%, NI verdadero 0 |128|164|3.15|66.38% |
| 16, Brier DIST_ATR 2%, NI verdadero 0 |111|138|2.65|76.26% |
| 16, Brier DIST_ATR 3%, NI verdadero 0 |111|137|2.63|76.67% |
| 16, Brier DIST_ATR 0.5%, NI verdadero 0 |—|—|—|1.24% |
Último escenario no satisface umbral práctico asintótico. A 5 años y efectos históricos, peor potencia 73.85%; 10 años 83.85%. 822 semanas ~20.233 fases a densidad histórica, no 20.233 independientes. Inflación covarianza 50%: 1.233 semanas (~23.7 años) para 90% histórico total, geometría 48 semanas. Si se exigiera demostrar reducción >=1% por límite inferior (sensibilidad estricta, no el gate principal), 8.425 semanas para total histórico, no diseño viable. Las duraciones no son promesas ni observación necesaria exacta: cálculo normal aproximado condicionando efecto/covarianza empíricos, potencia Monte Carlo y extrapolación en régimen estable, no incluye deriva ni incertidumbre de estimación de efectos. La sensibilidad no es un IC de potencia. La diferencia principal frente DIST_ATR apenas supera el mínimo de 1% puntual, especialmente 5/15 min. No se puede concluir que cualquier efecto sea constante. 90% de potencia no es probabilidad de que la hipótesis sea cierta. La regla de mínimo 2 años se mantiene como propuesta para estabilidad y diversidad, aunque geometría sola requiera menos según simulación.
## Dictamen y decisión pendiente
No aconsejo comprometer recursos durante ~16 años para el gate total bajo efectos actuales. Recomiendo separar explícitamente: (1) ratificar prospectivamente una pregunta más acotada, comprobar el efecto geométrico frente a NEUTRAL durante al menos 2 años completos (aprox 2.560 fases a densidad histórica; confirmar capacidad de captura y cobertura), manteniendo ajuste conservador 16 y resultados vs DIST_ATR como secundarios exploratorios, no declarar mejora incremental; (2) buscar mejoras incrementales con una hipótesis nueva, posiblemente fuentes adicionales sincronizadas u otros pares para generalización separada, nunca sumar pares/horizontes como observaciones independientes; si se conservan los mismos 16 coprimarios, un plazo 2 años tiene ~55% de potencia bajo efecto histórico y no es un sustituto del diseño. El escenario 2% es hipotético, no resultado probado. Cualquier cambio de familia es un nuevo protocolo previo a nuevas etiquetas, no adoptar automáticamente. 
No se ha fijado fecha de inicio ni final, debido a datos no disponibles, ratificación pendiente y autenticación/procedencia de feed/reloj y anclaje externo del registro pendientes. Confirmar fuente y disponibilidad real; 2025–26 no son nueva muestra independiente y su calentamiento necesita autorización específica, no se ha realizado. No hay prueba de orientación futura a distancias iguales, rentabilidad ni valor comercial. R16.14-B0 termina cálculo y propone una decisión; R16.14-B no iniciado.
