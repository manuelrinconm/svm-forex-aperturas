# Evidencias C02-R · Procedimiento reproducible

## Preparar una copia selectiva

Se leyó el encargo en [3d43c2d](https://github.com/manuelrinconm/svm-forex-aperturas/commit/3d43c2deb9e5d51a6cf543d0d610e7b4cde285d8) y se extrajeron únicamente las rutas de [fuentes.json](fuentes.json) desde [01d735c](https://github.com/manuelrinconm/svm-forex-aperturas/commit/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba) mediante la integración de GitHub. Cada archivo se cotejó byte a byte con su identificador Git y se calculó su SHA-256. No se descargó el directorio de investigación de mercado.

Para reproducir desde una copia local de Git que contenga los dos commits y esta carpeta de auditoría, partir de la raíz del repositorio. Usar una carpeta temporal nueva. Los siguientes comandos reconstruyen los mismos archivos versionados sin cambiar la rama activa. El directorio E contiene exclusivamente la auditoría.

    set -eu
    E="$PWD/docs/revision_tecnica_c02/EVIDENCIAS"
    A="$(mktemp -d)"
    export E A
    python3 -B - <<'PY'
    import hashlib, json, os, subprocess
    from pathlib import Path
    base = Path(os.environ["E"])
    dest = Path(os.environ["A"]) / "src"
    m = json.loads((base/"fuentes.json").read_text())
    for f in m["archivos"]:
        nombre = f["ruta"]
        assert ".." not in nombre and not nombre.startswith(("/", "research/"))
        b = subprocess.check_output(["git","cat-file","blob",m["commit"]+":"+nombre])
        assert len(b) == f["bytes"]
        assert hashlib.sha256(b).hexdigest() == f["sha256"]
        ruta = dest/nombre
        ruta.parent.mkdir(exist_ok=True, parents=True)
        ruta.write_bytes(b)
    PY
    cd "$A/src"
    test ! -e research

El verificador usa Python sin optimización, falla si encuentra `research` en el directorio de prueba y no acepta una ruta externa de mercado. Los ejemplos se generan dentro de los scripts. En la reproducción propia se añadió al camino de importación una carpeta aislada con PyArrow 22.0.0. La receta supone esas dependencias instaladas en el intérprete activo.

## Comandos y lectura de los resultados

Entorno de referencia Linux x86_64, CPython 3.12.16, NumPy 2.3.5, PyArrow 22.0.0, tzdata 2026.6 e IANA 2026f. Desde la copia dispersa preparada en el paso anterior, con E y A exportadas, ejecutar las tres pruebas específicas y los dos verificadores.

    export PYTHONPATH=. PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python3 -B -m unittest discover -s tests -p 'test_calendario_c02.py' -v
    python3 -B -m unittest discover -s tests -p 'test_medicion_c02.py' -v
    python3 -B -m unittest discover -s tests -p 'test_integracion_c023.py' -v
    rc=0
    python3 -B "$E/auditar.py" > "$A/resultados.json" || rc=$?
    python3 -B "$E/escala.py" > "$A/escala.json"
    python3 -B - <<'PY'
    import json, os
    from pathlib import Path
    def leer(v, n):
        x = json.loads((Path(os.environ[v])/n).read_text())
        return {k:r for k,r in x.items() if not k.startswith(("segundos","maxrss"))}
    for n in ("resultados.json","escala.json"):
        assert leer("E",n) == leer("A",n), n
    PY
    test "$rc" = 1
    (cd "$E/.." && sha256sum -c SHA256SUMS)

`auditar.py` devuelve 1 si terminó **con desviaciones**. Un error con JSON incompleto no es una reproducción. Las dos corridas congeladas emitieron 50 resultados, 31 conformes y 19 desviaciones en 10,977 y 10,096 s. `escala.py` devolvió 0 dos veces. El registro estructurado [repeticion.json](repeticion.json) separa tiempos y memoria del contenido comprobado.

Se utilizó la semilla 20261215 en geometría, 20261216 en sufijos y 20261215+L para índices. Los controles negativos son diagnósticos del corte original. Una versión corregida debe recibir expectativas de regresión explícitas y otra identidad. No se debe exigir que vuelva a producir los defectos.

## Procedencia de las pruebas de GitHub Actions

Se consultaron los metadatos de ejecución, el trabajo asociado y el log de cada job. Se contaron líneas de pruebas con resultado `ok` y se contrastaron con el resumen. Las revisiones de cada ejecución son distintas. [actions.json](actions.json) conserva los identificadores, pasos, versiones visibles, extractos pertinentes y objetos Git de los módulos, pruebas y flujos cotejados con la revisión congelada. Se excluyen rutas del corredor y datos de autenticación.

| Ejecución anterior | Trabajo y commit | Registro de CI | Reproducción propia en 01d735c |
|---|---|---|---|
| [C02.1](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49689390764) | 153058903020 · ebc52d4 | 4/4 · 0,512 s | [4/4 · 0,335 s](calendario_c02.log) |
| [C02.2](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49689549770) | 153059426333 · 66ff9bb | 6/6 · 1,183 s | [6/6 · 0,796 s](medicion_c02.log) |
| [C02.3](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49690392598) | 153062316115 · 80d9d69 | 6/6 · 0,395 s | [6/6 · 0,485 s](integracion_c023.log) |
| [General](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49690397790) | 153062334102 · 67dcd2d | 160/160 · 5,192 s | No ejecutada aquí |

Los 16 resultados específicos no se suman a los 160. El registro de C02.1 imprime los 1.043 días y el de C02.2 las 8.420 secuencias. El número 156 se comprueba además en la aserción final de [test_t15_legacy](https://github.com/manuelrinconm/svm-forex-aperturas/blob/01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba/tests/test_medicion_c02.py#L65) y al reproducir ese método. Los registros remotos no vuelven a certificar los archivos binarios instalados en corredores ya terminados. Las cuatro huellas concretas de TZif fueron recalculadas localmente y se conservan en A01.

El primer acceso genérico a detalles de trabajos no estaba disponible en el conector. Los endpoints especializados de trabajos y logs devolvieron la evidencia necesaria. El PyArrow inicial del intérprete no estaba instalado. Se incorporó la versión declarada en un directorio de esta auditoría antes de ejecutar las pruebas.

## Escala artificial y límites del ensayo

[escala.py](escala.py) construye 1.440 sellos por fecha de lunes a viernes de 2016–2019. El patrón de enteros inventados se repite cada 120 minutos. Se incluyen los minutos ajenos a las tres jornadas y se omiten los fines de semana en el origen simulado. El piloto nunca fue abierto. La [salida completa](escala.json) contiene el SHA y los bytes del archivo **artificial**. No utilizar esos datos para autorizar otra fuente.

| Medida | Corrida 1 | Corrida 2 |
|---|---|---|
| Filas artificiales de entrada | 1.501.920 | 1.501.920 |
| Generación | 4,504 s | 4,848 s |
| Publicación del lector al destino | 56,658 s | 57,474 s |
| Relectura de claves, conteos y esquemas | 0,830 s | 0,870 s |
| Pico RSS del proceso, Linux | 150.608 KiB | 150.720 KiB |
| Particiones y archivos | 4 años, 24 archivos | Los mismos 24 hashes |

La relectura verificó 6.258 jornadas de escenario, 60.494 vínculos, 27.481 intervalos únicos, 27.481 métricas, 134.398 episodios y cero incidencias. No hay 6.258 sesiones independientes. Las seis tablas se validaron en orden global por clave, también cuando estaban vacías. Ocupación binaria Parquet de 27.871.875 bytes. El archivo de entrada temporal ocupó 81.103.718 bytes. Todos los temporales de esta carga se retiraron al finalizar.

La integración usa lotes diarios, un grupo por minuto y escritores por año. El lector conserva todas las filas repetidas de un minuto hasta consolidar. La RAM puede crecer con duplicados extremos y los metadatos de los grupos Parquet. Una sola forma de trayectoria, en una máquina y sin huecos en esta carga, no caracteriza el peor caso ni predice el rendimiento del piloto. Los fallos de proceso abrupto, energía y escritores no cooperantes no se probaron.
