"""C02.3D: descriptive primitives, no fitting or selection."""
from math import floor,ceil,isfinite
from datetime import date
import hashlib

def cuantil7(valores,p):
    if not 0<=p<=1:raise ValueError("Probabilidad fuera de rango")
    x=sorted(valores)
    if any(type(v) not in (int,float) or not isfinite(v) for v in x):raise ValueError("Valor no finito")
    if not x:return None
    w=(len(x)-1)*p;j=floor(w)
    return x[j]+(w-j)*(x[min(j+1,len(x)-1)]-x[j])

def observaciones(vinculos,metricas,escenario,sujeto,funcion,campo):
    """One role per agenda date; never duplicate a physical interval in one view.
    None retains missing, nonapplicable and undefined dates.
    """
    met={r["intervalo_id"]:r for r in metricas}
    if len(met)!=len(metricas):raise ValueError("Métrica duplicada")
    out={};fisicos=set()
    for r in vinculos:
        if (r["escenario"],r["sujeto"],r["funcion"])!=(escenario,sujeto,funcion):continue
        d=r["D"];k=r["intervalo_id"]
        if d in out or k is not None and k in fisicos:raise ValueError("Fecha o alias duplicado")
        if k is not None:fisicos.add(k)
        out[d]=met[k][campo] if k in met else None
    return out

def indices_bloques(fechas,L,B,semilla):
    """Shared date indices, stratified by year, no circular wrap.
    A complete chronological Monday–Friday agenda is required.
    """
    import numpy as np
    from datetime import timedelta
    fechas=list(fechas)
    if not fechas or L<1 or B<1 or fechas!=sorted(set(fechas)) or any(d.weekday()>4 for d in fechas):
        raise ValueError("Agenda inválida")
    esperadas=[];d=fechas[0]
    while d<=fechas[-1]:
        if d.weekday()<5:esperadas.append(d)
        d+=timedelta(days=1)
    if fechas!=esperadas:raise ValueError("Agenda incompleta")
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
