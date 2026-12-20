# R14.4 — Dictamen de recorrido significativo pendiente
2026-12-19. Protocolo previo 4ae14f29801b36a91f8ffe7c60bb693b5d7cf8ac; código ec0572e959ffc404b6cd372f39851926a3bb2039. Ejecución FIN, salida 0. EURUSD BID M1 I+D 2016–24; 2025–26 no evaluados. Paridad R14.3 exacta de 307.222 filas (HIT + CLEAN, cuatro ventanas), etiquetas segura/posible, delta desde O, SHA de predicciones; 3.135 comprobaciones SIMPLE64. Prefijos causales y cierres históricos antes de apertura actual verificados. Candidatos limpios con distancia pendiente d>=10/20/30, apertura y adverso original (20% objetivo de apertura, no 20% del recorrido pendiente).
## Probabilidad
HIST_TRAY vs SCALE64, control con misma escala S y 252 fases históricas; 10/12 gates Brier superados (IC simultáneo 99,7917%, familia 24). Reducción relativa:
|min|>=10|>=20|>=30|
|--:|--:|--:|--:|
|5|2.49% PASS|2.34% PASS|2.30% PASS|
|15|3.25% PASS|2.80% PASS|2.49% PASS|
|30|3.70% PASS|2.33% PASS|1.41% FAIL|
|60|3.77% PASS|2.02% PASS|1.77% FAIL|
Todas diferencias puntuales favorables, dos IC simultáneos incluyen cero. No identificar causalmente el mecanismo aislado; cambia modo de inferencia (vecinos vs proyección), no solo escala. No extrapolar al nuevo período.
## Selección de un lado y objetivo por fase/mínimo/ventana, 2021–24
Frecuencia observada entre filtrados por cuantil causal HIST_TRAY:
|min|>=10|>=20|>=30|
|--:|--:|--:|--:|
|5|38.42%|22.76%|13.64%|
|15|40.52%|23.66%|14.27%|
|30|39.91%|21.66%|11.58%|
|60|39.92%|18.23%|9.46%|
Solo 5 min / >=10 supera todos los gates, 360/937 vs SCALE64 314/925, precisión 38.42% vs 33.95%, delta +4.47 pp (IC simultáneo +1.32 a +7.52 pp), cuatro años favorables, cobertura elegibles 18.22% vs 17.99%, cobertura todas fases 18.19%, distancia pendiente P50 14.9 pips (P25 13.3, P75 16.4). Base del lado/objetivo elegido sin filtro HIST_TRAY 22.15%; base de al menos un candidato limpio (retrospectiva, distinta pregunta) 31.65%. Importante: selección solo 1/12 PASS; no declarar superioridad de selecciones >=20/30. Ejemplos 15min/>=20: 221/934, mediana pendiente 24.0, 23.66% vs 20.00%, sin gate (IC simultáneo incluye 0 y cobertura difiere >2 pp); >=30 máximo puntual 15min 118/827 14.27%, mediana 33.7, sin gate. Candidatos a través de objetivos en una misma fase no se cuentan como operaciones separadas en cada combinación; entre combinaciones hay dependencia. No sumar.
## Interpretación
Al filtrar movimientos aún pendientes la precisión baja frente a R14.3, que mezclaba objetivos próximos. Tolerancia adversa desde O no es stop desde cierre de emisión; no se simulan ejecución, spread ni rendimiento. No se demuestra dirección futura incremental aislada en este experimento; selección combina lado y objetivo. Validación histórica reutilizada, no confirmación externa. No añadir arquitecturas por inercia: el límite de selección para >=20/30 es sustantivo.
## Próximo R14.5 propuesto
Auditoría y congelación de candidato HIST_TRAY 5min/pendiente>=10 y referencias, con especificación de entradas, umbral causal, trazabilidad de emisión, criterios de rechazo, sin modificar R12. No elegir retrospectivamente otra política; estudiar estabilidad por fase y año sin optimizar. Validación prospectiva con observaciones nuevas no consultadas antes (2025–26 fueron vistos en R12); plan de muestra y congelación antes de observar etiquetas. Si la meta sigue siendo >=20 pips, explicitar que aún no hay selección validada y decidir si vale explorar una línea separada con nuevas características/datos. No cambiar entrada/adversidad ni abrir backtest económico sin definición y autorización específicas.
