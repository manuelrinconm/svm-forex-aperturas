"""C02.3A — bounded reader. Only the synthetic authorization is enabled.
A future C03 entry point must independently authorize the certified pilot.
"""
import csv
import hashlib
import re
import tempfile
from datetime import date, datetime, time
from pathlib import Path
from collections import defaultdict
from .calendario_c02 import INICIO, FIN, UTC, MIN

PERMISO="C02.3_SINTETICO"
BLOQUE=1024*1024
HEADER=("time (eet)","open","high","low","close","volume")

def validar_manifiesto(m):
    if not isinstance(m,dict) or m.get("permiso")!=PERMISO or m.get("tipo")!="SINTETICO":
        raise ValueError("Sólo pruebas artificiales C02.3; C03 no autorizado")
    if (m.get("zona"),m.get("sello"),m.get("reloj_confirmado"),m.get("recepcion_historica_confirmada"))!=("Europe/Helsinki","inicio",False,False):
        raise ValueError("Convención horaria no autorizada")
    if type(m.get("bytes")) is not int or m["bytes"]<=0 or not re.fullmatch(r"[0-9a-f]{64}",str(m.get("sha256",""))):
        raise ValueError("Falta corte o huella válida")
    for k in ("identidad","procedencia","cabecera"):
        if not isinstance(m.get(k),str) or not m[k].strip():raise ValueError("Falta "+k)
    if m.get("registro_final_integro") is not True:raise ValueError("Corte no certificado")
    a,b=(date.fromisoformat(m[k]) for k in ("inicio","fin_exclusivo"))
    if not INICIO<=a<b<=FIN:raise ValueError("Fuera de 2016–2019")
    if tuple(x.strip().lower() for x in next(csv.reader([m["cabecera"]])))!=HEADER:
        raise ValueError("Cabecera incompatible")
    return datetime.combine(a,time(),UTC),datetime.combine(b,time(),UTC)

def copiar_prefijo(origen,copia,m,abrir=open):
    """Only read B bytes, unbuffered; no EOF probe. Destination must not exist."""
    validar_manifiesto(m)
    restante=m["bytes"];h=hashlib.sha256();ultimo=b""
    with abrir(origen,"rb",buffering=0) as src, open(copia,"xb") as dst:
        while restante:
            raw=src.read(min(restante,BLOQUE))
            if not raw or len(raw)>restante:raise ValueError("Prefijo truncado o lectura fuera de límite")
            dst.write(raw);h.update(raw);restante-=len(raw);ultimo=raw[-1:]
        if src.tell()!=m["bytes"]:raise ValueError("Posición física incorrecta")
    if ultimo!=b"\n" or h.hexdigest()!=m["sha256"] or Path(copia).stat().st_size!=m["bytes"]:
        raise ValueError("Huella o registro final incorrectos")

def sello_utc(texto,zona):
    if not re.fullmatch(r"\d{4}\.\d{2}\.\d{2} \d{2}:\d{2}:\d{2}",texto):
        raise ValueError("Sello inválido")
    local=datetime.strptime(texto,"%Y.%m.%d %H:%M:%S")
    if local.second:raise ValueError("Sello no alineado")
    c={local.replace(tzinfo=zona,fold=f).astimezone(UTC) for f in (0,1)}
    v={t for t in c if t.astimezone(zona).replace(tzinfo=None)==local}
    if len(v)!=1:raise ValueError("Sello ambiguo o inexistente")
    return v.pop()

def tick(s):
    # Exact decimal arithmetic, no floats and no exponent; five fractional digits at most.
    s=s.strip().replace(",",".")
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]{1,5})?",s):raise ValueError("PRECIO_FORMATO")
    a,_,b=s.partition(".");v=int(a)*100000+int(b.ljust(5,"0"))
    if not 0<v<2**63:raise ValueError("PRECIO_DOMINIO")
    return v

def ohlc(row):
    """Quoted decimals or legacy unquoted EET decimal commas.
    Legacy split uses EUR/USD range 0.5–2 for fractional tokens and 1/2
    for integer prices; the final 1/2 tokens are the unused volume field.
    Ambiguous interpretations are quarantined, never chosen by order.
    """
    if len(row)==6:
        vals=tuple(tick(s) for s in row[1:5])
        if not vals[2]<=min(vals[0],vals[3])<=max(vals[0],vals[3])<=vals[1]:
            raise ValueError("OHLC_INCOHERENTE")
        return vals
    p=[s.strip() for s in row[1:]]; candidates=set()
    def rec(i,vals):
        if len(vals)==4:
            if len(p)-i in (1,2) and vals[2]<=min(vals[0],vals[3])<=max(vals[0],vals[3])<=vals[1]:
                candidates.add(tuple(vals))
            return
        if i>=len(p):return
        w=p[i]
        if w in ("1","2"):rec(i+1,vals+[tick(w)])
        if w in ("0","1","2") and i+1<len(p) and re.fullmatch(r"[0-9]{1,5}",p[i+1]):
            x=tick(w+"."+p[i+1])
            if 50000<=x<=200000:rec(i+2,vals+[x])
    rec(0,[])
    if len(candidates)!=1:raise ValueError("OHLC_AMBIGUO" if candidates else "OHLC_INVALIDO")
    return candidates.pop()

def consolidar(filas):
    vals=set(); motivos=set()
    for v,err in filas:
        if err:motivos.add(err)
        else:vals.add(v)
    if len(vals)>1:motivos.add("DUPLICADO_CONFLICTIVO")
    return dict(barra=next(iter(vals)) if len(vals)==1 and not motivos else None,
                filas=len(filas),duplicados=len(filas)-1,motivos=sorted(motivos))

def leer_copia(copia,m,zona):
    """Yield (UTC minute, consolidated record), ordered. Only verified copy."""
    inicio,fin=validar_manifiesto(m)
    with open(copia,"r",encoding="utf-8-sig",newline="") as f:
        header=f.readline().rstrip("\r\n")
        if header!=m["cabecera"]:raise ValueError("Cabecera distinta del manifiesto")
        prev=None;grupo=[]
        for numero,linea in enumerate(f,2):
            try:row=next(csv.reader([linea],strict=True))
            except csv.Error as exc:raise ValueError("CSV estructural inválido") from exc
            if not row:raise ValueError("Sello ausente")
            t=sello_utc(row[0],zona)
            if not inicio<=t<fin or prev is not None and t<prev:
                raise ValueError("Sello fuera del dominio o desordenado")
            if prev is not None and t!=prev:
                yield prev,consolidar(grupo);grupo=[]
            try:grupo.append((ohlc(row),None))
            except ValueError as exc:grupo.append((None,str(exc)))
            prev=t
        if prev is not None:yield prev,consolidar(grupo)

def leer_acotado(origen,m,zona,abrir=open):
    validar_manifiesto(m)
    with tempfile.TemporaryDirectory(prefix="c02-sintetico-") as d:
        copia=Path(d)/"prefijo.csv"
        copiar_prefijo(origen,copia,m,abrir)
        yield from leer_copia(copia,m,zona)
