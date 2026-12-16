"""C02.3C: typed local Parquet and immutable publication, synthetic only."""
import hashlib
import json
import os
import shutil
import sys
import tempfile
import subprocess
from pathlib import Path
from .calendario_c02 import cargar_zonas
from .integracion_c023 import TABLAS, CLAVES, iterar_fechas, validar_tablas
from .lector_c023 import validar_manifiesto

def esquemas():
    import pyarrow as pa
    t=pa.timestamp("us",tz="UTC");d=pa.date32();s=pa.string();i=pa.int32();l=pa.int64();f=pa.float64();b=pa.bool_()
    def schema(campos):return pa.schema(campos)
    key=[("intervalo_id",s)]
    return {
        "jornada":schema([("D",d),("plaza",s),("escenario",s),("zona",s),("T",t),("E",t),("offset_inicio_min",i),("offset_fin_min",i),("dia_iso",i),("festivo",b),("fuente_festivo",s),("lunes",b),("viernes",b)]),
        "intervalo":schema(key+[("inicio_utc",t),("fin_utc",t)]+[(k,i) for k in ("n","validos","invalidos","ausentes","duplicados","hueco_max")]+[("estado",s),("version",s)]),
        "vinculo":schema([("D",d),("escenario",s),("sujeto",s),("funcion",s)]+key+[("n",i),("hito",t),("fraccion",f),("minuto_inicio",i),("minuto_fin",i),("estado",s),("motivo",s)]),
        "metrica":schema(key+[(k,l) for k in ("O","Z","H","L","delta","d","A","B","R","GH","GL","D_c","D_inf","D_sup","U_c","U_inf","U_sup","ancho_D","ancho_U","V","Vmin","salto_abs","Q","F","C_op","M_c","M_inf","M_sup","G")]+[(k,i) for k in ("n","s","n_saltos","iH1","iH2","nH","iL1","iL2","nL","arriba","abajo","igual","cruces","n_ep_D","n_ep_U")]+[(k,f) for k in ("pos","balance","ef","ef_max","vol","vol_m1","RV_log","frac_arriba","frac_abajo","frac_igual","vel_neta","vel_abs","ritmo","conservacion")]+[("nulos",s)]),
        "episodio":schema(key+[("sentido",s),("ordinal",i),("inicio",i),("profundidad_indice",i),("ultimo",i),("recuperacion",i),("profundidad_ticks",l),("duracion",i),("censurado",b),("motivo",s)]),
        "incidencia":schema([("minuto_utc",t),("motivo",s),("filas",i),("duplicados",i)])
    }

def json_canon(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(",",":"))

def tabla_arrow(nombre,rows,schemas):
    import pyarrow as pa
    sc=schemas[nombre];rr=[]
    for r in sorted(rows,key=lambda r:tuple(r[c] for c in CLAVES[nombre])):
        r=dict(r)
        if set(r)!=set(sc.names):raise ValueError("Esquema distinto: "+nombre)
        if nombre=="metrica":r["nulos"]=json_canon(r["nulos"])
        # Arrow's coercion must not silently accept NaN, infinity or lossy integer input.
        for k,v in r.items():
            if v is None:continue
            typ=sc.field(k).type
            if pa.types.is_integer(typ) and type(v) is not int:raise ValueError("Entero exigido: "+k)
            if pa.types.is_floating(typ) and (type(v) not in (int,float) or not __import__("math").isfinite(v)):
                raise ValueError("Flotante inválido: "+k)
        rr.append(r)
    return pa.Table.from_pylist(rr,schema=sc)

def hash_file(path):
    with open(path,"rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def verificar_publicacion(path):
    p=Path(path)
    m=json.loads((p/"manifiesto.json").read_text())
    archivos={str(f.relative_to(p)) for f in p.rglob("*") if f.is_file()}-{"manifiesto.json"}
    if archivos!=set(m["salidas"]):raise ValueError("Inventario distinto")
    for name,h in m["salidas"].items():
        if hash_file(p/name)!=h:raise ValueError("Hash distinto: "+name)
    return m

def revision_verificada(revision):
    """Bind the executing source files to the local Git HEAD (synthetic checkout only)."""
    raiz=Path(__file__).resolve().parents[1]
    def git(*args):
        return subprocess.check_output(["git","-C",str(raiz),*args],stderr=subprocess.DEVNULL)
    try:
        head=git("rev-parse","HEAD").decode().strip()
        if revision!=head:raise ValueError("Revisión distinta de HEAD")
        for nombre in ("calendario_c02","medicion_c02","lector_c023","integracion_c023","publicacion_c023","estadistica_c023"):
            rel="caracterizacion/"+nombre+".py"
            if (raiz/rel).read_bytes()!=git("show",head+":"+rel):
                raise ValueError("Código distinto de revisión: "+rel)
    except (OSError,subprocess.CalledProcessError) as exc:
        raise ValueError("No se puede verificar la revisión ejecutada") from exc
    return head

def cerrar_escritores(writers):
    errores=[]
    for k,w in list(writers.items()):
        try:w.close()
        except BaseException as e:errores.append((k,e))
        finally:writers.pop(k)
    if errores:
        primero=errores[0][1]
        for k,e in errores[1:]:primero.add_note("Cierre adicional "+k+": "+repr(e))
        raise primero

def publicar_sintetico(origen,m,destino,revision,*,iterador=iterar_fechas):
    """Do not call with historical inputs. No C03 permission exists in this module.
    Lock serializes cooperating writers. Staging directory and final directory
    share the same filesystem. The manifest contains no private source path.
    """
    validar_manifiesto(m)
    if not isinstance(revision,str) or len(revision)!=40 or any(c not in "0123456789abcdef" for c in revision):
        raise ValueError("Revisión Git exacta exigida")
    revision=revision_verificada(revision)
    import pyarrow as pa
    import pyarrow.parquet as pq
    import tzdata
    p=Path(destino)
    if not p.parent.is_dir():raise ValueError("Directorio padre inexistente")
    lock=p.parent/("."+p.name+".lock")
    lock.mkdir()
    tmp=None;writers={};counts={k:0 for k in TABLAS}
    try:
        if p.exists() or p.is_symlink():raise FileExistsError(p)
        tmp=Path(tempfile.mkdtemp(prefix="."+p.name+".tmp-",dir=p.parent))
        z,huellas=cargar_zonas();sc=esquemas()
        year=None
        def cerrar():
            cerrar_escritores(writers)
        for fecha,t in iterador(origen,m,z):
            validar_tablas(t)
            if fecha.year!=year:
                cerrar();year=fecha.year
                carpeta=tmp/str(year);carpeta.mkdir()
                for k in TABLAS:writers[k]=pq.ParquetWriter(carpeta/(k+".parquet"),sc[k],compression="zstd")
            for k in TABLAS:
                table=tabla_arrow(k,t[k],sc)
                if table.num_rows:writers[k].write_table(table)
                counts[k]+=table.num_rows
        cerrar()
        salidas={str(f.relative_to(tmp)):hash_file(f) for f in sorted(tmp.rglob("*.parquet"))}
        # Deterministic scientific identity; operational clocks deliberately excluded.
        meta=dict(version="C02.3-sintetico-v1",revision=revision,entrada=m,escenarios=["BASE","LD16"],
                  entorno=dict(python=sys.version.split()[0],pyarrow=pa.__version__,tzdata=tzdata.__version__,
                  iana=tzdata.IANA_VERSION),tzif=huellas,conteos=counts,salidas=salidas,
                  reserva="2025–2026 no procesada",run_id=hashlib.sha256(json_canon(dict(m=m,revision=revision)).encode()).hexdigest())
        (tmp/"manifiesto.json").write_text(json_canon(meta)+"\n",encoding="utf-8")
        verificar_publicacion(tmp)
        if p.exists() or p.is_symlink():raise FileExistsError(p)
        os.rename(tmp,p);tmp=None
        return meta
    finally:
        original=sys.exception()
        errores=[]
        for tarea in (lambda:cerrar_escritores(writers),
                      lambda:shutil.rmtree(tmp) if tmp is not None else None,
                      lock.rmdir):
            try:tarea()
            except BaseException as e:errores.append(e)
        if errores:
            if original is not None:
                for e in errores:original.add_note("Limpieza adicional: "+repr(e))
            else:raise errores[0]
