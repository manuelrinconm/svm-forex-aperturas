# L11.6 — Matrices 15 × 15 cada 15 minutos
Continúa [L11.5](L11_5_MATRICES_PRELIMINAR.md). Ensayo retrospectivo exploratorio 2016–2024; V3 intacta y reserva 2025–2026 cerrada.
## Método
Mismos indicadores y periodos observados de L11.5; 6957 sesiones completas, instantáneas 15/30/180 min (36/18/3 por sesión). 205094 matrices válidas de 205191 candidatas deduplicadas por instante (incluyen cortes predictivos del piloto no usados como entradas). Cuatro manifiestos y nueve hashes de cachés verificados; paridad muestreada 28800 celdas contra NumPy (atol/rtol 2e-5); 32 controles registrados superados. Numba protege denominador CCI casi cero. Reloj provisional.
Misma plaza, 1 o 3 últimas sesiones completas finalizadas <= corte menos 1 min; anticipación 30 min. Cohorte común 3574 evaluaciones 2020–2024, entrenamiento expansivo anterior con purga, mismo soporte y etiquetas L11.5. PCA16 compartido por fold ajustado exclusivamente con hasta 20000 instantes únicos muestreados de entradas de entrenamiento, log1p y StandardScaler, recorte ±5; varianza 74.39–74.93%. Codificar cada instante individualmente, resumir media/desviación/cambio extremo por paso de cada componente, concatenar sesiones, escalar y ajustar Ridge alpha40 residual sobre Media20 más calendario. 30 ajustes nuevos, 18 configuraciones totales con referencias y mezclas 50/50 con geometría20. 500 bootstrap semanales pareados estratificados por año; IC nominal sin corrección múltiple.
## Resultados
| Modelo | MAE | AP |
|---|---:|---:|
| Media20 |20.83251|.35904|
| Geometría20 |20.66889|.38507|
| Encoder180m 1s |20.84500|.35180|
| Encoder30m 1s |20.91137|.34872|
| Encoder15m 1s |20.90559|.34698|
| Encoder15m 3s |20.91276|.34282|
| Mezcla geometría+encoder15m 3s |20.61313|.36249|
| Mezcla geometría+encoder180m 3s |20.60604|.36415|
15m vs 180m 1s: delta MAE +.06059 IC [-.02125,.15758]; delta AP -.004828 [-.014319,.004395]. Tres sesiones 15m vs 180m: delta MAE +.02747 [-.11547,.20410], delta AP +.000224 [-.014445,.011851]. Mezcla 15m 3s vs geometría20: delta MAE -.05576 [-.16722,.08185], delta AP -.022584 [-.038147,-.003807]. Vs mezcla control geometría/Media20: delta MAE -.05975 [-.15308,.04109], AP -.014119 [-.027761,.001274].
No se acredita mejora incremental por resolución. Geometría20 conserva mejor AP. Mejor MAE observado de las mezclas corresponde a 180m 3s, no 15m. No descartar representación temporal completa: resumen de tres estadísticas pierde orden interno. No se usaron LSTM/CNN ni 2025–2026. Lunes Tokio excluidos por soporte común.
## Custodia y continuidad
Paquete local L11_6_matrices15_2016_2024.zip SHA256 126b9e1a83134bd83e5862967e4af10791f4d1ead631469d2ecd28bdbf7a85ac; código, controles, predicciones, bootstrap, métricas, custodia, versiones y SHA256SUMS. Requiere las cuatro carpetas previas y caches; ejecutar experimento.py /ruta/insumos y bootstrap.py con BLAS a un hilo. Evidencia local, no CI ni código productivo. Próximo: ablación de geometría20 y, si se quiere estudiar el orden temporal, un encoder temporal pequeño (GRU/LSTM o HMM) con contraste contra resumen actual, sin aumentar resolución automáticamente ni reoptimizar V3.