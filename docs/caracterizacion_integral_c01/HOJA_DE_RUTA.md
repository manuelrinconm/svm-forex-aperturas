# Hoja de ruta técnica · C01 a C05

## Primera tarea exacta del equipo

**C02.1 · Implementar y probar el calendario sin precios.** Tras la aceptación del diseño, crear `tests/test_calendario_c02.py` con T01–T04 y emplear el [CSV de referencia](ANEXOS/calendario_2016_2019.csv) como resultado esperado independiente. Desarrollar después `caracterizacion/calendario_c02.py` con la función pura `construir_fecha(fecha, zonas, escenario)`. C01 no modificó esos módulos. No se requiere el CSV de cotizaciones.

| Contrato | Condición de aceptación |
|---|---|
| Entradas | Fecha civil, zonas IANA cargadas desde bytes identificados y escenario BASE o LD16. Para el piloto limitar la generación a 2016–2019. Rechazar fechas fuera del dominio antes de consultar cualquier origen. |
| Salidas | Jornadas, intervalos únicos y vínculos ordenados. El fin de semana produce una agenda vacía. Toda fecha de lunes a viernes tiene tres plazas aunque sea festivo. |
| Comprobación | En BASE, contrastar cada una de las 1.043 filas, las 3.129 anclas, 65 días con desfase, 1.335.960 minutos únicos, 353.700 compartidos y cero triples. Comprobar por separado la sensibilidad LD16. |
| Separación | Ninguna dependencia de archivos de mercado, red, modelos, puntuaciones ni funciones de ejecución. Aceptar sólo pruebas reproducibles y revisión del contrato. |

Comando previsto cuando exista el módulo de prueba, desde la raíz del repositorio.

    python3 -B -m unittest discover -s tests -p 'test_calendario_c02.py' -v

**C02.2.** Implementar la medición pura `medir_intervalo(barras)`. Salidas bilaterales primero, campos orientados con signo final después. Aceptación con T05–T08 y T15, cálculos escalares de referencia y comparación de entornos.

**C02.3.** Implementar esquema, lector acotado y publicación atómica sólo con archivos artificiales. Superar T09–T14, validar máscaras y cuadrar las claves de todas las vistas. Registrar versiones, pruebas realmente ejecutadas y discrepancias en una revisión independiente antes de pedir acceso histórico.

## Permisos, costes y puntos de parada

| Etapa | Trabajo y condición para avanzar |
|---|---|
| C01 | Diseño y comprobación de identidades con fechas y ejemplos artificiales. Entrega de documentos, anexos y huellas. |
| C02 | Desarrollo posterior sin precios reales. Separar calendario, medición y custodia. Revisar que se pueda ejecutar sin montar el histórico. |
| C03 | Sólo con permiso explícito para el piloto 2016–2019, corte certificado, hipótesis de reloj aceptada y C02 verificada. Auditar cobertura, paridad y resultados técnicos. |
| C04 | Con autorización para los derivados, publicar estadística descriptiva por horizonte y plaza, primero del piloto. Solicitar nuevo permiso antes de caracterizar 2020–2024. Exigir un intervalo segregado y repetir los controles. |
| C05 | Interpretar resultados por plaza, fases y cambios de población. Entregar incógnitas y limitaciones. Definir calidad sería otra decisión del propietario. |

**Presupuesto orientativo.** Adquisición adicional prevista de USD 0 con la fuente ya custodiada. Para el piloto hay 1.689.660 posiciones de minuto si se suman los tres completos. La unión necesita 1.335.960 posiciones. Cuatro int64 por posición única ocuparían cerca de 40,8 MiB sin tiempos, índices ni estructuras auxiliares. No es una estimación del tamaño del CSV ni del consumo de objetos Python.

Una implementación por fecha requiere una pasada por las filas autorizadas y trabajo proporcional a la suma de longitudes de intervalos únicos. Puede retener sólo los minutos de la fecha activa y emitir por lotes. Planificar inicialmente una CPU, 2 GiB de RAM, espacio temporal para B bytes del prefijo más salidas y hasta una hora para un primer ensayo local. Son reservas de planificación, no un rendimiento comprobado. Medir en sintético antes de abrir el piloto. C04 agrega 6.000 réplicas de fechas con índices compartidos, sin recalcular OHLC.

**Detenerse** ante un acceso fuera de alcance, prefijo sin certificar, cambio de reloj, fallo de integridad, discrepancia de paridad o pérdida de filas de agenda. Un hueco localizado se documenta en vez de descartar la fecha. La reserva 2025–2026, predicción, entrenamiento, backtesting y operaciones permanecen fuera de C01–C05.
