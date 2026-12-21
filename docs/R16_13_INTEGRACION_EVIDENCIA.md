# R16.13 — Integración científica y candidato dinámico A/B
20-12-2026, Colombia. Estado: **SÍNTESIS COMPLETA — candidato geométrico para validación independiente, no adoptado para producción.** No se ha entrenado ni ajustado un modelo nuevo, ni leído nuevas etiquetas o cotizaciones. No se habilita operativa.

## 1. Evidencia consolidada
Se revisaron los 12 dictámenes R16, sus CSV de contrastes y el antecedente R14.4–5. Los manifiestos SHA de R16.2–5 y R16.8–12 se verificaron con éxito desde sus raíces correctas. R16.1, .6 y .7 no tienen manifiesto raíz en el workspace; sus CSV y dictámenes se inventariaron por hash actual, no se certifica retrospectivamente su inmutabilidad. El programa integrar.py contrasta los recuentos y reproduce las reducciones de pérdida R16.4 desde agregados; no es réplica independiente de toda la investigación. Se verificó el cierre R16.12 en GitHub y se conserva la rama research/caracterizacion-sesiones de svm-forex-aperturas (distinta de la rama histórica svm-forex-quant).

| Etapa | Objeto | Contrastados / PASS | Dictamen |
|---|---|---:|---|
| R16.1 | Asimetría futura/prefijo | 24/1 | Reversión de posición a 15 min débil, no adoptada |
| R16.2 | Distribución A/B y escala | 7/5 | Escala ATR mejora probabilidades de magnitud, no dirección |
| R16.3 | Actualización histórica | 24/0 | Sin valor incremental SIGNED frente a controles |
| R16.4 | Probabilidades de objetivos A/B aún pendientes | 32/8 | Evidencia favorable de geometría (SYM frente NEUTRAL) |
| R16.5 | Distancias iguales desde cierre actual | 32/0 | Sin señal futura fiable |
| R16.6 | BID+ASK M1 | 48/0 | Sin valor incremental probado |
| R16.7 | Volatilidad especializada | 13/3 | Sin gate de adopción frente a C122 |
| R16.8 | Niveles | 18/0 | No adoptar |
| R16.9 | Momentum firmado | 24/0 | No adoptar |
| R16.10 | Semivarianzas y skew | 48/0 | No adoptar |
| R16.11 | Régimen | 96/0 | No adoptar |
| R16.12 | Indicadores técnicos | 210/0 | No adoptar |

576 contrastes documentados, 17 PASS en sus familias originales. No son estudios independientes ni una familia inferencial global; no sumar significancias ni presentar 17 como descubrimientos. El estudio reutiliza 2016–24. 2025–26 ya fueron vistos en otras etapas del proyecto.

## 2. Hallazgo central R16.4
A y B son máximos movimientos desde O (apertura), no retorno de cierre. En h, C es cierre de última M1 ya cerrada, a y b extremos ya observados desde O, d=C−O en pips. F_U y F_D son excursiones positivas futuras desde C. Cada escenario genera A=max(a,d+F_U), B=max(b,−d+F_D), R=A+B. Se conserva el par de escenarios y su reflexión con igual masa: F_U,F_D no tienen pronóstico de orientación preferente. La proyección puede generar distribución final A/B asimétrica porque las distancias y extremos ya conocidos son diferentes. No penalizar retrocesos internos por encima/debajo de la entrada favorable; adversidad R11–14 sigue definida respecto de O, no desde C. Este candidato predice alcance, NO limpieza ni orden de extremos.

Ejemplo algebraico, no pronóstico real: O=1.10000, C=1.10100, a=12 pips, b=5 pips; para objetivos 20 pips desde O quedan 10 pips hacia arriba y 30 hacia abajo. Ambos siguen pendientes. Si un escenario futuro simétrico asigna F_U=F_D=15, proyecta A=25 y B=5; la asimetría se debe a la geometría, sin pronóstico direccional adicional.

| h | pares fase/objetivo pendientes | reducción error diferencia vs NEUTRAL | reducción Brier 4 estados vs NEUTRAL | AUC exclusivo |
|---:|---:|---:|---:|---:|
|5|25450|6.1170%|2.6281%|.679293|
|15|24414|9.8961%|4.2327%|.729885|
|30|22883|14.5587%|6.1396%|.781563|
|60|18623|20.1470%|8.2232%|.829710|

8/8 contrastes geométricos pasan (IC ajustados en geometria.csv), 5/5 años favorable. AUC se condiciona a exactamente un alcance, condición conocida sólo al cierre: no es precisión operativa ni probabilidad de que se materialice el evento. Horizontes tienen cohortes distintas: 60 min n=5917 fases, otros 6449; un mismo evento puede aparecer varias veces. No elegir el horizonte 60 por AUC ni sumar pares como casos independientes.
NEUTRAL es ablación que iguala masas sólo A/sólo B preservando ninguna/ambas; no es un adversario fuerte de distancias. Frente a DIST_ATR, reducción descriptiva del error de diferencia SYM: +0.0136%, −0.0073%, +0.0176%, +0.0874%; Brier conjunto +1.1458%, +1.1425%, +1.2191%, +1.3530%. No hubo contraste confirmatorio preespecificado frente a DIST_ATR; casi toda discriminación proviene de geometría. La posible mejora de distribución conjunta por amplitud R50 es hipótesis nueva, no hallazgo confirmado.

## 3. Selección de candidato de investigación
Conservar **GEOM_R50 = SYM exacto R16.4**. No se mezcla con SIGNED, indicadores, ni se ajustan pesos. Abertura O fija, horizontes 5/15/30/60 min si duración>h, objetivos 10/20/30/40, salida cuatro estados ninguno/sólo A/sólo B/ambos coherentes, pA y pB y distribución de magnitudes finales. 252 fases anteriores cerradas de misma fase/duración; si <30, 252 misma fase; <30 abstención. F etiquetadas al cierre de cada fase histórica; se normaliza cada par por ATR histórico, se escala con R50 actual / mediana de R_hist/ATR_hist, refleja los pares y usa pesos uniformes. R50 del modelo C122 RAW preapertura causal, no cuantiles calibrados, no rango realizado. Los datos de prefijo no modifican el modelo de amplitud. R16.13 incluye núcleo puro candidato_geometrico.py y ensayo sintético de paridad con código original (10 casos), reflexión, masa, monotonicidad, certeza de hit conocido y rechazo futuro. Es una especificación comprobada, no un adaptador de emisión prospectiva ni congelación completa de estado. La selección se basa en la única familia de evidencia asimétrica aprobada, sin seleccionar el mejor tiempo o objetivo.

El modelo R14.5 HIST_TRAY queda separado: selección limpia a 5min y mínimo 10 pips pendientes, 38.42% vs 33.95% histórico, no valida la magnitud bilateral y no se fusiona con GEOM_R50. R12.1 confirmó distribución R y bilateral simétrica sobre 2504 fases 2025–26 con pesos congelados, no el candidato GEOM_R50 ni generalización comercial. La asimetría del futuro a igual distancia sigue sin demostración. No equiparar pronóstico con rentabilidad.

## 4. Próxima etapa R16.14: propuesta de preregistro, aún no ejecutada ni autorizada para datos nuevos
A) Antes de cualquier nueva etiqueta: versionar núcleo, modelo C122 RAW ya congelado, extractor C03, calendario DST, ATR, estado específico F por horizonte, histórico de actualización exclusivamente tras cierre y hash de cada fuente. Verificar paridad histórica por fase y 4 estados con R16.4, no basta la prueba sintética; probar faltantes, reinicio, duplicados, reloj, causalidad, emisión y cierre atómico. 2025–26 no son holdout virgen; cualquier calentamiento debe ser documentado y autorizado por separado, sin evaluar. Guardar una fecha de inicio prospectiva posterior a congelación efectiva y última etiqueta consultada; no contar observaciones pasadas como prospectivas incluso si no se han visto globalmente. B) Contrastar en observaciones prospectivas nuevas: GEOM_R50 vs NEUTRAL (reproduce efecto geométrico), vs DIST_ATR (control directo equivalente de geometría con escala ATR; objetivo valor incremental), conservar HIST_R50 como diagnóstico. Métricas primarias: error cuadrático pA−pB y Brier 4 estados para ambos pendientes, peso igual por fase/horizonte; hit conocido no puntuado; reportar amplitudes marginales cuantiles/MAE, cobertura, calibración y todos los faltantes como secundarios, sin elegir subconjuntos. Comparar sobre misma muestra por h; bloquear h si incumple cobertura preespecificada, no usar completitud posterior para decidir emisión. Análisis de igualdad de distancias desde C como control negativo separado (no se exige dirección a GEOM_R50).
C) Propuesta para decisión antes de nuevos datos: 8 contrastes de superioridad GEOM vs NEUTRAL (2 métricas × 4 h), 4 de superioridad Brier conjunto vs DIST_ATR y 4 de no inferioridad de error de diferencia vs DIST_ATR; familia 16, IC simultáneos Bonferroni, bootstrap por bloques de semanas y sensibilidad al tamaño del bloque. Umbral mínimo de superioridad relativa 1%, margen propuesto no inferioridad 0.5% de pérdida de referencia (preespecificar y ratificar antes de emisión; no optimizar con nuevas etiquetas). Fijar tamaño por potencia de diferencias emparejadas y bloques usando exclusivamente I+D, criterio de calendario/estabilidad y cobertura antes de iniciar. Los agregados actuales no contienen pérdidas emparejadas por fase necesarias para calcular potencia fiable; no fijar n arbitrario ni trasladar 10500 de R14.5. Sin análisis intermedio de rendimiento. Si sólo supera NEUTRAL, conservar como explicación geométrica, no reivindicar mejora incremental sobre distancias. Si supera además DIST_ATR bajo protocolo ratificado, evidencia prospectiva de la mejora conjunta. Si no hay datos nuevos, R16.14-B permanece bloqueada. No usar rentabilidad como criterio en esta etapa.

## 5. Dictamen
No más búsquedas indiscriminadas de indicadores OHLC con este histórico. Mantener predictor de amplitud y bilateral base; candidato dinámico plausible respecto a O, no respecto a igual distancia desde C. Para una verdadera mejora de dirección futura, futura línea de fuentes exógenas sincronizadas (otros pares/ticks) separada y preespecificada, si se dispone de datos. No se necesita calendario económico para R16.14. La investigación demuestra evidencia histórica específica, no novedad científica universal, capacidad de ejecución o explotación económica.
