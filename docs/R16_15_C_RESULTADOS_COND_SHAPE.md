# R16.15-C — Dictamen histórico COND_SHAPE (21-12-2026)
**NO ADOPTAR. 7/36 contrastes primarios PASS (todos vs DIST_ATR); 0/4 horizontes.** Manuel ratificó explícitamente el checkpoint recortado y la ejecución. Se ejecutó una vez, exit 0, código B/C intacto, adaptador del dictamen de reconstrucción, SHA global del checkpoint 3a59d14a03f6357a2dd584c6aa612c0c1d009241d85f49bd9195f695a48ce2e4 y manifiesto comprobados; 12/12 pruebas sintéticas PASS de nuevo. No se reentrenó, no se alteró protocolo ni modelo, ni se consultaron etiquetas 2025–26, otros pares o ticks.

## Integridad
25.264/25.264 emisiones (100% por año/h del universo certificado, no calendario prospectivo), 6.449 fases distintas OOF 2020–24, 101.056 pérdidas por cuatro modelos (dependientes). 6.449/6.449/6.449/5.917 puntuables para CRPS intensidad y Brier futuro; 6.445/6.436/6.406/5.721 Brier final doblemente pendiente. Paridad A de GEOM_R50/DIST_ATR en Brier conjunto/diferencia 7.105427357601002e-15; controles GEOM_R50, DIST_ATR, UNSIGNED idénticos a B por fila en siete pérdidas/diagnósticos comunes (máximo 0.0 al leer CSV). CRPS de suma futura igual a GEOM_R50 (max error 0.0), conservación de magnitud física y masa simétrica verificada por código. Dos estratos activos en 25.234/25.264, uno en 22, ninguno en 8; no se omiten fallback. No inferir mejora por cobertura.

## Resultados
Reducción relativa % (positivo favorece candidato). Todos los IC simultáneos y sensibilidad 4/13 calculables, sin ajustes posteriores. Valores redondeados.
|h|Brier final vs GEOM_R50|vs DIST_ATR|vs UNSIGNED|Brier futuro vs GEOM_R50|vs DIST_ATR|vs UNSIGNED|CRPS intensidad vs GEOM_R50|vs DIST_ATR|vs UNSIGNED|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|5|-0.0335|1.1127 PASS|-0.0249|-0.0242|1.0208 PASS|-0.0184|-0.3213|-0.3213|-0.3050|
|15|-0.0382|1.1047 PASS|-0.0385|-0.0235|1.0542 PASS|-0.0331|-0.2055|-0.2055|-0.1869|
|30|-0.0431|1.1765 NO PASS|-0.1482|-0.0580|1.2295 PASS|-0.2927|-0.3033|-0.3033|-0.2774|
|60|-0.0596|1.2942 PASS|-0.1131|-0.0660|1.1243 PASS|-0.3004|-0.4532|-0.4532|-0.3615|

Brier final 30 vs DIST_ATR no pasa por 4/5 años favorables. Ninguno de los 24 contrastes vs GEOM_R50/UNSIGNED mejora siquiera puntualmente; máximos límites superiores simultáneos de reducción 0.1344% y 0.1627% respectivamente, por debajo de 1% (para esta especificación, no cota para todos los modelos). CRPS intensidad 60 vs GEOM_R50 deterioro 0.4532%, IC de reducción [-0.6944%, -0.1983%], 0/5 años favorables. CRPS intensidad es invariante a escala uniforme, por eso GEOM_R50 y DIST_ATR son estructuralmente iguales en ese control; no contar dos resultados como señales independientes. 7 PASS vs DIST_ATR no prueban aporte incremental, porque GEOM_R50 ya aporta geometría y escala. Conservar GEOM_R50; no retocar COND_SHAPE. No implica imposibilidad de toda señal OHLC M1, ni orientación preferente futura ni rentabilidad. 
## Continuidad
R16.15-B y C agotan las dos hipótesis incrementales concretamente prerregistradas (escala y forma). No queda experimento incremental previamente ratificado. Proceder R16.15-D: auditoría final de saturación práctica; sólo si encuentra hipótesis M1 genuinamente distinta, protocolo previo, controles fuertes y autorización específica. No adquirir otros pares/ticks automáticamente. R16.14-B1/B independientes, bloqueadas por prerrequisitos prospectivos. Datos privados, publicar únicamente agregados.

Artefacto privado: [R16_15_C_cond_shape_resultados.zip](https://chatgpt.com/library?file_id=libfile_63e56ae4ef4c8191a586149d8a8cb361&account_id=personal), SHA256 98a6299a3b7e788107f07cee81425cd2c0d8dce263412a1d2564ba4b909611e3. Incluye pérdidas, contrastes, cobertura, diagnósticos por fase/año, estratos, recibo, código y manifiesto.
