"""C02.1: calendar-only pure functions, pilot 2016–2019.
No reader, market data, calibration, scoring or execution.
"""
from datetime import date, datetime, time, timedelta, timezone
from itertools import combinations, pairwise
from importlib.resources import files
from zoneinfo import ZoneInfo
import hashlib
import io

MIN=timedelta(minutes=1)
UTC=timezone.utc
INICIO=date(2016,1,1)
FIN=date(2020,1,1)
PLAZAS=("TK","LD","NY")
ZONAS={"TK":"Asia/Tokyo","LD":"Europe/London","NY":"America/New_York"}
HUELLAS={
    "Asia/Tokyo":"59a3871430f0d3b93e619fa30a43a41d1e88bdd49ff26f09d0f405a500706f96",
    "Europe/London":"676541f0b8ad457c744c093f807589adcad909e3fd03f901787d08786eedbd33",
    "America/New_York":"d7f2206b3a45989fc9ad63d558922532fa7352280d5f87176bf1db79cb1d1fa9",
    "Europe/Helsinki":"71ca4af5998f09990c5e875d350fc3c8e34f280bae6fe14f36d4692face7a563",
}

def cargar_zonas():
    """Load exactly the TZif bytes used by C01, never system fallback."""
    import tzdata
    if tzdata.__version__!="2026.6" or tzdata.IANA_VERSION!="2026f":
        raise ValueError("Versión horaria distinta de C01")
    z,h={},{}
    for nombre,esperada in HUELLAS.items():
        raw=files("tzdata.zoneinfo").joinpath(*nombre.split("/")).read_bytes()
        h[nombre]=hashlib.sha256(raw).hexdigest()
        if h[nombre]!=esperada:
            raise ValueError("TZif distinto: "+nombre)
        z[nombre]=ZoneInfo.from_file(io.BytesIO(raw),key=nombre)
    return z,h

def instante(fecha,hora,zona):
    local=datetime.combine(fecha,time(hora))
    candidatos={local.replace(tzinfo=zona,fold=f).astimezone(UTC) for f in (0,1)}
    validos={x for x in candidatos if x.astimezone(zona).replace(tzinfo=None)==local}
    if len(validos)!=1:
        raise ValueError("Hora inexistente o ambigua")
    return validos.pop()

def minutos(t,e):
    if t.tzinfo is None or e.tzinfo is None or t.utcoffset()!=timedelta(0) or e.utcoffset()!=timedelta(0):
        raise ValueError("UTC obligatorio")
    dt=e-t
    if dt<=timedelta(0) or dt%MIN or t.second or t.microsecond or e.second or e.microsecond:
        raise ValueError("Intervalo no positivo o no alineado")
    return dt//MIN

def parcial(a,h):
    return (a[0],h) if a[0]<h<a[1] else None

def interseccion(a,b):
    t,e=max(a[0],b[0]),min(a[1],b[1])
    return (t,e) if t<e else None

def construir_fecha(fecha,zonas,escenario="BASE"):
    """Return jornadas, unique physical interval keys, role links. All UTC.
    Caller must supply verified IANA zones from cargar_zonas.
    """
    if type(fecha) is not date or not INICIO<=fecha<FIN:
        raise ValueError("Fecha fuera del piloto 2016–2019")
    if escenario not in ("BASE","LD16"):
        raise ValueError("Escenario inválido")
    if fecha.weekday()>=5:
        return dict(jornadas=[],intervalos=[],vinculos=[])
    jornadas=[]; vinculos=[]; intervalos=set(); rangos={}
    for p,op,cl in (("TK",9,18),("LD",8,16 if escenario=="LD16" else 17),("NY",8,17)):
        z=zonas[ZONAS[p]]
        t,e=instante(fecha,op,z),instante(fecha,cl,z)
        n=minutos(t,e)
        if t.date()!=fecha or e.date()!=fecha or n!=(cl-op)*60:
            raise ValueError("Duración o fecha UTC distinta de la convención C01")
        rangos[p]=(t,e)
        jornadas.append(dict(D=fecha,plaza=p,escenario=escenario,zona=ZONAS[p],T=t,E=e,
            offset_inicio_min=t.astimezone(z).utcoffset()//MIN,
            offset_fin_min=e.astimezone(z).utcoffset()//MIN,
            dia_iso=fecha.isoweekday(),festivo=None,fuente_festivo=None,
            lunes=fecha.weekday()==0,viernes=fecha.weekday()==4))
    def vincular(sujeto,funcion,iv,hito=None,fraccion=None,origen=None,motivo=None):
        n=minutos(*iv) if iv else 0
        if iv:
            intervalos.add(iv)
        else:
            motivo=motivo or "NO_APLICA"
        vinculos.append(dict(D=fecha,escenario=escenario,sujeto=sujeto,funcion=funcion,
            intervalo=iv,n=n,hito=hito,fraccion=fraccion,
            minuto_inicio=(iv[0]-origen)//MIN if iv and origen is not None else None,
            minuto_fin=(iv[1]-origen)//MIN if iv and origen is not None else None,
            estado="APLICA" if iv else "NO_APLICA",motivo=motivo))
    hitos={"TK":rangos["LD"][0],"LD":rangos["NY"][0],"NY":rangos["LD"][1]}
    for p in PLAZAS:
        t,e=rangos[p];n=minutos(t,e)
        vincular(p,"COMPLETA",(t,e),e,1.,t)
        h=hitos[p];iv=parcial((t,e),h)
        vincular(p,"PARCIAL",iv,h,minutos(*iv)/n if iv else None,t,
                None if iv else "HITO_NO_INTERIOR")
        vincular(p,"C30",(t,t+30*MIN),t+30*MIN,30/n,t)
        for pct in (25,50,75,100):
            k=n*pct//100;h=t+k*MIN
            vincular(p,"P"+str(pct),(t,h) if k else None,h,k/n,t)
    for p,q in combinations(PLAZAS,2):
        iv=interseccion(rangos[p],rangos[q])
        vincular(p+"+"+q,"INTERSECCION",iv,origen=iv[0] if iv else None,
                 motivo=None if iv else "SIN_INTERSECCION")
    limites=sorted({v for r in rangos.values() for v in r})
    i=0
    for t,e in pairwise(limites):
        activos=[p for p in PLAZAS if rangos[p][0]<=t<rangos[p][1]]
        if activos:
            i+=1
            vincular("+".join(activos),f"FASE_{i:02d}",(t,e),origen=t)
    claves={(v["sujeto"],v["funcion"]) for v in vinculos}
    if len(claves)!=len(vinculos):raise ValueError("Vínculo duplicado")
    return dict(jornadas=jornadas,intervalos=sorted(intervalos),vinculos=vinculos)
