# R14.5 — Dictamen de auditoría y congelación (19-12-2026)

**Estado: PASS de reproducción y congelación del candidato de investigación. Validación prospectiva BLOQUEADA.**

## Evidencia
- Ajuste histórico 2016–24: 11.237 fases elegibles. Reproducción cronológica 2020–24: 6.449 fases, 6.439 con al menos un objetivo elegible; 40.329 predicciones CLEAN elegibles por modelo (HIST_TRAY, SCALE64, SIMPLE64).
- Paridad de probabilidades (diferencia máxima 1,11e-16), decisiones y etiquetas seguras/posibles contra R14.4; paridad cinco cuantiles D1 de 2024. Custodia de entradas y pesos verificada.
- Pruebas sintéticas de causalidad, orden, empate, ausencia, duplicidad y prefijo: PASS. Recarga en proceso nuevo, hashes y corte temporal de estado: PASS. Ejecución con Python optimizado (-O) rechazada.
- Entre las 5.150 fases de selección 2021–24, HIST_TRAY a 5 min y mínimo 10 pips pendientes: 360/937 = 38,42%; SCALE64: 314/925 = 33,95%. Diferencia +4,47 puntos porcentuales, IC ajustado R14.4 +1,32 a +7,52 pp. Sólo 1 de 12 pruebas de selección R14.4 pasó; no hay evidencia confirmada para mínimos de 20 o 30 pips pendientes. Mediana de pendiente seleccionada 14,9 pips; cobertura sobre todas las fases 18,19%.
- Estado al cierre de 2024: 2.236 trayectorias de 10 claves fase/duración; 3.780 puntuaciones en 15 claves fase/modelo. Pesos R50 reutilizados de R12.0, sin cambio de pesos. No se evaluaron 2025–26 en R14.5.

## Estabilidad descriptiva (no usar para elegir fase, año o lado)
| Año | Precisión HIST_TRAY | Precisión SCALE64 | Cobertura HIST_TRAY sobre fases con emisión propia |
|---|---:|---:|---:|
| 2021 | 33,33% | 28,26% | 11,77% |
| 2022 | 40,55% | 36,09% | 38,05% |
| 2023 | 42,00% | 33,64% | 7,75% |
| 2024 | 35,58% | 34,07% | 15,99% |

La cobertura varía sustancialmente. Mejoras retrospectivas no equivalen a demostrar rentabilidad ni a una predicción bilateral asimétrica preapertura fiable. Aquí se selecciona un objetivo tras cinco minutos observados y se conserva la apertura original como referencia. Las excursiones internas que no crucen O no cuentan como adversidad.

## Límites y continuidad
El núcleo no certifica por sí mismo el lector C03, procedencia/causalidad de las 122 características, la bitácora inmutable, ni la cobertura de fases futuras. El replay utiliza fases históricas completas y etiquetas previamente construidas; no es una auditoría externa independiente. En prospectivo no se puede exigir completitud posterior para emitir; faltantes se registran y se someten al gate del protocolo. No hay backtest económico, ejecución ni verificación de precio negociable bid/ask.

R14.6 propuesto: construir/certificar adaptador C03–C122 y bitácora de emisiones; congelar contrato y probar con datos sintéticos. Antes de utilizar 2025–26 como calentamiento del estado, pedir autorización explícita. No reentrenar, seleccionar, ni medir rendimiento durante calentamiento. R12 ya reveló esos años: no son un holdout nuevo. Faltan datos posteriores al arranque real; el protocolo fija 10.500 fases elegibles para la prueba confirmatoria, estimación temporal aproximada de ocho años, no garantía de potencia. Si no se autoriza calentamiento, preregistrar arranque en frío. No operar en vivo.

Evidencias: PROTOCOLO.md; CONTRATO.md; motor_congelado.py; auditar_congelar.py; ejecucion.log; resultados/manifest.json; resultados/replay.csv; resultados/estabilidad.csv. Los pesos/estado y datos por fase se mantienen privados, no se publican en GitHub.
