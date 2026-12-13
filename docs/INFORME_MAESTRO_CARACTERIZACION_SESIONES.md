# Informe maestro de caracterización de las sesiones EUR/USD M1
**Versión 1.0 — 12 de diciembre de 2026. Estado: etapa descriptiva cerrada.**

## 1. Pregunta y alcance

¿Cómo se comportan las sesiones completas del EUR/USD? El objetivo es describir magnitud, dirección, velocidad, duración, excursión contraria desde apertura, retrocesos internos, eficiencia, permanencia, estructura y distribución temporal, sin definir todavía calidad, objetivo predictivo ni rentabilidad.

Datos BID OHLC M1, 2016–2024. No se usa volumen, ASK ni variables externas. Los años 2025–2026 siguen reservados. Tokio 09–18, Londres 08–17 y Nueva York 08–17 en sus zonas locales; son ventanas convencionales de nueve horas, no cierres oficiales. Se interpreta el reloj de origen como Europe/Helsinki y sello de inicio de vela, hipótesis pendientes de confirmación del proveedor. Las sesiones se solapan; no son observaciones independientes.

Protocolo y fórmulas: [CARACTERIZACION_SESIONES_EURUSD.md](CARACTERIZACION_SESIONES_EURUSD.md). Código: [auditoría](../caracterizacion/auditar_datos.py), [caracterización](../caracterizacion/caracterizar_sesiones.py); pruebas sintéticas en tests/. No se modifica main.

## 2. Auditoría y verificación

Según la ejecución local de auditoría: 3.367.377 minutos únicos, 3.367.370 válidos, 7 inválidos o ambiguos y cero duplicados; 7.044 sesiones previstas, 6.998 completas (99,35%), 30 sin barras y 16 restantes incompletas. No se imputan precios. Primera barra auditada 2016-01-03 22:00 UTC; última 2024-12-31 21:59 UTC. SHA-256 del prefijo auditado: `77f41f977529ed9636dca7e630cdb4b9d6dd2517710bb0ccdde26f943448ec15`.

Se verificaron directamente los cuatro resultados exportados por el usuario: 6.998 filas, 76 columnas, fechas 2016-01-04 a 2024-12-31, 540 velas por fila y ningún duplicado fecha-sesión. Coinciden todas las medianas numéricas del CSV con el JSON (tolerancia absoluta 1e-8). El perfil horario contiene 27 filas; los movimientos 1.719.252 filas, de las cuales 1.650.868 son tramos interiores confirmados, 33.557 de frontera inicial, 33.557 censurados finales y 1.270 con ambas fronteras. Verificación de resultados exportados, no relectura del histórico original ni certificación del proveedor.

| Año | Tokio | Londres | Nueva York |
|---|---:|---:|---:|
| 2016 | 260 | 260 | 260 |
| 2017 | 259 | 259 | 259 |
| 2018 | 259 | 259 | 259 |
| 2019 | 259 | 259 | 259 |
| 2020 | 260 | 258 | 259 |
| 2021 | 260 | 260 | 260 |
| 2022 | 259 | 259 | 258 |
| 2023 | 258 | 259 | 257 |
| 2024 | 260 | 260 | 260 |
| Total | 2334 | 2333 | 2331 |

## 3. Resultados de las diez dimensiones

Medianas de las sesiones completas, salvo indicación. Pip EUR/USD = 0,0001. Los extremos OHLC se localizan por vela, no por instante intraminuto; los recorridos, cruces y giros se calculan con cierres. Las medianas se calculan por separado, por lo que no representan una trayectoria individual.

| Indicador | Tokio | Londres | Nueva York |
|---|---:|---:|---:|
| Rango (pips) | 34,8 | 56,2 | 49,3 |
| Desplazamiento absoluto al cierre (pips) | 14,4 | 24,4 | 20,3 |
| Excursión dominante (pips) | 26,25 | 42,80 | 37,15 |
| Excursión contraria (pips) | 7,30 | 10,80 | 9,95 |
| Excursión contraria/dominante (%) | 29,19 | 26,85 | 28,09 |
| Velocidad hasta extremo dominante (pips/min) | 0,0614 | 0,1185 | 0,1673 |
| Minuto del extremo dominante | 478 | 421,5 | 235 |
| Minuto del extremo contrario | 121 | 76 | 52 |
| Eficiencia de cierres (%) | 3,80 | 3,90 | 3,80 |
| Cota superior eficiencia OHLC (%) | 1,51 | 1,49 | 1,44 |
| Cruces de apertura | 11 | 10 | 9 |
| Cierres sobre apertura (%) | 51,48 | 50,37 | 50,00 |
| Máx. retroceso orientación alcista (pips) | 24,7 | 39,9 | 34,6 |
| Máx. retroceso orientación bajista (pips) | 24,75 | 39,2 | 34,5 |
| Mediana por sesión de profundidad alcista (pips) | 2,1 | 3,5 | 3,25 |
| Mediana por sesión de profundidad bajista (pips) | 2,1 | 3,8 | 3,7 |
| Mediana por sesión de recuperación alcista (min) | 4,5 | 4 | 4 |
| Mediana por sesión de recuperación bajista (min) | 4,5 | 5 | 4,5 |

Las excursiones dominantes excluyen diez empates (n=6988). La recuperación solo considera episodios cerrados; las medianas no estiman recuperación de los censurados. Los retrocesos por orientación corresponden a la sesión entera, no exclusivamente al impulso dominante.

### Dirección y permanencia

| Concordancia de cuatro signos | Tokio | Londres | Nueva York |
|---|---:|---:|---:|
| Alcista | 773 | 788 | 854 |
| Bajista | 724 | 817 | 827 |
| Mixta o indeterminada | 837 | 728 | 650 |
| Concordancia total (%) | 64,14 | 68,80 | 72,11 |

La concordancia exige coincidencia de signo del cierre, mayor excursión, pendiente OLS y balance de permanencias respecto a apertura. No prueba intensidad o continuidad de tendencia. En total, mayor excursión alcista en 3506 sesiones y bajista en 3482; 10 empates. No se concluye sesgo direccional explotable.

### Excursión contraria y secuencia

| Percentil del cociente contrario/dominante (%) | Tokio | Londres | Nueva York |
|---|---:|---:|---:|
| P10 | 3,33 | 3,54 | 3,20 |
| P25 | 11,52 | 10,42 | 11,02 |
| P50 | 29,19 | 26,85 | 28,09 |
| P75 | 55,43 | 54,88 | 55,56 |
| P90 | 77,57 | 78,47 | 80,00 |

El extremo contrario precede estrictamente al dominante en 5653/6988 (80,90%): Tokio 1859/2330, Londres 1917/2328, Nueva York 1877/2330. No significa que el primer movimiento sea necesariamente contrario o que la secuencia sea predecible.

Control exploratorio reproducido para este informe: 30.000 trayectorias gaussianas independientes de 540 incrementos N(0,1), empezando en cero, numpy.default_rng(20261212), 30 lotes de 1000, extremos de niveles discretos y primera aparición de cada extremo. El menor extremo precede al mayor en 24.280/30.000 (80,93%), sin empates. Esta ejecución sustituye la cifra ilustrada previamente sin semilla registrada. El control no replica OHLC intraminuto, volatilidad horaria ni dependencia; ilustra el sesgo geométrico de selección retrospectiva, no demuestra equivalencia.

### Ventanas móviles: mediana del mayor desplazamiento absoluto entre cierres (pips)

| Minutos | Tokio | Londres | Nueva York |
|---|---:|---:|---:|
| 5 | 10,3 | 15,2 | 14,7 |
| 10 | 12,9 | 19,1 | 18,4 |
| 15 | 14,7 | 21,4 | 20,6 |
| 30 | 18,0 | 26,2 | 25,3 |
| 60 | 21,0 | 31,4 | 29,6 |
| 120 | 22,8 | 36,8 | 34,5 |

Los máximos se seleccionan después de observar toda la sesión. No son recorridos disponibles a priori ni necesariamente eficientes.

### Perfil horario: mediana del rango OHLC (pips)

| Plaza | H1 | H2 | H3 | H4 | H5 | H6 | H7 | H8 | H9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tokio | 9,8 | 9,85 | 8,1 | 6,7 | 6,3 | 8,0 | 12,5 | 17,0 | 17,2 |
| Londres | 18,4 | 16,3 | 14,1 | 13,6 | 14,8 | 19,9 | 20,0 | 22,3 | 16,5 |
| Nueva York | 20,0 | 20,0 | 22,3 | 16,7 | 13,0 | 11,5 | 10,2 | 8,9 | 6,8 |

H1 es la primera hora desde apertura. El máximo horario puede deberse parcialmente a otra plaza solapada; no se establece causalidad.

### Estructura interna: tramos confirmados interiores

| Escala (pips) | n | Magnitud mediana (pips) | Duración (min) | Velocidad (pips/min) | Retroceso relativo (%) | Eficiencia (%) |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 875041 | 2,9 | 3 | 1,067 | 0,0 | 100,0 |
| 2 | 484426 | 4,6 | 5 | 1,050 | 2,5 | 95,0 |
| 4 | 208788 | 8,0 | 10 | 0,900 | 13,73 | 69,23 |
| 8 | 68120 | 14,6 | 22 | 0,705 | 20,37 | 49,02 |
| 16 | 14493 | 27,0 | 49 | 0,592 | 23,74 | 35,37 |

Las escalas de giro de 1–16 pips son resoluciones exploratorias; condicionan por construcción las métricas. Excluir fronteras también condiciona la muestra. Los extremos retrospectivos no son señales; conservar minuto de confirmación.

## 4. Estabilidad descriptiva anual

| Año | Rango mediano Tokio | Londres | Nueva York |
|---|---:|---:|---:|
| 2016 | 39,55 | 63,35 | 56,40 |
| 2017 | 36,50 | 55,50 | 49,10 |
| 2018 | 41,80 | 64,70 | 55,90 |
| 2019 | 23,70 | 41,50 | 37,10 |
| 2020 | 40,00 | 62,25 | 50,60 |
| 2021 | 30,20 | 45,95 | 40,25 |
| 2022 | 49,00 | 74,00 | 65,45 |
| 2023 | 33,70 | 60,00 | 53,40 |
| 2024 | 25,50 | 43,75 | 40,85 |

El orden Londres > Nueva York > Tokio se observa en cada año, aunque los niveles cambian. La mediana anual de excursión contraria relativa varía entre 27,20–30,55% en Tokio, 22,58–34,57% en Londres y 26,36–30,64% en Nueva York. No se han estimado intervalos de confianza para estas comparaciones.

## 5. Relaciones exploratorias (no definición de calidad)

Cuartiles de velocidad por plaza (pandas.qcut, 4 grupos, solo excursión dominante definida):

| Plaza | Contraria relativa Q1 / Q4 (%) | Contraria absoluta Q1 / Q4 (pips) | Dominante Q1 / Q4 (pips) |
|---|---:|---:|---:|
| Tokio | 52,04 / 15,27 | 7,50 / 7,10 | 15,6 / 48,3 |
| Londres | 49,55 / 15,46 | 11,75 / 10,10 | 26,6 / 72,6 |
| Nueva York | 47,14 / 22,10 | 10,50 / 10,40 | 26,1 / 51,5 |

La asociación relativa se explica parcialmente por el denominador compartido: velocidad D/t y cociente A/D. No se demuestra menor retroceso absoluto ni causalidad.

Como exploración previa al cierre se calcularon cuartiles de 2016–2019 por plaza: D>=P75, D/t>=P75, A/D<=P25; se aplicaron sin cambios a 2020–2024. Resultados Tokio 99/1036 y 104/1294; Londres 80/1035 y 104/1293; Nueva York 65/1037 y 86/1293. Total 244 y 294 sesiones. Son filtros descriptivos elegidos para ilustrar coocurrencia, no umbrales óptimos ni variable objetivo aprobada. Ambos periodos ya fueron examinados; no son validación ciega.

## 6. Conclusiones y límites

- Tokio: menor magnitud, menor velocidad hasta extremo dominante, más cruces y mayor actividad final.
- Londres: mayor magnitud y excursión dominante; menor cociente contrario mediano por margen pequeño.
- Nueva York: mayor velocidad hasta extremo dominante, mayor concordancia direccional y menos cruces; mayor actividad inicial.
- La eficiencia global entre cierres es similar y baja (cerca de 4%); no mide la eficiencia de cada impulso.
- El cociente contrario/dominante es comparable entre plazas, pero no constituye por sí solo una ventaja estadística.
- La secuencia extremo menor–mayor ocurre también en un control aleatorio simple.
- Los diez ejes descriptivos han sido medidos. Se cierra esta fase sin imponer una puntuación, umbrales de calidad, entrada, salida, stop, take profit, entrenamiento o simulación de operaciones.
- Limitaciones: solapamiento y dependencia temporal, selección de extremos a posteriori, censura, OHLC sin orden intraminuto, ausencia de ASK/costes y supuestos horarios. No se infiere rentabilidad o predictibilidad.

## 7. Artefactos y reproducción

Los archivos derivados permanecen locales (outputs/ ignorado por Git). SHA-256 de los cuatro archivos adjuntados y verificados:

| Archivo | SHA-256 |
|---|---|
| sesiones_caracterizadas.csv | ef5be73b5618c4f8db3296c8f8ddd5f34bd21ca70f7547900c00c0337bc8fb63 |
| perfil_horario.csv | ad06ace659f90466ca8becc77dff3767f01ea2d211d0587382b214a3a38e12f2 |
| movimientos.csv | 2c63ebfeaf16e07167790bfdbd053f7549179c515427ef929b7ddd471a36b1d7 |
| resumen_caracterizacion.json | 1539556589a821b05473080f184c78bf39b781b50658c03ebed8603212ce100a |

Desde la raíz de la rama, con RUTA_BID apuntando al archivo original:

```bash
python3 -m unittest discover -s tests -p 'test_auditoria_sesiones.py' -v
python3 -m unittest discover -s tests -p 'test_caracterizacion_sesiones.py' -v
python3 -m caracterizacion.auditar_datos --csv "$RUTA_BID" --inicio 2016-01-01 --fin 2024-12-31 --salida outputs/caracterizacion/auditoria
python3 -m caracterizacion.caracterizar_sesiones --csv "$RUTA_BID" --auditoria outputs/caracterizacion/auditoria --salida outputs/caracterizacion/sesiones
```

Los hashes de salida identifican los archivos recibidos, no prometen identidad binaria entre plataformas. Las comprobaciones adicionales del informe se reproducen con agrupaciones por fecha/plaza, medianas de columnas, comparación de minutos y cuantiles lineales. No se ejecutaron nuevamente las pruebas unitarias ni se accedió al archivo BID original en esta revisión.

## 8. Próxima pregunta de investigación

¿Qué características tienen las sesiones que presentan mayor potencial observable de trading? La etapa siguiente requiere una definición no circular y operacionalmente reproducible de potencial, análisis conjunto de magnitud/tiempo/retroceso, alternativas sin pesos o umbrales arbitrarios y controles apropiados. Mantener separación entre potencial retrospectivo, capacidad de anticipación y rentabilidad neta. La reserva 2025–2026 no se abre sin autorización. Véase [prompt de revisión independiente](PROMPT_POTENCIAL_SESIONES.md).
