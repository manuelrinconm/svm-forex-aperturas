# Calendario y horizontes · C01

## Tres relojes locales y un solo eje UTC

El EUR/USD al contado se negocia en un mercado extrabursátil repartido entre centros. Los intervalos de este estudio son convenciones analíticas. No certifican la presencia de participantes, las pausas ni los límites operativos de una fuente. El criterio para elegirlos es reproducir el objeto de nueve horas ya documentado y mantener comparabilidad entre años [R1–R5].

| Plaza | Zona IANA | Apertura y fin locales | Hito interior propuesto |
|---|---|---|---|
| Tokio (TK) | Asia/Tokyo | 09:00–18:00 | Apertura de Londres |
| Londres (LD) | Europe/London | 08:00–17:00 | Apertura de Nueva York |
| Nueva York (NY) | America/New_York | 08:00–17:00 | Cierre de Londres |

**Fundamento de los cierres.** FOREX.com presenta los horarios locales de Tokio y Nueva York indicados y termina Londres a las 16:00. IG presenta Londres hasta las 17:00 locales. Esta divergencia entre convenciones impide atribuir al mercado un único cierre londinense. Se eligen las 17:00 por continuidad previa. Queda registrada una sensibilidad con cierre a las 16:00 sin escoger la versión por sus resultados. Las tablas comerciales no se usan para convertir horas [R4–R5].

Para cada fecha civil D de lunes a viernes se generan las tres plazas, incluso si es festivo. Convertir por separado la apertura T y el final E de cada plaza a UTC. Resolver el hito H con la zona de la plaza que lo determina y la misma fecha D. Verificar la fecha de cada extremo, sin trasladar el hito al siguiente día negociado. Un horario ambiguo o inexistente sin regla certificada bloquea la versión del calendario.

El intervalo completo es `[T,E)` y el parcial es `[T,H)` sólo para `T < H < E`. Un contacto en un extremo tampoco es un hito interior. Conservar `NO_APLICA`, la hora candidata y el motivo si falla la condición. El completo sigue siendo independiente. Registrar `n = (fin − inicio) / 60 s` exacto en UTC. El último sello de inicio admisible es fin menos un minuto.

## Calendario verificado del piloto

Se calcularon fechas civiles con Python 3.12.16, paquete tzdata 2026.6 e IANA 2026f, cargando directamente los archivos TZif. El [registro de control](ANEXOS/control.json) identifica sus cuatro huellas. La conversión se contrastó con las anclas del proyecto. El calendario de referencia incluye 1.043 días de lunes a viernes, incluso festivos. Se comprobó la condición estricta de los 3.129 hitos. Ninguno quedó fuera en este calendario [R6–R9].

| Fecha ilustrativa | Tokio UTC | Londres UTC | Nueva York UTC | Parciales TK / LD / NY en min |
|---|---|---|---|---|
| 15 ene 2019 | 00–09 | 08–17 | 13–22 | 480 / 300 / 240 |
| 18 mar 2019 | 00–09 | 08–17 | 12–21 | 480 / 240 / 300 |
| 15 jul 2019 | 00–09 | 07–16 | 12–21 | 420 / 300 / 240 |
| 28 oct 2019 | 00–09 | 08–17 | 12–21 | 480 / 240 / 300 |

| Situación del reloj | Fechas | TK con LD | LD con NY | Unión diaria |
|---|---|---|---|---|
| Ambos en hora estándar | 363 | 60 min | 240 min | 1.320 min |
| EE. UU. en verano y Reino Unido en hora estándar | 65 | 60 min | 300 min | 1.260 min |
| Ambos en hora de verano | 615 | 120 min | 240 min | 1.260 min |

Estados Unidos cambia en marzo y noviembre en fechas distintas del Reino Unido. Japón mantiene UTC+9. En los 65 días con desfase el parcial de Londres pierde una hora y el de Nueva York gana una. Cada sesión completa sigue teniendo 540 minutos. Las cifras son de agenda, nunca de cobertura observada.

El [CSV de calendario](ANEXOS/calendario_2016_2019.csv) usa D en formato ISO, día ISO 1–5, horas UTC HH:MM de la misma fecha, desfases locales en minutos con signo, parciales, intersecciones y unión en minutos. `ny_par_ld16_min` es la sensibilidad londinense. Los hitos se reconstruyen con `ld_utc`, `ny_utc` y `ld_fin_utc`.

## Cómo separar sesiones y traslapes

Para dos sesiones A y B, la intersección empieza en `max(T_A,T_B)` y termina en `min(E_A,E_B)`. Su duración es el máximo entre cero y la diferencia en minutos. Si es cero se registra la relación sin mediciones de precio. Para la partición general se ordenan todos los extremos únicos y se asigna a cada intervalo consecutivo el conjunto de plazas activas al comenzar. Omitir sólo conjuntos vacíos de la unión.

| Tramo del 18 de marzo de 2019 | Duración | Lectura temporal |
|---|---|---|
| 00:00–08:00 UTC | 480 | Sólo TK. Coincide con su parcial. |
| 08:00–09:00 UTC | 60 | TK y LD. Pertenece a ambas jornadas. |
| 09:00–12:00 UTC | 180 | Sólo LD. El parcial de Londres ya incluye el tramo anterior. |
| 12:00–17:00 UTC | 300 | LD y NY. Coincide con el parcial de NY. |
| 17:00–21:00 UTC | 240 | Sólo NY. |

Sobre todas las fechas del piloto, sumar las tres sesiones por separado da 1.689.660 minutos de plaza. La unión suma 1.335.960 minutos distintos. Los 353.700 minutos compartidos se dividen en 99.480 de TK–LD y 254.220 de LD–NY. TK–NY y la intersección triple están vacías. Estos recuentos se obtienen sólo del calendario. No se extrapolan a sesiones con otros horarios.

**Criterio de atribución.** Para una fase aislada se toma su propia apertura. Para un perfil acumulado se mantiene O de la sesión. Publicar por separado el cambio del precio en el límite entre dos fases. No adjudicar a ninguna plaza la causa de una variación compartida [R2].

La sensibilidad LD16 conserva las tres aperturas, reduce el completo de LD a 480 minutos, reduce el parcial de NY y su traslape en 60 minutos, y amplía en 60 la fase exclusiva de NY. El parcial LD, el completo NY, TK y la unión quedan iguales en esta agenda. Sólo se compararían fechas comunes y coberturas respectivas.

## Hitos, perfiles y casos de calendario

**Dos horizontes principales.** Publicar siempre el completo y el parcial sobre sus propias agendas. Para estudiar la evolución, añadir el control C30 en `[T,T+30 min)`. Añadir, como diagnóstico, prefijos de 25, 50, 75 y 100 % del completo. Para p en esas cuatro fracciones usar `k = piso(p·n)` y registrar la fracción efectiva k/n. Si k es cero, el hito no aplica. Con 540 minutos resultan 135, 270, 405 y 540. El 100 % es un alias del completo.

**Dos formas de representar el tiempo.** El perfil acumulado muestra el estado desde T. La trayectoria por tramos disjuntos muestra lo que cambió en cada fase. Guardar las coordenadas UTC y los minutos relativos de inicio y fin en ambas vistas. Una fracción de la sesión no implica la misma hora civil ni los mismos minutos compartidos en todas las fechas. Todo máximo acumulado se recalcula hasta el corte, sin mirar la jornada posterior.

    Para cada D de lunes a viernes en el intervalo permitido
        Resolver T, E y desfases de las tres plazas con IANA fijada
        Construir completo, parcial si aplica, C30 y cuatro prefijos
        Para cada par, construir la intersección si tiene duración positiva
        Ordenar límites y construir fases con sus plazas activas
        Vincular funciones coincidentes a una misma clave física
        Verificar unión, duraciones, pertenencia, orden y duplicados

**Fin de semana y festivos.** Una jornada de lunes se mide desde T aunque haya reabierto antes. La del viernes conserva E aunque el proveedor termine antes. Si faltan minutos, quedan ausentes. Guardar día ISO y banderas de lunes y viernes. Una marca de festivo sólo se añade con calendario documentado por jurisdicción y versión. Sin ese insumo su estado es desconocido. Ni ceros de movimiento ni huecos prueban festivo o cierre.

El calendario de C01 es independiente de los precios. El CSV local parte de la hipótesis Europe/Helsinki y sello de inicio. No usar ese reloj para fijar los horarios de las plazas. La verificación de IANA tampoco confirma el reloj del proveedor.
