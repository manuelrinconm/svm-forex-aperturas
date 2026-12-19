# R11.4 — Resultados de referencia
19 diciembre 2026. Protocolo previo c8aa30d4b304482ee9c495ee3613df420785d2cf. 3850 fases 2022–24; 2021 arranque; historia 252–252. Paridad, causalidad de prefijo, exclusividad ANY seguro y suma marginal <=1 PASS. 2025–26 no evaluados. Sin ajuste de modelos; sin cambio de definición de adversidad ni P80.
## Primario: ANY seguro, tolerancia 20%, TOP20, macro de 4 objetivos
|Modelo|Cobertura|Base|Precisión|Lift macro|Recall|AUC macro|AP macro|Brier ANY|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|HIST|.292857|.221299|.256133|1.235379|.359818|.582164|.259323|.160593|
|FACT_SIM|.244351|.221299|.285217|1.424729|.346403|.654259|.312114|.158930|
|HGB_C11|.233117|.221299|.279125|1.386040|.327552|.652169|.306838|.156585|
|HGB_C122|.235909|.221299|.288463|1.429589|.341457|.652450|.309584|.156736|
Lift macro = media de lift por objetivo, no cociente de medias. 
IC95 bootstrap pareado C11 vs HIST +.022992 [.005388,.041812], cobertura -5.974 pp; vs FACT_SIM -.006092 [-.016274,.004979], cobertura -1.123 pp; vs TODAS +.057826 [.041659,.075748]. Gate FAIL (no superioridad vs FACT_SIM y diferencia de cobertura HIST >3pp). No promover C11 para ranking por su Brier favorable; C122 descriptivo, no gate preespecificado para él. 
## C11 ANY, tolerancia 20%
|Objetivo|Base|TOP10 precisión|TOP10 cobertura|TOP20 precisión|TOP20 cobertura|TOP30 precisión|TOP30 cobertura|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|10|.35766|.38581|.11714|.36084|.21091|.36585|.29818|
|20|.27091|.36538|.13506|.33678|.22597|.32205|.31455|
|30|.16182|.28445|.14701|.25782|.24078|.23684|.32571|
|40|.09481|.18981|.14779|.16106|.25481|.15132|.32442|
40 pips TOP10: 108/569, base 365/3850; lift 2.002 descriptivo no preespecificado primario. FACT_SIM TOP10 macro precisión .3141 vs C11 .3064; TOP30 .2717 vs .2690. 
Cobertura C11 TOP20 macro anual 2022 48.09%, 2023 4.57%, 2024 17.99%; FACT_SIM 49.68%, 2.61%, 21.71%. La deriva de scores impide interpretar TOP20 nominal como cobertura fija; no forzar top del futuro. Sensibilidad posible C11 precisión .281198 vs .279125 segura. ANY = evento al menos un lado, no inferir el lado vencedor ni rendimiento neto.
## Decisión
Mantener FACT_SIM referencia de selección; HGB C11 FIX candidato para predicción probabilística, no evidencia incremental de selección. Estudiar estabilidad causal de umbrales (adaptación temporal y diagnóstico de deriva, sin seleccionar pips/tolerancia) antes de congelar políticas. No aprobar trading. Historial reutilizado, no confirmación independiente. 
Script evaluar_seleccion.py SHA256 3cebc34e62c6a6cf685f730646db26c33400fba8c387a6f3fb400a16fc0df287. Requiere resultados_R11_3/FIX_predicciones.npz y resultados_R11_2/meta.csv. Salidas resultados_R11_4: seleccion.csv (todos los modelos/lados/objetivos/tolerancias/top), discriminacion.csv, estratos.csv, bootstrap_primario.csv, resumen_primario.csv, selecciones.npz, config.json. Réplica Ubuntu pendiente.

## Réplica Ubuntu — 19 diciembre 2026
3850 fases; paridad/prefijo PASS. TOP20 macro precisión HIST .256133, FACT_SIM .284350, C11 .280738, C122 .290178. C11 vs HIST delta .024605 IC95 [.005947,.044319], cobertura -6.052 pp; vs FACT_SIM -.003612 [-.015425,.008998]; vs TODAS .059440 [.041776,.078300]. Gate FAIL confirmado. 40 pips TOP10 C11: 110/575 (19.13%), base 9.48%, lift 2.0179. Cobertura C11 TOP20 por año 48.01%, 4.80%, 17.60%. Diferencias pequeñas por entorno y mismos criterios. Continúa R11.5 sin reentrenar. No validación independiente ni acceso a 2025–26.
