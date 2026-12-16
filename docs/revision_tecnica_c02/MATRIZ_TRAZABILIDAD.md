# Matriz de trazabilidad C01 frente a C02

[Plan T01–T15](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/caracterizacion_integral_c01/PLAN_PRUEBAS.md) · [Código de referencia independiente](EVIDENCIAS/auditar.py) · [Controles y hallazgos](EVIDENCIAS/controles.csv). Las líneas remiten al corte congelado.

## T01–T04 · Calendario independiente

[Contrato de horarios](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/caracterizacion_integral_c01/CALENDARIO_Y_HORIZONTES.md) · [Implementación](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/calendario_c02.py) · [Pruebas originales](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/tests/test_calendario_c02.py). Los números de las dos columnas centrales son líneas del módulo y del archivo de pruebas, respectivamente.

| Requisito | Código | Prueba previa | Nueva evidencia y dictamen |
|---|---|---|---|
| T01 · Agenda | 13–36, 61–119 | 16–65 | A01–A04. Cubierto. 1.043 fechas y cuatro huellas TZif. |
| T02 · Horarios estacionales | 38–44, 72–81 | 66–69 | A02–A03. Cubierto. 65 desfases con transiciones correctas en cada año. |
| T03 · Dominio y fecha | 38–44, 65–83 | 70–78 | A05. Cubierto con zonas verificadas. 418 sábados y domingos sin jornadas. |
| T04 · Extremos y alias | 46–59, 84–119 | 79–85 | A02–A06. Cubierto. Hitos interiores y contactos vacíos. P100 y NY parcial coinciden con su clave física. |

Se calcularon fechas de transición por los domingos establecidos para EE. UU. y Reino Unido en el piloto, independientemente de `ZoneInfo`. Tokio empieza a 00:00 UTC. Londres empieza en el minuto UTC 480 o 420 y Nueva York en 780 o 720. Se contrastaron extremos, desfases, índices relativos, días ISO, lunes, viernes, festivo desconocido y marcas acumuladas. Los relojes de Londres rechazaron horas ambiguas e inexistentes. El límite del día 1 de enero de 2020 quedó excluido.

| Escenario | Principales | Fases | Pares positivos / vacíos | Minutos únicos | Compartidos |
|---|---|---|---|---|---|
| BASE | 6.258 | 5.215 | 2.086 / 1.043 | 1.335.960 | 353.700 |
| LD16 | 6.258 | 5.215 | 2.086 / 1.043 | 1.335.960 | 291.120 |

BASE tiene 21.903 intervalos distintos y LD16 tiene 21.223. Al unirlos se comparten 15.645 claves y quedan 27.481 intervalos únicos. No sumar las dos agendas como observaciones independientes. El acuerdo horario no certifica el sello del proveedor.

## T05–T08 y T15 · Geometría y paridad

[Diccionario](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/caracterizacion_integral_c01/DICCIONARIO_METRICAS.md) · [Medición](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/medicion_c02.py) · [Pruebas](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/tests/test_medicion_c02.py). Se verificó cada nombre de campo, tipo y valor frente a otra implementación, además de nulos y episodios completos.

| Requisito | Código | Prueba previa | Nueva evidencia y dictamen |
|---|---|---|---|
| T05 · Extremos, plano, censura y cotas | 10–82 | 10–27, 46–64 | B01–B03 y B05. Cubierto en la escala probada. B06 revela el límite R10. |
| T06 · Traslación y reflexión | 38–76 | 28–40 | B02. Cubierto. Los logaritmos se vuelven a calcular con cada nivel. |
| T07 · Invariantes de forma | 58–79 | 28–40 | B01–B03. Cubierto con nulos explícitos y sustitución D por U. |
| T08 · Saltos y prefijos | 42–58 e integración 28–49 | 41–45 | D01, D04. Parcial. Se preservan prefijos y salto al medir conjuntamente. Falta la vista de fronteras R07. |
| T15 · Legado | 64–82 | 65–fin | B04. Cubierto en artificial. Paridad histórica no ejecutada. |

**Referencia escalar.** La prueba B01 construye los dos órdenes de visita de los extremos de cada barra, enumera todos sus productos y compara las distancias de todos los pares ordenados. Los 20 OHLC válidos sobre 7, 10 y 15 producen 8.420 secuencias de hasta tres barras y 65.640 rutas con multiplicidad. Visitar el mínimo antes del máximo minimiza el descenso exigido dentro de la barra. Invertir el orden maximiza el descenso posible. Se verifica U por el sentido inverso. Las cotas de cada sentido son marginales y no requieren que todos los extremos sean alcanzables simultáneamente.

Se contrastaron Vmin por rutas, Q por diferencias, RV_log con `log1p`, episodios mediante agrupación de profundidades positivas y razones con tolerancias absoluta y relativa de 10⁻¹². Se conservaron los primeros empates de profundidad y la censura. Las bandas de identificación intravela no son intervalos de confianza.

## T09–T12 · Lectura, cobertura e intervalos

[Esquema C01](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/caracterizacion_integral_c01/ESQUEMA_DATOS.md) · [Lector](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/lector_c023.py) · [Integración](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/integracion_c023.py) · [Pruebas](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/tests/test_integracion_c023.py).

| Requisito | Código | Prueba previa | Nueva evidencia y dictamen |
|---|---|---|---|
| T09 · Alcance, huella y limpieza | Lector 17–44, 100–126 | 36–48 | C01–C04, C13–C14, P07–P10. Parcial. El flujo fuente se acota. Persisten problemas de custodia y limpieza. |
| T10 · Año y zona | Lector 46–54, 111–113 | 49–56 | C05–C07. Parcial. Con la zona fijada el corte es correcto. La API aislada admite otra interpretación. |
| T11 · Formatos y duplicados | Lector 56–119 | 57–70 | C06, C08–C12 y D03. Parcial y bloqueante. El dialecto de comas permite falsos válidos. |
| T12 · Agenda y huecos | Integración 14–87 | 71–91 | A04, D01–D06 y P04. Parcial. El flujo nominal conserva ausencias y alias. La barrera final admite lotes inválidos. |

**Control físico.** La prueba C02 instrumentó `FileIO` sin búfer sobre un archivo temporal real inventado de tres bloques de 1.048.576 bytes y un resto de 177, seguido de un centinela. Ninguna lectura del proceso pidió bytes después de B=3.145.905. Esta cifra sólo identifica la prueba. No mide las lecturas internas de la caché del sistema ni define un corte histórico.

**Ventanas.** D01 contrastó 26 intervalos distintos en la fecha de desfase y modificó el sufijo en los 23 con minutos posteriores. El signo y la geometría de cada uno se conservaron. D02 probó nueve huecos, incluidos el último minuto de C30 y el primero posterior, los límites del traslape y el último minuto de la jornada. D03 mostró tres registros de motivo sobre un único minuto físico con conflicto, duplicados y fila inválida.

El código normal excluye las métricas de las ventanas afectadas sin eliminar las demás. El tratamiento de barra ausente difiere del salto entre dos barras consecutivas. La identificación de un festivo o un cierre del proveedor no se deriva de esos huecos.

## T13–T14 · Persistencia y estadística

[Protocolo descriptivo](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/docs/caracterizacion_integral_c01/PROTOCOLO_DESCRIPTIVO.md) · [Publicación](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/publicacion_c023.py) · [Primitivas estadísticas](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/caracterizacion/estadistica_c023.py) · [Pruebas de integración](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/tests/test_integracion_c023.py).

| Requisito | Código | Prueba previa | Nueva evidencia y dictamen |
|---|---|---|---|
| T13 · Parquet, integridad y repetición | Publicación 13–109 e integración 53–74 | 92–110 | D05–D06, P01–P10 y escala. Parcial y bloqueante. La producción nominal fue reproducible. Los fallos inducidos muestran controles faltantes. |
| T14 · Cuantiles, máscaras y bloques | Estadística 6–54 | 111–fin | E01–E08. Parcial. Cálculo nominal correcto. Límites de agenda, valores extremos y pérdidas por motivo pendientes. |

La prueba E01 contrastó 800 cuantiles con interpolación lineal y casos n=0, 1, 2 y empates. Se rechazaron entradas no finitas. Para E06 se construyeron y compararon elemento a elemento **6.000 vectores de índices de fechas** con una referencia vectorizada. Se usó PCG64, bloques sin envolver, 2.000 repeticiones para cada L, orden de réplica y año, y semilla 20261215+L. Las cuatro agendas anuales se concatenaron por réplica y las máscaras artificiales se indexaron conjuntamente.

| L | Semilla | Huella abreviada de la matriz int32 en orden C |
|---|---|---|
| 5 | 20261220 | 587b7599d6149efc |
| 10 | 20261225 | b24e96bdca35504d |
| 20 | 20261235 | 18866d9ac8016025 |

Las huellas completas constan en E06. El generador de índices es reproducible. Las tablas descriptivas, las distribuciones, los perfiles comunes, las correlaciones y las bandas de 6.000 réplicas sobre estadísticas reales **no están cubiertas por C02**. No se ejecutaron. Corresponden a C04. La futura paridad de precios históricos, la ratificación del sello y la certificación del prefijo corresponden a C03.
