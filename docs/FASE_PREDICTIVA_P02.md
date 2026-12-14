# P02 — Auditoría exploratoria de predictores P01

Fuente congelada: commit c36d82f003c9cdbfef264e93e00f83880e13c795, research/predictiva/p01. Periodo 2016–2024. Reloj provisional Europe/Helsinki, sello inicio; no entrenar hasta resolver y autorizar. No se accedió a datos originales ni reserva 2025–2026.

## Integridad y método
Se recuperaron los tres CSV completos desde GitHub y recalculó SHA-256 de los bytes ASCII (incluidos CRLF), coincidente con cada hash del manifiesto. Se comprobó unicidad de 7044 claves en cada tabla, unión exacta por (fecha,sesion,apertura_utc), fechas autorizadas, cardinalidad de columnas, coherencia de cobertura previa, elegibilidad, presencia/ausencia de las 33 características y tres componentes de objetivo, límites de forma y consistencia abs(neto) y eficiencia = abs/recorrido (cero si recorrido cero). Se comprobaron los marcadores de predicción T-1 min y fin de etiqueta T+30. Esto no acredita por sí solo la causalidad desde las velas originales ni confirma el reloj.

Cohorte común: 6842 eventos elegibles con 120 minutos previos y 30 posteriores válidos; 3037 en 2016–2019 y 3805 en 2020–2024. Ambos periodos son explorados. Por plaza, referencia/posterior: Tokio 963/1208; Londres 1037/1299; Nueva York 1037/1298. Tokio: 306/470 lunes elegibles, no asumir ausencia aleatoria.

Algoritmo reproducible: unir CSV por clave triple sin imputar; filtrar elegible=1. Para cada plaza, periodo 2016–2019, 2020–2024 y cada año individual, asignar rangos medios a empates por columna y calcular Pearson entre rangos centrados (Spearman); indefinido si varianza nula. Comparar cada una de 33 columnas con d_pips, u_inf y u_sup por separado (3267 filas). Para cada plaza y dos periodos agrupados, calcular 528 pares distintos entre 33 variables (3168 filas); marcar como redundancia exploratoria si |rho| >=0.90 en las seis combinaciones. No se hacen contrastes confirmatorios, no hay p-valores ni selección optimizada, no se agrupan plazas como observaciones independientes. Los máximos son descriptivos sujetos a multiplicidad y mezcla de regímenes. Los resultados anuales permiten comprobar cambios de signo.

## Hallazgos
| Plaza | Mayor asociación con d, 2020–24 | rho 2016–19 | rho 2020–24 | rango rho anual 2020–24 |
|---|---|---:|---:|---:|
| Tokio | pre60_rango_vela_medio_pips | .2570 | .3100 | .0919–.2429 |
| Londres | pre60_rango_vela_medio_pips | .2764 | .3321 | .1682–.3694 |
| Nueva York | pre120_rango_vela_medio_pips | .2244 | .2688 | .1368–.3275 |

Las asociaciones de esos candidatos con magnitud son positivas en los cinco años posteriores. No equivalen a exactitud ni ventaja predictiva fuera de muestra. La diferencia entre correlación agrupada y anual puede reflejar cambios de régimen.

Para forma, el máximo absoluto sobre las 33 variables y tres plazas en 2020–2024 es .05915 (u_inf) y .05640 (u_sup). Por plaza, máximos absolutos de u_inf: Tokio .05112, Londres .05915, NY .04609. No se identifica una asociación monotónica marginal fuerte; no prueba impredecibilidad ni ausencia de relaciones no lineales o conjuntas. La magnitud por sí sola no sustituye la calidad V2.

Doce pares tienen |rho| >= .90 en todos los grupos de redundancia. Ejemplos: recorrido vs volatilidad en 30/60/120 minutos, rango medio de vela vs ambas métricas y rango medio en horizontes adyacentes. Además, abs(neto) y eficiencia son transformaciones deterministas de neto y recorrido, aunque Spearman no necesariamente detecta redundancia no monotónica. No eliminar automáticamente; elegir representantes de familias antes de ajustar y contrastar utilidad incremental.

## Archivos
[Asociaciones](../research/predictiva/p02/asociaciones.csv), [redundancia](../research/predictiva/p02/redundancia.csv), [resumen](../research/predictiva/p02/resumen.json). CSV agregados sin precios individuales adicionales.

## Decisión propuesta
P02 exploratoria completada; selección definitiva pendiente. Conservar como familia candidata actividad/volatilidad/rango medio de vela para magnitud, no afirmar capacidad de anticipar forma. Antes de entrenar: auditar F01–F13 existentes y evitar duplicar fórmulas; investigar características relativas al régimen previo (normalización causal por plaza, contracción/expansión, persistencia y estructura en subventanas), preespecificar sus definiciones sin optimizar cortes, considerar ventanas 30/60 para reducir exclusión de lunes de Tokio y mantener comparaciones en muestra común y cobertura propia. Resolver reloj/sello, definir cohortes y purga UTC, congelar baselines por plaza, pérdidas por componente y control de multiplicidad; solicitar revisión de Astra y autorización expresa de entrenamiento. No modificar V2, no entrenar, no ejecutar backtesting ni reservar periodos por conveniencia.
