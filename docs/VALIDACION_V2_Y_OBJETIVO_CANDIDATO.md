# Validación descriptiva V2 y elección del objetivo predictivo candidato
Fecha: 2026-12-13. No es autorización de entrenamiento.

## Integridad
Se verificaron SHA-256 de las once entradas declaradas en manifiesto_v2.json y del CSV V2 (5b27ad6e62509d66cfafdb447f2991f252fbad09787081c80876414e5419eb76), 48.986 claves únicas fecha/plaza/h, periodo 2016–2024 y cotas ordenadas. Se analizaron 3.887 sesiones posteriores a la referencia (2020–2024: Tokio 1297, Londres 1296, Nueva York 1294). No se leyó el histórico original, no se accedió a la reserva y no se ajustó un modelo predictivo.

## Apertura frente al resto
Para h en 5,10,15,30,60,120, comparar d del inicio cero y u inferior del inicio cero con D y U_inf de la sesión completa; repetir con medianas de ventanas cuyo inicio i>=h (sin compartir incrementos con la apertura). u inferior=d/(d+m_sup) para d>0, cero si d=0. Correlación Spearman dentro de plaza y horizonte, rangos medios para empates. Resultados 2020–2024 (cada celda D / U, apertura contra resto):
| h | Tokio | Londres | Nueva York |
|---|---|---|---|
| 5 | .294 / -.010 | .369 / .014 | .248 / .069 |
| 10 | .280 / .026 | .316 / .009 | .205 / .024 |
| 15 | .298 / .047 | .297 / .003 | .208 / -.015 |
| 30 | .297 / .004 | .308 / .054 | .258 / .053 |
| 60 | .282 / .034 | .233 / -.054 | .215 / .007 |
| 120 | .228 / -.049 | .119 / -.038 | .136 / -.001 |

Magnitud: asociación positiva limitada (rho .119 a .369). Forma: rho entre -.054 y .069, cercana a cero en toda la rejilla. A 30 minutos, rho de forma contra la sesión incluyendo la apertura es .077/.130/.103 (Tokio/Londres/NY); al excluirla cae a .004/.054/.053. No implica independencia, imposibilidad predictiva ni causalidad. No se calcularon pruebas de hipótesis ni bandas. No considerar ambos objetivos intercambiables.

## Sensibilidad a particiones disjuntas
Por cada fase t=0,...,h-1 se evalúan inicios t,t+h,...; comparar mediana de d y u inferior con mediana de todos los inicios en la misma plaza. Mediana de las correlaciones por plaza/fase:
| h | rho D | rho U |
|---|---:|---:|
| 5 | .959 | .655 |
| 10 | .928 | .616 |
| 15 | .902 | .602 |
| 30 | .839 | .584 |
| 60 | .801 | .604 |
| 120 | .733 | .590 |
Reproduce el diagnóstico del informe independiente, p.21. La forma es sensible al cambio de estimando; las particiones no crean observaciones independientes. Mantener perfil de todos los inicios, no sustituir por una fase arbitraria.

## Estabilidad temporal
Medianas anuales de magnitud típica a 30 min (2020 a 2024): Tokio 3.1,2.5,4.1,2.9,2.2 pips; Londres 5.6,4.5,7.0,5.2,4.0; Nueva York 4.3,3.3,5.4,4.0,3.3. La mediana anual de U_inf a 30 min oscila .413–.433 en Tokio, .414–.428 Londres, .411–.429 NY. Estos son niveles agregados, no prueban estabilidad de la clasificación individual. Se conservan las bandas intravela y el retroceso absoluto.

## Referencias cronológicas sin entrenamiento
Por plaza, h, componente (d de apertura, u inferior/superior de apertura, D, U_inf, U_sup de sesión) y año y=2020,...,2024, predecir la mediana histórica de todos los años anteriores a y; comparar con mediana fija de 2016–2019. Calcular MAE por año y agregación ponderada por número de sesiones. MAE móvil a 30 minutos, orden Tokio/Londres/NY:
- apertura d (pips): 2.6697/5.1398/4.4337;
- apertura u inferior (escala 0–1): .1820/.1801/.1829;
- sesión D (pips): .9783/1.6180/1.3846;
- sesión U_inf: .0392/.0374/.0415.
El error es más alto para una apertura individual que para una mediana de toda la sesión; los estimandos son distintos, no es criterio para elegir el objetivo. La referencia móvil no es uniformemente mejor que la fija. No usar resultados para escoger retrospectivamente una referencia débil: comparar ambas en futuros ensayos. Ambos periodos son conocidos.

## Decisión propuesta (pendiente de ratificación)
Dado el propósito original de anticipar aperturas, adoptar como objetivo candidato primario el vector (d0 en pips, u0_inf, u0_sup) de los primeros 30 minutos de cada plaza. Conservar retroceso absoluto m0_inf/m0_sup, signo y duración como campos descriptivos; el signo no se predice en esta etapa. Mantener la V2 de sesión completa como objetivo secundario separado. Horizonte de 30 min por continuidad del objetivo original y resolución de medición razonable, NO porque se haya demostrado optimalidad. Los restantes horizontes son análisis secundarios, no elegir ganador a posteriori. Si el objetivo del usuario es sesión completa, ratificar esa alternativa antes de diseñar un predictor. No hay clase binaria, pesos ni nota global.

Siguiente gate: confirmar el reloj/sello del proveedor; preespecificar entradas exclusivamente anteriores al instante de apertura (velas cerradas), ventanas de historia, partición cronológica y purga de intervalos, referencias y pérdidas por componente; revisión independiente de ese protocolo. Evaluación con origen móvil por año, todas las plazas de la fecha juntas, selección interna temporal, errores y diferencias pareadas por bloques; no usar resultados posteriores como predictores. No entrenar hasta autorización. Reserva 2025–2026 intacta. N1/N2 adicionales solo si se formula una hipótesis de estructura no aleatoria; no equivalen a capacidad predictiva.

Los cálculos se realizaron sobre derivados locales adjuntos. Se generaron cuatro CSV agregados: apertura_vs_sesion.csv, sensibilidad_fases.csv, estabilidad_anual.csv, referencias_cronologicas.csv. No se publican las series históricas en GitHub. Pendientes: confirmación de reloj, incertidumbre muestral, validación fuera de exploración, revisión de robustez del objetivo de apertura.