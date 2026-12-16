# C02-R2 — Encargo de cierre independiente para Astra

Repositorio privado: https://github.com/manuelrinconm/svm-forex-aperturas
Rama: research/caracterizacion-sesiones
Revisión exacta del código y ensayo de escala: [35e6c40bbdac04ecfc6aca02e093c0893d6fe46d](https://github.com/manuelrinconm/svm-forex-aperturas/commit/35e6c40bbdac04ecfc6aca02e093c0893d6fe46d). Verificar que las fuentes de producción de la rama no hayan cambiado. Auditar esta revisión; no confundir con la revisión original 01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba.

## Mandato

Actúa como auditor científico y técnico independiente. Reevalúa los 12 hallazgos de tu auditoría anterior, contrasta código corregido con C01 y reproduce los controles adaptados. Busca fallos nuevos. No declares que un hallazgo está cerrado sólo por el éxito de CI. No repitas investigación general ni accedas a datos reales. Mantén C03 bloqueada hasta el dictamen y los permisos del propietario.

## Lectura obligatoria

- [Auditoría original](revision_tecnica_c02/README.md), [hallazgos](revision_tecnica_c02/HALLAZGOS.md), [plan](revision_tecnica_c02/PLAN_CORRECCIONES.md), [continuidad](revision_tecnica_c02/CONTINUIDAD_C03.md), [auditar.py](revision_tecnica_c02/EVIDENCIAS/auditar.py), [escala original](revision_tecnica_c02/EVIDENCIAS/escala.py).
- [Correcciones R01/R04–R06](C02_R_CORRECCIONES_R01_R04_R06.md), [R02/R03/R05](C02_R_CORRECCIONES_R02_R03.md), [R07–R12](C02_R_CORRECCIONES_R07_R12.md).
- [Diseño C01](caracterizacion_integral_c01/README.md), esquema, diccionario y plan de pruebas.
- Los seis módulos calendario_c02, medicion_c02, lector_c023, integracion_c023, publicacion_c023 y estadistica_c023 en caracterizacion/; todas las pruebas C02 y nuevas regresiones en tests/.
- [CI aislada 35 pruebas](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49701824180) y [general 179](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49701824320), commit eb0d233332818e357814b3c0f32b6353b512cefd.
- [Ensayo escala v3](revision_tecnica_c02_cierre/EVIDENCIAS/escala_v3.py), [ejecución remota](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49702180221). Verificar conclusión y ambos logs; si no han terminado o fallaron, no atribuir resultados. Revisar el informe de escala v3 si existe. El generador de entrada original conserva SHA-256 d528b484b6f54f868ad3835e8ee4c5929f9d84f144c2558c8ae6d92b05752781, 81.103.718 bytes. Se añadió el dialecto CSV_PUNTO_VOL_ENTERO al manifiesto, no a los bytes de datos.

## Controles

1. Reproducir 16 pruebas originales adaptadas y las 19 nuevas: 35 específicas, entorno Python 3.12.16, NumPy 2.3.5, PyArrow 22.0.0, tzdata 2026.6. La función de publicación exige Git HEAD efectivo y fuentes idénticas a blobs; usar checkout Git disperso de revisión fija, no una copia sin .git. No descargar research ni archivos de datos de mercado.
2. Adaptar los 50 controles originales al nuevo contrato, manteniendo identificación de cada uno. Un rechazo esperado debe ser éxito. No alterar evidencias originales; conservar resultados anteriores y nuevos lado a lado. Si un control no es aplicable, explicar por qué y qué lo reemplaza. Añadir contraejemplos nuevos.
3. R01: gramática declarada, no reinterpretar precio como volumen, tres contraejemplos C09/C11; validar otros dialectos, cuarentena y ambigüedad residual si se desconoce formato real.
4. R02/R03: pérdida de fecha, duplicados, cobertura, claves, nulos, episodios, orden, alteración de valores y conteos, relectura antes de publicación, identidad y recibo externo; independencia de la custodia del recibo y limitaciones de concurrencia/energía. Verificar D05/P04/P05/P06.
5. R04–R06: alcance, hash de copia consumida, reloj fijado, revisión, manifiesto estricto, errores simultáneos de cierre y limpieza. Diferenciar verificación sintética de autorización real externa.
6. R07: fronteras, primer cuerpo y reconciliación de delta/V/Q, sin duplicar pesos ni sumar rangos. Probar fases incompletas y saltos negativos, positivos, cero.
7. R08/R09: dominio exacto, máscaras por causa, índices de remuestreo y huellas E06; vistas emparejadas y denominadores de C04 todavía no materializados.
8. R10/R11: estabilidad de logaritmos y cuantiles, extremos y no finitos.
9. R12: reproducibilidad en entorno aislado, dependencias, límites de versiones fijadas.
10. Repetir escala 1.501.920 filas artificiales, con revisión Git y gramática declarada. Comparar SHA de entrada, conteos, 28 archivos (siete tablas y cuatro años), 8.344 fronteras por escenario acumuladas, hashes lógicos y binarios entre réplicas, tiempos, RAM y limpieza. No comparar tiempo de máquinas distintas como aceleración demostrada.
11. Dictaminar por R01–R12: cerrado, parcial/diferido o abierto; indicar evidencia, impacto, corrección y condición de aceptación. Hallazgo nuevo crítico/alto o defecto de integridad bloquea C03. R05 permiso externo, reloj provisional, gramática histórica y prefijo segregado certificado siguen siendo requisitos de entrada C03; no inventar evidencia. R09 productos de C04 siguen diferidos.

## Publicación obligatoria

Publicar en una carpeta NUEVA, docs/revision_tecnica_c02_cierre_astra/ (si existe, nueva versión). No modificar código productivo ni documentación congelada. Entregar README.md, DICTAMEN_CIERRE.pdf, MATRIZ_CIERRE_R01_R12.md, HALLAZGOS_NUEVOS.md, CONTINUIDAD_C03.md, EVIDENCIAS/ con scripts, logs, resultados, versiones, semillas y SHA256SUMS. Verificar publicación remota. Si PDF no es posible, informe Markdown íntegro y declarar bloqueo.

No otorgar permiso histórico en nombre del propietario ni habilitar CLI real. No abrir archivo mixto, cotizaciones, derivados individuales ni reserva 2025–2026. No entrenar, calificar, predecir, hacer backtesting ni operar. Emitir dictamen APTO TÉCNICAMENTE CON CONDICIONES, REQUIERE CORRECCIONES ANTES DE C03 o NO APTO; explicar límites y primera tarea exacta. Cualquier decisión favorable es técnica y no constituye autorización de datos reales.
