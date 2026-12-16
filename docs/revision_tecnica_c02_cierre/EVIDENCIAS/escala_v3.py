"""Reproduce C02-R load with v3. No external data or source path accepted."""
import hashlib
import json
import platform
import resource
import subprocess
import tempfile
import time
import sys
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import tzdata

from caracterizacion.integracion_c023 import CLAVES
from caracterizacion.publicacion_c023 import (
    esquemas, publicar_sintetico, verificar_publicacion, recibo,
)

# Import only the original synthetic generator; leave frozen evidence untouched.
ORIGINAL=Path("docs/revision_tecnica_c02/EVIDENCIAS")
sys.path.insert(0,str(ORIGINAL))
from escala import generar
sys.path.pop(0)

def main():
    if not __debug__ or Path("research").exists() or len(sys.argv)!=1:
        raise RuntimeError("Checkout aislado, sin argumentos ni datos de mercado")
    rev=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    ref=json.loads((ORIGINAL/"escala.json").read_text())
    with tempfile.TemporaryDirectory(prefix="c02-escala-v3-") as d:
        p=Path(d);src=p/"inventado.csv";dest=p/"prueba"
        t0=time.perf_counter();n,m=generar(src);t1=time.perf_counter()
        assert n==ref["filas_entrada"]==1501920
        assert m==ref["entrada"], "El generador debe reproducir bytes y metadatos originales"
        m["dialecto"]="CSV_PUNTO_VOL_ENTERO"
        meta=publicar_sintetico(src,m,dest,rev);t2=time.perf_counter()
        pico=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        sc=esquemas();filas={}
        for k,campos in CLAVES.items():
            previo=None;count=0
            for y in range(2016,2020):
                obj=pq.ParquetFile(dest/str(y)/(k+".parquet"))
                assert obj.schema_arrow==sc[k]
                assert obj.metadata.num_rows==sum(obj.metadata.row_group(i).num_rows for i in range(obj.metadata.num_row_groups))
                cols=list(campos)
                if k=="frontera":cols+=["salto","ajuste_V","ajuste_Q","motivo"]
                for batch in obj.iter_batches(batch_size=8192,columns=cols):
                    for r in batch.to_pylist():
                        clave=tuple(r[c] for c in campos)
                        assert previo is None or previo<clave,(k,previo,clave)
                        previo=clave;count+=1
                        if k=="frontera":
                            assert r["salto"]==r["ajuste_V"]==r["ajuste_Q"]==0 and r["motivo"] is None
            filas[k]=count
        assert filas==meta["conteos"]==dict(ref["filas_releidas"],frontera=8344)
        assert len(meta["salidas"])==28
        assert verificar_publicacion(dest)==meta
        digest=recibo(dest).read_text().strip()
        assert digest==hashlib.sha256((dest/"manifiesto.json").read_bytes()).hexdigest()
        assert sorted(x.name for x in p.iterdir())==["inventado.csv","prueba","prueba.manifest.sha256"]
        t3=time.perf_counter()
        reporte=dict(solo_artificial=True,revision=rev,plataforma=platform.system(),
            arquitectura=platform.machine(),python=platform.python_version(),
            numpy=np.__version__,pyarrow=pa.__version__,tzdata=tzdata.__version__,
            filas_entrada=n,entrada=m,filas_releidas=filas,run_id=meta["run_id"],
            resultado_id=meta["resultado_id"],manifest_sha256=digest,
            parquet_bytes=sum((dest/k).stat().st_size for k in meta["salidas"]),
            salidas=meta["salidas"],logicas=meta["logicas"],
            segundos_generar=round(t1-t0,3),segundos_publicar=round(t2-t1,3),
            segundos_releer=round(t3-t2,3),maxrss_publicacion_kib_linux=pico,
            maxrss_total_kib_linux=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    assert not p.exists()
    reporte["temporal_eliminado"]=True
    print("RESULTADO_ESCALA="+json.dumps(reporte,sort_keys=True,separators=(",",":")),flush=True)

if __name__=="__main__":
    main()
