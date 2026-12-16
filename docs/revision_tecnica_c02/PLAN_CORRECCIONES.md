# Plan de correcciones · C02-R

Este plan describe una intervención posterior sobre una revisión nueva. [Hallazgos originales](HALLAZGOS.md) · [Controles reproducibles](EVIDENCIAS/controles.csv). Mantener inmutables la evidencia y el código congelado.

## Orden de las correcciones previas al piloto

**1. Resolver R01 en el lector.** Empezar por la prueba `test_cierre_legacy_invalido_no_se_convierte_en_volumen`. Construir el minuto 30 según C11. Demostrar el fallo en la revisión de partida. Declarar una gramática de fuente con separador, comillas, precisión y cantidad de componentes del volumen. Rechazar toda fila que dependa de reinterpretar un precio para recuperar coherencia. Si se desconoce la gramática, detener la entrada. No utilizar el volumen como medida.

    Dado un formato artificial con cuatro comas decimales y volumen entero
        Generar 29 filas válidas y la última fila C09 con cierre 1,123456
        Validar la forma del registro antes del dominio OHLC
        Exigir motivo de precisión inválida y una sola incidencia física
        Exigir 29 válidos, 1 inválido y 0 ausentes
        Exigir que C30 no tenga metrica ni episodio
        Repetir con cierre fuera del rango y volumen ausente

**2. Vincular fuente, reloj y custodia.** Resolver R04, R05 y R06. Usar un manifiesto estricto y acotado. Autenticar el alcance de lectura fuera del propio archivo. Verificar reloj, revisión y bytes consumidos. Aislar la copia, prever cierres fallidos y registrar una recuperación segura de restos. Conservar pruebas negativas de versión y permisos antes de abrir el origen. Probar todo con archivos inventados.

**3. Garantizar agenda y relaciones.** Resolver R02. Comparar cada fecha emitida con la expectativa independiente. Verificar cobertura no negativa, motivos, signos, unicidad de claves, intervalos y episodios. Conciliar las relaciones entre escenarios por extremos UTC. El conjunto de métricas debe coincidir exactamente con el de intervalos completos. Rechazar fechas extra, duplicadas, ausentes o desordenadas, incluidos errores entre particiones.

El orden evita que una fila mal interpretada pase a considerarse válida sólo porque las tablas resultantes cuadran matemáticamente.

## Verificación final y trabajo diferible

**4. Cerrar R03 antes del renombrado.** Con escritores cerrados, cotejar el inventario previsto, tipos, filas y huellas lógicas. Verificar orden dentro de cada archivo y entre años. Comparar las claves por tabla con las registradas durante la generación. Incluir un caso que modifique valores sin cambiar la cantidad de filas. Conservar la huella del manifiesto fuera del conjunto. Publicar sólo tras aprobar todos los controles.

**5. Completar el contrato de fases.** Resolver R07 antes de generar derivados que obligarían a releer precios. Definir cómo conservar el primer cuerpo o el primer cierre de cada fase y cómo relacionar la frontera con los intervalos contiguos. Verificar la identidad de Δ, V y Q y sus nulos. Para R08 asegurar en C02 el dominio temporal de la agenda, aunque las vistas de C04 se construyan después.

| Prioridad posterior | Entrega y condición de cierre |
|---|---|
| R08 y R09 · Estadística | Antes de C04 exigir fechas exactas, vistas disponibles y emparejadas, causas de ausencia y denominadores. Documentar que ningún alias duplica el peso de una jornada. |
| R10 y R11 · Estabilidad | Probar niveles extremos y operaciones no finitas. Corregir o justificar el dominio admitido sin alterar V2 ni sus resultados. |
| R12 · Reproducción continua | Completar dependencias y fijar el entorno de pruebas aisladas. Mantener la separación de las ejecuciones generales. |

**6. Revisión independiente de cierre.** En un directorio distinto, registrar nuevo commit, cambios, versiones y pruebas. Volver a ejecutar las 16 pruebas originales, añadir regresiones y repetir la prueba grande. La referencia congelada informa lo que ocurrió en esa versión. Para evaluar correcciones, adaptar las pruebas negativas para que un rechazo esperado sea un éxito y actualizar explícitamente su revisión. No cambiar los resultados antiguos ni interpretar un fallo intencionado del auditor como un fallo de infraestructura.

La salida de esta etapa es una decisión técnica documentada por hallazgo, con discrepancias aceptadas o abiertas. Si persisten errores de integridad, custodia o agenda, C03 sigue detenida. El cierre técnico no concede autorización sobre datos.
