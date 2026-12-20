# R16.3 — Actualización bilateral probabilística
Protocolo previo 540d7ec6a80e9f0c149740d4d7809c43d826c2c5. I+D 2016–24; evaluación 2020–24 en 6449 fases (5917 a 60 minutos por duración>60). No ML, no 2025–26. Hashes certificados, reconstrucción de extremos M1, continuidad, paridad exacta Brier R16.2 preapertura, reflexión, invariancia de prefijo, cuantiles y coherencia de objetivos conocidos PASS; 10 fallbacks fase en cada horizonte. No se altera modelo congelado. Objetivos 10/20/30/40 desde apertura original.
| Min | Brier pendiente PRE_ATR | HIST_R50 | SIGNED | UNSIGNED | Reducción SIGNED vs PRE_ATR (descriptiva) |
|---:|---:|---:|---:|---:|---:|
|5|.144827|.136911|.136634|.136558|5.66%|
|15|.144616|.130882|.130512|.130484|9.75%|
|30|.142698|.121209|.120737|.120728|15.39%|
|60|.142050|.107529|.107120|.107137|24.59%|
PRE_ATR usa escenarios de fase completa preapertura con suelo realizado, sin actualizar distribución; HIST_R50 usa escenarios futuros proyectados con R50 causal. El contraste con PRE_ATR es descriptivo y mezcla cambios de escala y condicionamiento temporal; no atribuirlo sólo al prefijo ni a la ponderación signed. No comparar Brier entre horizontes como mismo conjunto de eventos: pendientes cambian, 60 min excluye fases de duración 60. Los ya alcanzados (0.67%, 2.70%, 5.76%, 11.34% de eventos lado/objetivo) no aportan a la métrica pendiente.
## Evidencia incremental
0/24 contrastes primarios pasa el criterio conjunto preestablecido. SIGNED vs HIST_R50 mejora puntual Brier pendiente 0.20/0.28/0.39/0.38%; vs UNSIGNED −0.056/−0.021/−0.008/+0.015%. Ningún horizonte llega a 1% frente a ambas referencias. Brier dominio F de SIGNED .250290/.250128/.250068/.249868 frente a .25 de UNSIGNED; sin señal incremental confirmada. F bilateral tampoco pasa. No adoptar SIGNED ni seleccionar retrospectivamente 60 minutos. El suelo observado produce proyecciones finales potencialmente asimétricas, aunque el futuro desde cierre siga sin asimetría predictiva demostrada. No afirmar imposibilidad general ni confirmación independiente.
## Siguiente
Evaluar por separado calibración y discriminación de las diferencias P(A>=x)-P(B>=x) y probabilidades conjuntas de extremos finales, restringiendo ambos lados pendientes para no premiar hits ya conocidos; comparar referencias HIST_R50, simétrica proyectada y distancia restante, y verificar si la asimetría pronosticada distingue resultados. Si no hay ganancia, justificar incorporación de información realmente nueva (otras divisas, noticias/calendario, spreads) antes de mayores arquitecturas. Sin acciones de trading.
## Reproducción
python actualizar_probabilidades_ab.py --root /ruta/workspace --out resultados
Requiere numpy/pandas y estructura de archivos del código; fuentes históricas y predicciones por fila no incluidas en ZIP. Los CSV generados contienen agregados.
