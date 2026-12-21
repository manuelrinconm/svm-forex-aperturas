# R16.15-C — Acta de preflight y recuperación (2026-12-21)

**Estado: AUTORIZADO, BLOQUEADO por integridad de insumos. Sin ejecución histórica ni dictamen de rendimiento.**

Manuel autorizó explícitamente la ejecución histórica del protocolo COND_SHAPE prerregistrado en 74fb623ddbbfd85d2b8a0d8a9ca751900d013fa6. La autorización permanece vigente para ese protocolo intacto. No equivale a autorización de nuevos modelos, cambios de hashes, uso de 2025–26, adquisición de datos ni ejecución prospectiva.

## Verificación
- Código C SHA-256 `16ed4e81331805b71f3a587955c863d6bcd0cc98dd302c68d69b52921054158a`; pruebas C `032339a4a9e4cb4abaf38809f73b56ca34cf24a0a754bb6fbb6c493527ab5256`; dependencia B `fcbfed552c8a31d8f720f4700b58b478b7354b5bfc42b73e91a9dfb98be802b5`: coinciden con los prerregistrados. Las 12/12 pruebas sintéticas previas no son resultados reales.
- El workspace temporal del replay B ya no estaba disponible al intentar C. Se buscaron archivos por nombre en el workspace actual, Library y árbol Git de la rama; se inspeccionaron los paquetes R16.14-A, R16.12, R14.5, R12.0, R09.1, R09.6 y los archivos de R16.3/4 disponibles. Tres de seis insumos recuperados con identidad byte a byte:

| Ruta relativa | SHA-256 esperado | Estado y fuente |
|---|---|---|
| R16_14_A/resultados/perdidas_pareadas.csv | fe50d14576909c9b198dc6dc552ac8ab2b132687e6a7deb7fc0ff2559754db87 | Coincide, ZIP R16.14-A |
| R09_1_tensores/muestras.csv | c7e4b6c5b273b3e281c5ebfd07406c6c15764b14d418f7c36d5591e69aca70a1 | Coincide, ZIP R09.1 |
| R16_AB/EURUSD_movimientos_A_B_2016_2024.csv | 971a31045f91c7a6fbe30447c47e535a89b112a185c7c607df133f0cb15dace9 | Coincide, CSV Library |
| R12_2/tmp/t.npy | 9dd882f161d57119ec5c7db84a53c0fe9e4dbafa32f5de220980a5f65d1460dd | No localizado |
| R12_2/tmp/b.npy | 1d30a917e3864821963cbbefc346f3666fbc34eb0323abdc1134ed29a9b480dd | No localizado |
| R09_distribucion/resultados/predicciones.csv | a60ecfcb93b1ae9fdaeae552d0968109dbdf6d8efc91036a04c6474a4de15f42 | No localizado |

Se verificaron hashes y nombres, no se evaluaron etiquetas 2025–26. No se inició replay C, no se cambiaron parámetros y no hay métricas de C. La ausencia de cachés es un incidente de reproducibilidad, no un resultado nulo ni prueba de saturación M1. R16.15-B conserva su dictamen NO ADOPTAR.

## Paso siguiente
1. Recuperar los tres archivos faltantes en su versión exacta, incluida búsqueda local del usuario si existe copia. Restaurar los otros tres desde sus fuentes privadas identificadas y verificar los seis hashes y los del código. No cargar datos crudos o matrices privadas a GitHub.
2. Si no hay copias exactas, diseñar un preflight de reconstrucción reproducible limitado a 2016–24 con originales ya disponibles, congelando previamente el procedimiento, verificando paridad de referencias y cohortes. Si los hashes no coinciden, requerir nueva ratificación de un protocolo de recuperación antes de ejecutar C, sin sustituir silenciosamente insumos ni recalibrar sobre 2025–26.
3. Si 6/6 coinciden, ejecutar el protocolo C autorizado sin retoques, con `python -u research/R16_15_C/forma.py --root <raíz-insumos-certificados> --out <directorio-nuevo> --execute`. Validar paridad, invariancia de amplitud, cobertura, 36 contrastes y dictamen de adopción. Guardar checkpoint reproducible privado (con manifiesto) para no depender de un workspace transitorio; no evaluar ni abrir resultados de 2025–26.
4. B1 permanece bloqueado por sus propios gates. No cambiar de par ni de fuente de ticks.
