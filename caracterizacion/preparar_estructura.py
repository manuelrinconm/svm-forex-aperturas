"""P03B: estructura intraventana previa, sin etiquetas ni entrenamiento."""
import argparse
import json
import math
import shutil
import tempfile
from collections import deque
from decimal import Decimal
from pathlib import Path
from statistics import mean
from caracterizacion.preparar_aperturas import (
    HASH, BYTES, MIN, agenda, cargar, escribir, cobertura)
from caracterizacion.perfiles_sesion import aislar_prefijo, ventanas
from construir_preapertura import (
    FEATURES, calculo_pre, diferencias, volatilidad, escala_habitual)

NUEVAS = ("pre30_forma_inf","pre30_forma_sup","pre30_retroceso_inf_pips",
          "pre30_retroceso_sup_pips","pre30_concentracion_actividad",
          "pre30_desequilibrio_mechas","pre30_persistencia_5m")
CAMPOS = (*FEATURES, *NUEVAS)


def fechas(t,n):
    return [t-i*MIN for i in range(n+1,1,-1)]


def estructura(b):
    """30 velas enteras en decimas de pip; todas anteriores al corte."""
    if len(b)!=30:
        raise ValueError("Se requieren 30 velas")
    d,m,k,s,L,Lmin,mi,ms=map(int,ventanas(b,30)[0])
    rangos=[hi-lo for o,hi,lo,c in b]
    total=sum(rangos)
    up=sum(hi-max(o,c) for o,hi,lo,c in b)
    down=sum(min(o,c)-lo for o,hi,lo,c in b)
    bloques=[sum(rangos[i:i+5]) for i in range(0,30,5)]
    netos=[b[i+4][3]-b[i][0] for i in range(0,30,5)]
    signos=[(v>0)-(v<0) for v in netos if v]
    return dict(pre30_forma_inf=d/(d+ms) if d else 0.,
        pre30_forma_sup=d/(d+mi) if d else 0.,
        pre30_retroceso_inf_pips=mi/10 if d else None,
        pre30_retroceso_sup_pips=ms/10 if d else None,
        pre30_concentracion_actividad=max(bloques)/total if total else None,
        pre30_desequilibrio_mechas=abs(up-down)/total if total else None,
        pre30_persistencia_5m=abs(sum(signos))/len(signos) if signos else None)


def fila(d,plaza,t,bars,invalidos,hist):
    ts=fechas(t,121)
    n,i,a=cobertura(ts,bars,invalidos)
    corto=ts[-31:]
    nc,ic,ac=cobertura(corto,bars,invalidos)
    def precios(q):
        return [tuple(Decimal(v)/100000 for v in bars[k]) for k in q]
    values={k:None for k in CAMPOS}
    memoria=hist[plaza]
    previas=len(memoria)
    if nc==31:
        f01=math.log(1+volatilidad(diferencias(precios(corto))))
        values.update(F01=f01,F03=escala_habitual(f01,memoria))
        if n==121:
            values.update(calculo_pre(precios(ts),memoria))
        memoria.append(f01)
    if all(k in bars for k in ts[-30:]):
        values.update(estructura([bars[k] for k in ts[-30:]]))
    return dict(fecha=d.isoformat(),sesion=plaza,apertura_utc=t.isoformat(),
        corte_utc=(t-MIN).isoformat(),pre121_validos=n,pre121_invalidos=i,
        pre121_ausentes=a,pre31_validos=nc,pre31_invalidos=ic,
        pre31_ausentes=ac,historia_previa=previas,**values)


def ejecutar(path,auditoria,salida):
    meta=json.loads(auditoria.read_text(encoding="utf-8"))["meta"]
    if (meta["sha256_prefijo"],int(meta["bytes_prefijo"]),meta["zona"],meta["sello"])!=(HASH,BYTES,"Europe/Helsinki","inicio"):
        raise ValueError("Fuente incompatible con P01")
    if salida.exists():
        raise FileExistsError(salida)
    salida.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix=".p03-",dir=salida.parent))
    try:
        prefijo=tmp/"prefijo.csv"
        aislar_prefijo(path,prefijo,meta)
        eventos=sorted(agenda(),key=lambda e:e[2])
        wanted={q for d,s,t in eventos for q in fechas(t,121)}
        bars,invalidos=cargar(prefijo,wanted)
        prefijo.unlink()
        hist={s:deque(maxlen=60) for d,s,t in eventos}
        rows=[fila(d,s,t,bars,invalidos,hist) for d,s,t in eventos]
        if len(rows)!=7044:
            raise ValueError("Agenda inesperada")
        digest=escribir(tmp/"predictores_estructura.csv",rows,list(rows[0]))
        man=dict(version="P03B.0",periodo="2016-2024",sha256_prefijo=HASH,
            reloj_confirmado=False,estado="provisional; no entrenar",
            prediccion="T-1",eventos=len(rows),variables=list(CAMPOS),
            no_nulos={k:sum(r[k] is not None for r in rows) for k in CAMPOS},
            por_sesion={s:{k:sum(r[k] is not None for r in rows if r["sesion"]==s)
                for k in CAMPOS} for s in hist},
            sha256_salidas={"predictores_estructura.csv":digest},
            notas=["No etiquetas ni OHLC original publicado.",
                   "F01/F03 pueden existir con 31 velas; resto de F exige 121.",
                   "Estructura exige 30; faltantes matematicos sin imputacion.",
                   "Historial F03 se actualiza despues del evento sin consultar objetivos."])
        (tmp/"manifiesto.json").write_text(json.dumps(man,indent=2,ensure_ascii=False),encoding="utf-8")
        tmp.rename(salida)
        return man
    except BaseException:
        shutil.rmtree(tmp,ignore_errors=True)
        raise


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",type=Path,required=True)
    p.add_argument("--auditoria",type=Path,required=True)
    p.add_argument("--salida",type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(ejecutar(a.csv,a.auditoria,a.salida),indent=2,ensure_ascii=False))


if __name__=="__main__":
    main()
