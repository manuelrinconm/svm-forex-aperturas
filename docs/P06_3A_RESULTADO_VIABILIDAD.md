# P06.3A — Viabilidad preliminar: resultado y decisión

15 diciembre 2026. [Diseño previo](P06_3A_DISENO_VIABILIDAD.md). [Run 49602900032](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49602900032), job 152750808013, commit 05094b4248fb9cd75b599e14e88e6ac4d0fe2d68: éxito, cuatro pruebas sintéticas aprobadas. Se verificaron hashes de emisiones/evaluaciones y 6.232 sellos, 1.558 eventos emitidos, 1.556 puntuables; las cuatro diferencias reconstruidas coinciden con el resumen interno. Sin nuevos ajustes ni datos.

## Resultado condicional de planificación

120.000 réplicas (20.000 nulo + 10.000 alternativa por cada L), cinco años sintéticos por réplica, umbral marginal .05/3 y escenario hipotético de 10 pp de mejora total en PPV y .0025 de Brier. Frecuencia simulada de superar conjuntamente los cuatro umbrales, sin exigir cuota:

| Bloques | Tokio | Londres | Nueva York |
|---|---:|---:|---:|
| 5 | 40.77% | 45.57% | 30.04% |
| 10 | 42.79% | 43.35% | 28.44% |
| 20 | 51.90% | 35.22% | 22.01% |
| 60 | 65.98% | 70.43% | 29.01% |

Ninguna alcanza 80%, ni siquiera sin cuota. L10 con cuota válida en los cinco años sintéticos: 0.03%, 0.20%, 0.70%, respectivamente. Estos últimos valores son frecuencias condicionales al remuestreo de selecciones ya emitidas y al calentamiento original, **no** estimaciones definitivas del éxito prospectivo del algoritmo de cola. No se reconstruyó selección ni reentrenamiento. Las bandas Wilson cuantifican ruido Monte Carlo, no incertidumbre de representatividad de 2018–19. Un caso alternativo inválido en NY L60 se contó como fallo. No se comprobó error familiar de la simulación completa.

Las cotas máximas algebraicas de mejora PPV, con las selecciones observadas y cualquier etiqueta común compatible con su pertenencia (sin imponer prevalencia), varían de 22.22 a 60 puntos. La coincidencia no impide matemáticamente el margen de 5 pp; no es evidencia de que el efecto exista.

## Diagnóstico de pronósticos P3 (etiqueta inequívoca)
| Plaza | AUC 2018 | AUC 2019 | Probabilidad media 2019 | Frecuencia real 2019 |
|---|---:|---:|---:|---:|
| Tokio | .496 | .642 | 16.90% | 7.69% |
| Londres | .568 | .529 | 17.25% | 10.04% |
| Nueva York | .561 | .470 | 16.55% | 12.36% |

La ordenación es débil/inestable y el modelo sobreestima la frecuencia en 2019 en las tres plazas. En Nueva York, la selección de 2018 presenta 26.19% de eventos frente a 18.30% previsto, y en 2019 9.80% frente a 19.99% previsto. La calibración es descriptiva, sin bandas simultáneas, no se certifica equivalencia ni se recalibra.

## Decisión y límites
No abrir P06.4, P05.5 ni reserva. La aproximación preliminar no justifica invertir de inmediato en la costosa simulación anidada completa (que requeriría generador coherente, reajustes, nulos parciales y control de error familiar). Clasificar potencia definitiva como desconocida. No concluir que cuatro variables son insuficientes en todos los modelos; sólo que esta especificación no ha demostrado ventaja robusta. Recomendar una revisión de viabilidad que priorice una hipótesis incremental causal y parsimoniosa (por ejemplo concentración J30, ya propuesta por Astra, requiere barras originales y permiso) o la actualización separada durante apertura; no autorizar ninguna automáticamente. Conservar un diseño previo a nuevos análisis, y discutir coste de ampliar fuente frente a utilidad científica. No buscar umbrales o indicadores para aprobar P06 retrospectivamente. No backtesting ni operaciones.

## Evidencia
[Resumen permanente](../research/predictiva/p06/viabilidad_condicional_resumen.json), commit dfdd2283e3e6c7f4917bdc760c12ad5969069bf0, recuperado del registro del job. [Artefacto 16909262776](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49602900032/artifacts/16909262776), 8.261 bytes, digest ZIP informado por GitHub 1a3f7283ca824ac71a53b673d4cbd8050783a867125e7298f06604a6162f99c2, vence 14 enero 2027. Contiene diagnóstico completo P0–P3 y ambos extremos; no se descargó ni comprobó independientemente su huella. El resumen permanente conserva planificación completa y detalle P3. Reproducción desde artefacto P06.2 congelado y código versionado. La decisión de usar remuestreo condicional y umbral conservador se documentó antes de simular. Reloj y recepción efectiva siguen pendientes.