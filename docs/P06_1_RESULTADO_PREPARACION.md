# P06.1 — Preparación histórica completada

15 diciembre 2026. Autorización: [ratificación](P06_0_RATIFICACION_P061.md). Ejecución [49600266240](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49600266240), commit c7728e200a646b046d1fec5883c689081cc69f48, job 152741318929, éxito. Cuatro pruebas específicas aprobadas; se mantienen las 14 pruebas sintéticas de P06.0. Fuente P01 fijada, tres SHA-256 verificados. Se interpretaron únicamente las primeras 3.129 filas por CSV correspondientes a 2016–2019, con comparación exacta de agenda y claves.

## Resultado verificado

| Conjunto | Pares completos |
|---|---:|
| Anclaje 2016–2017 | 1.558 |
| Piloto 2018–2019 | 1.556 |
| Total | 3.114 |

Agenda 3.129. En el piloto: 1.566 eventos de agenda, 1.558 emisiones teóricas y 1.556 pares. Entre los pares, 211 favorables inequívocos, 21 ambiguos (232 posibles incluyendo los inequívocos) y 1.324 descartados por la definición del evento. Coinciden exactamente los recuentos de Astra y las tres anclas racionales. Los umbrales no se modificaron.

| Plaza | Pares piloto | Inequívocos | Ambiguos | Descartados |
|---|---:|---:|---:|---:|
| Tokio | 520 | 62 | 3 | 455 |
| Londres | 518 | 72 | 11 | 435 |
| Nueva York | 518 | 77 | 7 | 434 |

Se verificó consistencia de d, m y u de V2 y se separaron agenda.csv, entrada.csv y resultado.csv. La salida mantiene ausencia posterior como nulo; la entrada no utiliza etiquetas ni cobertura posterior.

## Evidencia y reproducción
[Resumen y huellas](../research/predictiva/p06/preparacion_resumen.json), commit 3393cf31c5e918c51fb2311d6388261bc50f1498. [Artefacto 16907329279](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49600266240/artifacts/16907329279), 233.775 bytes, SHA-256 del ZIP informado por GitHub f568689f1fc175d2eafcf0631772a308f4ffb0287a408afdb576426efa434cbd, vence 14 enero 2027. Archivos regenerables desde fuente y código versionados. No se descargó ni recalculó independientemente la huella del ZIP en este paso; las huellas de los tres CSV provienen del registro del job.

```bash
python -m caracterizacion.preparar_p061 --source research/predictiva/p01 --config research/predictiva/p06/contrato.json --authorization research/predictiva/p06/autorizacion_p061.json --out outputs/p061
```

## Puerta siguiente
P06.1 superó la comprobación de recuentos. P06.2 sigue pendiente de autorización expresa para entrenar P0–P3 exclusivamente en el piloto interno, con ajustes cronológicos y cuatro entradas ya fijadas. Verificar antes del ajuste las máscaras y soporte (incluidos estratos de lunes), manifiesto, purga y madurez; guardar predicciones selladas y fallos. No se ejecutó entrenamiento ni potencia. Pendiente acreditar recepción y reloj real, registrar entorno temporal completo y verificar causalidad desde OHLC original con permiso. No se evaluaron 2020–2024 (sólo se verificaron hashes de los archivos P01 completos) ni se accedió a reserva 2025–2026. No backtesting. P05.5 y P06.4 cerradas. No se alteraron V2/V2.1.
