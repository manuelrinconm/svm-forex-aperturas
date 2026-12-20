# R14.1 — Actualización bilateral y pronóstico del movimiento pendiente
19 diciembre 2026. [Prerregistro](R14_1_PROTOCOLO.md), commit 3a205c9456c1e781a101df3398fe2ee41e916edb. Código 700870da805b0608fbf17253ec8226d76bb971ee. EURUSD BID, 11.237 fases completas elegibles 2016–24; cinco fases por día incluidas superposiciones. 6.449 evaluaciones cronológicas comunes 2020–24 para cada horizonte. M1 truncado antes de 2025. R12 permanece congelado; no se consultó 2025–26 para esta investigación.
## Definición y comprobaciones
Se observan exclusivamente los primeros 5/15/30 minutos (última vela M1 cerrada), mantenemos el final original de cada fase. C es el cierre observado, O apertura original, U0 y D0 extremos ya conocidos. F_U y F_D son excursiones futuras medidas matemáticamente desde C incluyendo C; U=max(U0,C−O+F_U), D=max(D0,O−C+F_D). No nueva entrada operativa ni redefinición de adversidad: esta sigue medida contra la apertura original, no contra retrocesos internos. HGB estima marginales de F_U y F_D y su proyección monótona a U,D; no se infiere distribución conjunta ni dirección HGB. HIST y KNN mantienen pares conjuntos completos. Paridad total M1 U/D de R10.1: error cero, continuidad M1 verificada. Pruebas sintéticas de reflexión, prefijo y proyección PASS. Prefijo real en 100 fases × 3 ventanas PASS. No se simula ejecución ni costos.
## Resultados del objetivo principal: excursiones aún futuras
| Minutos | HIST_ATR pinball | HIST_R50 pinball | KNN64 pinball | HGB_CTRL pinball | HGB_PREFIX pinball | MAE HIST_R50 (pips) |
|---:|---:|---:|---:|---:|---:|---:|
|5|3,48795|3,45416|3,48841|3,48053|3,47836|9,78653|
|15|3,41794|3,38164|3,40911|3,41404|3,41368|9,58332|
|30|3,27931|3,24325|3,26859|3,27318|3,26677|9,22367|
HIST_R50 es la distribución empírica de excursiones FUTURAS de pares históricos, escalada por R50 de D1. Es una referencia nueva dinámica, no congelada ni validada independientemente. El mejor HGB_PREFIX frente a su propio control mejora 0,196% a los 30 min (Δ −0,006409, IC simultáneo 99,4444% [−0,011825,−0,000898]); aun así empeora frente a HIST_R50: +0,023517 [0,005379,0,047975]. KNN empeora frente a HIST_R50 en las tres ventanas. Ninguna variante cumple los gates primarios, incluidos los mínimos de mejora práctica, estabilidad y lados. No adoptar. La disminución del MAE al esperar también refleja la reducción del horizonte pendiente, no una comparación de idéntico problema futuro.
## Diagnóstico del lado dominante
| Minutos observados | Persistencia del signo observado, futuro | HIST_R50 futuro | KNN64 futuro | HIST_R50 total |
|---:|---:|---:|---:|---:|
|5|50,53%|50,50%|50,06%|59,71%|
|15|48,80%|50,81%|51,16%|64,74%|
|30|49,63%|50,43%|49,92%|70,47%|
Exactitud sin empates observados, abstención p=0,5 puntúa 50%. Para HIST_R50 a 30 min AUC futuro 0,50071, Brier signo 0,25126; AUC total 0,78512, Brier total 0,18829. Los totales incorporan información ya realizada; no equivalen a acertar el sentido desde C ni a saber cuál lado se moverá más desde ahora. No se ajustó un clasificador dedicado de dirección postapertura en este laboratorio; no permite descartar cualquier señal futura.
## Actualización del objetivo completo
| Tiempo de emisión | MAE total HIST_R50 (pips) | Pinball total | Cobertura marginal80 | U final ya visto | D final ya visto |
|---|---:|---:|---:|---:|---:|
|Preapertura SIM_R50|10,00137|3,52033|79,69%|—|—|
|5 min|9,48564|3,33033|83,72%|12,56%|13,77%|
|15 min|8,88235|3,11919|85,74%|20,24%|21,12%|
|30 min|8,01530|2,81888|87,13%|27,86%|28,61%|
MAE de medianas marginales desciende 19,86% y pinball 19,93% al actualizar a 30 min frente a preapertura (mismo objetivo completo, distinta información). Cobertura superior a 80% implica intervalos conservadores, no calibración perfecta. Promedio rango ya conocido 5,42/8,76/12,13 pips vs 32,14 pips total; rango futuro desde C 31,54/30,64/29,20. Extremo ya visto se refiere a que el extremo verdadero final pudo alcanzarse antes de emitir; se sabe retrospectivamente, no es una señal disponible. Mejora total descriptiva no se atribuye a predicción adicional del camino futuro.
## Dictamen
R14.1 confirma capacidad de actualizar la distribución de extremos completos desde O a medida que llegan datos. Sin embargo los candidatos más complejos no mejoran el futuro contra una referencia empírica y el lado dominante futuro queda alrededor de 50%. Mantener SIM_R50 y R12 congelados; HIST_R50 actualizado es referencia exploratoria, no candidato certificado. No se ha demostrado capacidad operativa ni rentabilidad. No reutilizar 2025–26 para seleccionar.
Siguiente R14.2 propuesto, pendiente: pronosticar la probabilidad de EXTENSIÓN de un extremo todavía no alcanzado, desde apertura original y hasta fin de fase, evaluando solo fases donde el objetivo aún está pendiente al emitir. Comparar probabilidades causales contra referencia empírica al mismo instante, distinguir alcance de objetivo de excursión contraria previa desde O y no contar retrocesos internos. No adoptar nueva entrada ni cambiar ventanas. Criterios preespecificados sobre Brier/calibración/selección frente a histórico, sin considerar como aciertos objetivos ya observados. R14.2 no ejecutado.
## Reproducción
```bash
python R14_1/actualizar_bilateral.py --smoke
python -u R14_1/actualizar_bilateral.py --root . --out R14_1/resultados
```
Requiere entradas previas R12_2/tmp, R10_1, R09_1_tensores, R09_distribucion, R10_5. Paquete con código, log, configuración y métricas agregadas; sin precios, pesos ni predicciones individuales.
