"""P06.1: prepare only 2016–2019 frozen P01 derivatives; no fitting."""
import argparse
import csv
import hashlib
import itertools
import json
import math
import platform
from collections import Counter
from datetime import date,datetime,timedelta
from fractions import Fraction
from pathlib import Path
from caracterizacion.contrato_p06 import ANCHORS,CLOCK,FEATURES,anchor,iso,inputs,label,MIN

CONTRACT_HASH="2ed87ed5c367f477bf61add67d124dcb5804f5b354370caacd638b6575d69447"
SOURCE="c36d82f003c9cdbfef264e93e00f83880e13c795"
HASHES={
 "cobertura.csv":"bbac826f2b3dca7672fc7dabf24bdd47a7c39aea90ba9289dcf9c63d0255876d",
 "predictores_candidatos.csv":"5d1e6170747c4c6102b6f4368c402dc4cfad5fa1819cd0336cc374477a7be06c",
 "objetivos_v2.csv":"7518958367494bca5631235f5ddd13444d5bbd8acfa9660eef4b27741478926e"}
KEY=("fecha","sesion","apertura_utc")

def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def agenda():
    d=date(2016,1,1)
    out=[]
    while d<date(2020,1,1):
        if d.weekday()<5:
            for s in CLOCK:
                t,c,e=anchor(d,s)
                out.append(((d.isoformat(),s,t.isoformat()),t,c,e))
        d+=timedelta(days=1)
    return sorted(out,key=lambda a:a[1])

def prefix(path,expected):
    # The full-file byte hash is verified separately. Only authorized rows
    # are decoded as records; no call to next after the fixed prefix.
    out={}
    with path.open(newline="",encoding="utf-8") as f:
        rd=csv.DictReader(f)
        for row,k in zip(itertools.islice(rd,len(expected)),expected):
            if None in row or any(v is None for v in row.values()):
                raise ValueError("Incomplete row")
            actual=tuple(row[x] for x in KEY)
            if actual!=k or actual in out:
                raise ValueError("Unexpected P01 prefix key/order")
            out[actual]=row
    if len(out)!=len(expected):
        raise ValueError("Short prefix")
    return out

def coverage(c,h,side):
    v=tuple(int(c[f"{side}{h}_{x}"]) for x in ("validos","invalidos","ausentes"))
    if min(v)<0 or sum(v)!=h:
        raise ValueError("Invalid coverage")
    return v

def ticks(s):
    v=Fraction(s)*10
    if v.denominator!=1 or v<0:
        raise ValueError("Nonexact tick or negative")
    return int(v)

def quantile(v,q):
    if not v:
        raise ValueError("Empty anchor")
    a=sorted(v); z=(len(a)-1)*q
    i=z.numerator//z.denominator
    return a[i]+(z-i)*(a[min(i+1,len(a)-1)]-a[i])

def features(c,x):
    v30,_,_=coverage(c,30,"pre")
    v,i,a=coverage(c,60,"pre")
    if v30>v:
        raise ValueError("Non-nested coverage")
    fields=("pre30_rango_vela_medio_pips","pre60_rango_vela_medio_pips","pre30_eficiencia","pre30_posicion_cierre")
    vals=[]
    for field,n,h in zip(fields,(v30,v,v30,v30),(30,60,30,30)):
        value=float(x[field]) if x[field] else None
        if (n==h)!=(value is not None and math.isfinite(value)):
            raise ValueError("Feature availability mismatch")
        vals.append(value)
    f=inputs(*vals) if v==60 else dict.fromkeys(FEATURES)
    return dict(pre60_validos=v,pre60_invalidos=i,pre60_ausentes=a,
                emision_teorica=int(v==60),motivo="" if v==60 else "pre60_incompleta",**f)

def outcomes(c,y,plaza):
    n,i,a=coverage(c,30,"post")
    fields=("d_pips","m_inf_pips","m_sup_pips","u_inf","u_sup")
    if n!=30:
        if any(y[x] for x in fields):
            raise ValueError("Incomplete result has values")
        return dict(observable=0,motivo="post30_incompleta",d_ticks=None,m_inf_ticks=None,m_sup_ticks=None,u_inf=None,u_sup=None,Y_inf=None,Y_sup=None)
    d=ticks(y["d_pips"])
    lo=ticks(y["m_inf_pips"]) if y["m_inf_pips"] else None
    hi=ticks(y["m_sup_pips"]) if y["m_sup_pips"] else None
    yi,ys=label(plaza,d,lo,hi)
    u,l=float(y["u_inf"]),float(y["u_sup"])
    expect=(d/(d+hi),d/(d+lo)) if d else (0.,0.)
    if not all(math.isclose(a,b,rel_tol=0,abs_tol=1e-12) for a,b in zip((u,l),expect)):
        raise ValueError("V2 inconsistency")
    return dict(observable=1,motivo="",d_ticks=d,m_inf_ticks=lo,m_sup_ticks=hi,u_inf=u,u_sup=l,Y_inf=yi,Y_sup=ys)

def write(path,rows):
    with path.open("x",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader(); w.writerows(rows)

def execute(source,config,authorization,out):
    if out.exists():
        raise FileExistsError(out)
    if digest(config)!=CONTRACT_HASH:
        raise ValueError("Contract changed")
    cfg=json.loads(config.read_text())
    auth=json.loads(authorization.read_text())
    expected_permissions={"preparacion_p061":True,"entrenamiento_p062":False,"potencia_p063":False,"evaluacion_externa":False,"reserva":False,"backtesting":False}
    if auth["estado"]!="ratificado_para_p061" or auth["historico_autorizado"]!=[2016,2019] or auth["contrato_sha256"]!=CONTRACT_HASH or auth["permisos"]!=expected_permissions:
        raise ValueError("Authorization mismatch")
    if cfg["fuente"]["sha256"]!=HASHES or cfg["fuente"]["commit"]!=SOURCE:
        raise ValueError("Source contract mismatch")
    for n,h in HASHES.items():
        if digest(source/n)!=h:
            raise ValueError("P01 hash mismatch: "+n)
    ag=agenda(); keys=[r[0] for r in ag]
    c,x,y=(prefix(source/n,keys) for n in HASHES)
    aa=[]; xx=[]; yy=[]
    for k,t,cut,end in ag:
        cr=c[k]
        if cr["fecha_utc"]!=t.date().isoformat() or datetime.fromisoformat(cr["prediccion_utc"])!=cut or datetime.fromisoformat(cr["etiqueta_fin_utc"])!=end:
            raise ValueError("Invalid timestamp")
        key=dict(fecha_local=k[0],plaza=k[1],apertura_utc=iso(t))
        aa.append(dict(**key,fecha_utc=t.date().isoformat(),corte_utc=iso(cut),inicio_pre60=iso(cut-60*MIN),fin_objetivo=iso(end),zona=CLOCK[k[1]][0]))
        xx.append(dict(**key,corte_utc=iso(cut),fuente=SOURCE,**features(cr,x[k])))
        yy.append(dict(**key,madurez_utc=iso(end),**outcomes(cr,y[k],k[1])))
    paired=[(a,b) for a,b in zip(xx,yy) if a["emision_teorica"] and b["observable"]]
    anchors={}
    for plaza in CLOCK:
        r=[b for a,b in paired if b["plaza"]==plaza and b["fecha_local"]<"2018"]
        d=quantile([Fraction(b["d_ticks"],10) for b in r],Fraction(2,3))
        m=quantile([Fraction(b["m_sup_ticks"],10) for b in r if b["d_ticks"]>0],Fraction(1,2))
        if (d,m)!=ANCHORS[plaza] or len(r)!=cfg["plazas"][plaza]["n_anclaje"]:
            raise ValueError("Anchor discrepancy: "+plaza+" "+str((d,m,len(r))))
        anchors[plaza]=dict(a_pips=str(d),b_pips=str(m),n=len(r))
    stats=[]
    for year in range(2016,2020):
        for plaza in CLOCK:
            r=[(a,b) for a,b in zip(xx,yy) if a["fecha_local"].startswith(str(year)) and a["plaza"]==plaza]
            p=[b for a,b in r if a["emision_teorica"] and b["observable"]]
            stats.append(dict(year=year,plaza=plaza,agenda=len(r),emision=sum(a["emision_teorica"] for a,b in r),observable=sum(b["observable"] for a,b in r),pares=len(p),inequivocas=sum(b["Y_inf"] for b in p),posibles=sum(b["Y_sup"] for b in p),ambiguas=sum(b["Y_sup"]-b["Y_inf"] for b in p)))
    internal=[r for r in stats if r["year"]>=2018]
    counts={k:sum(r[k] for r in internal) for k in ("agenda","emision","observable","pares","inequivocas","posibles","ambiguas")}
    if tuple(counts[k] for k in ("agenda","emision","pares","inequivocas","posibles","ambiguas"))!=(1566,1558,1556,211,232,21):
        raise ValueError("Astra recount discrepancy "+str(counts))
    out.mkdir(parents=True,exist_ok=False)
    for n,r in (("agenda.csv",aa),("entrada.csv",xx),("resultado.csv",yy)):
        write(out/n,r)
    manifest=dict(version="P06.1-v1",estado="preparado_sin_entrenar",periodo=[2016,2019],source=SOURCE,source_hashes=HASHES,contract_hash=CONTRACT_HASH,authorization_hash=digest(authorization),idealizado=True,reloj_confirmado=False,recepcion_confirmada=False,agenda=len(ag),pares=len(paired),anclas=anchors,piloto=counts,por_plaza_anio=stats,python=platform.python_version(),sha256_salidas={n:digest(out/n) for n in ("agenda.csv","entrada.csv","resultado.csv")})
    (out/"manifiesto.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps(manifest,ensure_ascii=False),flush=True)
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("source","config","authorization","out"):
        p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args(); execute(a.source,a.config,a.authorization,a.out)
