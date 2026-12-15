# P06.2 — Resultado del piloto probabilístico interno

15 diciembre 2026. [Autorización](P06_2_AUTORIZACION_PILOTO.md). [Run 49601628680](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49601628680), job 152746231276, commit 4935eaeade86042f0a83dba238422630d753e47b: éxito. Las 18 pruebas previas (14 de contrato y 4 del piloto) pasaron. Hashes de los tres CSV P06.1 contrastados con constantes congeladas. Sin acceso a P01 en este job. 12 plaza-años 2016–2019 cumplen soporte previo; mínimo estrato lunes Tokio 18/19. Sin purgas adicionales; etiquetas ausentes excluidas del ajuste.

48 ajustes (24 regresiones logísticas y 24 referencias de frecuencia), cero fallos, 6.232 emisiones método-evento correspondientes a 1.558 aperturas con entrada, 1.556 puntuables. No son observaciones independientes. Entrenamiento expansivo y selección causal de las últimas 60 emisiones; sin selección de hiperparámetros. 2 emisiones sin etiqueta, no imputadas.

## Comparación descriptiva interna

Promedios de dos años con igual peso. Precisión se refiere al evento inequívoco V2 bajo anclas congeladas y soporte común después de calentamiento.

| Plaza | Frecuencia base | PPV P2 | PPV P3 | P3–P2 (pp) | P3–base (pp) | Brier P2–P3 | Brier P0–P3 | Cuota comparable |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Tokio | 12.10% | 9.16% | 12.50% | +3.34 | +0.40 | -0.000374 | +0.000321 | No |
| Londres | 14.06% | 13.54% | 14.92% | +1.38 | +0.86 | -0.000134 | +0.000079 | Sí |
| Nueva York | 14.97% | 12.91% | 18.00% | +5.09 | +3.03 | +0.000190 | -0.001472 | Sí |

En Nueva York 2018 P3 identificó 11/42 favorables (26.19%) frente a 6/42 de P2 (14.29%); en 2019 P3 5/51 (9.80%) frente a 6/52 (11.54%). No hay estabilidad anual. Tokio incumple tolerancia de diferencia de cuota en 2018 y mínimo 15% en 2019. Ninguna plaza supera simultáneamente las cuatro condiciones descriptivas exigidas y comparabilidad. P3 seleccionó 269 aperturas puntuables, 40 favorables (14.87% agregado descriptivo); P2 274, 33 (12.04%). No comparar agregados como prueba ajustada. Los datos no prueban ausencia de toda señal.

## Evidencia
[Resumen anual, límites de identificación, cuotas, recuentos y hashes](../research/predictiva/p06/piloto_resumen.json), commit 83e7feb454be00528b8d3f37fc5e745fb08cd9d8. [Artefacto 16910275328](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49601628680/artifacts/16910275328) contiene ajustes, emisiones selladas, evaluaciones y resumen; tamaño 1.145.425 bytes; digest ZIP informado por GitHub fb5a86822cfcbbfc5dde1b23c2876d945d4e22356a60d608a12a2f64b5360e1c; vence 14 enero 2027. Huellas de salidas recuperadas del log, no se descargó y revalidó el ZIP independientemente. Reproducir desde los tres CSV P06.1 congelados y requirements-ml.txt.

## Decisión
No abrir P06.4 ni reserva. Evaluar viabilidad P06.3 y presupuesto antes de cualquier nuevo cálculo de potencia; autorización separada. El incumplimiento de cuota y los efectos internos débiles deben informarse, no corregirse eligiendo umbrales ex post. Pendiente auditoría de calibración completa (pérdida logarítmica, AP, AUC, grupos de selección, Brier bruto de cota superior), estratos de rendimiento y simulación completa; P06.2 aporta resultados primarios descriptivos, no certificación estadística. El almacén se implementó como JSON para evidencias de este piloto, con claves y sellos, no el CSV operativo definitivo. Los parámetros numéricos L-BFGS-B se registraron previamente. Reloj y recepción siguen hipotéticos. Sin operaciones ni backtesting.