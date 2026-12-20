# R14.6-A — Calentamiento del estado histórico autorizado
Fecha: 19-12-2026. **PASS del calentamiento hasta la última fase certificada; prospectivo aún bloqueado.**

## Resultado técnico (no rendimiento)
| Año | Fases programadas | Trayectorias completas incorporadas | Sólo scores (prefijo válido, fase incompleta) | Sin prefijo |
|---|---:|---:|---:|---:|
| 2025 | 1305 | 1294 | 2 | 9 |
| 2026 | 1215 | 1210 | 0 | 5 |
| Total | 2520 | 2504 | 2 | 14 |

722.158 M1 de 2025–26 cotejadas con SHA256 bruto y normalizado y caché certificado R12.2 (373.558 y 348.600). Paridad independiente C122 sobre las fases completas, incluido histórico; comprobación con prefijo truncado en una fase de cada año. Las dos fases parciales se reconstruyeron usando exclusivamente contexto antes de apertura; no se incorporaron trayectorias incompletas. 14 fases sin prefijo registradas y sin emisión. Los resultados de settle sólo alimentan el estado del modelo, no se evaluaron, compararon, ni reportaron resultados de rendimiento sobre 2025–26. No se leyó el informe de rendimiento de R12 ni se hizo fit. Se preservó la definición R14.5 de adversidad frente a O, toda la fase, cinco primeras M1 y mínimo diez pips pendientes. 

Estado anterior: 2.236 trayectorias / 3.780 scores. Estado actualizado: 2.316 trayectorias / 3.780 scores (colas de hasta 252 por clave). Serialización y recarga en proceso nuevo, hashes, cronología y cadena de recibos locales PASS. Pesos SHA256 sin cambios: 9ef1f7c6bed12597859e238be799a7018907e548a7ac9549753d1ab5d8c49009. Nuevo estado SHA256: 4eebde7f5a557d9049ac9e39a2f83325e4c1371f576bd4357097ae1c31ef43ba. 

Última fase cerrada: 2026-12-07 22:00 UTC. Última barra disponible cierra 2026-12-08 00:00 UTC. No hay fuentes certificadas posteriores en los materiales disponibles. 2025–26 no constituyen un holdout nuevo (R12 los evaluó); este calentamiento no es validación prospectiva ni demuestra desempeño.

## Continuidad
R14.6-B: construir adaptador autónomo C03–C122 para entradas nuevas y bitácora persistente de emisión, con pruebas de causalidad, calendario, reinicio, recepción tardía y ausencia de barras. El script actual usa matrices y cachés previamente auditados para fases completas, y reconstrucción independiente de contexto para dos fases parciales; no es un motor autónomo de adquisición de datos. Cadena hash local no es sello inmutable externo. Completar brecha desde 2026-12-08 hasta arranque real, exclusivamente calentamiento con fuentes certificadas y sin métricas ni ajuste. No evaluar en directo, ni operar, hasta definir y verificar la adquisición y registro. Mantener protocolo R14.5 para evaluación futura.

Artefactos privados: estado, manifiesto y registro de calentamiento; código y protocolo en GitHub. El paquete permite cargar el estado con el núcleo original y pesos congelados, en el entorno de R14.5; para reproducir el calentamiento desde cero se requieren las fuentes, cachés y scripts de auditoría de R12.2 en sus rutas originales. Los datos brutos no se redistribuyen.
