"""C02.3B: join calendar with coverage; one metric row per physical interval.
Only synthetic runner; the historical authorization gate remains closed.
"""
from datetime import date, datetime, timedelta
from itertools import groupby
from .calendario_c02 import construir_fecha, cargar_zonas, minutos, MIN
from .lector_c023 import validar_manifiesto, leer_acotado
from .medicion_c02 import medir_intervalo

TABLAS=("jornada","intervalo","vinculo","metrica","episodio","incidencia")
def id_intervalo(iv):
    return None if iv is None else "/".join(t.isoformat() for t in iv)

def fecha_tablas(d,zonas,registros):
    """registros: consolidated UTC minutes from one date; no imputation."""
    if any(t.date()!=d for t in registros):raise ValueError("Minuto de otra fecha")
    out={k:[] for k in TABLAS};ivs=set()
    for escenario in ("BASE","LD16"):
        a=construir_fecha(d,zonas,escenario)
        out["jornada"].extend(a["jornadas"]);ivs.update(a["intervalos"])
        for v in a["vinculos"]:
            v=dict(v);v["intervalo_id"]=id_intervalo(v.pop("intervalo"));out["vinculo"].append(v)
    for t,r in sorted(registros.items()):
        motivos=list(r["motivos"])
        if r["duplicados"]:motivos.append("DUPLICADOS_ADICIONALES")
        for motivo in motivos:
            out["incidencia"].append(dict(minuto_utc=t,motivo=motivo,filas=r["filas"],duplicados=r["duplicados"]))
    for t,e in sorted(ivs):
        n=minutos(t,e);b=[];invalidos=ausentes=duplicados=hueco=max_hueco=0
        for i in range(n):
            r=registros.get(t+i*MIN)
            if r is None:ausentes+=1
            else:
                duplicados+=r["duplicados"]
                if r["barra"] is None:invalidos+=1
                else:b.append(r["barra"])
            if r is None or r["barra"] is None:
                hueco+=1;max_hueco=max(max_hueco,hueco)
            else:hueco=0
        validos=len(b);estado="COMPLETA" if validos==n else "SIN_FILAS" if ausentes==n else "INCOMPLETA"
        if n!=validos+invalidos+ausentes:raise ValueError("Cobertura no cuadra")
        key=id_intervalo((t,e))
        out["intervalo"].append(dict(intervalo_id=key,inicio_utc=t,fin_utc=e,n=n,validos=validos,
            invalidos=invalidos,ausentes=ausentes,duplicados=duplicados,hueco_max=max_hueco,
            estado=estado,version="C02.2-v1"))
        if estado=="COMPLETA":
            z=medir_intervalo(b)
            out["metrica"].append(dict(intervalo_id=key,**z["metrica"],nulos=z["nulos"]))
            out["episodio"].extend(dict(intervalo_id=key,**ep) for ep in z["episodios"])
    validar_tablas(out)
    return out

CLAVES={"jornada":("D","plaza","escenario"),"intervalo":("intervalo_id",),
        "vinculo":("D","escenario","sujeto","funcion"),"metrica":("intervalo_id",),
        "episodio":("intervalo_id","sentido","ordinal"),"incidencia":("minuto_utc","motivo")}
def validar_tablas(out):
    for k,cols in CLAVES.items():
        keys=[tuple(r[c] for c in cols) for r in out[k]]
        if len(keys)!=len(set(keys)):raise ValueError("Clave duplicada: "+k)
    iv={r["intervalo_id"]:r for r in out["intervalo"]}
    links={r["intervalo_id"] for r in out["vinculo"] if r["intervalo_id"] is not None}
    if links!=set(iv):raise ValueError("Vínculos no cuadran")
    met={r["intervalo_id"]:r for r in out["metrica"]}
    if set(met)!={k for k,r in iv.items() if r["estado"]=="COMPLETA"}:raise ValueError("Métricas y cobertura no cuadran")
    for r in out["vinculo"]:
        k=r["intervalo_id"]
        if k is None:
            if r["estado"]!="NO_APLICA" or r["n"]!=0:raise ValueError("Vínculo vacío incoherente")
        elif r["n"]!=iv[k]["n"]:raise ValueError("Duración incompatible")
    for r in out["episodio"]:
        if r["intervalo_id"] not in met:raise ValueError("Episodio huérfano")
    for k,r in met.items():
        if r["n"]!=iv[k]["n"]:raise ValueError("Métrica con duración incompatible")
        if {c for c,v in r.items() if v is None}!=set(r["nulos"]):raise ValueError("Nulos sin motivo")

def iterar_fechas(origen,m,zonas):
    """One active UTC day at a time, including all weekdays with no records."""
    t0,t1=validar_manifiesto(m);d=t0.date();end=t1.date()
    grupos=iter(groupby(leer_acotado(origen,m,zonas["Europe/Helsinki"]),key=lambda v:v[0].date()))
    actual=next(grupos,None)
    while d<end:
        regs={}
        if actual is not None and actual[0]==d:
            regs=dict(actual[1]);actual=next(grupos,None)
        yield d,fecha_tablas(d,zonas,regs)
        d+=timedelta(days=1)
    if actual is not None:raise ValueError("Registros fuera del alcance")
