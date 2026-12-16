"""C02.3A — bounded reader. Only the synthetic authorization is enabled.
A future C03 entry point must independently authorize the certified pilot.
"""
import csv
import hashlib
import re
import tempfile
import os
from functools import lru_cache
from zoneinfo import ZoneInfo
from datetime import date, datetime, time
from pathlib import Path
from collections import defaultdict
from .calendario_c02 import INICIO, FIN, UTC, MIN, cargar_zonas

PERMISO="C02.3_SINTETICO"
BLOQUE=1024*1024
HEADER=("time (eet)","open","high","low","close","volume")
# No autodetection. The custodian must certify one grammar for the whole source.
DIALECTOS={
    "LEGACY_COMA_4_PARES_VOL_ENTERO":(10,True,1),
    "LEGACY_COMA_4_PARES_VOL_DECIMAL":(11,True,2),
    "CSV_PUNTO_VOL_ENTERO":(6,False,1),
    "CSV_COMA_CITADA_VOL_ENTERO":(6,False,1),
}

CAMPOS=frozenset(("permiso","tipo","zona","sello","reloj_confirmado","recepcion_historica_confirmada","bytes","sha256","identidad","procedencia","cabecera","registro_final_integro","dialecto","inicio","fin_exclusivo"))

def validar_manifiesto(m):
    if not isinstance(m,dict) or m.get("permiso")!=PERMISO or m.get("tipo")!="SINTETICO":
        raise ValueError("Sólo pruebas artificiales C02.3; C03 no autorizado")
    if set(m)!=CAMPOS:raise ValueError("Campos de manifiesto distintos del contrato")
    if m["zona"]!="Europe/Helsinki" or m["sello"]!="inicio" or m["reloj_confirmado"] is not False or m["recepcion_historica_confirmada"] is not False:
        raise ValueError("Convención horaria no autorizada")
    if type(m.get("bytes")) is not int or m["bytes"]<=0 or not isinstance(m.get("sha256"),str) or not re.fullmatch(r"[0-9a-f]{64}",m["sha256"]):
        raise ValueError("Falta corte o huella válida")
    for k in ("identidad","procedencia","cabecera"):
        if not isinstance(m.get(k),str) or not m[k].strip():raise ValueError("Falta "+k)
    if m.get("registro_final_integro") is not True:raise ValueError("Corte no certificado")
    if not isinstance(m.get("dialecto"),str) or m["dialecto"] not in DIALECTOS:
        raise ValueError("Dialecto de origen no declarado o no admitido")
    for k in ("inicio","fin_exclusivo"):
        if not isinstance(m[k],str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",m[k]):raise ValueError("Fecha ISO obligatoria")
    a,b=(date.fromisoformat(m[k]) for k in ("inicio","fin_exclusivo"))
    if not INICIO<=a<b<=FIN:raise ValueError("Fuera de 2016–2019")
    if tuple(x.strip().lower() for x in next(csv.reader([m["cabecera"]])))!=HEADER:
        raise ValueError("Cabecera incompatible")
    return datetime.combine(a,time(),UTC),datetime.combine(b,time(),UTC)

def copiar_prefijo(origen,copia,m,abrir=open):
    """Read exactly B bytes, no EOF probe; remove only a copy created here on failure."""
    validar_manifiesto(m)
    restante=m["bytes"];h=hashlib.sha256();ultimo=b"";creada=False
    try:
        with abrir(origen,"rb",buffering=0) as src, open(copia,"xb") as dst:
            creada=True
            while restante:
                raw=src.read(min(restante,BLOQUE))
                if not raw or len(raw)>restante:raise ValueError("Prefijo truncado o lectura fuera de límite")
                if dst.write(raw)!=len(raw):raise OSError("Escritura parcial")
                h.update(raw);restante-=len(raw);ultimo=raw[-1:]
            if src.tell()!=m["bytes"]:raise ValueError("Posición física incorrecta")
        if ultimo!=b"\n" or h.hexdigest()!=m["sha256"] or Path(copia).stat().st_size!=m["bytes"]:
            raise ValueError("Huella o registro final incorrectos")
    except BaseException:
        if creada:Path(copia).unlink(missing_ok=True)
        raise

@lru_cache(maxsize=1)
def zona_verificada():
    return cargar_zonas()[0]["Europe/Helsinki"]

def exigir_zona(zona):
    if not isinstance(zona,ZoneInfo) or zona.key!="Europe/Helsinki":
        raise ValueError("Reloj distinto del declarado")
    # Never use caller-supplied rules: resolve with independently loaded TZif.
    return zona_verificada()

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

def precio_declarado(entero,fraccion):
    if not re.fullmatch(r"[0-9]+",entero) or not re.fullmatch(r"[0-9]+",fraccion):
        raise ValueError("PRECIO_FORMATO")
    if len(fraccion)>5:raise ValueError("PRECIO_PRECISION")
    return tick(entero+"."+fraccion)

def ohlc(row,dialecto=None):
    """Fix the field boundary BEFORE interpreting prices. Never search plausible splits.
    Volume is not measured: only its declared token count and lexical form are checked.
    Legacy requires four decimal pairs, including a fractional part for integer prices.
    """
    if not isinstance(dialecto,str) or dialecto not in DIALECTOS:
        raise ValueError("Dialecto de origen no declarado o no admitido")
    n,legacy,nvol=DIALECTOS[dialecto]
    if len(row)!=n:raise ValueError("ESTRUCTURA_CAMPOS")
    p=[v.strip() for v in row[1:]]
    if not all(re.fullmatch(r"[0-9]+",v) for v in p[-nvol:]):
        raise ValueError("ESTRUCTURA_VOLUMEN")
    if legacy:
        vals=tuple(precio_declarado(p[i],p[i+1]) for i in (0,2,4,6))
    else:
        sep="." if dialecto=="CSV_PUNTO_VOL_ENTERO" else ","
        vals=[]
        for v in p[:4]:
            a,delimiter,b=v.partition(sep)
            if delimiter:vals.append(precio_declarado(a,b))
            elif re.fullmatch(r"[0-9]+",a):vals.append(tick(a))
            else:raise ValueError("PRECIO_FORMATO")
        vals=tuple(vals)
    if not vals[2]<=min(vals[0],vals[3])<=max(vals[0],vals[3])<=vals[1]:
        raise ValueError("OHLC_INCOHERENTE")
    return vals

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
    inicio,fin=validar_manifiesto(m);zona=exigir_zona(zona)
    h=hashlib.sha256();total=0
    with open(copia,"rb") as f:
        antes=os.fstat(f.fileno())
        if antes.st_size!=m["bytes"]:raise ValueError("Tamaño de copia distinto")
        def lineas():
            nonlocal total
            for raw in f:
                total+=len(raw)
                if total>m["bytes"]:raise ValueError("Copia excede corte")
                h.update(raw)
                yield raw.decode("utf-8-sig")
        it=lineas()
        header=next(it,"").rstrip("\r\n")
        if header!=m["cabecera"]:raise ValueError("Cabecera distinta del manifiesto")
        prev=None;grupo=[]
        for linea in it:
            try:row=next(csv.reader([linea],strict=True))
            except csv.Error as exc:raise ValueError("CSV estructural inválido") from exc
            if not row:raise ValueError("Sello ausente")
            t=sello_utc(row[0],zona)
            if not inicio<=t<fin or prev is not None and t<prev:
                raise ValueError("Sello fuera del dominio o desordenado")
            if prev is not None and t!=prev:
                yield prev,consolidar(grupo);grupo=[]
            try:grupo.append((ohlc(row,m["dialecto"]),None))
            except ValueError as exc:grupo.append((None,str(exc)))
            prev=t
        despues=os.fstat(f.fileno())
        if total!=m["bytes"] or h.hexdigest()!=m["sha256"] or (antes.st_dev,antes.st_ino,antes.st_size,antes.st_mtime_ns,antes.st_ctime_ns)!=(despues.st_dev,despues.st_ino,despues.st_size,despues.st_mtime_ns,despues.st_ctime_ns):
            raise ValueError("Copia consumida no coincide con manifiesto")
        if prev is not None:yield prev,consolidar(grupo)

def leer_acotado(origen,m,zona,abrir=open):
    validar_manifiesto(m);zona=exigir_zona(zona)
    with tempfile.TemporaryDirectory(prefix="c02-sintetico-") as d:
        copia=Path(d)/"prefijo.csv"
        copiar_prefijo(origen,copia,m,abrir)
        yield from leer_copia(copia,m,zona)
