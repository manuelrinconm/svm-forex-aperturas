"""C02.3B: join calendar with coverage; one metric row per physical interval.
Only synthetic runner; the historical authorization gate remains closed.
"""
from datetime import date, datetime, timedelta
from math import isfinite
from itertools import groupby, pairwise
from .calendario_c02 import construir_fecha, cargar_zonas, minutos, MIN, UTC
from .lector_c023 import validar_manifiesto, leer_acotado
from .medicion_c02 import medir_intervalo, I64

TABLAS=("jornada","intervalo","vinculo","metrica","episodio","incidencia","frontera")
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
            estado=estado,version="C02.2-v2"))
        if estado=="COMPLETA":
            z=medir_intervalo(b)
            out["metrica"].append(dict(intervalo_id=key,**z["metrica"],nulos=z["nulos"]))
            out["episodio"].extend(dict(intervalo_id=key,**ep) for ep in z["episodios"])
    out["frontera"]=fronteras(out["vinculo"],out["intervalo"],out["metrica"])
    validar_tablas(out,d,zonas)
    return out

CLAVES={"jornada":("D","plaza","escenario"),"intervalo":("intervalo_id",),
        "vinculo":("D","escenario","sujeto","funcion"),"metrica":("intervalo_id",),
        "episodio":("intervalo_id","sentido","ordinal"),"incidencia":("minuto_utc","motivo"),"frontera":("D","escenario","instante_utc")}
def fronteras(vinculos,intervalos,metricas):
    """One transition per adjacent phase and scenario; not an additional observation
    of market movement. Shared physical intervals remain stored once.
    """
    iv={r["intervalo_id"]:r for r in intervalos}
    met={r["intervalo_id"]:r for r in metricas}
    grupos={}
    for v in vinculos:
        if v["funcion"].startswith("FASE_"):
            grupos.setdefault((v["D"],v["escenario"]),[]).append(v)
    out=[]
    for (d,esc),vs in sorted(grupos.items()):
        vs=sorted(vs,key=lambda v:v["funcion"])
        for a,b in pairwise(vs):
            ka,kb=a["intervalo_id"],b["intervalo_id"]
            if iv[ka]["fin_utc"]!=iv[kb]["inicio_utc"]:
                raise ValueError("Fases no contiguas")
            x,y=met.get(ka),met.get(kb)
            motivo=None if x is not None and y is not None else (
                "AMBAS_INCOMPLETAS" if x is None and y is None else "IZQUIERDA_INCOMPLETA" if x is None else "DERECHA_INCOMPLETA")
            g=None if motivo else y["O"]-x["Z"]
            c=None if y is None else y["cuerpo_inicial"]
            dv=None if motivo else abs(g+c)-abs(c)
            dq=None if motivo else (g+c)**2-c*c
            if any(v is not None and abs(v)>I64 for v in (g,c,dv,dq)):
                raise OverflowError("Frontera no cabe en int64")
            out.append(dict(D=d,escenario=esc,instante_utc=iv[kb]["inicio_utc"],
                izquierda_id=ka,derecha_id=kb,salto=g,cuerpo_inicial=c,ajuste_V=dv,ajuste_Q=dq,motivo=motivo))
    return out

def fechas_esperadas(m):
    a,b=validar_manifiesto(m);d=a.date()
    while d<b.date():
        yield d
        d+=timedelta(days=1)

def plan_fecha(d,zonas):
    jornadas=[];vinculos=[];intervalos=set()
    for esc in ("BASE","LD16"):
        a=construir_fecha(d,zonas,esc)
        jornadas.extend(a["jornadas"]);intervalos.update(a["intervalos"])
        for v in a["vinculos"]:
            v=dict(v);v["intervalo_id"]=id_intervalo(v.pop("intervalo"));vinculos.append(v)
    return jornadas,vinculos,{id_intervalo(i):i for i in intervalos}

def validar_tablas(out,d=None,zonas=None):
    if set(out)!=set(TABLAS):raise ValueError("Tablas distintas del contrato")
    for k,cols in CLAVES.items():
        keys=[tuple(r[c] for c in cols) for r in out[k]]
        if len(keys)!=len(set(keys)):raise ValueError("Clave duplicada: "+k)
    fechas={r["D"] for k in ("jornada","vinculo","frontera") for r in out[k]}
    fechas.update(r["inicio_utc"].date() for r in out["intervalo"])
    fechas.update(r["minuto_utc"].date() for r in out["incidencia"])
    if d is None:
        if len(fechas)!=1:raise ValueError("Fecha del lote no identificable")
        d=next(iter(fechas))
    if type(d) is not date or fechas-{d}:raise ValueError("Fecha del lote distinta")
    if zonas is None:zonas=cargar_zonas()[0]
    j,v,plan=plan_fecha(d,zonas)
    for k,esperado in (("jornada",j),("vinculo",v)):
        key=lambda r:tuple(r[c] for c in CLAVES[k])
        if sorted(out[k],key=key)!=sorted(esperado,key=key):
            raise ValueError("Agenda o vínculos distintos: "+k)
    iv={r["intervalo_id"]:r for r in out["intervalo"]}
    if set(iv)!=set(plan):raise ValueError("Intervalos físicos distintos del plan")
    for k,r in iv.items():
        t,e=plan[k]
        if (r["inicio_utc"],r["fin_utc"])!=(t,e) or r["n"]!=minutos(t,e):
            raise ValueError("Extremos o duración no coinciden")
        for c in ("n","validos","invalidos","ausentes","duplicados","hueco_max"):
            if type(r[c]) is not int or r[c]<0:raise ValueError("Cobertura no entera o negativa")
        n=r["n"];validos=r["validos"];perdidos=r["invalidos"]+r["ausentes"]
        estado="COMPLETA" if validos==n else "SIN_FILAS" if r["ausentes"]==n else "INCOMPLETA"
        if validos+perdidos!=n or r["estado"]!=estado or not int(perdidos>0)<=r["hueco_max"]<=perdidos:
            raise ValueError("Cobertura incoherente")
    met={r["intervalo_id"]:r for r in out["metrica"]}
    if set(met)!={k for k,r in iv.items() if r["estado"]=="COMPLETA"}:raise ValueError("Métricas y cobertura no cuadran")
    episodios={}
    for r in out["episodio"]:
        k=r["intervalo_id"];s=r["sentido"]
        if k not in met or s not in ("D","U"):raise ValueError("Episodio huérfano o sentido inválido")
        n=met[k]["n"];a=r["inicio"];p=r["profundidad_indice"];u=r["ultimo"];rec=r["recuperacion"]
        if not 1<=a<=p<=u<=n or r["profundidad_ticks"]<=0:raise ValueError("Índices o profundidad inválidos")
        if r["duracion"]!=u-a+1:raise ValueError("Duración de episodio inválida")
        if r["censurado"] is True:
            if rec is not None or u!=n or r["motivo"]!="CENSURA_FINAL":raise ValueError("Censura incoherente")
        elif r["censurado"] is not False or rec!=u+1 or rec>n or r["motivo"] is not None:
            raise ValueError("Recuperación incoherente")
        episodios.setdefault((k,s),[]).append(r)
    orientados=("F","C_op","M_c","M_inf","M_sup","G","conservacion")
    for k,r in met.items():
        if r["n"]!=iv[k]["n"]:raise ValueError("Métrica con duración incompatible")
        if r["delta"]!=r["Z"]-r["O"] or r["s"]!=(r["delta"]>0)-(r["delta"]<0) or r["d"]!=abs(r["delta"]):
            raise ValueError("Signo o desplazamiento incoherente")
        if not r["L"]<=min(r["O"],r["Z"])<=max(r["O"],r["Z"])<=r["H"]:raise ValueError("Extremos incoherentes")
        if (r["A"],r["B"],r["R"],r["GH"],r["GL"])!=(r["H"]-r["O"],r["O"]-r["L"],r["H"]-r["L"],r["H"]-r["Z"],r["Z"]-r["L"]):
            raise ValueError("Geometría incoherente")
        esperados={c:"DENOMINADOR_CERO" for c,den in (("pos",r["R"]),("balance",r["R"]),("ef",r["V"]),("ef_max",r["Vmin"])) if not den}
        if not r["s"]:esperados.update({c:"SIN_SIGNO" for c in orientados})
        if r["nulos"]!=esperados or {c for c,v in r.items() if v is None}!=set(esperados):
            raise ValueError("Nulos o causas incoherentes")
        if any(type(v) is float and not isfinite(v) for v in r.values()):raise ValueError("Métrica no finita")
        for sentido,campo,prof in (("D","n_ep_D","D_c"),("U","n_ep_U","U_c")):
            ep=sorted(episodios.get((k,sentido),[]),key=lambda x:x["ordinal"])
            if [x["ordinal"] for x in ep]!=list(range(1,r[campo]+1)) or max((x["profundidad_ticks"] for x in ep),default=0)!=r[prof]:
                raise ValueError("Episodios no conciliados")
            if any(x["recuperacion"] is None or x["recuperacion"]>=y["inicio"] for x,y in zip(ep,ep[1:])):
                raise ValueError("Episodios superpuestos")
    esperadas=fronteras(out["vinculo"],out["intervalo"],out["metrica"])
    if sorted(out["frontera"],key=lambda x:(x["D"],x["escenario"],x["instante_utc"]))!=esperadas:
        raise ValueError("Fronteras no conciliadas")
    for r in out["incidencia"]:
        t=r["minuto_utc"]
        if t.utcoffset()!=timedelta(0) or t.second or t.microsecond or not r["motivo"] or type(r["filas"]) is not int or r["filas"]<1 or r["duplicados"]!=r["filas"]-1:
            raise ValueError("Incidencia incoherente")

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
