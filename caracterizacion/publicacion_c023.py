"""C02.3C: typed local Parquet and immutable publication, synthetic only."""
import hashlib
import json
import os
import shutil
import sys
import tempfile
import subprocess
from pathlib import Path
from datetime import date, datetime
from itertools import groupby
from .calendario_c02 import cargar_zonas, HUELLAS
from .integracion_c023 import TABLAS, CLAVES, iterar_fechas, validar_tablas, fechas_esperadas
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
        "metrica":schema(key+[(k,l) for k in ("O","Z","H","L","cuerpo_inicial","delta","d","A","B","R","GH","GL","D_c","D_inf","D_sup","U_c","U_inf","U_sup","ancho_D","ancho_U","V","Vmin","salto_abs","Q","F","C_op","M_c","M_inf","M_sup","G")]+[(k,i) for k in ("n","s","n_saltos","iH1","iH2","nH","iL1","iL2","nL","arriba","abajo","igual","cruces","n_ep_D","n_ep_U")]+[(k,f) for k in ("pos","balance","ef","ef_max","vol","vol_m1","RV_log","frac_arriba","frac_abajo","frac_igual","vel_neta","vel_abs","ritmo","conservacion")]+[("nulos",s)]),
        "episodio":schema(key+[("sentido",s),("ordinal",i),("inicio",i),("profundidad_indice",i),("ultimo",i),("recuperacion",i),("profundidad_ticks",l),("duracion",i),("censurado",b),("motivo",s)]),
        "incidencia":schema([("minuto_utc",t),("motivo",s),("filas",i),("duplicados",i)]),
        "frontera":schema([("D",d),("escenario",s),("instante_utc",t),("izquierda_id",s),("derecha_id",s),("salto",l),("cuerpo_inicial",l),("ajuste_V",l),("ajuste_Q",l),("motivo",s)])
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

def serializar(x):
    if isinstance(x,(date,datetime)):return x.isoformat()
    raise TypeError(type(x).__name__)

def actualizar_huella(h,rows):
    for row in rows:
        h.update(json.dumps(row,default=serializar,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(",",":")).encode("utf-8")+b"\n")

def fecha_fila(k,r):
    if k in ("jornada","vinculo","frontera"):return r["D"]
    if k=="incidencia":return r["minuto_utc"].date()
    if k=="intervalo":return r["inicio_utc"].date()
    return date.fromisoformat(r["intervalo_id"][:10])

def identidad(meta):
    config={k:meta[k] for k in ("version","revision","entrada","escenarios","entorno","tzif","politica","claves")}
    return hashlib.sha256(json_canon(config).encode()).hexdigest()

def identidad_resultado(meta):
    return hashlib.sha256(json_canon({k:meta[k] for k in ("run_id","conteos","salidas","logicas")}).encode()).hexdigest()

def recibo(path):
    p=Path(path)
    return p.parent/(p.name+".manifest.sha256")

def verificar_publicacion(path,*,huella_esperada=None):
    """Re-read persisted data, not just hashes. Trust the external receipt or a
    caller-supplied independently retained digest; neither is a signature."""
    import pyarrow.parquet as pq
    p=Path(path);mf=p/"manifiesto.json"
    if huella_esperada is None:huella_esperada=recibo(p).read_text().strip()
    if hash_file(mf)!=huella_esperada:raise ValueError("Huella externa del manifiesto distinta")
    m=json.loads(mf.read_text())
    validar_manifiesto(m["entrada"])
    if m["version"]!="C02.3-sintetico-v3" or m["tzif"]!=HUELLAS or m["escenarios"]!=["BASE","LD16"] or m["claves"]!={k:list(v) for k,v in CLAVES.items()} or m["politica"]!="COBERTURA_ESTRICTA":
        raise ValueError("Configuración de publicación distinta")
    if m["run_id"]!=identidad(m) or m["resultado_id"]!=identidad_resultado(m):
        raise ValueError("Identidad distinta")
    fechas=list(fechas_esperadas(m["entrada"]))
    years=sorted({d.year for d in fechas})
    esperados={str(y)+"/"+k+".parquet" for y in years for k in TABLAS}
    archivos={str(f.relative_to(p)) for f in p.rglob("*") if f.is_file()}-{"manifiesto.json"}
    if archivos!=esperados or archivos!=set(m["salidas"]) or archivos!=set(m["logicas"]):
        raise ValueError("Inventario distinto")
    sc=esquemas();z,_=cargar_zonas();totales={k:0 for k in TABLAS}
    for y in years:
        grupos={};act={}
        def filas(pf,k,nombre):
            h=hashlib.sha256();n=0;prev=None
            for batch in pf.iter_batches(batch_size=4096):
                rows=batch.to_pylist()
                actualizar_huella(h,rows)
                for r in rows:
                    key=tuple(r[c] for c in CLAVES[k])
                    if prev is not None and key<=prev:raise ValueError("Clave repetida o desordenada: "+nombre)
                    prev=key;n+=1
                    if fecha_fila(k,r).year!=y:raise ValueError("Partición distinta")
                    if k=="metrica":r["nulos"]=json.loads(r["nulos"])
                    yield r
            if n!=pf.metadata.num_rows or {"filas":n,"sha256":h.hexdigest()}!=m["logicas"][nombre]:
                raise ValueError("Filas o huella lógica distinta: "+nombre)
            totales[k]+=n
        for k in TABLAS:
            nombre=str(y)+"/"+k+".parquet";f=p/nombre
            if hash_file(f)!=m["salidas"][nombre]:raise ValueError("Hash distinto: "+nombre)
            pf=pq.ParquetFile(f)
            if not pf.schema_arrow.equals(sc[k],check_metadata=True):raise ValueError("Esquema distinto: "+nombre)
            grupos[k]=iter(groupby(filas(pf,k,nombre),key=lambda r,k=k:fecha_fila(k,r)))
            act[k]=next(grupos[k],None)
        for d in (d for d in fechas if d.year==y):
            t={}
            for k in TABLAS:
                g=act[k];t[k]=[]
                if g is not None and g[0]==d:
                    t[k]=list(g[1]);act[k]=next(grupos[k],None)
                elif g is not None and g[0]<d:raise ValueError("Fecha fuera de agenda")
            validar_tablas(t,d,z)
        if any(g is not None for g in act.values()):raise ValueError("Filas fuera del periodo")
    if totales!=m["conteos"]:raise ValueError("Conteos persistidos distintos")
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
    tmp=None;writers={};counts={k:0 for k in TABLAS};logicas={};receipt_created=False;published=False
    try:
        if p.exists() or p.is_symlink() or recibo(p).exists() or recibo(p).is_symlink():raise FileExistsError(p)
        tmp=Path(tempfile.mkdtemp(prefix="."+p.name+".tmp-",dir=p.parent))
        z,huellas=cargar_zonas();sc=esquemas()
        year=None
        def cerrar():
            cerrar_escritores(writers)
        agenda=iter(fechas_esperadas(m))
        for fecha,t in iterador(origen,m,z):
            if fecha!=next(agenda,None):raise ValueError("Fecha omitida, repetida, extra o desordenada")
            validar_tablas(t,fecha,z)
            if fecha.year!=year:
                cerrar();year=fecha.year
                carpeta=tmp/str(year);carpeta.mkdir()
                for k in TABLAS:
                    writers[k]=pq.ParquetWriter(carpeta/(k+".parquet"),sc[k],compression="zstd")
                    logicas[str(year)+"/"+k+".parquet"]=[0,hashlib.sha256()]
            for k in TABLAS:
                table=tabla_arrow(k,t[k],sc)
                if table.num_rows:writers[k].write_table(table)
                counts[k]+=table.num_rows
                q=logicas[str(year)+"/"+k+".parquet"];q[0]+=table.num_rows
                actualizar_huella(q[1],table.to_pylist())
        if next(agenda,None) is not None:raise ValueError("Agenda incompleta")
        cerrar()
        salidas={str(f.relative_to(tmp)):hash_file(f) for f in sorted(tmp.rglob("*.parquet"))}
        # Deterministic scientific identity; operational clocks deliberately excluded.
        meta=dict(version="C02.3-sintetico-v3",revision=revision,entrada=m,escenarios=["BASE","LD16"],
                  entorno=dict(python=sys.version.split()[0],pyarrow=pa.__version__,tzdata=tzdata.__version__,
                  iana=tzdata.IANA_VERSION),tzif=huellas,conteos=counts,salidas=salidas,
                  reserva="2025–2026 no procesada",politica="COBERTURA_ESTRICTA",claves={k:list(v) for k,v in CLAVES.items()},
                  logicas={k:dict(filas=v[0],sha256=v[1].hexdigest()) for k,v in logicas.items()})
        meta["run_id"]=identidad(meta);meta["resultado_id"]=identidad_resultado(meta)
        (tmp/"manifiesto.json").write_text(json_canon(meta)+"\n",encoding="utf-8")
        digest=hash_file(tmp/"manifiesto.json")
        verificar_publicacion(tmp,huella_esperada=digest)
        if p.exists() or p.is_symlink():raise FileExistsError(p)
        with open(recibo(p),"x",encoding="ascii") as f:
            receipt_created=True;f.write(digest+"\n")
        os.rename(tmp,p);tmp=None;published=True
        return meta
    finally:
        original=sys.exception()
        errores=[]
        for tarea in (lambda:cerrar_escritores(writers),
                      lambda:shutil.rmtree(tmp) if tmp is not None else None,
                      lambda:recibo(p).unlink(missing_ok=True) if receipt_created and not published else None,
                      lock.rmdir):
            try:tarea()
            except BaseException as e:errores.append(e)
        if errores:
            if original is not None:
                for e in errores:original.add_note("Limpieza adicional: "+repr(e))
            else:raise errores[0]
