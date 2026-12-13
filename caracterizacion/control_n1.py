"""Piloto N1: reflejos por minuto sobre calendario UTC común.
Solo perfiles de cierres (d,m), rejilla previa r=1, sin p-valores confirmatorios.
"""
import argparse
import csv
import json
import shutil
import tempfile
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

from caracterizacion.auditar_datos import sesiones, INICIO, FIN, MINUTO
from caracterizacion.caracterizar_sesiones import leer_dias
from caracterizacion.perfiles_sesion import aislar_prefijo, HORIZONTES


def reflejar_dia(barras, replicas, rng):
    """Una transformación por minuto UTC, compartida por todas las plazas.
    Fila 0 observada; cada otra fila usa signos independientes.
    Retorna tiempos, aperturas y cierres relativos por bloque contiguo.
    No se construye ni se interpreta OHLC sintético: control exclusivo de cierres.
    """
    tiempos=sorted(barras)
    b=np.array([barras[t] for t in tiempos],dtype=np.int64)
    o,c=b[:,0],b[:,3]
    cortes=[0]+[i for i in range(1,len(tiempos))
                if tiempos[i]-tiempos[i-1]!=MINUTO]+[len(tiempos)]
    signos=np.ones((replicas+1,len(tiempos)),dtype=np.int64)
    signos[1:]=2*rng.integers(0,2,size=(replicas,len(tiempos)),dtype=np.int64)-1
    O=np.empty_like(signos); C=np.empty_like(signos)
    for a,z in zip(cortes,cortes[1:]):
        body=c[a:z]-o[a:z]
        delta=np.r_[body[0],np.diff(c[a:z])]
        s=signos[:,a:z]
        C[:,a:z]=np.cumsum(s*delta,axis=1)
        O[:,a:z]=C[:,a:z]-s*body
        if not np.all(np.abs(C[:,a]-O[:,a])==abs(body[0])):
            raise ValueError("Magnitud inicial alterada")
        if not np.all(np.abs(np.diff(C[:,a:z],axis=1))==np.abs(delta[1:])):
            raise ValueError("Magnitudes alteradas")
        if not np.all(np.abs(C[:,a:z]-O[:,a:z])==np.abs(body)):
            raise ValueError("Cuerpo alterado")
    return tiempos,O,C


def unir(A,B):
    """Resumen asociativo de dos segmentos consecutivos y no solapados.
    min, max, caída máxima ordenada, subida máxima ordenada.
    """
    lo,hi,down,up=A
    l,r,d,u=B
    return (np.minimum(lo,l),np.maximum(hi,r),
            np.maximum(np.maximum(down,d),hi-l),
            np.maximum(np.maximum(up,u),r-lo))


def preparar(x):
    """Tabla de segmentos de longitud potencia de dos para todos los inicios."""
    cero=np.zeros_like(x)
    tabla=[(x,x,cero,cero)]
    paso=1
    while 2*paso<=x.shape[1]:
        t=tabla[-1]
        tabla.append(unir(tuple(v[:,:-paso] for v in t),
                          tuple(v[:,paso:] for v in t)))
        paso*=2
    return tabla


def dm(x,h,tabla=None):
    """Desplazamiento y retroceso orientado; O(log h) operaciones vectoriales.
    Divide cada ventana de h+1 niveles en bloques disjuntos.
    """
    if not 1<=h<x.shape[1]: raise ValueError("Horizonte inválido")
    if tabla is None: tabla=preparar(x)
    n=x.shape[1]-h
    restante=h+1; offset=0; acc=None
    while restante:
        j=restante.bit_length()-1
        bloque=tuple(v[:,offset:offset+n] for v in tabla[j])
        acc=bloque if acc is None else unir(acc,bloque)
        paso=1<<j
        offset+=paso;restante-=paso
    neto=x[:,h:]-x[:,:n]
    d=np.abs(neto)
    m=np.where(neto>0,acc[2],np.where(neto<0,acc[3],-1))
    return d,m


def conteos(d,m,A,B):
    """Recuento de la rejilla y del denominador de magnitud; no pondera cortes."""
    out=np.empty((d.shape[0],len(A),len(B)+1),dtype=np.int64)
    for i,a in enumerate(A):
        mask=(d>=a)&(d>0)
        out[:,i,-1]=mask.sum(axis=1)
        for j,b in enumerate(B):
            out[:,i,j]=(mask&(m<=b)).sum(axis=1)
    return out


def leer_esperadas(auditoria):
    with (auditoria/"cobertura_sesiones.csv").open(encoding="utf-8",newline="") as f:
        return {(r["fecha"],r["sesion"]) for r in csv.DictReader(f) if r["completa"]=="True"}


def emitir(tmp,acum,ns,rej,replicas,referencia):
    # Validación externa contra perfil real v1.0.1, sin recalibrar la rejilla.
    with referencia.open(encoding="utf-8",newline="") as f:
        ref={(r["periodo"],r["sesion"],int(r["h"]),
              round(float(r["a_pips"])*10),round(float(r["b_pips"])*10)):
             (int(r["n"]),float(r["media_fraccion"]))
             for r in csv.DictReader(f) if float(r["r"])==1.0}
    periodos={}
    for (year,p,h),v in acum.items():
        per="2016–2019" if year<=2019 else "2020–2024"
        key=(per,p,h)
        if key not in periodos: periodos[key]=[0,np.zeros_like(v)]
        periodos[key][0]+=ns[(year,p,h)]
        periodos[key][1]+=v
    vistos=set()
    for (per,p,h),(n,v) in periodos.items():
        for i,a in enumerate(rej[str(h)]["d_ticks"]):
            for j,b in enumerate(rej[str(h)]["m_ticks"]):
                key=(per,p,h,a,b)
                nr,f=ref[key]
                if n!=nr or abs(v[0,i,j]/(n*(541-h))-f)>1e-10:
                    raise ValueError(f"Perfil observado difiere de v1: {key}")
                vistos.add(key)
    if vistos!=set(ref): raise ValueError("Rejilla de referencia incompleta")
    cols=["periodo","sesion","h","a_pips","b_pips","sesiones",
          "real_fraccion","nulo_media","nulo_p05","nulo_p95","diferencia_pp",
          "real_fraccion_magnitud","nulo_media_magnitud",
          "real_condicional","nulo_media_condicional","nulo_p05_condicional",
          "nulo_p95_condicional","diferencia_condicional_pp","replicas_condicional_validas"]
    grupos=[(str(y),p,h,ns[(y,p,h)],v) for (y,p,h),v in acum.items()]
    grupos += [(per,p,h,n,v) for (per,p,h),(n,v) in periodos.items()]
    # Guardar recuentos de cada réplica para contrastes posteriores reproducibles.
    np.savez_compressed(tmp/"recuentos_replicas.npz",
        ids=np.asarray([(per,p,str(h),str(n)) for per,p,h,n,v in grupos]),
        **{f"g{i}":v for i,(per,p,h,n,v) in enumerate(grupos)})
    with (tmp/"control_n1.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
        for per,p,h,n,v in grupos:
            N=n*(541-h)
            for i,a in enumerate(rej[str(h)]["d_ticks"]):
                denom=v[:,i,-1]
                for j,b in enumerate(rej[str(h)]["m_ticks"]):
                    r=v[:,i,j]/N
                    q=np.divide(v[:,i,j],denom,out=np.full(replicas+1,np.nan),where=denom>0)
                    valid=q[1:][np.isfinite(q[1:])]
                    qm=float(np.mean(valid)) if len(valid) else None
                    w.writerow(dict(periodo=per,sesion=p,h=h,a_pips=a/10,b_pips=b/10,sesiones=n,
                        real_fraccion=r[0],nulo_media=float(np.mean(r[1:])),
                        nulo_p05=float(np.quantile(r[1:],.05)),nulo_p95=float(np.quantile(r[1:],.95)),
                        diferencia_pp=100*(r[0]-np.mean(r[1:])),
                        real_fraccion_magnitud=denom[0]/N,nulo_media_magnitud=float(np.mean(denom[1:]/N)),
                        real_condicional=q[0] if np.isfinite(q[0]) else None,nulo_media_condicional=qm,
                        nulo_p05_condicional=float(np.quantile(valid,.05)) if len(valid) else None,
                        nulo_p95_condicional=float(np.quantile(valid,.95)) if len(valid) else None,
                        diferencia_condicional_pp=100*(q[0]-qm) if qm is not None and np.isfinite(q[0]) else None,
                        replicas_condicional_validas=len(valid)))
    return len(vistos)


def ejecutar(path,auditoria,perfiles,salida,replicas,semilla):
    if salida.exists(): raise FileExistsError(salida)
    if not 2<=replicas<=500: raise ValueError("Replicas entre 2 y 500")
    meta=json.loads((auditoria/"resumen_auditoria.json").read_text(encoding="utf-8"))["meta"]
    man=json.loads((perfiles/"manifiesto.json").read_text(encoding="utf-8"))
    esperadas=leer_esperadas(auditoria)
    if (man["sha256_prefijo"]!=meta["sha256_prefijo"] or
        man["sesiones"]!=len(esperadas) or man["zona"]!=meta["zona"] or
        man["sello"]!=meta["sello"] or man["horizontes"]!=list(HORIZONTES)):
        raise ValueError("Manifiesto incompatible")
    rej=man["rejilla_calibracion_2016_2019"]
    agenda=sesiones(INICIO,FIN);rng=np.random.default_rng(semilla)
    acum={};ns=defaultdict(int);hechas=set();year=None
    salida.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix=".n1-",dir=salida.parent))
    try:
        pref=tmp/"prefijo.csv";aislar_prefijo(path,pref,meta)
        for dia,barras in leer_dias(pref,meta):
            if dia.year!=year:
                year=dia.year;print(f"N1 {year}...",flush=True)
            sesiones_dia=agenda.get(dia,[])
            if not sesiones_dia: continue
            tiempos,O,C=reflejar_dia(barras,replicas,rng)
            idx={t:i for i,t in enumerate(tiempos)}
            for s in sesiones_dia:
                key=(s["fecha"],s["sesion"])
                t=datetime.fromisoformat(s["apertura_utc"])
                ind=[idx.get(t+i*MINUTO) for i in range(540)]
                completa=all(i is not None for i in ind)
                if completa!=(key in esperadas): raise ValueError(f"Cobertura distinta {key}")
                if not completa: continue
                i=ind[0]
                if ind!=list(range(i,i+540)): raise ValueError("Sesión no contigua")
                x=np.column_stack((O[:,i],C[:,i:i+540]))
                tabla=preparar(x);hechas.add(key)
                for h in HORIZONTES:
                    d,m=dm(x,h,tabla)
                    A=rej[str(h)]["d_ticks"];B=rej[str(h)]["m_ticks"]
                    v=conteos(d,m,A,B)
                    k=(year,s["sesion"],h)
                    if k not in acum: acum[k]=np.zeros_like(v)
                    acum[k]+=v;ns[k]+=1
        if hechas!=esperadas: raise ValueError("Sesiones incompletas")
        pref.unlink()
        nref=emitir(tmp,acum,ns,rej,replicas,perfiles/"comparacion_perfiles.csv")
        manifest=dict(version="1.0",control="N1 cierres, rejilla exploratoria previa r=1",
            periodo="2016–2024",sha256_prefijo=meta["sha256_prefijo"],
            sesiones=len(hechas),replicas=replicas,semilla=semilla,
            generador=type(rng.bit_generator).__name__,numpy=np.__version__,
            horizontes=HORIZONTES,rejilla=rej,
            ventanas_observadas=len(hechas)*sum(541-h for h in HORIZONTES),
            celdas_observadas_validadas_con_v1=nref,
            notas=["Una realización común por día UTC y réplica; huecos reinician la trayectoria.",
                   "Conserva magnitud de retorno cierre-cierre y cuerpo por minuto; no genera OHLC.",
                   "P05/P95 son cuantiles de réplicas, no intervalos de confianza.",
                   "Rejilla derivada de datos observados: piloto descriptivo, sin p-valor confirmatorio.",
                   "No incluye k, cotas intravela, N2/N3 ni contraste de soporte completo.",
                   "Sin etiquetas, trading ni acceso a reserva 2025–2026."])
        (tmp/"manifiesto_n1.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
        tmp.rename(salida)
        print(json.dumps(manifest,ensure_ascii=False,indent=2))
    except BaseException:
        shutil.rmtree(tmp,ignore_errors=True);raise


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",type=Path,required=True)
    p.add_argument("--auditoria",type=Path,required=True)
    p.add_argument("--perfiles",type=Path,required=True)
    p.add_argument("--salida",type=Path,required=True)
    p.add_argument("--replicas",type=int,default=39)
    p.add_argument("--semilla",type=int,default=20261212)
    a=p.parse_args()
    ejecutar(a.csv,a.auditoria,a.perfiles,a.salida,a.replicas,a.semilla)

if __name__=="__main__":
    main()
