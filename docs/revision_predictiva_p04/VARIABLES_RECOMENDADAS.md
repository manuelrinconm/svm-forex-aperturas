# Catálogo de predictores y selección propuesta

## Cuatro entradas para el primer diseño

**Propuesta por ratificar.** La unidad es una apertura por plaza y fecha UTC. Sea T el marcador y C = T−1 minuto. Los bloques de h velas M1 BID son [C−h, C). La última vela comienza en T−2. Las cuatro entradas siguientes pueden calcularse con 60 minutos completos. Se usarían en las tres plazas con definiciones idénticas. Las letras son abreviaturas matemáticas de columnas del repositorio.

| Entrada | Columna exacta | Definición |
|---|---|---|
| A30 | `pre30_rango_vela_medio_pips` | Media de H−L en las últimas 30 velas, en pips |
| R | `log_actividad30_60` | ln[(A30 + 0,1)/(A60 + 0,1)] |
| E30 | `pre30_eficiencia` | Magnitud previa dividida por recorrido previo. Cero si el recorrido es cero |
| X30 | `extremidad30` | abs(2 × posición del último cierre − 1) |

**A30 · escala.** Las mediciones basadas en rangos y la persistencia de volatilidad motivan la referencia [1–6]. Con máximos y mínimos previos completos, la hipótesis es que la mediana de d aumenta con la escala. El recorrido, la dispersión y F01 compiten por la misma información. Comparar primero con ambas medianas temporales y después con un ajuste suave que use sólo A30.

**R · cambio de escala.** Las escalas anidadas permiten examinar expansión reciente [5–6]. Requiere los mismos extremos durante 60 minutos. R positivo señala actividad reciente mayor que la media de una hora. Se desconoce si mejora la magnitud futura. Es redundante con el par A30 y A60. Comparar A30 + R contra A30 en exactamente los mismos eventos.

**E30 y X30 · geometría.** E30 necesita la primera apertura y los 30 cierres. X30 necesita extremos y cierre. Se investiga si un recorrido directo que termina cerca del extremo conserva calidad, o si muestra agotamiento. Son hipótesis de signo abierto. E30 compite con F10 y la forma previa. X30 duplica F06 salvo precisión y convenciones de rango plano. Evaluar juntas frente a la base de escala y retirar cada una sólo en diagnósticos internos.

## Diccionario P01 y sus 33 columnas

Para h en 30, 60 y 120 se antepone `pre{h}_` a cada sufijo de la tabla. Las 11 definiciones originan 33 candidatos. Expresar precios en pips. Sea x el vector formado por la primera apertura y los h cierres, r su primera diferencia, N la suma de r, H y L los extremos del bloque, P la suma de valores absolutos de r y c el último cierre. El primer incremento va de la apertura al cierre de la primera vela.

| Sufijo | Definición matemática | Tratamiento inicial |
|---|---|---|
| neto_pips | N = c − primera apertura | Diagnóstico de asimetría. El objetivo es absoluto |
| abs_pips | Valor absoluto de N | Derivada exacta del neto. Reserva |
| rango_pips | H − L | Alternativa de escala. Sensible a extremos |
| recorrido_pips | P | Competidor de actividad, sensible al ruido M1 |
| volatilidad_pips | Raíz de la media de (r − media de r)² | Dispersión poblacional. Alternativa a A30 |
| rango_vela_medio_pips | Suma de rangos M1 dividida por h | Conservar 30. El de 60 alimenta R. Evaluar 120 en sensibilidad |
| eficiencia | Valor absoluto de N dividido por P | Conservar 30. Si P = 0, vale 0 |
| fraccion_alcista | Número de incrementos positivos dividido por h | Diagnóstico junto con ceros y fracción bajista |
| fraccion_bajista | Número de incrementos negativos dividido por h | Evitar redundancia con balance |
| cambios_signo | Cambios tras suprimir incrementos nulos | Reserva. Puede unir observaciones no adyacentes |
| posicion_cierre | (c − L)/(H − L), o 0,5 si H = L | Insumo de X30. Mantiene orientación |

Ninguno de estos campos usa volumen. En EUR/USD un pip son 0,0001 unidades de cotización. El código original valida enteros de décima de pip. Las discontinuidades entre cierres y aperturas impiden sustituir indiscriminadamente retornos de cierre a cierre por cuerpos de velas.

## Transformaciones P03A y procedencia

Se usan los 14 nombres de `p03/asociaciones_derivadas.csv`. Sea A_h el rango medio de vela del horizonte h, N_h su neto y ε = 0,1 pip. Cada historial es específico de plaza y horizonte. Se incorporan observaciones válidas después del cálculo, incluso si la etiqueta posterior falta. La réplica reconstruyó estas columnas directamente desde P01.

| Grupo y cantidad | Construcción | Decisión y riesgo |
|---|---|---|
| actividad{h}_relativa60eventos · 3 | ln[(A_h + ε)/(mediana previa de 60 A_h válidas + ε)] | Reserva de régimen. Usa 60 eventos, pierde arranque. Evaluar como alternativa a F03 |
| log_actividad{i}_{j} · 3 | ln[(A_i + ε)/(A_j + ε)] para 30/60, 60/120 y 30/120 | R usa 30/60. El tercero es la suma de los dos primeros en aritmética exacta |
| extremidad{h} · 3 | abs(2 × posición de cierre − 1) | Usar 30. Las demás escalas en reserva |
| balance_signos{h} · 3 | abs(fracción alcista − fracción bajista) | Reserva de persistencia. Ignora la secuencia |
| cambio_neto{i}_{j} · 2 | abs(N_i/i − (N_j − N_i)/i), con 30/60 y 60/120 | Proxy de contraste de velocidades. Los huecos afectan el ancla |

**Aclaración de versión.** Hay dos archivos P03 de 1.386 filas. El del commit `2eadf9593`, `p03/asociaciones.csv`, cruza siete variables con dos cohortes. Dentro de “comun” los tamaños cambian según variable. En Tokio 2016–2019 son 913 para actividad30_rel60 y 963 para extremo30. Se comprobaron estructura, claves y procedencia, sin atribuir a esta tabla las fórmulas de la versión posterior. El archivo de 14 transformaciones es el que permite reproducir las 12.276 asociaciones de P04.

En 2020–2024 las mayores diferencias absolutas entre ρ de muestra propia y común para d fueron 0,0119, 0,0077 y 0,0034 en Tokio, Londres y Nueva York. Las diferencias pequeñas de coeficiente agregado pueden coexistir con la exclusión completa de un subgrupo horario.

## Las ocho F de P03B

Los incrementos de esta familia se calculan entre cierres consecutivos en pips. La primera diferencia de las últimas 30 necesita un cierre ancla adicional. Sea V_h la raíz de la suma de cuadrados de h incrementos y G el rango de máximos y mínimos en un bloque. EPS vale 0,1 pip en los cocientes de escala.

| Campo | Fórmula publicada | Disponibilidad y decisión |
|---|---|---|
| F01 | ln(1 + V30) | 31 barras. Competidor de A30 como volatilidad realizada [5] |
| F03 | (F01 − mediana)/escala robusta de 60 F01 anteriores | 31 y memoria. Alternativa de régimen [6] |
| F04 | ln[(G últimos 15 + EPS)/(G primeros 15 + EPS)] | Contraste disjunto. Reserva frente a R |
| F06 | Valor absoluto de 2c − H − L, dividido por G de 30 | Ausente si G = 0. Preferir X30 por cobertura |
| F10 | Valor absoluto de suma de r30 dividido por suma de abs(r30) | Cero si recorrido nulo. Alternativa a E30 |
| F11 | Fracción de pares adyacentes de signos opuestos entre pares con ambos incrementos no nulos | Ausente sin pares. Reserva de alternancia |
| F12 | Suma de cuerpos absolutos / suma de rangos de 30 | Ausente sin rango. Reserva frente a mechas |
| F13 | ln[(V30/√30 + EPS)/(V90 anterior/√90 + EPS)] | 121 barras. Las dos escalas son disjuntas |

En F03 la escala es 1,4826 por la mediana de desviaciones absolutas. Si se anula, se usa rango intercuartílico dividido por 1,349. Si ambos se anulan, queda ausente. El historial original se actualiza después de observar la característica previa.

El exportador exige 121 barras para F04, F06 y F10–F13. F04, F06 y F12 usan matemáticamente las últimas 30. F10 y F11 necesitan 31. F13 sí usa 121. Flexibilizar esos requisitos sería una variante versionada con pruebas de igualdad en el soporte compartido y autorización separada. El protocolo inicial evita depender de ella.

## Siete medidas estructurales y redundancia

Estas columnas de P03B requieren 30 velas previas. Sea d₀ la magnitud del bloque previo y m₀ sus retrocesos orientados. La orientación se conoce al corte porque corresponde al tramo ya cerrado. Los retrocesos del resultado futuro quedan fuera de X.

| Nombre después de pre30_ | Fórmula | Uso propuesto |
|---|---|---|
| forma_inf | d₀/(d₀ + m₀ superior) | Sensibilidad frente a E30 |
| forma_sup | d₀/(d₀ + m₀ inferior) | Acompaña a la anterior |
| retroceso_inf_pips | Menor retroceso máximo compatible con OHLC | Diagnóstico en d₀ > 0 |
| retroceso_sup_pips | Mayor retroceso máximo compatible con OHLC | Diagnóstico en d₀ > 0 |
| concentracion_actividad | Máxima suma de rangos de seis bloques de cinco minutos / suma total | Reserva de actividad localizada |
| desequilibrio_mechas | Diferencia absoluta entre sumas de mechas superiores e inferiores / suma de rangos | Reserva de asimetría |
| persistencia_5m | Valor absoluto de la suma de signos de seis netos de cinco minutos / número no plano | Reserva de persistencia |

Con d₀ = 0, las formas previas valen cero y los retrocesos quedan indefinidos. La concentración y la asimetría requieren rango total positivo. La persistencia requiere algún bloque con neto distinto de cero. Estas ausencias estructurales deben etiquetarse al emitir el pronóstico.

**Redundancia exploratoria.** De 1.891 pares distintos, 22 alcanzan una correlación de rangos absoluta de 0,90 o más en cada una de las seis combinaciones de plaza y periodo sobre muestra común. X30 y F06 superan 0,99997. E30 y F10 superan 0,993. F01 y la dispersión de 30 superan 0,997. La redundancia también puede ser algebraica o no monotónica. La contribución marginal futura se decide por pérdida emparejada. [Pares](EVIDENCIAS/redundancia_estable.csv)

## Nuevas familias y extensión temporal

**Recomendación.** Cerrar la expansión del catálogo para el primer contraste. Las propuestas siguientes son hipótesis posteriores, sujetas a registro y autorización. Cada extensión se compara por separado con el mismo modelo sin ella, en fechas idénticas, y se informa además la cobertura que pierde. Las referencias numeradas remiten a la [bibliografía](REFERENCIAS.md).

**Asimetría de semivarianzas [7].** Con 31 cierres previos calcular S = (suma de r² para r > 0 − suma de r² para r < 0)/suma de r². Si el denominador es cero, marcar indefinida. Investiga si el sentido de los movimientos grandes añade información sobre d o el retroceso más allá de A30 y E30. Comparar contra balance de signos y F12. La evidencia externa sobre volatilidad requiere réplica en esta escala y mercado.

**Dependencia entre plazas [1–3].** Para Londres y Nueva York usar como única extensión el ln(1 + A30 en pips) de los 30 minutos previos a la apertura inmediatamente anterior del mismo día UTC. Exigir recepción antes de C y sello comprobado. Analizar si mejora d una vez conocida la actividad local. Riesgo alto de duplicar régimen. Tokio requiere un diseño distinto para la sesión de la víspera y el fin de semana. Contrastar en fechas completas y medir abstenciones técnicas.

**Subventanas y memoria [4–6].** F04 y la concentración ya describen evolución interna. Si se investiga una escala de cuatro horas, registrar antes ln[(A60 + 0,1)/(A180 anterior + 0,1)] usando 240 velas disjuntas por tramos y la misma fuente. Hipótesis de escala persistente para d, con fuerte solapamiento informativo con R y mayor sesgo de calendario. Medir primero soporte por horario. Comparar siempre sobre la misma intersección.

**Complejidad y reversión [8–10].** Una autocorrelación de primer orden o entropía ordinal puede reflejar discretización y cambios de cotización. Con 30 incrementos hay 28 patrones solapados de longitud tres y 27 de longitud cuatro para 24 órdenes posibles. Los empates agravan la escasez. Antes de admitirlos exigir estabilidad por rejilla, tratamiento de ceros, tamaño efectivo y réplica frente a F11. No se recomienda incorporarlos ahora.
