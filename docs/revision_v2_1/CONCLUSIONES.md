# Dictamen científico sobre las aperturas y sesiones del EUR/USD

13 de diciembre de 2026 · [Informe completo en PDF, 27 páginas](Dictamen_final_EURUSD_V2_1.pdf) · [Versión auditada del proyecto](https://github.com/manuelrinconm/svm-forex-aperturas/commit/797ac3c16f4420234a14593d601e2a206be08c16)

**Recomendación de la auditoría.** Se puede cerrar la definición de la calidad observable y avanzar al diseño predictivo. Conviene congelar la medición continua V2 y conservar V2.1 como consulta descriptiva. La capacidad de anticipación sigue sin demostrarse.

## Qué medir

| Objeto | Medición recomendada | Uso |
|---|---|---|
| Apertura | Desplazamiento absoluto en pips y cotas inferior y superior de la forma del recorrido en los primeros 30 minutos de cada plaza | Objetivo principal propuesto |
| Sesión completa | Medianas de las 511 ventanas de 30 minutos posibles en nueve horas | Objetivo secundario separado |
| Episodios excepcionales | Máximo de desplazamiento, hora y retroceso del mismo episodio | Análisis complementario |

Para una apertura, sean `d` el desplazamiento absoluto y `m_inf`, `m_sup` las cotas del retroceso máximo orientado, todos en pips. El vector propuesto es **(d, u_inf, u_sup)**. Si `d > 0`, se calcula `u_inf = d / (d + m_sup)` y `u_sup = d / (d + m_inf)`. Si `d = 0`, ambas formas se fijan en cero y los retrocesos quedan indefinidos. Los extremos reflejan la incertidumbre sobre el orden intravela de máximos y mínimos.

Mostrar siempre las dos cotas de retroceso en pips junto al vector. La dirección se conserva como diagnóstico posterior. Se propone fijar 30 minutos por la pregunta original del proyecto. Queda sin demostrar que sea el horizonte óptimo.

En [V2.1](../CLASIFICACION_ORDINAL_V2_1.md), alta, media y baja representan consenso por terciles. Mixta indica desacuerdo de los ejes e indeterminada indica incertidumbre de clasificación. Evitar convertir los cinco estados en una escala numérica única o en una probabilidad de éxito.

## Qué se verificó

Se analizaron derivados autorizados del EUR/USD BID OHLC M1 de 2016–2024 para Tokio, Londres y Nueva York. La réplica nativa y el cálculo independiente reprodujeron las **83.976 clasificaciones sin discrepancias**. Se comprobaron 6.998 sesiones completas, 21.042.986 ventanas y 48.986 filas de V2. Pasaron las 13 pruebas originales de V2 y V2.1.

Una corrección propuesta al comparar cada evento de referencia consigo mismo cambiaría 14 de 37.332 clasificaciones de 2016–2019. Ninguna corresponde a 30 minutos ni afecta a 2020–2024. La auditoría conserva los resultados publicados y recomienda versionar cualquier ajuste futuro.

## Qué cambia la interpretación

La referencia fija es 2016–2019 por plaza, objeto y horizonte. Los siguientes resultados corresponden a 3.887 eventos de 2020–2024, un periodo explorado previamente.

| Hallazgo a 30 minutos | Resultado |
|---|---:|
| Aperturas altas | 1.062 de 3.887 (27,32 %) |
| Sesiones altas | 727 de 3.887 (18,70 %) |
| Aperturas altas que coinciden con una sesión alta | 272 de 1.062 (25,61 %) |
| Aperturas altas que coinciden con un resto de sesión alto tras excluir los primeros 30 minutos y recalibrar | 246 de 1.062 (23,16 %) |
| Aperturas altas cuyo retroceso absoluto alcanza al menos el percentil 75 de su plaza incluso bajo la comparación conservadora | 148 de 1.062 (13,94 %) |
| Aperturas altas que siguen siendo altas a 60 minutos | 535 de 1.062 (50,38 %) |
| Aperturas que cambian de categoría al sustituir terciles por cuartiles | 1.228 de 3.887 (31,59 %) |

## Antes de entrenar

1. Documentar la zona horaria y el sello del proveedor. La hipótesis actual es `Europe/Helsinki` con sello de inicio. Si cambia la asignación de minutos a las plazas, regenerar los derivados y las referencias.
2. Construir una cohorte específica de aperturas. Registrar la disponibilidad de la historia previa y de los 30 minutos posteriores por separado, sin exigir que se completen las nueve horas.
3. Fijar previamente el instante de predicción y la disponibilidad real de cada vela. El informe propone ventanas de 30, 60 y 120 minutos con corte un minuto antes de la apertura.
4. Validar cronológicamente, agrupar por fecha UTC, purgar intervalos solapados y comparar el error absoluto de cada componente frente a las medianas histórica fija y expansiva. El protocolo y los criterios de aceptación aparecen en las páginas 20–23 y 27 del informe.

Esta revisión no incluyó entrenamiento, simulación de operaciones ni acceso a la reserva 2025–2026. La geometría del BID por sí sola no permite establecer rentabilidad.

## Trazabilidad

- [Medición V2](../CALIFICACION_DESCRIPTIVA_V2.md) · [Validación descriptiva](../VALIDACION_V2_Y_OBJETIVO_CANDIDATO.md) · [Material de revisión](README.md)
- Commit analizado `797ac3c16f4420234a14593d601e2a206be08c16`
- SHA-256 del PDF `0bd648655a3e619fd2abd67342138b04d391e5335caa53bf661aeda80872e033`
- El paquete de réplica y los archivos individuales permanecen fuera del repositorio.
