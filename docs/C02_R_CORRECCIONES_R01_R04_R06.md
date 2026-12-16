# C02-R — Correcciones R01, R04, R05 y R06

Continuación de la [auditoría independiente](revision_tecnica_c02/README.md) y su [plan](revision_tecnica_c02/PLAN_CORRECCIONES.md). No se alteran la revisión congelada ni sus evidencias. C03 permanece bloqueada.

## R01 — Regresión y corrección

- [Fallo reproducido](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49699923219), job 153094452164, commit 36735e50a94134f40e6586df462926199b7cd28e. Los tres ejemplos C09/C11 (precisión, cierre fuera de rango, volumen ausente) se aceptaban como C30 completo.
- Commit ea464759c633913a8f5713fca9f96bf8aca0458b: gramática declarada antes de interpretación OHLC; sin búsqueda de segmentaciones por plausibilidad. Cuatro dialectos sintéticos explícitos. Commit 70e9078f1ed9f451f4a5bf8959ef8192f9919c54: adaptación de fixtures.
- [Pruebas R01](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49700063919), job 153094914499, commit ae993879e10b70c3198774009605dd558840476d: 3/3. En C09/C11 se exigen 29 válidos, uno inválido, cero ausentes y ausencia de métricas/episodios de C30. Se preserva cuarentena de duplicados.
- El formato histórico exacto sigue sin certificar. Se exige gramática fija: no se permite deducir si un campo ausente desplazó otros. Si el origen carece de una estructura inequívoca, se deberá detener o conseguir exportación inequívoca. No se modificó el lector heredado ni se revalidaron derivados anteriores.

## R04–R06

- Commit 49d0ce9d389b49fd2bc75f09d370cb51813fd15e: manifiesto con conjunto cerrado de campos, tipos estrictos en booleanos, fechas y hash; lectura física acotada y limpieza de copia propia ante fallo; reloj resuelto internamente con TZif verificado; SHA-256 de bytes efectivamente analizados desde un descriptor y comprobación de estabilidad del archivo.
- Commit 491245e7d183f5f0186052a57e7d9e2e24657d0f: cotejo de revisión contra HEAD y de seis archivos fuente contra sus blobs Git; cierre independiente de todos los escritores, conservación de excepción primaria y limpieza separada de temporal y bloqueo.
- Commit cea79e14027a7f0568c66a7d5d2905ef5d11db2c: fixture de publicación usa revisión Git real.
- Commit b9b8d68e5800231c2d3f4e779582f00e4031eb10: seis nuevas regresiones. Incluyen modificación de copia del mismo tamaño, prefijo artificial de más de 2 MiB con centinela y lectura instrumentada, metadatos extra, ceros numéricos como booleanos, reloj ajeno, revisión ficticia, preservación de archivo preexistente y dos fallos simultáneos de cierre, seguidos de una publicación exitosa.
- Commit 2be0054291391e205ce37078613afa235cd0e411: CI aislada con Python 3.12.16, tzdata 2026.6, NumPy 2.3.5, PyArrow 22.0.0.
- [CI aislada](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49700475280), job 153096289915: 6/6 pruebas originales de integración y 6/6 de custodia, todas aprobadas.
- [CI general](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49700475304), job 153096289470: 169/169 pruebas aprobadas (3,634 s). Demostración heredada artificial exitosa.

## Límites

La verificación del hash del flujo consumido finaliza al agotar el iterador; un consumidor parcial no tiene certificación. La publicación normal consume el flujo y prepara salidas temporales, sin renombrar ante error. R02/R03 deberán reforzar además la completitud y la conciliación de las salidas. El cotejo Git verifica fuentes en disco, no constituye una atestación criptográfica del proceso. La validación sintética no autentica un permiso histórico externo ni acredita un origen real. R05 queda parcialmente resuelto hasta incorporar la autorización independiente, el identificador de configuración y la huella de resultados de R03/C03. R06 no garantiza recuperación ante SIGKILL, apagado o fallo del sistema de archivos; los bloqueos huérfanos requieren inspección controlada antes de retirar restos. No se abrió el histórico, se conserva la reserva y los derivados anteriores.

## Estado y continuidad

R01, R04 y R06 corregidos en el alcance sintético probado, pendientes de cierre independiente; R05 parcialmente corregido y probado. Siguiente tarea exacta: **R02**, conciliar calendario esperado y lotes, verificar cada clave, fecha, intervalo, cobertura, nulidad y episodio, y reproducir D05 y P04 de Astra. Después R03 (relectura, hashes lógicos y anclaje externo del manifiesto), R07–R12 y auditoría de cierre. No habilitar C03 hasta completar las condiciones del [plan](revision_tecnica_c02/CONTINUIDAD_C03.md).
