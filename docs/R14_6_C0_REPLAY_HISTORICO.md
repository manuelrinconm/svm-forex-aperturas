# R14.6-C0 — Replay técnico con histórico existente
20-12-2026. Manuel solicitó utilizar únicamente los datos disponibles. No es una prueba prospectiva. Ensayo ejecutado en el entorno de investigación, no en el Ubuntu de Manuel.

## Alcance y custodia
Se eligieron las primeras 20 fases programadas de 2025 (1–6 de enero), incluyendo Año Nuevo y el fin de semana; no se hizo selección por resultado. Copia temporal del estado congelado 2024, no el estado calentado a diciembre de 2026. Verificación SHA de pesos, semilla, caché M1, archivo original anual 2025, referencia de calentamiento A y tensores de referencia. Segmentos de filas originales se entregan con watermark cronológico simulado, sin velas futuras al adaptador. No se entrena ni se calculan métricas de rendimiento, ni se emiten órdenes. El código de reproducción es research/R14_6/replay_historico.py; requiere el árbol de artefactos privados de investigación.

## Hallazgo y corrección metodológica
El primer ensayo se detuvo en la fase 11745 por falta de igualdad byte a byte del recibo. La reconstrucción de ATR desde M1 dio 5.935401016537541 frente a 5.93540101654 procedente del CSV redondeado de R14.6-A; C122 fue equivalente a tolerancia 1e-9 y sus valores float32 fueron idénticos en este caso. No cambiar motores ni inventar coincidencia de SHA. Se conservó la falla inicial y se reconstruyó una segunda cadena independiente mediante los atributos congelados y ATR del CSV: cada recibo de referencia debió coincidir exactamente con su SHA A. La comparación entre motores se realizó con tolerancia ya usada para C122 (1e-9 relativa y absoluta), igualdad exacta de los prefijos y decisiones discretas, y comparación de probabilidades, posibilidades y adversidad/alcance restante. 

## Resultado
- 20/20 fases: 5 abstenciones por ausencia de prefijo, 15 emisiones y cierres completos.
- 4.320 velas M1 nuevas respecto a la semilla (históricas); 41 registros encadenados (1 INIT, 20 EMIT, 20 CLOSE), 21 reinicios/verificaciones.
- 15/15 recibos de referencia A reconstruidos con SHA exacto; 0/15 recibos autónomos iguales byte a byte por precisión numérica. 15/15 paridad numérica y decisional; diferencia máxima R50 1.2677503491431708e-10 pips, máxima diferencia de probabilidades 0.0.
- Tiempo EMIT con comprobaciones e inferencia: 2.825–3.310 s en el entorno de referencia (no extrapolar a Ubuntu ni a latencia en vivo).
- Cierre final 2025-01-06 22:00 UTC. Estado y bitácora de prueba temporales; no modificación de archivos de semilla, pesos o estado calentado de producción.
- FIN R14.6-C0 PASS técnico con tolerancia declarada; igualdad binaria de recibos autónomos frente a A no alcanzada.

## Límites
Muestra acotada, no cubre todos los regímenes ni todas las incidencias reales; reloj de recepción simulado y no autenticado. No es una validación de rentabilidad ni una estimación nueva de eficacia. R14.6-C prospectivo pendiente de fuente nueva, continuidad del estado tras 2026-12-08, reloj verificable, recepción real, custodia externa y ejecución en sombra. No requiere descargar más datos para C0, pero sí datos genuinamente posteriores y sellado previo para la comprobación prospectiva. 

## Réplica en Ubuntu de Manuel — 20-12-2026
Transcripción de terminal aportada por Manuel, no ejecución remota del asistente. `FIN R14.6-C0 PASS. Replay técnico, no prospectivo.` Los nueve hashes normalizados 2016–24 y custodia de pesos, semilla, fuente 2025 y registro A fueron PASS. Coinciden los 20 estados (5 NO_EMISSION, 15 COMPLETE_UPDATE), 4.320 velas, 41 registros, 21 reinicios y 15/15 recibos de referencia exactos; 0/15 recibos del adaptador byte a byte, 15/15 paridad numérica y decisional, diferencia máxima R50 1.2677503491431708e-10 pips, diferencia máxima de probabilidades 0.0. Tiempo EMIT de 15 emisiones: mínimo 7.334 s, promedio 8.2322 s, máximo 10.156 s. Último cierre 2025-01-06 22:00 UTC. Sin métricas de rendimiento predictivo ni entrenamiento. C0 ratificado técnicamente en el entorno del usuario bajo reloj simulado; la latencia de recepción real y el sellado externo siguen pendientes. El siguiente desarrollo puede usar el histórico para un monitor de predicciones de solo lectura; no equivale a aprobación prospectiva ni económica.
