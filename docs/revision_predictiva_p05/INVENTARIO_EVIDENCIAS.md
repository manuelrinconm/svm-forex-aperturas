# Procedencia, reproducción y depuración conservadora

[Índice](README.md) · [Huellas de entrega](SHA256SUMS) · [69 fuentes y sus huellas anteriores a la publicación](EVIDENCIAS/fuentes_fijadas.json)

## Puntos de control de la revisión

El primer documento consultado fue [la guía de continuidad original](https://github.com/manuelrinconm/svm-forex-aperturas/blob/5037d6462061f2b8a3b91565e7774445b9927d11/docs/P05_HANDOFF_ASTRA.md). Repositorio privado `manuelrinconm/svm-forex-aperturas`, rama `research/caracterizacion-sesiones`. Fecha de revisión 14 de diciembre de 2026.

| Hito | Identificador inmutable o evidencia | Qué se verificó |
|---|---|---|
| Congelación P01 | [c36d82f003c9cdbfef264e93e00f83880e13c795](https://github.com/manuelrinconm/svm-forex-aperturas/tree/c36d82f003c9cdbfef264e93e00f83880e13c795/research/predictiva/p01) | Fuente sin cambios posteriores en P01. Huellas de los tres CSV y claves triples |
| Dictamen P04 | [78837679f583f16e1eddcf2cd1eb6d923f5bb14b](https://github.com/manuelrinconm/svm-forex-aperturas/tree/78837679f583f16e1eddcf2cd1eb6d923f5bb14b/docs/revision_predictiva_p04) | Antecedente leído. Las 22 entradas de su SHA256SUMS presentes en la rama se verificaron. No se repitió el estudio P04 |
| Piloto P05.4 | [3cec7304aa437cc262879110e04b4f5b7ba487d3](https://github.com/manuelrinconm/svm-forex-aperturas/commit/3cec7304aa437cc262879110e04b4f5b7ba487d3) | [Ejecución 49340549450](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49340549450), trabajo 151834303735, éxito |
| Simulación P05.4B | [7429eee504acd4333b92c4eff3dbe9450dc17a76](https://github.com/manuelrinconm/svm-forex-aperturas/commit/7429eee504acd4333b92c4eff3dbe9450dc17a76) | [Ejecución 49354336359](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49354336359), trabajo 151883933521, éxito |
| Corte solicitado | [f30719ed9b703bbb4b974d0aade4bc4f5d962d87](https://github.com/manuelrinconm/svm-forex-aperturas/commit/f30719ed9b703bbb4b974d0aade4bc4f5d962d87) | Evidencia científica anterior a esta revisión |
| Cabeza al iniciar | [5037d6462061f2b8a3b91565e7774445b9927d11](https://github.com/manuelrinconm/svm-forex-aperturas/commit/5037d6462061f2b8a3b91565e7774445b9927d11) | Un cambio desde el corte, incorporación de la guía P05. Los módulos relevantes no cambiaron tras sus ejecuciones |

La publicación añade esta carpeta y un enlace al comienzo de la guía. Se preserva íntegro el texto histórico. El commit que contiene el informe se consulta en el historial de esta carpeta para evitar una autorreferencia imposible. Las huellas del manifiesto de entrega cubren todas las rutas nuevas excepto el propio manifiesto. La guía externa conserva su huella de origen en el inventario de fuentes.

## Archivo permanente de ejecuciones

Los dos artefactos temporales tenían vencimiento informado para el 28 de diciembre de 2026. Se recuperaron los ZIP originales, se validaron CRC, SHA-256 y contenido, y se incorporan en el mismo repositorio privado. Contienen derivados de las ejecuciones autorizadas. No se publican enlaces firmados ni datos de mercado adicionales.

| Archivo | Bytes | SHA-256 |
|---|---:|---|
| [acciones_16785280254.zip](EVIDENCIAS/acciones_16785280254.zip) | 704.666 | `d2bbc55191daab09b8e148f5aded25189d0088e7841fa74e62a31653a8c4ded7` |
| [acciones_16789444112.zip](EVIDENCIAS/acciones_16789444112.zip) | 5.336 | `36790f58021ec0beec68266ed9eecd20f3f49500e48fc4e9e77bc97dd61401f5` |

El primer ZIP contiene `resumen.json`, `ajustes.json`, `potencia.json` y `predicciones_internas.csv`. El segundo contiene `potencia_bloques.json`. El CSV interno conserva SHA-256 `256e57d118cf44a563d428e612d4c302369b633388fe41769779897c7e4749e9`. Las cinco huellas internas se registran en [verificaciones.json](EVIDENCIAS/verificaciones.json).

Los JSON de [resultados P05](../../research/predictiva/p05/) son equivalentes en los campos compartidos con los resúmenes archivados. Sólo añaden `commit_ejecucion`, `github_job` y `github_run`. El solapamiento es intencional. Los ZIP preservan exactamente la evidencia auditada y los JSON permiten consultarla desde GitHub. No se guarda otra copia descomprimida permanente.

**Pruebas y código original.** [Preparación](../../caracterizacion/preparar_ensayo_p05.py), [piloto](../../caracterizacion/piloto_interno_p05.py), [simulación](../../caracterizacion/potencia_bloques_p05.py), [pruebas](../../tests/), [flujo de piloto](../../.github/workflows/p05-piloto-interno.yml), [flujo de potencia](../../.github/workflows/p05-potencia-bloques.yml). Los 17 casos ejecutados localmente cubren seis de preparación, seis del piloto y cinco de simulación. [Registro íntegro](EVIDENCIAS/pruebas_originales.txt).

## Cómo reproducir desde la raíz del repositorio

Conservar también los módulos Python de la raíz importados por la preparación, incluidos analizar_multianual, analizar_aperturas, potencial_eurusd y resumir_anual. Trabajar en una copia de este commit con finales de línea originales de Git, sin conversión automática de CSV. Usar un entorno aislado con Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 y pandas 2.2.3. Las tres primeras dependencias de cómputo están fijadas en [requirements-ml.txt](../../requirements-ml.txt). La auditoría adicional requiere pandas. Guardar las salidas temporales fuera del repositorio.

```bash
set -eu
R=docs/revision_predictiva_p05
E="$R/EVIDENCIAS"
D=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
(cd "$R" && sha256sum -c SHA256SUMS)
python -m unittest discover -s tests -p 'test*05.py' -v
python "$E/auditar.py" . "$D/independiente"
```

La vía independiente parte de los dos ZIP locales, verifica las entradas y reconstruye los cálculos, incluido el certificado dual de los ajustes guardados. No depende de que Actions aún conserve los artefactos. A continuación se muestra la réplica nativa del mismo piloto permitido y el cotejo conjunto.

```bash
P=research/predictiva/p01
unzip -p "$E/acciones_16785280254.zip" predicciones_internas.csv \
  > "$D/original.csv"
python -m caracterizacion.piloto_interno_p05 --source "$P" \
  --salida "$D/piloto"
python -m caracterizacion.potencia_bloques_p05 \
  --predicciones "$D/original.csv" --salida "$D/potencia"
python "$E/auditar.py" . "$D/verificado" --replica "$D"
```

P05.4B verifica la huella del CSV recibido. Usar el original de Actions, aunque el CSV local reproduzca numéricamente los pronósticos. Las diferencias admitidas están en [auditar.py](EVIDENCIAS/auditar.py). La réplica numérica se comprobó con las salidas nativas. El modo independiente omite `comparacion_nativa.json` si no recibe `--replica`. Nunca usar Python con optimización que suprima aserciones.

## Mapa de resultados de la revisión

| Evidencia nueva en EVIDENCIAS | Uso y denominador |
|---|---|
| [fuentes_fijadas.json](EVIDENCIAS/fuentes_fijadas.json) | Lista de archivos recuperados antes de publicar con huellas SHA-256. Alcance documental y técnico de la revisión |
| [auditar.py](EVIDENCIAS/auditar.py) | Reconstrucción desde derivados, certificados, HAC, bloques, orden y sensibilidades. No ejecuta candidatos nuevos |
| [comparacion_nativa.json](EVIDENCIAS/comparacion_nativa.json) y [verificaciones.json](EVIDENCIAS/verificaciones.json) | Diferencias, conteos, correlaciones y concentración espectral |
| [soporte.csv](EVIDENCIAS/soporte.csv) | 21 filas de calendario y máscaras. Los cinco años posteriores sólo aportan soporte |
| [optimizador.csv](EVIDENCIAS/optimizador.csv) y [configuraciones.csv](EVIDENCIAS/configuraciones.csv) | 162 certificados y 216 filas de pérdidas por método, componente, plaza y año. Contar los cruces sólo una vez por configuración |
| [contrastes.csv](EVIDENCIAS/contrastes.csv) y [efectos_anuales.csv](EVIDENCIAS/efectos_anuales.csv) | 42 comparaciones internas y 84 resultados anuales. D incorpora margen. Las mejoras relativas son fracciones |
| [montecarlo.csv](EVIDENCIAS/montecarlo.csv) | 126 contrastes por longitud, críticos, Wilson, sensibilidad al crítico y segundo control del nulo |
| [conjuncion.csv](EVIDENCIAS/conjuncion.csv) | 54 escenarios por plaza, familia, longitud y corrección bajo desplazamientos hipotéticos conjuntos |
| [soporte_evento.csv](EVIDENCIAS/soporte_evento.csv) y [dependencias.csv](EVIDENCIAS/dependencias.csv) | Seis frecuencias y 108 asociaciones internas. «Segura» designa inequívoca bajo las cotas, sin interpretación financiera |
| [ordenacion.csv](EVIDENCIAS/ordenacion.csv) y [ordenacion_vs_B3.csv](EVIDENCIAS/ordenacion_vs_B3.csv) | 30 ordenaciones y 24 diferencias. Las dos AUC son de dos etiquetas observadas, no extremos de la AUC latente |
| [sensibilidad_ordenacion.csv](EVIDENCIAS/sensibilidad_ordenacion.csv) y [traslado_corte.csv](EVIDENCIAS/traslado_corte.csv) | 27 sensibilidades con semilla 14050 + L y seis traslados de cortes de 2018 a 2019 |

## Depuración documental y jerarquía de vigencia

| Acción | Rutas desde la raíz | Criterio |
|---|---|---|
| Conservar vigentes | `docs/P05_HANDOFF_ASTRA.md` y `docs/revision_predictiva_p05/` | Entrada actual, decisión, propuesta y evidencia. La propuesta no confiere autorización |
| Conservar contratos | `docs/revision_v2_1/`, `research/predictiva/p01/` y `docs/P05_0_RATIFICACION_RETROSPECTIVA.md` | Medición, proveedor hipotético y fuente inmutable. La ratificación limita el alcance |
| Conservar sin editar | `docs/P05_3_*`, `docs/P05_4*`, `research/predictiva/p05/`, módulos, pruebas y flujos P05 | Definen qué se hizo y qué resultados negativos quedaron. El resultado 4B completa al de 4 |
| Consolidar por enlaces | `docs/revision_predictiva_p04/` y `docs/FASE_PREDICTIVA_P01.md` a `P04.md` | Antecedentes sobre 62 entradas. El prerrequisito de MAE se cuestiona para la nueva pregunta. P05 original conserva sus reglas |
| Conservar como histórico | `README.md` raíz, informe maestro, V1 y comparadores de tramos | Explican objetivos anteriores. El índice 0–100 y el mejor tramo retrospectivo no definen el objetivo P06 |
| Archivar lógicamente después | `docs/FASE_PREDICTIVA_P05_PREVUELO.md` y `docs/P05_0_DECISION_PENDIENTE.md` | Sustituidos en estado por ratificación y piloto. Conservar contraste, fallos de conexión y fuentes de reloj |
| Revisar para archivo futuro | `research/predictiva/p05/preflight_cohortes.json`, `cohortes_4variables_preliminar.json` y `soporte_preliminar_por_plaza.json` | Resúmenes parcialmente solapados con diferentes máscaras. Conservar hasta garantizar generación y referencias equivalentes |
| Evitar eliminación errónea | `research/predictiva/p03/asociaciones.csv` y `asociaciones_derivadas.csv` | Ambos tienen 1.386 filas, pero distinto esquema, población, variables y SHA. El segundo corresponde a 14 transformaciones |
| Eliminar | Ningún archivo versionado identificado | Sólo cabría limpiar copias temporales locales tras verificar su identidad. No se eliminó, movió ni sobrescribió evidencia histórica |

El inventario se limita al material científico pertinente. Conservar las tablas P02–P04 y su réplica porque los generadores históricos no están todos completos. No convertir similitud de nombres o recuentos en prueba de duplicación.

## Inconsistencias resueltas sin cambiar la historia

1. El README raíz describe la fase inicial. Para continuidad predictiva empezar por la guía P05 y el presente índice. La caracterización de sesiones de nueve horas pertenece a un universo distinto de las aperturas de 30 minutos.
2. El encabezado P03 mantiene P03B pendiente. Los resultados posteriores de P03B y el inventario P04 documentan su existencia. La tabla antigua de siete variables conserva alcance histórico.
3. La fuente P01 mantiene el estado provisional. La ratificación P05.0 autorizó un ensayo retrospectivo idealizado. La semántica horaria y la disponibilidad real siguen sin certificación. Ninguna de las dos afirmaciones sustituye a la otra.
4. P05.1–2 habla de cinco pruebas y de la integración pendiente. El módulo recuperado contiene seis pruebas, ejecutadas satisfactoriamente en esta réplica. El prerregistro registra la comprobación anterior. No se modificó aquel documento.
5. El resultado inicial del piloto dejó pendiente la simulación, completada en P05.4B. Sus 33 contrastes con potencia suficiente en el escenario principal no equivalen a 33 mejoras observadas. El contador de ajustes incluye 54 casos sin penalización.
6. La guía antigua indica que los ZIP no se habían recalculado y dependían de Actions. Esta revisión recalculó ambas huellas y conserva los originales comprimidos. Los resúmenes permanentes coinciden en sus campos comunes.
7. El control de integridad del piloto no sustituye una auditoría de disponibilidad minuto a minuto sobre el archivo original. Las pruebas de separación de entradas y resultados operan en los derivados. Repetir invariancia sobre barras crudas sólo si se autoriza más adelante.

**Límites de ejecución.** Sin nuevos modelos, sin P05.5, sin reserva 2025–2026, sin operaciones ni simulación de negociación. La evaluación autorizada de resultados internos comprende únicamente 2018–2019. Los umbrales del diagnóstico se tomaron de 2016–2017. La propuesta futura queda separada de la evidencia original.
