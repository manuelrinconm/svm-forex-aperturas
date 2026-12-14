# Hoja de ruta y permisos de investigación

[Índice](README.md) · [Protocolo cuantitativo](PROTOCOLO_PROPUESTO.md) · [Fuentes](INVENTARIO_EVIDENCIAS.md)

## Primera tarea exacta del equipo de desarrollo

**P06.0 · Especificar y probar el contrato con casos sintéticos.** Después de la autorización documental y técnica, crear `docs/P06_0_PRERREGISTRO.md`, `research/predictiva/p06/contrato.json` y `tests/test_contrato_p06.py`. El contrato debe registrar el estado `propuesto` hasta ratificación. Esta publicación deja esas rutas como propuesta. No se ha programado P06 ni se ha autorizado su ejecución.

1. Fijar las huellas de los tres CSV de P01 y las definiciones V2. Registrar plaza, zona y versión horaria, T, C, horizonte, año, anclas por plaza, precisión e interpolación, ventanas y columnas permitidas. Fuente inmutable y salida nueva.
2. Declarar las tablas separadas `entrada`, `emision`, `resultado` y `evaluacion` con clave única (fecha, plaza, apertura_utc). La primera sólo contiene procedencia, cobertura previa y cuatro columnas. La segunda registra instante, versión, corte de ajuste, probabilidades crudas y ordenadas, historial, desempate y abstención. La tercera guarda d, ambas m y u, Y_inf, Y_sup, estado y madurez. La última une únicamente emisiones selladas.
3. Implementar primero casos sintéticos para d cero, exactitud en a y b, m_inf ≤ b < m_sup, cotas invertidas, huecos, duplicados, medianoche UTC, DST, recepción tardía, ventanas contiguas, cruce entre años y etiquetas aún sin madurar. Usar enteros de décima de pip o racionales para cortes del histórico. No redondear antes de comparar.
4. Probar que modificar etiquetas futuras o invertir retrospectivamente el signo posterior deja entradas y selección idénticas. Verificar memoria de 60, empates, fechas comunes, cobertura cero, selección idéntica, inclusión de abstenciones en Brier y rechazo de datos ajenos al alcance.
5. Registrar presupuesto, tolerancias, márgenes y simulación en un archivo de configuración con hash, revisado antes del primer ajuste. La integración continua de esta etapa sólo ejecutará datos sintéticos y deberá fallar si intenta cargar histórico.

## Qué se puede hacer después y cuándo detenerse

| Etapa | Entregable y decisión | Bloqueo |
|---|---|---|
| P05 cerrado | Mantener resultados negativos, incertidumbre y los dos ZIP íntegros | P05.5 permanece cerrada. No reinterpretar sus criterios |
| P06.0 | Contrato, pruebas sintéticas, prerregistro y revisión de hash | Ratificar objetivo, anclas, presupuesto de revisión, tolerancias, Δ, modelos, potencia y alcance idealizado |
| P06.1 | Regeneración causal de entradas y dos etiquetas en 2016–2019, sólo después de autorización | Deben coincidir anclas, 1.556 pares internos y 211/232 casos inequívocos/posibles. Cero fugas |
| P06.2 | Piloto cronológico P0–P3 sólo en 2018 y 2019, historial previo desde 2016 | Autorización expresa para entrenar. Publicar fallos, coberturas, intersecciones y todos los resultados |
| P06.3 | Viabilidad, nulo, potencia conjunta, precisión Monte Carlo y escenarios de cambio | Detener si no hay soporte, presupuesto comparable, tamaño controlado o potencia. No relajar los criterios |
| P06.4 | Evaluación exploratoria anual 2020–2024 de P06, distinta de P05.5 | Nueva autorización después de aprobar el diseño. Nunca describir este periodo como independiente |
| Confirmación | Protocolo y tamaño fijados con antelación sobre datos realmente nuevos | Autorización adicional, documentación temporal y captura de recepción. La reserva sigue cerrada |

**Prioridad estratégica.** B es la ruta principal. G detiene el uso de MAE como requisito universal y la selección por mejores resultados históricos. A sólo tendría sentido para documentar el rendimiento exploratorio de P05 si el propietario lo pidiera por separado. C queda limitada a una hipótesis futura de concentración. D no se justifica para la pregunta actual. E corresponde a otro horizonte de información. F carece de fundamento mientras la hipótesis directa siga sin probarse.

Antes de ratificar, acordar si el criterio de revisión realmente vale una apertura inequívoca más por cada veinte examinadas. Si no existe una preferencia defendible, publicar perfiles continuos y curvas descriptivas sin declarar un ganador. No elegir el margen que haga viable el ensayo tras observar el resultado.

## Investigación independiente durante la apertura

**Propuesta aplazada.** Comparar el valor de observar los cinco primeros minutos sólo para predecir lo que aún falta. Mantener el pronóstico original en C intacto. Definir C₂ = T + 5 minutos bajo disponibilidad teórica. Si se requiere latencia, fijar antes una versión alternativa con corte y comienzo del objetivo compatibles con recepción acreditada.

| Comparación | Información | Resultado común |
|---|---|---|
| Previa | Datos de [C − 60,C) | V2 recalculado sobre [T + 5,T + 30) |
| Actualizada | Misma historia y [T,T + 5) recibida en C₂ | Mismo tramo nuevo de 25 minutos |

Anclar la magnitud y el retroceso en la primera apertura del tramo restante. Estimar umbrales específicos de 25 minutos con historia previa. No incluir ni los cinco minutos observados ni la dirección final como parte del objetivo futuro. Si se lleva el comienzo a T + 6 para mantener un minuto de margen, ambos métodos deben predecir los mismos 24 minutos.

Como ampliación mínima usar sólo A5 y E5 con las mismas fórmulas de las entradas previas. Su disponibilidad exige barras ya cerradas y recibidas. La hipótesis es que la intensidad y persistencia iniciales añaden información sobre el recorrido restante. Ambas están expuestas al ruido y concentración de cinco minutos. Probarlas como un bloque contra el pronóstico previo para esa misma etiqueta. Nunca declarar mejora comparando el MAE de 25 minutos con el de 30.

Registrar disponibilidad en C y C₂ y resultados en soporte común, sin condicionar la emisión previa a datos futuros. Mantener cobertura y pérdidas por separado si hay huecos. Exigir familia de hipótesis y potencia propias, con fechas emparejadas y un nuevo prerregistro. Ninguna de estas tareas queda habilitada por la presente revisión.

**Punto de continuidad.** Leer primero el índice, comprobar las huellas y revisar la última decisión explícita del propietario. La tarea siguiente sigue siendo P06.0, sin entrenamiento, sin nuevos datos y sin tocar los algoritmos V2 ni las ramas de desarrollo.
