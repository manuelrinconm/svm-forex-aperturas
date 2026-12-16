# Protocolo estadístico descriptivo · C01

## Qué población representa cada cifra

La pregunta primaria es cómo se distribuyen las magnitudes de cada horizonte entre las fechas en que puede medirse íntegramente. Se censan las jornadas de lunes a viernes del periodo autorizado sin filtrar por dirección, nivel de actividad, rango, retroceso o resultados anteriores. Toda afirmación sobre precios debe identificar la población observable a la que se refiere.

| Denominador | Definición |
|---|---|
| `N_agenda` | Combinaciones previstas de fecha y sujeto para esa función, incluido el estado no aplicable. |
| `N_aplica` | Agenda menos hitos no interiores o intersecciones vacías. |
| `N_completa` | Aplicables con todos los minutos válidos. |
| `N_def` | Completas con valor definido para la métrica concreta. |
| `N_par` | Fechas con ambos valores definidos para la comparación indicada. |

Publicar los cinco recuentos cuando correspondan, `N_completa/N_aplica`, `N_def/N_completa` y población que se pierde entre etapas. Si el denominador es cero, indicar ausencia de estimación. Informar aparte minutos válidos, inválidos, ausentes, duplicados, mayor hueco consecutivo y jornadas sin ninguna fila. Distinguir minutos de plaza de minutos únicos en UTC.

**Dos vistas obligatorias.** La vista disponible conserva cada horizonte válido. La vista emparejada utiliza exactamente las fechas comunes del contraste y recalcula ambas distribuciones. Describir cuántas fechas aparecen sólo en A, sólo en B, en ambas o en ninguna. Comparar por año, plaza, día ISO y combinación de horarios. Para investigar selección, comparar un prefijo completo entre jornadas con y sin tarde íntegra. No imputar la tarde ni suponer que las pérdidas son aleatorias.

Si nunca se observa el inicio o el fin, el desplazamiento completo sigue siendo desconocido. Un mínimo observado del rango sobre los minutos disponibles puede documentarse aparte como cota inferior de cobertura parcial, nunca como rango de sesión. Esta sensibilidad no reemplaza la política estricta.

## Distribución y comparación entre horizontes

Para cada plaza y cada horizonte principal presentar una observación por fecha, con peso idéntico por fecha válida. Para cada fase, un registro por fecha y conjunto activo. Los diagnósticos C30 y acumulados se publican en tablas distintas. No mezclar los perfiles móviles de V2 con los prefijos. Para una vista de minutos globales trabajar sobre la unión UTC sin repeticiones.

**Resumen mínimo.** Publicar n, media, mínimo, cuantiles 10, 25, 50, 75, 90 y 95 %, máximo, rango intercuartílico y proporción de ceros. Usar para las medidas definidas el cuantil tipo 7 [R14]. En una muestra ordenada x con índices desde cero, usar `w=(n−1)p`, `j=piso(w)` y `Q(p)=x_j+(w−j)(x_min(j+1,n−1)−x_j)`. Para n=1 devolver ese valor. El método interpola estadísticos ordenados sin interpolar precios faltantes.

| Vista | Desglose y lectura |
|---|---|
| Principal | Plaza por completo y parcial. Separar las duraciones exactas de los parciales. Informar la mezcla de duraciones cuando se agregan. |
| Calendario | Repetir por año, día de semana y combinación de desfases LD–NY, un eje adicional cada vez. Mantener recuentos incluso en estratos pequeños. |
| Forma y escala | Mostrar d con D y U bilaterales, A con B, devolución G con F y posición con R. Mantener ticks o pips junto a razones. |
| Tiempo | Fracción de jornadas con extremos en cada tramo, tiempos de primera y última barra y número de empates. Recuperaciones cerradas separadas de episodios censurados. |

La tabla de signos informa las frecuencias aritméticas Δ<0, Δ=0 y Δ>0 sin convertirlas en categorías de calidad. La distribución de conservación usa sólo d>0 y declara cuántas filas quedaron fuera. Para cada cota de D y U mostrar los cuantiles de ambos extremos sobre las mismas filas. Por monotonía en cada observación, sus cuantiles acotan los de la trayectoria compatible. No son intervalos de confianza.

## Trayectorias y relaciones entre sesiones

**Conservar niveles y tasas.** Presentar d, V, R, D, U y Q en bruto junto a n. Para comparar ritmos, añadir V/n, d/n y Q/n indicando unidades. Una suma de cuadrados por minuto describe intensidad, mientras que dividir el rango entre minutos no elimina automáticamente el efecto de duración. Para comparar recorridos de duración igual utilizar C30 o un mismo n, siempre con las fechas emparejadas. No seleccionar la duración tras observar resultados.

**Perfil acumulado.** Por plaza y fracción, trazar mediana y banda intercuartílica de Δ, A, B, R, D_c, U_c, V y Q. Publicar las bandas de D y U en paneles separados. Repetir con la misma cohorte completa para todos los cortes. Los cuantiles punto a punto describen distribuciones marginales. La curva de medianas no es una jornada individual. R, V, Q, D_c y U_c nunca disminuyen en prefijos de la misma serie. d y conservación sí pueden disminuir.

**Contribución por fases.** Describir las cinco fases sin replicar los minutos compartidos. Dados dos tramos adyacentes I y J, `Δ_total=Δ_I+(O_J−Z_I)+Δ_J`. Si g es esa diferencia de apertura y b el primer cuerpo de J, al concatenar se reemplaza `abs(b)` por `abs(g+b)` en V y `b²` por `(g+b)²` en Q. R y retrocesos requieren extremos a ambos lados. Nunca sumar mecánicamente sus valores por fase.

**Dependencia.** Sobre las mismas fechas publicar diferencias pareadas de magnitudes y su mediana, separada de la diferencia entre medianas. Para dos ventanas con cobertura conjunta calcular la correlación de Spearman de Δ, d y Q/n usando rangos medios de empates por variable y correlación de Pearson de los rangos. Si una variable es constante o n<2, dejar nulo. Informar minutos comunes y fracción de unión compartida. Omitir correlaciones de un intervalo consigo mismo.

Como contraste descriptivo repetir entre fases exclusivas de TK, LD y NY por pares y dentro de cada configuración horaria. La diferencia frente a las sesiones completas puede reflejar duración y composición, además de minutos compartidos. No atribuir causalidad, transmisión de información ni capacidad de anticipación a una correlación [R2–R3].

## Incertidumbre y límites de interpretación

El recuento exacto de una agenda fija y los descriptivos de su cohorte no necesitan un intervalo para describir lo observado. Como análisis secundario de estabilidad ante composición de fechas, aplicar un remuestreo por bloques [R15] sólo a medianas de d, R, D_c, U_c y tasas de cobertura de los horizontes principales y a diferencias emparejadas entre completo y parcial. No remuestrear minutos, ventanas o plazas por separado.

    Ordenar todas las fechas de lunes a viernes, incluso las ausentes
    Formar una unidad diaria con las tres plazas, máscaras y fases
    Dentro de cada año, construir bloques contiguos de L fechas de agenda
    Para cada réplica sortear inicios uniformes con reemplazo sin envolver
    Concatenar hasta alcanzar la longitud anual y recortar el excedente
    Unir años y mantener un índice de réplica y posición para cada copia
    Aplicar las máscaras originales y recalcular cada estadístico conjunto
    Informar percentiles 2,5 y 97,5 y número de réplicas definidas

Fijar L=10 fechas, con sensibilidad L=5 y 20. Usar 2.000 réplicas por L, NumPy 2.3.5 con PCG64 y semilla `20261215+L`, recorriendo réplicas y años en orden ascendente. Usar `integers(0,N_a−L+1,size=techo(N_a/L))` con N_a fechas de agenda del año a. Reutilizar los mismos índices para todos los contrastes. Guardar su huella. Omitir la banda si algún año tiene menos de L fechas, hay menos de 5L fechas utilizables en total o quedan menos de 1.900 réplicas definidas. Estos límites son decisiones de presentación.

El remuestreo supone dependencia local suficientemente estable dentro del año. La estacionalidad, los cambios de régimen, los cortes de año y los faltantes pueden limitar su alcance. Mostrar las series anuales y la sensibilidad completa a L. Las bandas son puntuales y exploratorias. Mantener separadas la incertidumbre por composición de fechas, las cotas intravela y la incertidumbre del reloj. No hacer pruebas masivas, optimizar cortes, escoger la plaza con el resultado más llamativo ni extrapolar rentabilidad.
