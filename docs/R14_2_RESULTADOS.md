# R14.2 — Alcance pendiente y limpio durante la fase
Fecha: 2026-12-19. I+D exclusivamente 2016–2024. Protocolo previo c406a15e1ec6db6344257252d6744e9e2af92bda. Código ejecutado cf2c28992647e5ab6ddde4d2933575bc97e84a94.

## Resultado
11.237 fases elegibles; evaluación expansiva 2020–24: 6.449 fases a 5/15/30 min, 5.917 a 60 min (duración superior a 60). Ambas direcciones, objetivos 10/20/30/40 pips desde apertura original, no desde nueva entrada. HIT = alcance pendiente; CLEAN = alcance pendiente antes de adverso superior al 20% del objetivo, condicionado a seguir vivo. Retrocesos internos no cuentan. Cotas M1 de orden intravela; paridad R11.1 de 89.896 etiquetas PASS. Pruebas sintéticas y prefijo causal PASS.

| Min | HIT Brier HIST_TRAY | CLEAN Brier HIST_TRAY | CLEAN AUC | CLEAN Brier HGB | CLEAN Brier LOG |
|---:|---:|---:|---:|---:|---:|
|5|.136787|.094476|.80966|.094809|.096857|
|15|.130627|.096362|.83422|.096692|.099295|
|30|.120943|.095311|.84844|.095810|.098739|
|60|.106823|.091618|.85869|.092272|.094114|

Ninguno de los 16 contrastes superó el criterio de adopción preestablecido. Todos los deltas Brier de LOG y HGB son positivos. AUC agrupada incluye distinta dificultad de objetivos y sentidos: no es exactitud ni probabilidad de éxito. A 30 min AUC CLEAN por objetivo 10/20/30/40 = .7444/.7716/.8054/.8496. Los conjuntos de riesgo cambian con el tiempo; no inferir mejora causal por comparar Brier/AUC entre horizontes.

## Selección descriptiva causal, 2021–24
|Min|Eventos vivos|Seleccionados|Cobertura|Base|Precisión|Lift|
|---:|---:|---:|---:|---:|---:|---:|
|5|32565|5926|18.20%|13.03%|27.52%|2.113|
|15|26041|4640|17.82%|14.18%|31.77%|2.240|
|30|20869|3632|17.40%|14.46%|32.54%|2.251|
|60|14178|2452|17.29%|14.06%|35.15%|2.500|

Selección por cuantil móvil causal; 2020 arranque. No son operaciones únicas: cada fase aporta múltiples objetivos y sentidos. No hay contrastes confirmatorios de lift ni comparación con filtro simple de distancia. No es evidencia de rentabilidad o señal direccional futura. No adoptar política de operación.

## Dictamen y continuidad
Conservar HIST_TRAY como referencia experimental de alcance pendiente; rechazar incorporación de LOG/HGB en este laboratorio. R14.3 propuesto: medir valor incremental frente a un modelo condicionado simple por fase, distancia restante, tolerancia y tiempo; calibración y selección por objetivo con cobertura comparable, intervalos por bloques y una decisión por fase; congelar antes de una validación prospectiva nueva. 2025–26 ya fueron empleados por R12 y no son holdout virgen de todo el proyecto; no se utilizaron aquí. No seguir agregando arquitecturas sin demostrar valor incremental.

Incidencia de ejecución: primera corrida terminó las tablas pero falló al serializar un entero NumPy en config.json. Se convirtió ese contador a int de Python y se repitió íntegramente con salida FIN y código 0; sin cambio de etiquetas, modelos, criterios ni parámetros.
