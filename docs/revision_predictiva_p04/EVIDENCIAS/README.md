# Evidencias y reproducción independiente

## Procedencia y fronteras de la réplica

**Entrada controlada.** La raíz esperada es una copia del repositorio con los derivados del commit `523ee325e1044a806504baf19b2998e593aac632`. Las cinco carpetas de `research/predictiva` contienen 15 archivos. El script lee sólo los derivados especificados y su propio inventario. Comprueba SHA-256 e identificador de blob Git antes de interpretar las tablas. En Windows deben preservarse los bytes originales, incluidas las terminaciones CRLF de los CSV. Los demás archivos de `insumos.json` documentan la revisión, el código fuente y las pruebas.

P01 procede de `c36d82f003c9cdbfef264e93e00f83880e13c795`. P03B procede de `ddaa0dc4ebc01a98751bb80325c9354fbedb1a70`. Los cuatro CSV y ambos manifiestos tienen los mismos blobs en sus respectivos cortes de origen. El dictamen previo tiene SHA-256 `0bd648655a3e619fd2abd67342138b04d391e5335caa53bf661aeda80872e033`. Las cifras de la auditoría previa conservan su alcance original de sesiones completas.

**Frontera de evidencia.** Los 33 campos P01 y los 15 de P03B están exportados por evento. Las 14 transformaciones de P03A se reconstruyeron con la especificación escrita. El árbol revisado carece de generadores completos para las tablas publicadas de P02, P03A y P04. La réplica independiente compara por claves los números recalculados con sus CSV. Las tablas del informe antiguo y los resúmenes narrativos no se contabilizan otra vez como réplicas.

**Hallazgo documental.** El encabezado de la guía P03 todavía describe P03B como pendiente. El commit de resultados y las huellas acreditan que las salidas están presentes. La tabla histórica de siete variables en P03 recibe control de claves. Sin una definición inequívoca de cada transformación de esa versión, no se certifica su aritmética. P04 utiliza la tabla de 14 variables.

## Cómo se replicaron las tablas

Se generaron los marcadores de lunes a viernes con sus zonas IANA. Las cuatro tablas se unieron uno a uno por fecha local, plaza y apertura UTC. Se contrastaron el corte, el fin de la etiqueta, los recuentos de cobertura, el soporte de los campos, los ceros, las identidades geométricas de forma previa y posterior, las 60 F01 anteriores por plaza para F03 y la ausencia de infinitos. La revisión no puede inferir a partir de agregados la secuencia efectiva de publicación del proveedor.

Las asociaciones de Spearman se recalcularon con rangos medios para empates sobre observaciones emparejadas. Se usaron 11 periodos por plaza, dos agrupados y nueve anuales. La muestra común requiere P01 y las 62 entradas completas. La propia exige cada entrada y su objetivo. Los quintiles y terciles se estimaron por plaza en la muestra común 2016–2019 usando cuantiles lineales, con igualdad al grupo inferior. Se mantuvieron idénticos al calcular 2020–2024.

**Descomposición temporal.** Para la correlación intraanual se estandarizaron rangos dentro de cada año con varianza poblacional y se correlacionaron los resultados reunidos. La comparación entre plazas incorpora además el tercil de actividad del destino. El contraste de perfiles calcula la media de Q1 y Q5 agrupados por frecuencia menos Q3. Si alguno de los grupos requeridos está vacío se deja sin estimación.

**Dependencia.** Las bandas de medias usan bloques circulares de 5, 10 y 20 fechas hábiles UTC. En cada año se extraen bloques hasta completar su longitud, truncando el último. El algoritmo suma numeradores y denominadores y preserva la máscara de cada plaza. Las 5.000 réplicas por longitud usan PCG64 con semilla 14042024 más longitud. Se reportan percentiles 2,5 y 97,5 de los contrastes de medias, con terciles fijos y sin ajuste por multiplicidad. Son sensibilidad exploratoria, distinta del futuro contraste de errores.

## Ejecución desde la raíz del repositorio

Entorno verificado con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 y SciPy 1.17.0. Se necesita una base IANA disponible para `zoneinfo`. Usar un directorio de salida nuevo fuera de los datos originales. Estos comandos corresponden exclusivamente a los análisis descriptivos.

```bash
python3 -m venv /tmp/p04-replica-env
/tmp/p04-replica-env/bin/python -m pip install numpy==2.3.5 pandas==2.2.3 scipy==1.17.0
/tmp/p04-replica-env/bin/python docs/revision_predictiva_p04/EVIDENCIAS/reproducir.py --raiz . --salida /tmp/p04-replica-01
PYTHONPATH=.:tests /tmp/p04-replica-env/bin/python -m unittest test_preparar_aperturas test_preparar_estructura test_calificar_sesiones_v2 test_clasificar_calidad_v2 test_perfiles_sesion test_preapertura -q
```

La comparación de cada tabla exige claves únicas idénticas, conteos exactos y error absoluto máximo de 10⁻¹² en métricas. Ante diferencias se generan las filas discrepantes y se detiene la validación. Dos ejecuciones de los cálculos dieron los mismos bytes para las 11 salidas agregadas. Versiones de bibliotecas o plataformas distintas pueden cambiar últimos decimales.

| Archivo | Contenido |
|---|---|
| [insumos.json](insumos.json) | Tamaños, SHA-256 y blobs de 57 archivos consultados |
| [reproducir.py](reproducir.py) | Verificación y análisis adicionales con lista cerrada de insumos |
| [resultado.json](resultado.json) | Entorno, parámetros, cohortes y comprobaciones |
| [replica.csv](replica.csv) | Filas y errores por tabla |
| [seleccion.csv](seleccion.csv) | Denominadores, exclusiones secuenciales y días de semana |
| [lunes_tokio.csv](lunes_tokio.csv) | Estratos horarios y soporte de los lunes |
| [geometria.csv](geometria.csv) | Ambigüedad OHLC, ceros y dependencia entre resultados |
| [actividad.csv](actividad.csv) | Terciles fijos, medias, medianas y tamaños por periodo |
| [contrastes_anuales.csv](contrastes_anuales.csv) | Diferencia alta menos baja en las 15 plazas-año |
| [intervalos_bloques.csv](intervalos_bloques.csv) | 72 contrastes con bandas puntuales y denominadores |
| [diagnostico_62.csv](diagnostico_62.csv) | 186 perfiles de asociación, soporte, signo, estabilidad y curvatura |
| [redundancia_estable.csv](redundancia_estable.csv) | Pares con correlación absoluta ≥ 0,90 en los seis estratos |
| [contexto_plazas.csv](contexto_plazas.csv) | Actividad de la plaza anterior y resultado posterior, bruto y estratificado |
| [pruebas.json](pruebas.json) | Alcance y resultado de las pruebas descriptivas ejecutadas |

En `diagnostico_62.csv`, los sufijos ref y post designan 2016–2019 y 2020–2024. Propia utiliza toda la disponibilidad de la columna en el segundo periodo. Intra designa la correlación dentro de año. Min, max y positivos resumen los cinco coeficientes anuales posteriores. En `contexto_plazas.csv`, n_estratos cuenta observaciones con ambos rangos estandarizables. Los campos vacíos indican cantidades no definidas o sin soporte.
