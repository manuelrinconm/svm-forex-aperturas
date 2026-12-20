# R14.6-C1 — Prueba de ejecución en Ubuntu
20-12-2026. Preparación y prueba de referencia completadas; ejecución en Ubuntu de Manuel completada (ver apéndice). No datos nuevos requeridos.

El script prueba 28 comprobaciones sintéticas (fuente y bitácora) y normaliza el CSV 2016–24 con las excepciones C03 ancladas a sus hashes. Comprueba las huellas normalizadas por año, reconstruye tres aperturas históricas desde M1 y coteja las 122 características con C122 congelado. Cronometra características e inferencia técnica, no usa resultados de las fases, no reentrena ni evalúa rendimiento. No procesa 2025–26. Sólo carga pesos de hash conocido; no carga ni actualiza el estado calentado.

Referencia ejecutada aquí a partir de un CSV concatenado de las fuentes anuales certificadas (no se leyó directamente el CSV del disco de Manuel): 28/28 pruebas sintéticas, 9/9 hashes anuales, 3.367.239 M1, 3 × 122 características coincidentes. Tiempo total normalización 15,129 s; cálculo de contexto 0,846 / 1,041 / 1,047 s; carga + inferencia 0,039–0,040 s; pico RSS del proceso 453,6 MiB. No extrapolar a su hardware. Pruebas en máquina del usuario: ver apéndice. El script debe ejecutarse con PYTHONPATH del adaptador B, modelo A, tensores R09.1 y CSV original. No opera en vivo ni modifica archivos de origen. La certificación de nuevos datos, recepción real, reloj, sellado externo y validación prospectiva siguen pendientes.

## Ejecución en el Ubuntu de Manuel — 20-12-2026

Resultado comunicado por el usuario mediante transcripción completa de terminal: `FIN R14.6-C1 PASS`. No fue una ejecución remota por el asistente.

- 28/28 comprobaciones sintéticas PASS, incluida recuperación, integridad, cronología, emisión y liquidación.
- 9/9 hashes normalizados 2016–2024 PASS, total 3.367.239 velas M1; normalización inicial 224,052 s (3 min 44 s).
- Paridad C122: 3/3 casos PASS (filas 9307, 11699, 11739).

| Fila | Fase | C122 (s) | Carga + inferencia (s) | RSS pico (MiB) |
|---|---|---:|---:|---:|
| 9307 | LD | 2,338 | 0,096 | 449,1 |
| 11699 | NY | 2,974 | 0,097 | 479,2 |
| 11739 | NY | 3,058 | 0,101 | 479,2 |

Dictamen C1: PASS técnico en ambos entornos, sujeto a evidencia de terminal aportada por el usuario; aún no hay prueba de recepción real, latencia extremo a extremo en vivo, ni validación prospectiva. El escaneo inicial histórico no debe confundirse con la latencia de cada predicción. No se reentrenó ni modificó el modelo/estado, ni se evaluaron etiquetas posteriores. Siguiente: R14.6-C, verificar continuidad desde el último estado calentado y fuente nueva, reloj y sellado externo, y ejecutar en sombra sin órdenes ni ajuste de parámetros. El CSV conocido termina el 08-12-2026 01:59 EET; no puede demostrar recepción prospectiva posterior. No declarar rentabilidad ni ventaja predictiva nueva.
