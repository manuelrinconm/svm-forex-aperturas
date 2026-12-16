"""C02-R. Carga integral artificial. No admite rutas a fuentes externas."""

import hashlib
import json
import platform
import resource
import tempfile
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import tzdata

from caracterizacion.calendario_c02 import UTC, cargar_zonas
from caracterizacion.integracion_c023 import CLAVES
from caracterizacion.publicacion_c023 import (
    esquemas,
    publicar_sintetico,
    verificar_publicacion,
)

REV = "01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba"
HEADER = "Time (EET),Open,High,Low,Close,Volume"


def generar(p):
    inicio = date(2016, 1, 1)
    fin = date(2020, 1, 1)
    z = cargar_zonas()[0]["Europe/Helsinki"]
    # Cuerpos con cambio de signo cada 60 barras. Sólo geometría de prueba.
    niveles = [100000 + min(j, 120 - j) for j in range(120)] + [100000]

    def dec(i):
        return f"{i // 100000}.{i % 100000:05d}"

    patrones = []
    for x, y in zip(niveles, niveles[1:]):
        patrones.append(
            ",".join(map(dec, (x, max(x, y) + 1, min(x, y) - 1, y))) + ",0\n"
        )
    n = 0
    with p.open("wb") as f:
        f.write((HEADER + "\n").encode())
        for a in range((fin - inicio).days):
            d = inicio + timedelta(days=a)
            if d.weekday() >= 5:
                continue
            t = datetime(d.year, d.month, d.day, tzinfo=UTC)
            for i in range(1440):
                h = (
                    (t + timedelta(minutes=i))
                    .astimezone(z)
                    .strftime("%Y.%m.%d %H:%M:%S")
                )
                f.write((h + "," + patrones[i % 120]).encode("ascii"))
                n += 1
    with p.open("rb") as f:
        sha = hashlib.file_digest(f, "sha256").hexdigest()
    m = dict(
        identidad="C02-R-ondas-120",
        procedencia="ondas inventadas sin datos externos",
        permiso="C02.3_SINTETICO",
        tipo="SINTETICO",
        zona="Europe/Helsinki",
        sello="inicio",
        reloj_confirmado=False,
        recepcion_historica_confirmada=False,
        cabecera=HEADER,
        registro_final_integro=True,
        bytes=p.stat().st_size,
        sha256=sha,
        inicio=inicio.isoformat(),
        fin_exclusivo=fin.isoformat(),
    )
    return n, m


def verificar(p, meta):
    sc = esquemas()
    filas = {}
    for k, campos in CLAVES.items():
        previo = None
        n = 0
        for y in range(2016, 2020):
            ar = p / str(y) / (k + ".parquet")
            obj = pq.ParquetFile(ar)
            assert obj.schema_arrow == sc[k]
            assert obj.metadata.num_rows == sum(
                obj.metadata.row_group(i).num_rows
                for i in range(obj.metadata.num_row_groups)
            )
            for batch in obj.iter_batches(batch_size=8192, columns=campos):
                for r in batch.to_pylist():
                    clave = tuple(r[c] for c in campos)
                    assert previo is None or previo < clave, (k, previo, clave)
                    previo = clave
                    n += 1
        filas[k] = n
    assert filas == meta["conteos"] and len(meta["salidas"]) == 24
    assert filas["jornada"] == 6258 and filas["vinculo"] == 60494
    assert filas["intervalo"] == filas["metrica"] and not filas["incidencia"]
    assert verificar_publicacion(p) == meta
    return filas


def main():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        t0 = time.perf_counter()
        n, m = generar(p / "inventado.csv")
        assert n == 1043 * 1440
        t1 = time.perf_counter()
        meta = publicar_sintetico(p / "inventado.csv", m, p / "prueba", REV)
        t2 = time.perf_counter()
        assert all(".." not in k for k in meta["salidas"])
        pico = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        filas = verificar(p / "prueba", meta)
        t3 = time.perf_counter()
        reporte = dict(
            solo_artificial=True,
            revision=REV,
            plataforma=platform.system(),
            arquitectura=platform.machine(),
            python=platform.python_version(),
            numpy=np.__version__,
            pyarrow=pa.__version__,
            tzdata=tzdata.__version__,
            filas_entrada=n,
            entrada=m,
            run_id=meta["run_id"],
            filas_releidas=filas,
            parquet_bytes=sum(
                (p / "prueba" / k).stat().st_size for k in meta["salidas"]
            ),
            salidas=meta["salidas"],
            segundos_generar=round(t1 - t0, 3),
            segundos_publicar=round(t2 - t1, 3),
            segundos_releer=round(t3 - t2, 3),
            maxrss_publicacion_kib_linux=pico,
            maxrss_total_kib_linux=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        )
    print(json.dumps(reporte, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
