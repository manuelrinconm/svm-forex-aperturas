# R18.2 — Dictamen del contraste primario (recibo WSL)
28-12-2026 Colombia. Ejecución real posterior a autorización explícita de Manuel, protocolo congelado en 3426cf2cb87a84ad2e9433b6f5829e683463cb98. El recibo del terminal se distingue del ensayo sintético anterior. El [resumen transcrito](RECIBO_CONSOLA_R18_2.json) no es copia del informe agregado original ni una réplica independiente. No cambiar protocolo ni parámetros después del resultado.

## Integridad, potencia y soporte
Paquete autenticado, 9/9 pruebas sintéticas en WSL (62,912 s), INPUTS_VERIFIED 6449 B0 intacto tanto en verificación como en ejecución. La ejecución real completó los cinco cortes exteriores y emitió informe. Archivo 6449, común 6449, adicionales 25 (separados); 6449 LOCAL_MIX, 0 NO_EMISSION, 0 RAW_WARMUP. El código congelado exige controles de prefijo y paridad interna antes de publicar resultado; finalización normal no demuestra certificación física de reloj. Potencia interna previa 2017–19, 3888 filas, 10000 réplicas, MDE80 0,464296%, potencia simulada 100% al 1%/3%. Condicional a pronósticos fijos y selección en mismos años; puede ser optimista y no es garantía futura.

## Contraste primario
Reducción IS80 = 1−IS80(MIX)/IS80(Q_FASE252). Positivo favorece MIX. Valores en porcentajes:
| Bloques | Punto | IC95 nominal | IC98,333 ajustado |
|---|---:|---|---|
|4 (primario)|+0,317826|[−0,063148; +0,703495]|[−0,140358; +0,778960]|
|2|+0,317826|[−0,054463; +0,692554]|[−0,136730; +0,772804]|
|8|+0,317826|[−0,044454; +0,713399]|[−0,117312; +0,803346]|

La mejora puntual es inferior al 1%; LI ajustado no positivo y LS ajustado inferior a 1% para todas las longitudes. Aprobaron 8/11 puertas (pinball no peor que B0, cobertura global 78–82%, desviación por fase ≤5pp, ≥4/5 años, ≥3/5 fases, ninguna fase >3% peor, signo de bloques y exclusión de años). Fallaron 3 (reducción ≥1%, LI ajustado positivo, ancho80 no mayor que control). Estabilidad descriptiva favorable pero sin evidencia estadística suficiente. **CLOSE_BELOW_PRACTICAL**: cerrar mezcla parcial bajo esta receta, no promover ni retocar. No inferir que el control Q_FASE252 no sea útil frente a B0; su comparación agregada está pendiente del informe completo.
## Selección causal
MIX50 en 2020–2023; MIX80 en 2024. Elección en tres años anteriores; no elección retrospectiva del peso ganador global. Datos de selección, IC y puertas en recibo. 
## Pendientes y continuidad
Informe local: /mnt/c/Estrategia SVM Quant/Datos/R18_2_resultados_20261228_222039/informe_R18_2.json. Solicitar sólo ese JSON agregado para comparar B0/Q_FASE252/MIX, métricas absolutas, ancho/colas/calibración por fase, especialmente LD+NY, alertas, prefijos y hashes. No repetir calibración ni entrenar. Mantener B0 y C122 R17 congelados. R18.3 bosque cuantílico, independiente sobre B0 conforme Astra, sólo preparar después de cerrar revisión, ejecutar tras autorización separada. Reloj provisional, evaluación retrospectiva 2020–24, sin confirmación independiente; no 2025–26, dirección ni backtesting.
