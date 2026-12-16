# C02-R · Auditoría independiente de las jornadas del EUR/USD

**15 de diciembre de 2026 · Revisión congelada [01d735c](https://github.com/manuelrinconm/svm-forex-aperturas/commit/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba) · [Encargo](https://github.com/manuelrinconm/svm-forex-aperturas/blob/3d43c2deb9e5d51a6cf543d0d610e7b4cde285d8/docs/C02_REVISION_INDEPENDIENTE_ASTRA.md)**

[Dictamen técnico y científico en PDF](DICTAMEN_TECNICO_CIENTIFICO.pdf) · [Correcciones prioritarias](PLAN_CORRECCIONES.md) · [Límites de C03](CONTINUIDAD_C03.md)

## Dictamen y primera decisión

**REQUIERE CORRECCIONES ANTES DE C03.** Mantener cerrado el acceso histórico. El calendario y la geometría bilateral se reproducen sobre casos artificiales. El mayor riesgo está en interpretar una fila ambigua como precio válido y en certificar una publicación incompleta.

**Primera tarea exacta.** Abrir la corrección R01 en una revisión nueva. Escribir primero la prueba `test_cierre_legacy_invalido_no_se_convierte_en_volumen` con los ejemplos C09 y C11 de [auditar.py](EVIDENCIAS/auditar.py). La última barra de un C30 ficticio tiene un cierre con seis decimales. El lector acepta 1 en su lugar. Se debe impedir que ese intervalo aparezca como completo y exigir el formato de origen antes de interpretar filas. Conservar esta evidencia congelada.

| Componente | Dictamen parcial | Evidencia decisiva |
|---|---|---|
| C02.1 | Conforme en el dominio probado | 1.043 días de agenda, 3.129 anclas y 65 desfases. Se verificaron ambos escenarios. |
| C02.2 | Conforme para la escala probada, con un extremo numérico pendiente | 58 campos, 8.420 secuencias exhaustivas, 480 ejemplos generativos con transformaciones y paridad C30/540 artificial. |
| C02.3 | Bloqueante | Un cierre inválido produce una métrica. Lotes incompletos y metadatos alterados superan la verificación. |
| C03 | Cerrada | Faltan correcciones, revisión, autorización, corte certificado y ratificación del reloj. |

Resultado de la revisión por causa raíz, con 12 hallazgos. Hay 1 crítico, 4 altos, 4 medios y 3 bajos. Los identificadores R01–R12 se vinculan a pruebas reproducibles o inspección estática. Una desviación de un control no equivale necesariamente a un defecto distinto.

## Qué se verificó y qué queda fuera

La [rama examinada](https://github.com/manuelrinconm/svm-forex-aperturas/commit/3d43c2deb9e5d51a6cf543d0d610e7b4cde285d8) descendía directamente de `01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba`. La única diferencia fue la incorporación del encargo C02-R. Se verificaron 36 archivos de una copia dispersa mediante tamaño, identificador Git y SHA-256. El [inventario](EVIDENCIAS/fuentes.json) incluye la documentación C01, las seis unidades de código C02, las tres suites específicas, cuatro flujos y las dependencias locales necesarias.

| Procedencia | Resultado | Interpretación |
|---|---|---|
| Reproducción propia de pruebas existentes | 4/4, 6/6 y 6/6 | 16 pruebas específicas en el código congelado. |
| Controles nuevos sobre la misma revisión | 31 conformes y 19 desviaciones | 50 grupos, repetidos dos veces. Incluyen fallos inducidos, límites numéricos y requisitos futuros. |
| Carga artificial independiente | 1.501.920 filas en cada una de dos ejecuciones | 24 archivos por ejecución. Las 24 huellas coincidieron. |
| GitHub Actions anterior | 160/160 en [67dcd2d](https://github.com/manuelrinconm/svm-forex-aperturas/commit/67dcd2df3bdbad26c046ed9394ab9efdae0b450e) | Registro verificado. La suite general no se ejecutó aquí. |

Se reprodujeron sólo los tres módulos de pruebas inspeccionados. La suite general abarca etapas ajenas a C02, incluidas pruebas predictivas, y su flujo descarga el repositorio completo. El encargo admite una ejecución selectiva. La publicación documental omite CI automática para mantener ese aislamiento. Ningún resultado de otro commit se contabiliza como prueba propia.

No se abrieron cotizaciones ni derivados individuales. Se preservaron los cinco archivos históricos. No se leyó la reserva, no se simuló una estrategia ni se entrenaron modelos. El informe evalúa capacidad técnica y no describe la distribución histórica de las sesiones.

## Índice de la entrega y continuidad

| Documento | Cómo utilizarlo |
|---|---|
| [Dictamen formal](DICTAMEN_TECNICO_CIENTIFICO.pdf) | Lectura integral del alcance, resultados, riesgos y decisiones. |
| [Registro de hallazgos](HALLAZGOS.md) | Ubicación, contraejemplo, impacto, medida correctiva y aceptación. |
| [Matriz T01–T15](MATRIZ_TRAZABILIDAD.md) | Contrato científico, pruebas existentes, referencia independiente y riesgo residual. |
| [Plan de correcciones](PLAN_CORRECCIONES.md) | Secuencia de tareas y evidencias que deben solicitarse al desarrollador. |
| [Continuidad de C03](CONTINUIDAD_C03.md) | Decisiones del propietario y separación de C02, C03 y C04. |
| [Procedimiento de reproducción](EVIDENCIAS/REPRODUCIR.md) | Comandos, entorno, semillas, registros de CI y medición de recursos. |
| [Resultados por control](EVIDENCIAS/controles.csv) · [Resultados completos](EVIDENCIAS/resultados.json) | Enlazan cada desviación con su hallazgo y los valores observados. |
| [Carga artificial](EVIDENCIAS/escala.json) · [Repeticiones](EVIDENCIAS/repeticion.json) | Diferencian tiempos, memoria e identidad de contenido. |
| [SHA256SUMS](SHA256SUMS) | Huellas de todos los archivos de esta versión salvo el propio manifiesto. |

**Para continuar en otro chat**, leer el [encargo original](https://github.com/manuelrinconm/svm-forex-aperturas/blob/3d43c2deb9e5d51a6cf543d0d610e7b4cde285d8/docs/C02_REVISION_INDEPENDIENTE_ASTRA.md), esta decisión, el plan y los ejemplos R01. Mantener la copia de auditoría inmutable y dejar los cambios de producción para una intervención posterior. La rama de trabajo es `research/caracterizacion-sesiones` del repositorio privado `manuelrinconm/svm-forex-aperturas`.

La prioridad sigue siendo la descripción neutral de jornadas y traslapes. P07 permanece aplazada. La identificación de calidad futura, P05.5, P06.4, la ampliación a 2020–2024 y el acceso a la reserva 2025–2026 quedan fuera de esta entrega.
