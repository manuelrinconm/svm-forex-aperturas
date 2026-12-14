# Hoja de ruta para desarrollo

## P05.0 · Certificar la línea temporal

**Esta es la primera actividad pendiente.** Responsable propuesto, ingeniería de datos con revisión científica. Abrir un registro de evidencia del reloj y de la disponibilidad de cada vela. Empezar por la documentación ya custodiada del exportador, el identificador de la fuente BID y las trazas autorizadas. La revisión entrega un diseño. Toda lectura adicional del histórico original o adquisición se tramita por separado.

1. Identificar proveedor, versión de exportación, zona de la serie, política de horario estacional, semántica del sello, lado, precisión, ajustes y hora de recepción. Adjuntar documento verificable y su huella. Conservar como hipótesis provisional Europe/Helsinki y comienzo de vela.
2. Definir una tabla con sello original, offset, apertura UTC, final UTC, hora de publicación, hora de recepción por el proceso, fuente de evidencia y resolución. Marcar explícitamente lo que el archivo agregado no permite observar.
3. Contrastar al menos ambas estaciones, transiciones de Estados Unidos y Europa, semanas de divergencia, cambio de fecha en Tokio y reapertura dominical. Verificar en particular el minuto T−121 de los 161 lunes con 119 velas. Identificar el minuto ausente por evidencia directa.
4. Demostrar que la última vela iniciada en T−2 se conoce completa en T−1. Si llega tarde, conservar el hecho. Proponer un contrato alternativo de latencia para ratificación antes de reconstruir características. Una hora de cierre teórica no acredita recepción.
5. Registrar una decisión firmada sobre el reloj y la disponibilidad. Si cambia la asignación, versionar y regenerar los derivados afectados desde el origen autorizado, preservar el corte actual y conciliar cambios por evento antes de avanzar.

**Criterio de paso.** Zona, sello y lado sustentados, cero conflictos horarios sin resolver en el conjunto de control y evidencia de disponibilidad para la convención elegida. Si la fuente carece de latencias históricas, consignar la limitación y solicitar una decisión sobre un estudio idealizado o recogida prospectiva separada. Esta última requeriría permiso nuevo.

## P05.1 a P05.3 · Preparar un ensayo auditable

**P05.1 · Cohortes y trazabilidad.** Ingeniería de datos debe generar un diccionario de claves y máscaras por horizonte de 30, 60, 120 y 121 velas, separando agenda, disponibilidad previa, emisión y observabilidad posterior. Congelar una lista positiva de columnas admitidas en X. Excluir objetivos, dirección posterior, clasificación V2.1, cobertura posterior y elegibilidad retrospectiva de P01.

Comparar los recuentos con esta auditoría si el reloj se confirma. La muestra de 60 minutos con objetivo tiene 7.013 eventos. La de 30 tiene 7.014. La de 120 tiene 6.842. Para la matriz reducida usar sólo disponibilidad del horizonte requerido, sin heredar el filtro de los 62 predictores. Separar ceros previos, F11 indefinida, calentamiento y pérdida de barras. Documentar cualquier nuevo denominador. Criterio de paso, trazabilidad de todas las exclusiones y cero uniones ambiguas.

**P05.2 · Diseñar los pliegues sin entrenar.** Preparar el calendario de fechas UTC, límites de intervalos, purga, máscaras, orden de actualización, explicaciones de exclusión y pruebas unitarias con eventos fabricados. Verificar que cambiar cualquier dato posterior al corte deja intactas las entradas. Las estadísticas móviles sólo incorporan observaciones anteriores disponibles. Para cada corte exigir cero índices compartidos indebidamente, cero aprendizaje de transformaciones en prueba y cero accesos al periodo reservado.

**P05.3 · Prerregistro y decisión humana.** El equipo científico debe acordar el estimando, las cuatro variables, los controles B0–B3, los dos candidatos, las pérdidas, los márgenes, el plan para estimar potencia, el tratamiento de fallos y las 42 comparaciones. Registrar el plan y sus huellas antes del ajuste. La propuesta de esta auditoría requiere ratificación. El historial de exploraciones entre 2016 y 2024 debe acompañarla.

**Salida.** Entregar al propietario una matriz de requisitos verificados, pendientes y rechazados con sus evidencias. Solicitar autorización específica para entrenar sólo si los controles anteriores se satisfacen. Esta documentación no cambia los permisos del proyecto.

## P05.4 en adelante · Decisiones condicionadas

**P05.4 · Tras autorización de entrenamiento.** Implementar las medianas y el control por actividad antes de los candidatos. Congelar predicciones por pliegue y por versión, con hora de emisión, información disponible, errores de soporte y huellas de los parámetros. Verificar las pérdidas en ejemplos pequeños con solución manual. Calcular potencia con validación interna y documentar cualquier insuficiencia antes de abrir el bloque externo del procedimiento.

**P05.5 · Comparación retrospectiva autorizada.** Ejecutar los pliegues anuales en orden. Conservar errores emparejados por fecha, plaza y objetivo. Informar las referencias completas, los bloques de incertidumbre, la multiplicidad, las sensibilidades, las tasas de cobertura y los años adversos. Si sólo mejora d, limitar la conclusión a escala. Si falla la forma con precisión insuficiente, declarar incertidumbre. Si la magnitud tampoco supera B2 y B3, revisar la justificación de añadir complejidad.

**P06 · Confirmación por decidir.** Definir una futura cohorte temporal genuinamente independiente, con versión inmutable, tamaño elegido por potencia y una sola lectura final autorizada. Mantener la reserva 2025–2026 cerrada hasta una decisión expresa distinta. Una alternativa prospectiva exige su propio calendario y autorización. Cualquier cambio después de ver la prueba crea una versión exploratoria nueva.

**Límite de alcance.** La evaluación termina con calidad de pronóstico. Negociación, costes, posiciones, simulaciones, rentabilidad y despliegue pertenecen a decisiones y experimentos posteriores. El protocolo de esta carpeta queda propuesto para revisión. Los programas vigentes conservan sus versiones.

**Dictamen científico final.** La asociación con el tamaño del movimiento justifica diseñar una prueba de magnitud (A condicionada). La utilidad adicional de la geometría sigue abierta y requiere reformular la pregunta (C). Se conservan V2 y V2.1. La evidencia disponible todavía no demuestra ventaja predictiva para nuevas aperturas.

**Para retomar desde otra sesión.** Consultar el [índice](README.md), comprobar el commit del corte y las huellas, leer las [conclusiones](CONCLUSIONES.md) y el [protocolo](PROTOCOLO_PREDICTIVO.md), revisar la lista de variables y comenzar por P05.0. Si la rama avanza, comparar sus cambios con el corte auditado antes de reutilizar estos recuentos.
