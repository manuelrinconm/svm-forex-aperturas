# R14.3 — Resultados y dictamen
Fecha 2026-12-19; protocolo previo e8cddf182abd5a83e299b2c132ad5925810e3320; implementación 0a1c7d6bd80f4875ac0ffb85be7c656cc241dcdf. Ejecución completada con código 0. 2016–24 I+D; 2025–26 excluidos. Etiquetas de R11.1 (89.896) y conteos/Brier HIST_TRAY de R14.2 (todos horizontes y tareas) exactos. Pruebas sintéticas y prefijo causal PASS. Cinco fases completas (traslapes propios), objetivo y adverso desde apertura original. 20% relativo al objetivo. Sin restar retrocesos internos.
## Probabilidad de alcance limpio
| min | n eventos vivos | Brier SIMPLE64 | Brier HIST_TRAY | mejora relativa | IC99,75% delta | años favorables | gate |
|---:|---:|---:|---:|---:|---|---:|---|
|5|40329|.097497|.094476|3.10%|[-.004344,-.001866]|5/5|PASS|
|15|32001|.101270|.096362|4.85%|[-.007103,-.003195]|5/5|PASS|
|30|25562|.101684|.095311|6.27%|[-.009155,-.004173]|5/5|PASS|
|60|17299|.099694|.091618|8.10%|[-.010793,-.005598]|5/5|PASS|
Todos pasan materialidad, lados y sensibilidad posible. HIT secundario también mejora puntualmente. SUPERIORIDAD frente al control preespecificado, no frente a todos los modelos concebibles; HIST_TRAY usa además R50 (la referencia simple no), por lo que no separa contribución de escala y proyección.
## Selección de un lado por fase/objetivo 2021–24
Cada combinación independiente. Frecuencia de alcance limpio HIST_TRAY al filtrar por cuantil causal, en porcentaje:
|min|10|20|30|40|
|---:|---:|---:|---:|---:|
|5|64.78|40.58|24.24|14.74|
|15|69.46|51.28|29.58|17.11|
|30|73.60|54.09|32.01|19.02|
|60|73.72|58.10|38.76|21.63|
Tres de 16 combinaciones cumplen todos los gates de precisión frente a SIMPLE64: 15min/10 (398/573, delta 4.43 pp, IC99.75 [0.03,9.38] pp); 30min/10 (237/322, delta 11.57 pp, IC [3.23,19.92] pp); 60min/20 (287/494, delta 6.09 pp, IC [0.77,11.80] pp). Cobertura sobre todas fases del horizonte 11.13%, 6.25%, 10.45% respectivamente. 60min/10 mayor diferencia puntual pero no cobertura comparable. Ninguna combinación 30/40 pips pasa. No extrapolar ni declarar optimización o rentabilidad.
## Dirección
En casos retrospectivamente discordantes con ambos sentidos vivos y exactamente uno limpio, la regla de distancia simple es a menudo igual o mejor que HIST_TRAY. A 30 min/20 pips 70.43% vs DIST 72.57%, n=115 (DIST emite113); a 30 min/40 70.15% vs 73.48%, n=134 (DIST emite132). No demostrar capacidad direccional incremental; grupos limitados y selección por desenlace, no universo operativo.
## Diagnóstico adicional post hoc (descriptivo)
Distancia pendiente desde último cierre observado, sin cambiar apertura de referencia, sin redefinir adversidad. Entre seleccionados HIST_TRAY las medianas de pips pendientes para las tres combinaciones PASS son 3.5, 3.2 y 7.5 pips, respectivamente. A 60min/20 solo 24.9% de seleccionados tienen al menos 10 pips restantes. Por tanto no confundir 58.10% de alcance original con 58.10% de éxito de recorridos nuevos de 20 pips. No se midió spread ni retorno ejecutable.
## Decisión y continuidad
HIST_TRAY supera control SIMPLE64 en probabilidad de alcance pendiente; preservar como candidato experimental. Selección con objetivos grandes, asimetría direccional y utilidad operativa NO confirmadas. R14.4 propuesto: evaluar conjuntamente probabilidad de alcance limpio y magnitud pendiente al emitir (p. ej. al menos 10/20/30 pips todavía por recorrer), misma apertura y adversidad desde O; comparar referencia de igual escala y medir cobertura/exceso de probabilidad sobre control. Preespecificar, no seleccionar retrospectivamente. Si se pretende una nueva entrada operativa, requerirá decisión explícita sobre etiqueta y costes; no cambiar por cuenta propia. Validación prospectiva nueva antes de considerar adopción, porque 2025–26 ya fueron observados por R12. No backtest económico. 
