# Continuidad del proyecto · C03 bloqueada

## Antes de abrir cualquier cotización

El último resultado de esta línea es **REQUIERE CORRECCIONES ANTES DE C03** sobre [01d735c](https://github.com/manuelrinconm/svm-forex-aperturas/commit/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba). La primera actividad de desarrollo es R01 en el [plan de correcciones](PLAN_CORRECCIONES.md). La auditoría no ha cambiado código de producción, decisiones de C01, V2, V2.1, datos ni flujos de CI.

| Responsable | Evidencia requerida para el siguiente paso |
|---|---|
| Desarrollo C02 | Nueva revisión con los defectos bloqueantes resueltos, pruebas de regresión dispersas, carga artificial y conciliación de los archivos. |
| Revisión técnica | Cierre por hallazgo y decisión de aptitud sobre ese nuevo commit. Mantener el historial de resultados desfavorables. |
| Propietario | Autorización explícita del piloto, de su alcance exacto y de la ejecución histórica. Ratificación provisional de Europe/Helsinki y sello de inicio. |
| Custodio | Fuente de sólo lectura ya segregada para el piloto o prefijo certificado para ese intervalo, identificación, procedencia, gramática y huella verificable con independencia de la fuente. |

**Corte propuesto.** EUR/USD BID OHLC M1 con instantes UTC desde 2016-01-01 00:00 inclusive hasta 2020-01-01 00:00 exclusivo. El tamaño B y la huella SHA-256 del piloto siguen desconocidos. Los 198.495.104 bytes históricos de P01 corresponden a un ámbito más amplio y no son válidos para este objeto.

El custodio puede certificar un fichero que ya esté segregado mediante el recuento de sus bytes originales, SHA-256, cabecera y final de registro íntegro. Debe acreditar los límites y el orden con evidencia de origen autorizada, y fijar una versión inmutable del manifiesto. Si sólo existe un archivo mixto sin frontera certificada, detenerse. No recorrerlo para descubrir la primera fila posterior, no leer la reserva y no estimar el tamaño del corte.

El permiso sintético actual no autoriza C03. Una interfaz histórica requeriría una decisión posterior del propietario, validación contra una autorización independiente y acceso solamente al objeto certificado. Ninguna instrucción de esta carpeta habilita esa interfaz.

## C03 y C04 una vez satisfechas sus condiciones

**Piloto histórico futuro.** Revalidar el entorno, las cuatro huellas TZif y el reloj ratificado. Conservar `reloj_confirmado=false` y `recepcion_historica_confirmada=false` mientras sean hipótesis. Validar sello, límites, orden, cobertura y duplicados. Un minuto inválido localizable se documenta sin inventar precios. Un cambio de reloj no identificado, acceso fuera de alcance o descuadre de procedencia exige detener la ejecución.

Contrastar por fecha, plaza y T los resultados C30 de inicio cero contra un extracto P01 autorizado, sin imponer disponibilidad previa. A 540 minutos cotejar la intersección con las jornadas anteriores autorizadas. Comparar enteros, signos, nulos, razones y cotas. Conciliar las claves exclusivas de cada lado y la población perdida. La coincidencia con un lector heredado que comparte R01 no valida por sí sola la interpretación de los campos.

El resultado esperado de C03 es un informe de cobertura y paridad, con recuentos de agenda prevista, aplicabilidad, presencia, invalidación y pérdida por motivo. Verificar integridad de las particiones y huellas de publicación. Ante cualquier discrepancia material sin explicar, parar antes de la explotación estadística. No trasladar cotizaciones ni filas de mercado a la evidencia de esta revisión.

**C04 posterior.** Construir las vistas disponibles y por fechas comunes, las distribuciones y perfiles de las plazas y los tramos, los cambios de población y las correlaciones descriptivas. Usar máscaras compartidas y las mismas copias de fecha entre vistas. Calcular entonces las réplicas de los estadísticos autorizados. Separar el error de muestreo de las bandas geométricas intravela. No seleccionar cortes por resultados.

La extensión a 2020–2024 queda pendiente de nueva autorización. La reserva 2025–2026 permanece cerrada. Tampoco se habilitan predicción, calificación, entrenamiento, simulación de operaciones, backtesting, compras ni fusiones. Las evidencias previas, incluidos los cinco derivados de caracterización histórica, se preservan sin abrir sus filas.
