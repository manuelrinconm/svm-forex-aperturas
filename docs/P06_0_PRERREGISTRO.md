# P06.0 — Prerregistro propuesto (sin autorización de ajuste)

Fuente: [revisión de Astra](revision_predictiva_p05/README.md), [protocolo](revision_predictiva_p05/PROTOCOLO_PROPUESTO.md) y [hoja de ruta](revision_predictiva_p05/HOJA_DE_RUTA.md). El propietario solicitó continuar P06.0; ello permite preparar el contrato y pruebas sintéticas, no autoriza leer nuevos resultados históricos ni entrenar P06. P05.5 sigue cerrada.

## Propuesta de criterio de apertura favorable

Conservar V2 y V2.1 sin modificación. Para el ensayo inicial usar anclas de 2016–2017 reportadas por Astra, sin recalcular ni escoger las más favorables:

| Plaza | d mínimo (pips) | m máximo (pips) | Piso teórico u_inf |
|---|---:|---:|---:|
| Tokio | 5.5 | 4.6 | 55/101 |
| Londres | 10 | 8.5 | 20/37 |
| Nueva York | 113/15 | 7.7 | 226/457 |

El último piso es inferior a 0.5: el criterio es un evento estadístico de amplitud y retroceso absoluto acotado, no una definición universal de trayectoria excelente. En Nueva York el primer desplazamiento observable que supera 113/15 pips es 7.6 pips. No redondear el ancla antes de comparar. Para P06.1 verificar valores exactos y recuentos de Astra desde P01 únicamente tras permiso.

Una trayectoria inequívoca satisface d>=a y m_sup<=b; posible si d>=a y m_inf<=b. La diferencia entre ambas etiquetas identifica ambigüedad OHLC. No imputar datos ausentes. Si se requiere una condición adicional de retroceso relativo m/d <= r, deberá constituir una versión nueva, ratificada antes de consultar resultados o ajustar. Recomiendo preservar la definición inicial de Astra como prueba de viabilidad y evitar escoger r a partir de la muestra ya explorada.

## Contrato, decisión y alcance

[contrato.json](../research/predictiva/p06/contrato.json) contiene fuente, anclas racionales, variables, modelos P0–P3, presupuesto de selección, márgenes e inferencia. Estado propuesto, permisos históricos y de ajuste falsos. Se mantiene 20% aproximado de selección (15–25%, diferencia entre P2/P3 <=2 puntos), 60 emisiones de memoria, mejora de precisión >5 puntos porcentuales y superioridad Brier. Estos son criterios de investigación, no de rentabilidad. Pendiente ratificar valores y plausibilidad de escenarios de potencia, y dimensionar presupuesto de cómputo antes de P06.3. No autoriza nuevos datos ni reserva.

Aclaración técnica propuesta: para G1 y G2, usar la población común puntuable posterior al calentamiento de ambos métodos; la prevalencia G2 se estima en ese mismo universo, evitando comparar una selección que no podía emitir durante las primeras 60 observaciones contra una población con fechas adicionales. Brier utiliza todas las emisiones comunes puntuables, incluido calentamiento y abstención. Reportar además prevalencia sobre todas las emisiones puntuables como descriptiva. Registrar coberturas por separado. Esta aclaración debe ratificarse, no cambia los resultados históricos P05.

## Implementación sintética

Módulo caracterizacion/contrato_p06.py: anclas IANA para calendario piloto, ventana de 60 velas y comprobación opcional de recepción, comparación racional de etiquetas, transformación de cuatro entradas, orden de cotas probabilísticas, cola por método/plaza con desempate SHA256 y sello de emisión, unión después de madurez y separación de soportes para precisión/Brier. No incluye cargador histórico, entrenador, inferencia completa, cálculo de potencia, ni contrato de almacenamiento final. La prueba de ventana opera con marcas sintéticas y no certifica el proveedor.

Pruebas tests/test_contrato_p06.py exclusivamente sintéticas. El flujo específico realiza checkout limitado a código/pruebas/configuración y verifica huella del contrato. Otros workflows existentes del repositorio pueden seguir sus comprobaciones previas; no forman parte de este ensayo. Pendientes de P06.0: esquema persistente completo, pruebas de purga por fecha UTC y madurez de todas las etiquetas de ajuste (no sólo corte agregado), soporte conjunto para los cuatro contrastes y cotas de identificación, presupuesto, simulación e invariancia sobre OHLC original si se autoriza más adelante.

## Puerta
La especificación no queda ratificada por las pruebas. Antes de P06.1 solicitar aprobación del objetivo estadístico, anclas, cuota, tolerancias, margen, modelos y alcance idealizado. P06.2 exige autorización expresa independiente para entrenar. No abrir 2020–2024 para predicciones externas, 2025–2026 ni operar.