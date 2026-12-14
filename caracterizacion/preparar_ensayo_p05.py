"""P05.1/2: preparar entradas y particiones, sin ajuste ni reserva."""
import argparse
import csv
import hashlib
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from caracterizacion.preparar_aperturas import agenda

KEY=("fecha","sesion","apertura_utc")
FEATURES=("A30","R","E30","X30")
TARGETS=("d_pips","u_inf","u_sup")
MIN=timedelta(minutes=1)
HASHES={
    "cobertura.csv":"bbac826f2b3dca7672fc7dabf24bdd47a7c39aea90ba9289dcf9c63d0255876d",
    "predictores_candidatos.csv":"5d1e6170747c4c6102b6f4368c402dc4cfad5fa1819cd0336cc374477a7be06c",
    "objetivos_v2.csv":"7518958367494bca5631235f5ddd13444d5bbd8acfa9660eef4b27741478926e"}
SOURCE="c36d82f003c9cdbfef264e93e00f83880e13c795"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def leer(path):
    with path.open(newline="",encoding="utf-8") as f:
        reader=csv.DictReader(f)
        rows={}
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError("Fila CSV incompleta")
            k=tuple(row[x] for x in KEY)
            if k in rows:
                raise ValueError("Clave duplicada")
            rows[k]=row
        return rows


def cobertura(c,h):
    n,i,a=(int(c[f"pre{h}_{k}"]) for k in ("validos","invalidos","ausentes"))
    if min(n,i,a)<0 or n+i+a!=h:
        raise ValueError("Cobertura previa incoherente")
    return n,i,a


def entradas(c,x):
    # Esta funcion no recibe etiquetas ni utiliza post30/elegible retrospectivo.
    t=datetime.fromisoformat(c["apertura_utc"])
    if t.utcoffset()!=timedelta(0) or not 2016<=t.year<=2024:
        raise ValueError("Ancla fuera del periodo o UTC")
    cut=t-MIN
    if c["fecha_utc"]!=t.date().isoformat() or datetime.fromisoformat(c["prediccion_utc"])!=cut:
        raise ValueError("Corte incoherente")
    n30,i30,a30=cobertura(c,30)
    n60,i60,a60=cobertura(c,60)
    n120,i120,a120=cobertura(c,120)
    if not n30<=n60<=n120:
        raise ValueError("Ventanas no anidadas")
    fields=("pre30_rango_vela_medio_pips","pre60_rango_vela_medio_pips",
            "pre30_eficiencia","pre30_posicion_cierre")
    values=[float(x[k]) if x[k]!="" else None for k in fields]
    for v,h in zip(values,(30,60,30,30)):
        complete=(n30==30 if h==30 else n60==60)
        if complete!=(v is not None and math.isfinite(v)):
            raise ValueError("Entrada y cobertura incompatibles")
    a,b,e,p=values
    if (a is not None and a<0) or (b is not None and b<0) or (e is not None and not 0<=e<=1) or (p is not None and not 0<=p<=1):
        raise ValueError("Entrada fuera del dominio")
    emit=n60==60
    out={k:c[k] for k in KEY}
    out.update(fecha_utc=t.date().isoformat(),corte_utc=cut.isoformat(),
        inicio_pre60_utc=(cut-60*MIN).isoformat(),pre30_completa=int(n30==30),
        pre60_completa=int(emit),pre120_completa=int(n120==120),
        pre60_invalidos=i60,pre60_ausentes=a60,emision_teorica=int(emit),
        motivo="" if emit else "ventana_pre60_incompleta")
    out.update({k:None for k in FEATURES})
    if emit:
        out.update(A30=a,R=math.log((a+.1)/(b+.1)),E30=e,X30=abs(2*p-1))
    return out


def resultados(c,y):
    t=datetime.fromisoformat(c["apertura_utc"])
    end=t+30*MIN
    n,i,a=(int(c[f"post30_{k}"]) for k in ("validos","invalidos","ausentes"))
    if min(n,i,a)<0 or n+i+a!=30 or datetime.fromisoformat(c["etiqueta_fin_utc"])!=end:
        raise ValueError("Cobertura posterior incoherente")
    vals=[float(y[k]) if y[k]!="" else None for k in TARGETS]
    if n==30:
        if not all(v is not None and math.isfinite(v) for v in vals):
            raise ValueError("Objetivo ausente")
        d,l,u=vals
        if not (d>=0 and 0<=l<=u<=1) or (d==0 and (l!=0 or u!=0)):
            raise ValueError("Objetivo invalido")
    elif any(v is not None for v in vals):
        raise ValueError("Objetivo incompleto no puede ser observable")
    return {**{k:c[k] for k in KEY},"etiqueta_fin_utc":end.isoformat(),
        "observable":int(n==30),**dict(zip(TARGETS,vals))}


def particiones(xs,ys):
    # Fronteras conservadoras: envolvente de entrada y resultado.
    # Se elimina toda la fecha UTC de ajuste si alcanza la primera entrada
    # de la evaluacion. Incluye todos los eventos, aun no puntuables.
    if len(xs)!=len(ys) or any(tuple(x[k] for k in KEY)!=tuple(y[k] for k in KEY) for x,y in zip(xs,ys)):
        raise ValueError("Union de particiones invalida")
    events=[(x,y,datetime.fromisoformat(x["inicio_pre60_utc"]),
             datetime.fromisoformat(y["etiqueta_fin_utc"])) for x,y in zip(xs,ys)]
    folds=[]
    for year in range(2018,2025):
        tr=[r for r in events if int(r[0]["fecha_utc"][:4])<year]
        te=[r for r in events if int(r[0]["fecha_utc"][:4])==year]
        if not tr or not te:
            raise ValueError("Particion sin soporte")
        boundary=min(r[2] for r in te)
        purge={r[0]["fecha_utc"] for r in tr if r[3]>boundary}
        kept=[r for r in tr if r[0]["fecha_utc"] not in purge]
        if not kept or max(r[3] for r in kept)>boundary:
            raise ValueError("Solapamiento")
        def stats(rs):
            return dict(agenda=len(rs),emision=sum(r[0]["emision_teorica"] for r in rs),
                puntuables=sum(r[0]["emision_teorica"] and r[1]["observable"] for r in rs))
        folds.append(dict(year=year,train=stats(kept),test=stats(te),
            purged_dates=sorted(purge),first_test_input=boundary.isoformat(),
            last_train_label=max(r[3] for r in kept).isoformat()))
    return folds


def escribir(path,rows):
    with path.open("x",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def ejecutar(source,salida):
    if salida.exists():
        raise FileExistsError(salida)
    for n,h in HASHES.items():
        if digest(source/n)!=h:
            raise ValueError("Fuente P01 distinta: "+n)
    c,x,y=(leer(source/n) for n in HASHES)
    expected={(d.isoformat(),s,t.isoformat()) for d,s,t in agenda()}
    if len(expected)!=7044 or any(set(m)!=expected for m in (c,x,y)):
        raise ValueError("Agenda o union distinta a P01")
    keys=sorted(expected,key=lambda k:k[2])
    xs=[entradas(c[k],x[k]) for k in keys]
    ys=[resultados(c[k],y[k]) for k in keys]
    folds=particiones(xs,ys)
    count=sum(r["emision_teorica"] for r in xs)
    score=sum(a["emision_teorica"] and b["observable"] for a,b in zip(xs,ys))
    if (count,score)!=(7019,7013):
        raise ValueError("Soporte diferente al auditado")
    salida.mkdir(parents=True,exist_ok=False)
    escribir(salida/"entradas.csv",xs)
    escribir(salida/"objetivos.csv",ys)
    man=dict(version="P05.1-2.0",source=SOURCE,periodo="2016-2024",
        reloj_confirmado=False,recepcion_historica_confirmada=False,idealizado=True,
        columnas_X=list(FEATURES),objetivos=list(TARGETS),agenda=len(xs),
        emision_teorica=count,puntuables=score,folds=folds,
        sha256_salidas={n:digest(salida/n) for n in ("entradas.csv","objetivos.csv")},
        estado="preparado; sin entrenamiento")
    (salida/"manifiesto.json").write_text(json.dumps(man,indent=2)+"\n",encoding="utf-8")
    return man


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",required=True,type=Path)
    p.add_argument("--salida",required=True,type=Path)
    a=p.parse_args()
    print(json.dumps(ejecutar(a.source,a.salida),indent=2))


if __name__=="__main__":
    main()
