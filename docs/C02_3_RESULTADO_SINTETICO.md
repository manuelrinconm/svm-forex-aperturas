# C02.3 — Integración sintética y continuidad

**Estado: implementación inicial verificada con pruebas sintéticas. Cierre científico pendiente de revisión independiente. C03 bloqueada.** Continuación de [C02.1–C02.2](C02_1_2_RESULTADO_SINTETICO.md) y del [plan C01](caracterizacion_integral_c01/PLAN_PRUEBAS.md).

## Código publicado

| Componente | Commit | Alcance |
|---|---|---|
| [lector_c023.py](../caracterizacion/lector_c023.py) | b05cad8db87d31a024efe6299b7d92f3d769a47e | Validación previa del manifiesto, copia binaria sin búfer con límite B, hash y registro final; reloj Helsinki provisional, consolidación por minuto. |
| [integracion_c023.py](../caracterizacion/integracion_c023.py) | c6e735a54c0e2631a3459e6b3ae756497e332b37 | Agenda por día, BASE y LD16, claves físicas únicas, cobertura estricta, métricas únicamente completas, episodios e incidencias. |
| [publicacion_c023.py](../caracterizacion/publicacion_c023.py) | 24ce0810af5c1e9ab638ebea810eb73e6860bc8e | Seis tablas Parquet tipadas, lotes por día y partición por año, directorio temporal y bloqueo de escritores cooperantes, manifiesto e inventario SHA-256. |
| [estadistica_c023.py](../caracterizacion/estadistica_c023.py) | c48e1f9dc0140e76565b73f288df3eefd98c2aa6 | Cuantil tipo 7, extracción de una función por fecha sin alias repetido e índices de bloques compartidos y reproducibles. |

## Evidencia
- [Pruebas T09–T14](../tests/test_integracion_c023.py), commit 225bb631ecdfa2b0b5949af04d1a6bf3b0b723c3.
- [CI aislada 49690392598](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49690392598), job 153062316115, commit 80d9d699d17a782394fbc4d1bb0dea0c53228971: 6/6 pruebas aprobadas en 0,395 s, sin directorio research en el checkout.
- [CI general 49690397790](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49690397790), job 153062334102, commit 67dcd2df3bdbad26c046ed9394ab9efdae0b450e: 160/160 pruebas aprobadas en 5,192 s y demostración heredada artificial exitosa. Se añadió PyArrow 22.0.0 al flujo CI general, manteniendo tzdata 2026.6 y NumPy 2.3.5. No se modificaron los algoritmos heredados.

| Control | Evidencia sintética |
|---|---|
| T09 | Centinela después de B, instrumentación de read, hash erróneo, truncamiento, corte sin salto de línea y manifiesto inválido sin abrir origen. |
| T10 | Frontera UTC 2019/2020, 01:59 y 02:00 locales; segunda fila detrás del corte, no leída. |
| T11 | Repetición idéntica, conflicto en ambos órdenes, precio inválido, precisión excesiva, incoherencia OHLC, sello inválido, desorden y hora local no unívoca. |
| T12 | Hueco en minuto 31 conserva C30; ausencia compartida afecta ventanas correspondientes; conflicto físico único; alias BASE/LD16; día sin barras y fin de semana. |
| T13 | Escritura y lectura de Parquet, enteros y nulos, igualdad de manifiestos y hashes al repetir, rechazo de sobrescritura, excepción durante escritura, detección de corrupción. |
| T14 | Cuantiles n=0,1,2 y empates; repetición de índices de bloques, máscaras y plazas ligadas a la misma fecha; rechazo de duplicación por alias. |

## Limitaciones y decisiones de implementación

El lector admite la cabecera EET de seis campos y decimales normales o la segmentación legacy de comas decimales no citadas (dominio EUR/USD 0,5–2 para los componentes fraccionarios). Las interpretaciones ambiguas se invalidan, no se adivinan. Se requiere contraste del formato con el custodio antes del piloto. El archivo de prueba es inventado; los resultados no certifican todavía el proveedor real ni la integridad de la cobertura histórica. La autorización sintética es una condición de aplicación, no una barrera contra un usuario que falsifique deliberadamente el manifiesto. No hay CLI habilitada para C03. La prueba de atomicidad verifica fallo de proceso Python y escritores cooperantes, no resistencia a pérdida de energía o actores que no respeten el bloqueo. Los nulos de métricas se almacenan como NULL más mapa JSON de motivos. La publicación de resumen CSV, distribuciones y las 6.000 réplicas completas quedan para C04; aquí sólo se validan los componentes estadísticos básicos. No se ha medido rendimiento sobre millones de filas, ni reproducido aún la paridad histórica C30/540; revisión independiente y prueba integral del piloto pendientes. La prueba actual de lectura física instrumentada usa archivo pequeño, no un ensayo de estrés de múltiples bloques.

## Próximo paso obligatorio

1. Revisar independientemente la implementación C02.3, incluyendo seguridad del lector, consistencia de esquemas, límites de alcance, alias y cobertura; corregir hallazgos antes de C03.
2. Obtener autorización explícita para C03 y ratificar Europe/Helsinki y sello inicio como hipótesis provisionales. No confundir con certificación del proveedor.
3. El custodio debe aportar prefijo segregado o manifiesto certificado de bytes y SHA-256 para el piloto 2016–2019, con UTC exclusivo 2020-01-01T00:00Z. No usar como piloto el prefijo de 198.495.104 bytes de 2016–2024. No buscar límite leyendo filas fuera de autorización.
4. Sólo entonces habilitar ejecución C03 y contrastar con C30 y 540 del legado sobre claves comunes autorizadas. C04 requiere permiso de publicación de derivados y otra autorización antes de ampliar 2020–2024.

No se abrieron cotizaciones originales, ni se ejecutó C03, ni se modificaron los cinco derivados de 6.998 sesiones. Reserva 2025–2026 cerrada. No se han calificado sesiones ni realizado predicción, entrenamiento real, backtesting u operaciones.
