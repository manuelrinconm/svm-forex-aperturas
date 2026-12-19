# R12.1 — Validación temporal de candidatos congelados
**19 de diciembre de 2026.** EUR/USD. Protocolo preespecificado: commit e423f17bbc6ceb3a9b78a681699ba6dc6965c5e8 (antes de evaluar). Congelación R12.0: 11.237 fases elegibles 2016–2024; no reentrenamiento ni selección de parámetros sobre 2025–2026; actualización exclusiva del estado histórico causal después de cierre. Esta evaluación no constituye una muestra completamente virgen: R08 había examinado parcialmente estos años. Periodo 2026 parcial, hasta 7 de diciembre UTC.

## Integridad
- 1.294 fases elegibles 2025 y 1.210 2026, total 2.504. Cinco fases TK, TK+LD, LD, LD+NY, NY. No truncar a una hora.
- 373.558 velas 2025 y 348.600 2026; archivos originales recuperados de Biblioteca, SHA-256 anual coincide con recibos certificados. Sin cuarentena en estos años.
- Identidad de muestras y contexto R09.1, estado/pesos congelados, cronología, sintéticos M1 y prefijo causal superados.
- Comparación independiente de extremos R08 frente a reconstrucción M1: identidad exacta U, D, hit, predicciones RAW, cuantiles R y bilaterales, pHit en 2.504 fases.
- Adversidad exclusivamente contraria al precio de apertura hasta primer objetivo; retrocesos internos no se penalizan. Cotas seguro/posible resuelven orden intravela desconocido sin inventarlo.
- 5000 remuestras de bloques circulares de cuatro semanas UTC por año, semilla 676, IC 99,1667% Bonferroni para seis familias.

## Resultados primarios
| Familia | Candidato | Referencia | Candidato | Referencia | Diferencia | IC simultáneo | Gate |
|---|---|---|---:|---:|---:|---|---|
| 1 amplitud pinball | HGB_C122 Q_FASE252 | ATR_MOVIL |3,435395|3,578006|-0,142611|[-0,239148; -0,058321]|PASS|
| 2 bilateral pinball | SIM_R50 | ATR_MOVIL |3,332264|3,373955|-0,041691|[-0,069442; -0,015548]|PASS|
| 3 Brier pHit | SIM_R50 | ATR_MOVIL |0,135748|0,136969|-0,001221|[-0,002309; -0,000208]|PASS|
| 4 Brier condicional hit | HGB_C11 | FACT_SIM |0,146501|0,150164|-0,003662|[-0,006751; -0,000995]|PASS|
| 5 Brier limpio seguro | HGB_C11 | FACT_SIM |0,048573|0,048849|-0,000276|[-0,000544; -0,000034]|PASS|
| 5 Brier limpio seguro | HGB_C11 | HIST |0,048573|0,049140|-0,000566|[-0,001248; -0,000170]|PASS|
| 6 precisión macro ANY tol20 | FACT_SIM W252 | TODAS |27,9019%|20,3974%|+7,5045 pp|[+2,7956; +13,3623] pp|PASS|

6/6 familias superan sus criterios registrados, incluida la intersección de ambos contrastes de familia 5. Las mejoras de Brier son pequeñas, aunque detectables. Brier condicionado calculado solo sobre alcances realmente observados, 4.832 eventos de alcance (19.328 combinaciones de tolerancia). En resultados posibles se conserva el mismo orden de Brier que en seguro. La mejora no demuestra dirección dominante.

## Amplitud y cobertura
MAE mediana de amplitud: 9,43 vs 9,75 pips ATR; 2025 10,84 vs 11,14; 2026 7,93 vs 8,27. Cobertura nominal 80%: 78,16% (ATR 78,35%); anchura 28,68 frente a 31,20 pips. El intervalo mejora en puntuación y estrechez, pero la cobertura aún está algo por debajo de 80%. SIM_R50 bilateral cobertura 80,59%, anchura 29,66 pips (ATR 80,07%, 30,58). HGB_C11 seguro pmedia 5,5125% vs observado 5,4201%, agregado de objetivos/lados/tolerancias; no confundir con la precisión de selección.

## Selección FACT_SIM W252
Cada objetivo es evaluado como evento ANY (al menos un sentido; sin saber cuál), adverso previo máximo 20% del objetivo. El score no predice el sentido dominante. Selección causal sobre el 20% superior del historial móvil, no cuota exacta.

| Objetivo pips | Base | Seleccionados | Aciertos | Precisión | Recall |
|---|---:|---:|---:|---:|---:|
|10|34,67%|532|198|37,22%|22,81%|
|20|24,24%|514|168|32,68%|27,68%|
|30|14,26%|526|123|23,38%|34,45%|
|40|8,43%|524|96|18,32%|45,50%|

Cobertura macro global 20,93%; 2025 29,85%, 2026 11,38%. Precisión macro anual 27,99% y 27,69%. No se ha resuelto la estabilidad de cantidad de alertas. No se estableció superioridad de C11 como ranking (diagnóstico, no familia primaria); mantener FACT_SIM W252, tal como se preregistró.

## Dictamen
Se confirma temporalmente la arquitectura modular de predicción de magnitud y alcance limpio. Conservar HGB_C122 Q_FASE252 para amplitud; SIM_R50 RAW para distribución bilateral y pHit; HGB_C11 para probabilidad de alcance limpio seguro FIX; FACT_SIM W252 para selección ANY. No sustituir la definición por retroceso desde máximo. No entrenar nuevamente sobre este conjunto para rescatar resultados. Siguiente paso recomendado: auditoría independiente/reproducción Ubuntu con su propia congelación R12.0 y diseño de evaluación prospectiva; después, y por separado, estudiar reglas de entrada/salida, costes y riesgo. No es backtest económico ni prueba de rentabilidad. No se publican cotizaciones originales ni pesos.
