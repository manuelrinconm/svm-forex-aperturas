# P05 · ¿Podemos anticipar aperturas amplias y ordenadas?

**EUR/USD BID M1 · Tokio, Londres y Nueva York · 14 de diciembre de 2026**  
[Dictamen científico completo en PDF](DICTAMEN_CIENTIFICO.pdf) · [Conclusiones y tablas](CONCLUSIONES.md) · [Siguiente tarea](HOJA_DE_RUTA.md)

**Dictamen B. Reformular el objetivo predictivo.** El piloto P05 es reproducible. Su objetivo de mediana no resuelve la selección de un subconjunto. La evidencia interna tampoco demuestra que ordenar por magnitud baste. P05.5 permanece bloqueada. P06 es un diseño nuevo pendiente de autorización. Mantener V2 y V2.1 intactos.

## Resultado que cambia la decisión

En las 1.556 aperturas internas puntuables de 2018–2019 hubo 358 desplazamientos amplios. Al exigir también retroceso acotado, 211 aperturas cumplieron inequívocamente y otras 21 quedaron ambiguas. En el quinto de mayor magnitud prevista por M1, el cambio medio anual de la frecuencia inequívoca frente a todas fue de −1,35 puntos en Tokio, −3,32 en Londres y −3,28 en Nueva York. Las bandas descriptivas incluyeron cero. Es una comparación posterior al piloto.

La propuesta es estimar dos probabilidades anidadas y medir la precisión al seleccionar, la cobertura, la calibración y la estabilidad. Comparar P3 con A30, R, E30 y X30 frente a P2 con A30 y R. Misma agenda y tres plazas. No se requieren nuevas fuentes para el ensayo idealizado. El reloj y la recepción efectiva siguen pendientes. Los resultados no establecen ventaja predictiva ni utilidad económica.

## Guía de consulta

| Pregunta | Documento |
|---|---|
| ¿Cuál es el dictamen integral? | [DICTAMEN_CIENTIFICO.pdf](DICTAMEN_CIENTIFICO.pdf) |
| ¿Qué se comprobó y qué falló? | [CONCLUSIONES.md](CONCLUSIONES.md) |
| ¿Qué se quiere anticipar y cuándo se detendría el estudio? | [PROTOCOLO_PROPUESTO.md](PROTOCOLO_PROPUESTO.md) |
| ¿Qué se puede observar al corte y con qué modelos? | [VARIABLES_Y_DATOS.md](VARIABLES_Y_DATOS.md) |
| ¿Qué debe hacer el equipo y con qué permisos? | [HOJA_DE_RUTA.md](HOJA_DE_RUTA.md) |
| ¿Qué respalda cada decisión y con qué límites? | [REFERENCIAS.md](REFERENCIAS.md) |
| ¿Qué conservar, consolidar o archivar y cómo reproducir? | [INVENTARIO_EVIDENCIAS.md](INVENTARIO_EVIDENCIAS.md) |
| ¿Dónde están los ZIP originales, código, CSV y JSON? | [EVIDENCIAS](EVIDENCIAS/) · [Huellas](SHA256SUMS) |

## Continuidad sin conversaciones previas

1. Leer el [protocolo P05 original](../P05_3_PRERREGISTRO_PILOTO.md) y las conclusiones de esta revisión. El antecedente de [P04](../revision_predictiva_p04/README.md) sigue documentando la selección inicial. El [resultado de bloques](../P05_4B_RESULTADO_POTENCIA_BLOQUES.md) completa al [piloto interno](../P05_4_RESULTADO_PILOTO_INTERNO.md).
2. Comprobar `sha256sum -c SHA256SUMS` desde esta carpeta. Para regenerar los análisis seguir el inventario. Los dos ZIP provienen de las ejecuciones originales y se conservan en esta rama privada.
3. Siguiente paso tras ratificación, **P06.0**. Especificar el contrato y las pruebas sintéticas. El quinto de revisión, el margen de cinco puntos, las tolerancias y la penalización propuesta requieren aprobación antes de cualquier ajuste. Ningún permiso de P05 se amplía automáticamente.
4. Mantener cerrados los errores de 2020–2024, la reserva 2025–2026 y toda evaluación de operaciones. Los años 2020–2024 ya se exploraron descriptivamente. La disponibilidad al cierre es hipotética. Consultar la [ratificación temporal](../P05_0_RATIFICACION_RETROSPECTIVA.md).

Corte científico [f30719e](https://github.com/manuelrinconm/svm-forex-aperturas/commit/f30719ed9b703bbb4b974d0aade4bc4f5d962d87) · [Guía al inicio de la revisión](https://github.com/manuelrinconm/svm-forex-aperturas/blob/5037d6462061f2b8a3b91565e7774445b9927d11/docs/P05_HANDOFF_ASTRA.md) · [Guía vigente](../P05_HANDOFF_ASTRA.md).
