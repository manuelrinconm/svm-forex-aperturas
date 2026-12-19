# R11.3 — Resultados de referencia (réplica confirmada)
19 diciembre 2026. Protocolo previo 43f64bbae2e7f5fb7972d7be7a624d8eb00a63e3. Paridad R11.2 PASS; P80 prefijo, SHA M1, paridad pHit fijo PASS. Objetivos 0/5/10/20% evaluados por cada lado, 2021–24, ajuste años anteriores cerrado. 2025–26 excluidos. No cambiar V3.1.
|Familia|Modelo|N|Brier cond|Brier seguro|Brier posible (misma predicción)|
|---|---|---:|---:|---:|---:|
|FIX|HIST|5150|NA|.052308|.052834|
|FIX|FACT_SIM|5150|.151911|.052205|.052738|
|FIX|HGB_C11|5150|.148291|.051916|.052436|
|FIX|HGB_C122|5150|.148875|.051982|.052498|
|P80|HIST|5020|NA|.031868|.032010|
|P80|FACT_SIM|5020|.186404|.031234|.031377|
|P80|HGB_C11|5020|.179100|.031155|.031299|
|P80|HGB_C122|5020|.184594|.031223|.031366|
FIX 10478 combinaciones lado-objetivo alcanzadas, P80 920. P80 5020/5150 disponibles, 130 sin ventana completa. Objetivo P80 mediana 31.8 pips, mínimo 21, máximo 68.3; paridad adicional P80 frente M>=80 en 9297 filas elegibles con M verificado PASS. Sin casos P80 evaluación sin antecedentes, mínimo 194. No comparar errores absolutos entre diferentes universos/objetivos.
|Familia/modelo|Delta cond vs FACT_SIM|IC95|Delta seguro vs FACT_SIM|IC95|Delta seguro vs HIST|IC95|Gate|
|---|---:|---|---:|---|---:|---|---|
|FIX C11|-.003619|[-.005260,-.002078]|-.000288|[-.000410,-.000171]|-.000392|[-.000526,-.000260]|PASS|
|FIX C122|-.003035|[-.004606,-.001533]|-.000223|[-.000354,-.000096]|-.000326|[-.000457,-.000196]|PASS|
|P80 C11|-.007304|[-.011846,-.002945]|-.000079|[-.000175,.000012]|-.000714|[-.000949,-.000499]|FAIL|
|P80 C122|-.001810|[-.007701,.003739]|-.000011|[-.000128,.000110]|-.000645|[-.000861,-.000440]|FAIL|
Todos sin deterioro claro por lado según gate. FIX mejora incremental con ambos; C11 menor error descriptivo, candidato parsimonioso, no comparación inferencial directa entre modelos. P80 C11 mejora condicional pero no incondicional sobre FACT_SIM: no adoptar integralmente. Sensibilidad posible de R11.3 puntúa mismas predicciones seguras (distinto de R11.2 que reestima referencia para posible). Resultados exploratorios con IC nominales y múltiples contrastes. No afirmar utilidad económica ni predicción dirección. 
P80 20% evento seguro C11 pmean .06330 vs observado .06096, Brier .05576 vs FACT_SIM .05587 (descriptivo). FIX C11 reducción condicional 2.38%, Brier seguro vs HIST 0.75%. No seleccionar objetivo/tolerancia por estos resultados.
Script aprender_adversidad.py SHA256 5bc3c913c5d36cbdb503ba8e73e20056f871aba3f6141119ff514a99886b7fad. Requiere programas anteriores caracterizar_adversidad.py y predecir_alcance_limpio.py, archivos R09.1/D1, R10.1/6, R11.1/2 y CSV largo o fuentes anuales originales. Salidas resultados_R11_3. Próximo réplica; luego R11.4 integrar y calibrar sin cambiar pHit, evaluar capacidad discriminativa del objetivo limpio vs base histórica en cortes predefinidos; P80 queda pendiente de evidencia integral. No usar 2025–26 para selección.

## Réplica Ubuntu — 19 diciembre 2026
Log recibido del usuario: paridad R11.2, SHA M1, prefijo causal y pHit FIX PASS. FIX N=5150; C11 cond .148284, Brier .051908, delta vs FACT_SIM -.000299 IC95 [-.000426,-.000178], vs HIST -.000401 [-.000537,-.000266]; C122 cond .148998, Brier .051982, delta vs FACT_SIM -.000225 [-.000353,-.000096]. Ambos gates PASS. P80 N=5020; C11 cond .178904, Brier .031148, delta vs FACT_SIM -.000087 [-.000188,.000007]; C122 cond .183926, Brier .031230; ambos gates FAIL. Pequeñas diferencias numéricas sin cambio de decisión. C11 FIX queda candidato provisional por parsimonia, no superioridad inferencial. Continúa R11.4 sin 2025–26.
