# P04 — Evaluación conjunta descriptiva de candidatos (14 diciembre 2026)

## Fuentes e integridad
P01 c36d82f003c9cdbfef264e93e00f83880e13c795 y P03B ddaa0dc4ebc01a98751bb80325c9354fbedb1a70. SHA-256 recalculado y coincidente con los cuatro CSV de ambos manifiestos. 7044 claves únicas en cada tabla y unión exacta por fecha/plaza/apertura UTC; comprobados corte P03B contra P01, sumas de cobertura P03B, finitud, cotas de forma/retroceso y conteos no nulos contra manifiesto. Se reconstruyen las 14 transformaciones P03A según su especificación. 62 columnas candidatas (33+14+15), no necesariamente independientes. Sin acceder al CSV original, sin confirmar reloj. 

## Método y resultados
- Muestra común: P01 elegible, 62 candidatos finitos y tres objetivos finitos. 6595 eventos: 2827 en 2016–19 y 3768 en 2020–24. Tokio 2078, Londres 2256, NY 2261. Excluye calentamiento, ventanas incompletas y faltantes matemáticos, incluidos retrocesos indefinidos cuando el desplazamiento previo es cero. No implica ausencia aleatoria.
- Muestra disponible: por candidato, cualquier evento con ese candidato y objetivo observable. Cobertura conjunta pre30/post30: Tokio 2342, Londres 2336, NY 2336. No comparar correlaciones de diferente composición como si fueran pareadas.
- Spearman (rangos medios para empates) para cada candidato y cada uno de d_pips,u_inf,u_sup, por plaza, dos periodos y nueve años, ambas muestras. 12276 filas. 
- Perfiles no monotónicos: quintiles por candidato y plaza, cortes interpolados linealmente en muestra común 2016–19, igualdad al corte cae en grupo inferior, cortes repetidos pueden dejar grupos vacíos. Se conservan cortes para 2020–24; por celda n y medias/medianas de los tres componentes. 1860 filas. 
- Cruce ilustrativo 3x3: rango medio vela 30m y cota inferior de forma previa 30m, terciles fijos 2016–19 por plaza, media de los tres objetivos por celda. 54 filas. No se buscaron combinaciones ganadoras ni se estimaron modelos. No equivale a una evaluación multivariable exhaustiva ni una prueba de capacidad incremental. Elección exploratoria de quintiles y terciles, no criterios de trading. Los dos periodos son conocidos, no holdout.
- Máximos absolutos descriptivos 2020–24, muestra común: magnitud Tokio .308, Londres .329, NY .270 (P01 rango medio de vela); forma inferior Tokio .0685, Londres .0552, NY .0614. Las nuevas familias no superan la asociación marginal de magnitud de P01. Los máximos de forma inferior cambian de signo o son casi nulos en referencia. F06 y extremidad30 son prácticamente la misma característica.
- Actividad baja y alta agrupando terciles de forma previa (medias ponderadas por n):
  - Tokio, 2016-2019: d 2.843 vs 5.675 pips; u_inf 0.3877 vs 0.4254; n 302/296. Diferencia u_inf entre forma previa alta y baja dentro de actividad alta -0.0019.
  - Tokio, 2020-2024: d 3.072 vs 6.003 pips; u_inf 0.4316 vs 0.4178; n 554/324. Diferencia u_inf entre forma previa alta y baja dentro de actividad alta 0.0280.
  - Londres, 2016-2019: d 5.781 vs 9.413 pips; u_inf 0.4134 vs 0.4132; n 325/323. Diferencia u_inf entre forma previa alta y baja dentro de actividad alta 0.0545.
  - Londres, 2020-2024: d 5.915 vs 11.940 pips; u_inf 0.4129 vs 0.4358; n 535/360. Diferencia u_inf entre forma previa alta y baja dentro de actividad alta -0.0475.
  - Nueva York, 2016-2019: d 4.526 vs 7.111 pips; u_inf 0.3733 vs 0.3731; n 324/323. Diferencia u_inf entre forma previa alta y baja dentro de actividad alta -0.0236.
  - Nueva York, 2020-2024: d 4.909 vs 8.986 pips; u_inf 0.4150 vs 0.4018; n 427/480. Diferencia u_inf entre forma previa alta y baja dentro de actividad alta -0.0016.
- La actividad previa distingue descriptivamente magnitud; no demuestra forma ni dirección. Variación de forma entre quintiles/celdas no certifica relaciones reproducibles, no se estiman intervalos ni contrastes confirmatorios. No convertir estas agrupaciones en señales.

## Archivos
[Asociaciones](../research/predictiva/p04/asociaciones.csv), [quintiles](../research/predictiva/p04/quintiles.csv), [cruce actividad-forma](../research/predictiva/p04/conjunto_actividad_forma.csv), [resumen](../research/predictiva/p04/resumen.json).

## Puerta siguiente
Solicitar revisión independiente de Astra antes de ampliar indicadores o fijar modelos. Preguntas: ¿mantener V2 como vector o separar objetivos? ¿qué familias mínimas preespecificar? ¿es necesaria una fase adicional de información causal? ¿cómo evaluar utilidad incremental frente a mediana histórica y una baseline sencilla de actividad? ¿cómo tratar ceros, ventanas cortas y lunes Tokio? Confirmar documentación del proveedor y sello, disponibilidad real a T−1; definir pérdida por componente, calendario walk-forward agrupado por UTC, purga de solapamientos y multiplicidad, criterios cuantitativos previos. No entrenar ni simular operaciones sin autorización. Reserva 2025–26 intacta; no cambiar V2.