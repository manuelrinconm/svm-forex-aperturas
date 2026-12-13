"""Caracterización descriptiva de sesiones completas EUR/USD BID M1.
Sin clasificación de calidad, entrenamiento ni operaciones. Reserva 2025–2026.
"""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean, median
from zoneinfo import ZoneInfo

from analizar_multianual import precios_eet, FormatoOHLCError
from caracterizacion.auditar_datos import sesiones, INICIO, FIN, UTC, MINUTO
from potencial_eurusd import ZONAS

ESCALAS = (1, 2, 4, 8, 16)  # pips; escalas exploratorias, no umbrales de calidad
HORIZONTES = (5, 10, 15, 30, 60, 120)


def signo(x):
    return (x > 0) - (x < 0)


def razon(a, b):
    return a / b if b else None


def pips(x):
    return x / 10


def cuantiles(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return {"n": 0}
    def q(p):
        i = (len(xs)-1)*p
        j = int(i)
        return xs[j] + (xs[min(j+1,len(xs)-1)]-xs[j])*(i-j)
    return dict(n=len(xs), media=mean(xs), min=xs[0], p10=q(.1), p25=q(.25),
                mediana=q(.5), p75=q(.75), p90=q(.9), p95=q(.95), max=xs[-1])


def retrocesos(x, orientacion):
    """Episodios bajo máximo previo en cierres; último episodio puede quedar abierto."""
    z = [orientacion*v for v in x]
    pico = z[0]
    inicio = None
    profundidad = 0
    episodios = []
    for i,v in enumerate(z[1:],1):
        if v >= pico:
            if inicio is not None:
                episodios.append((profundidad, i-inicio, True))
                inicio = None
                profundidad = 0
            pico = v
        else:
            if inicio is None:
                inicio = i
            profundidad = max(profundidad, pico-v)
    if inicio is not None:
        episodios.append((profundidad, len(z)-inicio, False))
    cerrados = [e[1] for e in episodios if e[2]]
    return dict(max_pips=pips(max((e[0] for e in episodios),default=0)),
                episodios=len(episodios), abiertos=sum(not e[2] for e in episodios),
                mediana_profundidad_pips=median([pips(e[0]) for e in episodios]) if episodios else None,
                mediana_recuperacion_min=median(cerrados) if cerrados else None,
                max_duracion_observada_min=max((e[1] for e in episodios),default=0))


def medir(barras):
    """OHLC en ticks de 0.1 pip. Extremos por vela; trayectorias por cierres."""
    o = barras[0][0]
    h = [b[1]-o for b in barras]
    l = [b[2]-o for b in barras]
    x = [0]+[b[3]-o for b in barras]
    n = len(barras)
    a,b = max(h),-min(l)
    ia,ib = h.index(a)+1,l.index(-b)+1
    neto = x[-1]
    recorrido = sum(abs(v-u) for u,v in zip(x,x[1:]))
    minimo_ohlc = sum(abs(bar[0]-o-x[i])+2*(bar[1]-bar[2])-abs(bar[3]-bar[0])
                      for i,bar in enumerate(barras))
    tmedia = n/2
    pendiente = sum((i-tmedia)*v for i,v in enumerate(x))/sum((i-tmedia)**2 for i in range(n+1))
    arriba = sum(v>0 for v in x[1:])
    abajo = sum(v<0 for v in x[1:])
    lados = [signo(v) for v in x if v]
    cruces = sum(u!=v for u,v in zip(lados,lados[1:]))
    dom = signo(a-b)
    votos = [signo(neto),dom,signo(arriba-abajo),signo(pendiente)]
    # Concordancia descriptiva, no umbral de tendencia ni etiqueta de calidad.
    concordancia = "alcista" if all(v==1 for v in votos) else "bajista" if all(v==-1 for v in votos) else "mixta_o_indeterminada"
    r = dict(velas=n, apertura=o/100000, cierre=barras[-1][3]/100000,
        rango_pips=pips(a+b), desplazamiento_neto_pips=pips(neto), desplazamiento_abs_pips=pips(abs(neto)),
        excursion_alcista_pips=pips(a), excursion_bajista_pips=pips(b),
        direccion_mayor_excursion={1:"alcista",-1:"bajista",0:"empate"}[dom],
        direccion_cierre={1:"alcista",-1:"bajista",0:"neutra"}[signo(neto)],
        pendiente_pips_min=pips(pendiente), concordancia_direccional=concordancia,
        balance_excursiones=razon(a-b,a+b),
        excursion_dominante_pips=pips(max(a,b)) if dom else None,
        excursion_contraria_pips=pips(min(a,b)) if dom else None,
        excursion_contraria_pct=100*min(a,b)/max(a,b) if dom else None,
        minuto_maximo=ia, minuto_minimo=ib,
        minuto_extremo_dominante=(ia if dom==1 else ib) if dom else None,
        minuto_extremo_contrario=(ib if dom==1 else ia) if dom else None,
        secuencia_extremos="maximo_minimo" if ia<ib else "minimo_maximo" if ib<ia else "misma_vela_indeterminado",
        velocidad_alcista_pips_min=pips(a)/ia, velocidad_bajista_pips_min=pips(b)/ib,
        velocidad_neta_abs_pips_min=pips(abs(neto))/n,
        velocidad_hasta_dominante_pips_min=(pips(a)/ia if dom==1 else pips(b)/ib) if dom else None,
        recorrido_cierres_pips=pips(recorrido), recorrido_min_ohlc_pips=pips(minimo_ohlc),
        eficiencia_cierres=razon(abs(neto),recorrido),
        eficiencia_ohlc_cota_superior=razon(abs(neto),minimo_ohlc),
        pct_cierres_arriba=100*arriba/n,pct_cierres_abajo=100*abajo/n,
        pct_cierres_en_apertura=100*(n-arriba-abajo)/n, cruces_apertura=cruces)
    for orientacion,nombre in [(1,"alcista"),(-1,"bajista")]:
        r.update({f"retroceso_{nombre}_{k}":v for k,v in retrocesos(x,orientacion).items()})
    for h0 in HORIZONTES:
        if h0<=n:
            ds=[abs(x[i+h0]-x[i]) for i in range(n-h0+1)]
            m=max(ds)
            r[f"ventana_{h0}m_max_pips"]=pips(m)
            r[f"ventana_{h0}m_mediana_pips"]=pips(median(ds))
            r[f"ventana_{h0}m_max_pips_min"]=pips(m)/h0
    return r


def movimientos(x, escala):
    """Giros confirmados por cierres; extremos retrospectivos, no señales.
    Primer y último tramo marcados como frontera/censura.
    """
    umbral=escala*10
    lo=hi=0
    sentido=0
    extremo=0
    origen=0
    confirmado=None
    salida=[]
    def tramo(fin,confirmacion,estado):
        if fin<=origen:
            return
        z=x[origen:fin+1]
        d=abs(z[-1]-z[0])
        recorrido=sum(abs(v-u) for u,v in zip(z,z[1:]))
        retro=retrocesos(z,sentido)["max_pips"]
        salida.append(dict(escala_pips=escala,direccion="alcista" if sentido==1 else "bajista",
            minuto_inicio=origen,minuto_fin=fin,minuto_confirmacion_inicio=confirmado,
            minuto_confirmacion_fin=confirmacion,estado=estado, pips=pips(d),duracion_min=fin-origen,
            velocidad_pips_min=pips(d)/(fin-origen),retroceso_max_pips=retro,
            retroceso_relativo_pct=100*retro/pips(d) if d else None,eficiencia=razon(d,recorrido)))
    for i,v in enumerate(x[1:],1):
        if not sentido:
            if v<=x[lo]: lo=i
            if v>=x[hi]: hi=i
            if x[hi]-x[lo]>=umbral:
                sentido=1 if hi>lo else -1
                origen,extremo=(lo,hi) if sentido==1 else (hi,lo)
                confirmado=i
        elif sentido*(v-x[extremo])>=0:
            extremo=i
        elif sentido*(x[extremo]-v)>=umbral:
            tramo(extremo,i,"frontera_inicial" if not salida else "confirmado")
            origen,extremo=extremo,i
            sentido=-sentido
            confirmado=i
    if sentido:
        tramo(extremo,None,"censurado_final" if salida else "frontera_inicial_y_final")
    return salida


def leer_dias(path,meta):
    """Reproduce hash y reglas del auditor; guarda como máximo un día en memoria."""
    tz=ZoneInfo(meta["zona"])
    desde=datetime.fromisoformat(meta["inicio"]+"T00:00:00+00:00")
    hasta=datetime.fromisoformat(meta["fin"]+"T00:00:00+00:00")+1440*MINUTO
    sha=hashlib.sha256()
    actual=None
    valores=set()
    malo=False
    dia=None
    barras={}
    def guardar():
        if actual is not None and not malo and len(valores)==1:
            barras[actual]=next(iter(valores))
    with path.open("rb") as f:
        raw=f.readline()
        header=next(csv.reader([raw.decode("utf-8-sig")]))
        if [v.strip().lower() for v in header[:5]]!=["time (eet)","open","high","low","close"]:
            raise ValueError("Cabecera incompatible")
        sha.update(raw)
        for linea,raw in enumerate(f,2):
            if not raw.strip():
                sha.update(raw)
                continue
            local=datetime.strptime(raw.split(b",",1)[0].decode("ascii"),"%Y.%m.%d %H:%M:%S")
            l0=local.replace(tzinfo=tz,fold=0)
            if l0.utcoffset()!=local.replace(tzinfo=tz,fold=1).utcoffset():
                raise ValueError(f"Hora ambigua o inexistente: {linea}")
            t=l0.astimezone(UTC)
            if meta["sello"]=="cierre": t-=MINUTO
            if t>=hasta: break
            sha.update(raw)
            if t<desde: continue
            if t.second or t.microsecond or (actual is not None and t<actual):
                raise ValueError(f"Reloj inválido: {linea}")
            if t!=actual:
                guardar()
                if dia is not None and t.date()!=dia:
                    yield dia,barras
                    barras={}
                dia=t.date()
                actual,valores,malo=t,set(),False
            try:
                vals=precios_eet(next(csv.reader([raw.decode("utf-8")])),linea)
                valores.add(tuple(int(v*100000) for v in vals))
            except FormatoOHLCError:
                malo=True
    guardar()
    if dia is not None: yield dia,barras
    if sha.hexdigest()!=meta["sha256_prefijo"]:
        raise ValueError("El archivo no coincide con el prefijo auditado")


def escribir_csv(path,rows):
    if not rows: raise ValueError(f"No hay filas para {path}")
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def resumir(rows):
    numericas=[k for k,v in rows[0].items() if isinstance(v,(int,float)) and k!="velas"]
    # Incluir métricas nulas en la primera sesión pero definidas posteriormente.
    numericas=list(dict.fromkeys(numericas+[k for r in rows for k,v in r.items() if isinstance(v,(int,float)) and k!="velas"]))
    cats=("direccion_mayor_excursion","direccion_cierre","concordancia_direccional","secuencia_extremos")
    def grupo(rs):
        return dict(n=len(rs),distribuciones={k:cuantiles([r.get(k) for r in rs]) for k in numericas},
                    categorias={k:dict(Counter(r[k] for r in rs)) for k in cats})
    return dict(total=grupo(rows),por_sesion={s:grupo([r for r in rows if r["sesion"]==s]) for s in ZONAS},
        por_anio_sesion={y:{s:grupo([r for r in rows if r["fecha"][:4]==y and r["sesion"]==s]) for s in ZONAS}
                         for y in sorted({r["fecha"][:4] for r in rows})})


def ejecutar(path,auditoria,salida):
    meta=json.loads((auditoria/"resumen_auditoria.json").read_text(encoding="utf-8"))["meta"]
    if not (meta["inicio"]=="2016-01-01" and meta["fin"]=="2024-12-31"):
        raise ValueError("Se requiere la auditoría completa 2016–2024")
    with (auditoria/"cobertura_sesiones.csv").open(encoding="utf-8",newline="") as f:
        esperadas={(r["fecha"],r["sesion"]) for r in csv.DictReader(f) if r["completa"]=="True"}
    agenda=sesiones(INICIO,FIN)
    salida.mkdir(parents=True,exist_ok=True)
    (salida/"resumen_caracterizacion.json").unlink(missing_ok=True)
    rows=[]
    horarios=defaultdict(list)
    conteo=Counter()
    movimientos_tmp=salida/"movimientos.tmp"
    movcols=["fecha","sesion","escala_pips","direccion","minuto_inicio","minuto_fin","minuto_confirmacion_inicio",
             "minuto_confirmacion_fin","estado","pips","duracion_min","velocidad_pips_min","retroceso_max_pips",
             "retroceso_relativo_pct","eficiencia"]
    with movimientos_tmp.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=movcols)
        w.writeheader()
        year=None
        for dia,barras in leer_dias(path,meta):
            if dia.year!=year:
                year=dia.year
                print(f"Caracterizando {year}...",flush=True)
            for s in agenda.get(dia,[]):
                key=(s["fecha"],s["sesion"])
                t=datetime.fromisoformat(s["apertura_utc"])
                bs=[barras.get(t+i*MINUTO) for i in range(s["esperados"])]
                completa=all(v is not None for v in bs)
                if completa!=(key in esperadas):
                    raise ValueError(f"Cobertura distinta a auditoría: {key}")
                if not completa: continue
                r=dict(fecha=key[0],sesion=key[1],apertura_utc=s["apertura_utc"],**medir(bs))
                x=[0]+[v[3]-bs[0][0] for v in bs]
                for escala in ESCALAS:
                    ms=movimientos(x,escala)
                    r[f"giros_confirmados_{escala}pips"]=sum(m["minuto_confirmacion_fin"] is not None for m in ms)
                    r[f"tramos_confirmados_interiores_{escala}pips"]=sum(m["estado"]=="confirmado" for m in ms)
                    for m in ms:
                        w.writerow(dict(fecha=key[0],sesion=key[1],**m))
                        conteo[(key[1],escala,m["estado"])]+=1
                rows.append(r)
                for i in range(9):
                    b=bs[i*60:(i+1)*60]
                    origen=b[0][0]
                    horarios[(key[1],i+1)].append((pips(max(v[1] for v in b)-min(v[2] for v in b)),
                        pips(abs(b[-1][3]-origen)),pips(sum(abs(x[j+1]-x[j]) for j in range(i*60,(i+1)*60)))))
    if {(r["fecha"],r["sesion"]) for r in rows}!=esperadas:
        raise ValueError("No coinciden las sesiones completas con la auditoría")
    escribir_csv(salida/"sesiones_caracterizadas.csv",rows)
    hr=[]
    for (s,h),rs in sorted(horarios.items()):
        r=dict(sesion=s,hora_relativa=h,n=len(rs))
        for j,k in enumerate(("rango_pips","desplazamiento_abs_pips","recorrido_cierres_pips")):
            r.update({k+"_"+q:v for q,v in cuantiles([a[j] for a in rs]).items()})
        hr.append(r)
    escribir_csv(salida/"perfil_horario.csv",hr)
    movimientos_tmp.replace(salida/"movimientos.csv")
    resumen=dict(meta=dict(sha256_prefijo=meta["sha256_prefijo"],reserva="2025–2026 no procesada",
        sesiones_solapadas=True,escalas_pips=ESCALAS,horizontes_min=HORIZONTES,
        nota="Dominio de excursión no equivale a tendencia; concordancia estricta descriptiva. Extremos OHLC por minuto; retrocesos y giros por cierres. Sin etiquetas de calidad."),
        **resumir(rows),conteo_movimientos=[dict(sesion=s,escala_pips=e,estado=t,n=n) for (s,e,t),n in sorted(conteo.items())])
    (salida/"resumen_caracterizacion.json").write_text(json.dumps(resumen,ensure_ascii=False,indent=2,allow_nan=False),encoding="utf-8")
    principales=["rango_pips","desplazamiento_abs_pips","excursion_dominante_pips","excursion_contraria_pips",
        "excursion_contraria_pct","velocidad_hasta_dominante_pips_min","eficiencia_cierres","pct_cierres_arriba","cruces_apertura"]
    compacto={s:{"n":g["n"],"categorias":g["categorias"],
        **{k:g["distribuciones"][k] for k in principales}} for s,g in resumen["por_sesion"].items()}
    print(json.dumps(compacto,ensure_ascii=False,indent=2))
    print(f"Sesiones completas: {len(rows)}. Resultados: {salida}")
    return resumen


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",required=True,type=Path)
    p.add_argument("--auditoria",required=True,type=Path)
    p.add_argument("--salida",required=True,type=Path)
    a=p.parse_args()
    ejecutar(a.csv,a.auditoria,a.salida)


if __name__=="__main__":
    main()
