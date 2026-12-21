# R16.5 — Alcances futuros a distancias iguales
Protocolo previo 93237ebf576cc649ab279a309e906b866f1bc1ac. EURUSD M1 BID 2016–24; evaluación anual expansiva 2020–24, 6449 fases (5917 a 60 min). 19.347/19.347/19.347/17.751 pares fase-objetivo 10/20/30 pips desde cierre observado, diagnóstico de futuro no nueva entrada. No 2025–26. SHA, cronología, reflexión, invariancia de prefijo, reconstrucción M1 y paridad R16.3 Brier futuro 12/12 PASS. Corrección técnica antes de cierre: fijación explícita de masa exclusiva 50/50 del control SYM para evitar diferencias AUC por redondeo; corrida íntegra repetida, sin cambiar modelos o criterios.
## Hallazgos
| Min | Acierto condicional SIGNED | LOG_REF | HGB_REF | Brier condicional LOG_REF (eventos) | HGB_REF |
|---:|---:|---:|---:|---:|---:|
|5|49.47%|51.06%|50.87%|.250160|.251015|
|15|50.06%|51.15%|50.25%|.250260|.251083|
|30|50.68%|50.91%|50.65%|.250172|.252318|
|60|51.79%|50.76%|50.18%|.250747|.251925|
Acierto condicionado a exactamente un alcance, no incondicional. Control SYM .25 Brier, AUC .5. Los modelos LOG_REF y HGB_REF (27 características, reflexión y ajustes anuales) no superan ningún gate: 0/32 contrastes primarios pasa, 0/8 gates. Error de ambos mayor que SYM en todos los horizontes. No adoptar. HGB_REF produce |d|>=.20 en menos del 1% de casos por horizonte; frecuencia y precisión de selección descriptivas, no evidencia confirmatoria. Subconjunto de ambos extremos nuevos tampoco evidencia una mejora fiable (diagnóstico, no nuevo gate).
R16.4 sí demostró valor de la asimetría respecto a apertura original; R16.5 indica que quitar ventaja geométrica deja la dirección futura aproximadamente en azar con características probadas. No demuestra imposibilidad general. No cambiar objetivo A/B ni candidato congelado. Reutilización histórica, sin prueba independiente ni estrategia.
## Alcance en cualquiera de los sentidos (frecuencia observada; no ranking direccional)
|Min|10|20|30|
|---:|---:|---:|---:|
|5|88.29%|49.87%|26.21%|
|15|86.93%|47.91%|24.24%|
|30|83.49%|45.08%|22.47%|
|60|82.24%|41.25%|20.18%|
La probabilidad de magnitud sigue siendo más útil que intentar inferir la dirección a igual distancia. Próximo recomendado: R16.6 examinar información nueva disponible BID/ASK (sin asumir simultaneidad intravela; spread de apertura/cierre como proxy si reloj y formato verifican ambos lados y correspondencia temporal); evaluar si agrega señal incremental frente al control simétrico, antes de nuevas redes. Considerar otras divisas sincronizadas posteriormente. No afirmar señal de spread antes de experimentar.
## Reproducción
python R16_5/predecir_distancias_iguales.py --root /ruta/workspace --out resultados
Incluye código auxiliar de R16.3/4 y resumen R16.3, requiere fuentes históricas certificadas (no incluidas), numpy, pandas, scipy, scikit-learn. Salidas agregadas, no datos por fila.
