# Auditoría predictiva P04 · Aperturas EUR/USD

**14 de diciembre de 2026 · Dictamen independiente sobre derivados de 2016–2024.** La investigación pregunta si a T−1 minuto se puede anticipar cuánto se desplazará el EUR/USD BID y cuán ordenado será su recorrido entre T y T+30 en Tokio, Londres y Nueva York. [Leer el dictamen científico completo](DICTAMEN_CIENTIFICO.pdf)

**Decisión.** A condicionada para diseñar la predicción de magnitud. C para reformular la evaluación de forma como información incremental sobre una referencia de actividad. Conservar el vector continuo V2 y utilizar V2.1 como interfaz descriptiva. El valor predictivo fuera de la historia explorada sigue abierto.

**Retomar por P05.0.** Elaborar el registro de reloj y disponibilidad del feed. Documentar zona y política estacional, lado BID, significado del sello y evidencia de que la vela iniciada en T−2 estaba completa y recibida en T−1. Contrastar la pérdida estacional de los lunes de Tokio. [Criterio de paso y responsables](HOJA_DE_RUTA.md)

## Documentos de trabajo

| Entregable | Uso |
|---|---|
| [Dictamen científico en PDF](DICTAMEN_CIENTIFICO.pdf) | Revisión completa, análisis cuantitativo, gráficos y decisión |
| [Conclusiones](CONCLUSIONES.md) | Réplica independiente, hallazgos adicionales y límites |
| [Protocolo predictivo](PROTOCOLO_PREDICTIVO.md) | Objetivos, control temporal, referencias, modelos candidatos, incertidumbre y reglas propuestas |
| [Variables recomendadas](VARIABLES_RECOMENDADAS.md) | Diccionario de los 62 candidatos, cuatro entradas iniciales y extensiones condicionadas |
| [Hoja de ruta](HOJA_DE_RUTA.md) | Actividades desde P05.0, requisitos y autorizaciones |
| [Referencias](REFERENCIAS.md) | 23 fuentes científicas y sus límites de aplicación |
| [Evidencias y reproducción](EVIDENCIAS/README.md) | Script autónomo sobre derivados, CSV agregados, pruebas e inventario de insumos |
| [Huellas de entrega](SHA256SUMS) | SHA-256 de todos los archivos de esta carpeta salvo el propio listado |

## Alcance comprobado y límites

**Verificado.** Se recalcularon 22.011 filas de seis tablas, incluidas las 12.276 asociaciones, 1.860 celdas por quintiles y 54 cruces de P04. Se conciliaron 7.044 eventos, 7.014 objetivos observables, 6.842 elegibles P01, 6.662 de P03A y 6.595 de la muestra común. Pasaron las 41 pruebas descriptivas seleccionadas. La equivalencia de los cuatro CSV principales se comprobó con SHA-256 y objetos Git.

**Exploratorio.** En las 15 combinaciones de plaza y año de 2020–2024, la actividad alta presentó mayor media de desplazamiento y de retroceso superior que la baja. La forma inferior aumentó en ocho. Se calcularon intervalos por bloques de fechas UTC, sensibilidad a composición, dependencia entre plazas y redundancia. Las dos tablas P03 de 1.386 filas tienen esquemas distintos. La réplica de P04 usa las 14 variables de `asociaciones_derivadas.csv`.

**Hipótesis y permisos.** El protocolo propone comparar errores con referencias simples y comprobar la utilidad adicional de la geometría. Sus umbrales están pendientes de ratificación. El reloj, el sello y la disponibilidad del feed continúan pendientes. Esta entrega comprende exclusivamente investigación documental y cálculos descriptivos. Entrenamiento, backtesting, reserva 2025–2026, cambios de algoritmos y fusiones quedan fuera del mandato.

## Procedencia para continuar

- Repositorio privado `manuelrinconm/svm-forex-aperturas`, rama `research/caracterizacion-sesiones`. [Corte auditado 523ee325e1044a806504baf19b2998e593aac632](https://github.com/manuelrinconm/svm-forex-aperturas/commit/523ee325e1044a806504baf19b2998e593aac632)
- [Revisión previa de V2 y V2.1](../revision_v2_1/README.md) · [P01](../FASE_PREDICTIVA_P01.md) · [P02](../FASE_PREDICTIVA_P02.md) · [P03](../FASE_PREDICTIVA_P03.md) · [P04](../FASE_PREDICTIVA_P04.md)
- [Tablas predictivas en el corte](https://github.com/manuelrinconm/svm-forex-aperturas/tree/523ee325e1044a806504baf19b2998e593aac632/research/predictiva) · [Inventario de 57 archivos](EVIDENCIAS/insumos.json) · [Resultado de la réplica](EVIDENCIAS/resultado.json)

Al retomar, verificar las huellas desde esta carpeta con `sha256sum -c SHA256SUMS`. Si la rama avanzó, consultar la versión auditada antes de comparar cifras. Los datos M1 originales y los resultados individuales de la revisión anterior no forman parte de los archivos disponibles para esta auditoría.
