"""C02.3D: descriptive primitives, no fitting or selection."""
from math import floor,ceil,isfinite
from datetime import date,timedelta
from .calendario_c02 import INICIO,FIN
import hashlib

def cuantil7(valores,p):
    if not 0<=p<=1:raise ValueError("Probabilidad fuera de rango")
    x=sorted(valores)
    if any(type(v) not in (int,float) or not isfinite(v) for v in x):raise ValueError("Valor no finito")
    if not x:return None
    w=(len(x)-1)*p;j=floor(w)
    a,b=x[j],x[min(j+1,len(x)-1)];f=w-j
    v=(1-f)*a+f*b if a<0<b else a+f*(b-a)
    if not isfinite(v):raise ValueError("Cuantil no finito")
    return v

def agenda_exacta(inicio,fin_exclusivo):
    if type(inicio) is not date or type(fin_exclusivo) is not date or not INICIO<=inicio<fin_exclusivo<=FIN:
        raise ValueError("Dominio de fechas inválido")
    return [inicio+timedelta(days=i) for i in range((fin_exclusivo-inicio).days) if (inicio+timedelta(days=i)).weekday()<5]

def observaciones(vinculos,metricas,escenario,sujeto,funcion,campo,*,inicio,fin_exclusivo):
    """Reduced numeric view only. Use vista_estados for denominator accounting."""
    met={r["intervalo_id"]:r for r in metricas}
    if len(met)!=len(metricas):raise ValueError("Métrica duplicada")
    out={};fisicos=set()
    for r in vinculos:
        if (r["escenario"],r["sujeto"],r["funcion"])!=(escenario,sujeto,funcion):continue
        d=r["D"];k=r["intervalo_id"]
        if type(d) is not date or d in out or k is not None and k in fisicos:raise ValueError("Fecha o alias duplicado/inválido")
        if k is not None:fisicos.add(k)
        out[d]=met[k][campo] if k in met else None
    if sorted(out)!=agenda_exacta(inicio,fin_exclusivo):raise ValueError("Agenda incompleta o extra")
    return dict(sorted(out.items()))

def vista_estados(vinculos,intervalos,metricas,escenario,sujeto,funcion,campo,*,inicio,fin_exclusivo):
    """Preserve nonapplicability, missing coverage and mathematical null separately."""
    valores=observaciones(vinculos,metricas,escenario,sujeto,funcion,campo,inicio=inicio,fin_exclusivo=fin_exclusivo)
    iv={r["intervalo_id"]:r for r in intervalos};met={r["intervalo_id"]:r for r in metricas}
    if len(iv)!=len(intervalos):raise ValueError("Intervalo duplicado")
    out={}
    for r in vinculos:
        if (r["escenario"],r["sujeto"],r["funcion"])!=(escenario,sujeto,funcion):continue
        d=r["D"];k=r["intervalo_id"];valor=valores[d]
        if k is None:
            if r["estado"]!="NO_APLICA":raise ValueError("Vínculo incoherente")
            estado="NO_APLICA";motivo=r["motivo"]
        else:
            if k not in iv:raise ValueError("Intervalo huérfano")
            estado=iv[k]["estado"];motivo=None
            if estado not in ("COMPLETA","INCOMPLETA","SIN_FILAS") or (estado=="COMPLETA")!=(k in met):
                raise ValueError("Cobertura y métricas incoherentes")
            if estado=="COMPLETA" and valor is None:
                motivo=met[k]["nulos"][campo]
            elif estado!="COMPLETA":motivo=estado
        out[d]=dict(intervalo_id=k,estado=estado,valor=valor,motivo=motivo)
    return dict(sorted(out.items()))

def indices_bloques(fechas,L,B,semilla,*,inicio,fin_exclusivo):
    """Shared date indices, stratified by year, no circular wrap."""
    import numpy as np
    fechas=list(fechas)
    if not fechas or type(L) is not int or type(B) is not int or L<1 or B<1 or any(type(d) is not date for d in fechas):
        raise ValueError("Agenda inválida")
    if fechas!=agenda_exacta(inicio,fin_exclusivo):raise ValueError("Agenda incompleta o extra")
    anos={}
    for i,d in enumerate(fechas):anos.setdefault(d.year,[]).append(i)
    if any(len(v)<L for v in anos.values()):raise ValueError("Año con menos de L fechas")
    rng=np.random.Generator(np.random.PCG64(semilla))
    out=np.empty((B,len(fechas)),dtype="<i4")
    for i in range(B):
        k=0
        for v in anos.values():
            starts=rng.integers(0,len(v)-L+1,size=ceil(len(v)/L))
            ids=[v[int(s)+j] for s in starts for j in range(L)][:len(v)]
            out[i,k:k+len(v)]=ids;k+=len(v)
    return out,hashlib.sha256(out.tobytes(order="C")).hexdigest()
