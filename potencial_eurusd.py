"""Medición retrospectiva del recorrido de una apertura de EUR/USD. Versión 1.0.

Python 3.10+ y datos de zonas horarias IANA para la conversión local. Sin dependencias
de terceros. No lee archivos, no consulta servicios ni procesa series al importarse.
La demostración usa únicamente ocho secuencias artificiales. No calcula ganancias.

Uso con precios decimales, si se estudian datos en el futuro:
  t = ancla("Londres", fecha_local)      # fecha_local debe ser datetime.date
  informe = medir_apertura(t, barras)     # 30 tuplas (datetime_con_zona, O, H, L, C)
Cada marca es el inicio del minuto. Usar cadenas decimales para evitar redondeos.
Para formas puramente geométricas: perfil([(O,H,L,C), ...]) en pips relativos.
"""
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from math import sqrt
from statistics import median
from zoneinfo import ZoneInfo

ZONAS = {"Tokio": ("Asia/Tokyo", 9), "Londres": ("Europe/London", 8),
         "Nueva York": ("America/New_York", 8)}
VENTANAS = ((0, 30), (0, 10), (5, 15), (10, 20), (15, 25), (20, 30))
UTC = timezone.utc


def ancla(plaza, fecha):
    """Convención local, sin consultar festivos. También permite revisar fechas a mano."""
    zona, h = ZONAS[plaza]
    if fecha.weekday() >= 5:
        raise ValueError("Se esperan días de lunes a viernes en hora local")
    return datetime.combine(fecha, time(h), ZoneInfo(zona)).astimezone(UTC)


def _entero(x, factor):
    v = Decimal(str(x)) * factor
    if not v.is_finite() or v != v.to_integral_value():
        raise ValueError("Se requieren precios finitos con precisión de hasta 0,1 pip")
    return int(v)


def _validar(b):
    if not b:
        raise ValueError("Sin velas")
    for o, h, l, c in b:
        if not l <= min(o, c) <= max(o, c) <= h:
            raise ValueError("OHLC inconsistente")


def _utc(t):
    if not isinstance(t, datetime) or t.utcoffset() is None or t.second or t.microsecond:
        raise ValueError("Se espera el inicio exacto de minuto y zona horaria explícita")
    return t.astimezone(UTC)


def medir_apertura(t, barras):
    """Entrada oficial. Un evento completo. Rechaza huecos, conflictos y duplicados."""
    t = _utc(t)
    if not datetime(2015, 1, 1, tzinfo=UTC) <= t <= datetime(2027, 1, 1, tzinfo=UTC) - timedelta(minutes=30):
        raise ValueError("Fuera del periodo de estudio")
    b = []
    for i, (ts, *precios) in enumerate(barras):
        if _utc(ts) != t + timedelta(minutes=i) or len(precios) != 4:
            raise ValueError("Orden o cobertura no válidos")
        fila = tuple(_entero(v, 100000) for v in precios)
        if min(fila) <= 0:
            raise ValueError("Precio no positivo")
        b.append(fila)
    return dict(t_utc=t.isoformat(), **_perfil(b))


def perfil(velas_pips):
    """Un bloque de 30 velas artificiales en pips, admite valores relativos negativos."""
    return _perfil([tuple(_entero(v, 10) for v in z) for z in velas_pips])


def _giros(x, umbral):
    """Cierres y apertura inicial en décimas de pip. Un giro requiere dirección previa."""
    minimo = maximo = x[0]
    im = ix = lado = 0
    giros = []
    for i, p in enumerate(x[1:], 1):
        if lado == 0:
            if p >= maximo:
                maximo, ix = p, i
            if p <= minimo:
                minimo, im = p, i
            if maximo - minimo >= umbral:
                lado = 1 if ix > im else -1
        elif lado == 1:
            if p >= maximo:
                maximo, ix = p, i
            elif maximo - p >= umbral:
                giros.append((ix, i))
                minimo, im, lado = p, i, -1
        else:
            if p <= minimo:
                minimo, im = p, i
            elif p - minimo >= umbral:
                giros.append((im, i))
                maximo, ix, lado = p, i, 1
    return giros


def _forma(u, k=10):
    return 100 * u / (k + u)


def _ventana(b, a, fin):
    # Todos los cálculos internos de distancia usan enteros de 0,1 pip.
    bloques = b[a:fin]
    x = [b[a-1][3] if a else b[0][0]] + [v[3] for v in bloques]
    n = fin-a
    delta = [j-i for i, j in zip(x, x[1:])]
    d = abs(x[-1]-x[0])
    lc = sum(map(abs, delta))
    lmin = sum(abs(o-x[i])+2*(h-l)-abs(c-o)
               for i, (o,h,l,c) in enumerate(bloques))
    rc = max(x)-min(x)
    r = max([x[0]]+[v[1] for v in bloques])-min([x[0]]+[v[2] for v in bloques])
    ec = d/lc if lc else 0.0
    e = d/lmin if lmin else 0.0
    diferencias = [(x[j]-x[i],j-i) for j in range(1,n+1) for i in range(j)]
    tau = abs(sum((v>0)-(v<0) for v,_ in diferencias))/len(diferencias)
    paso = abs(median(v/dt for v,dt in diferencias))/10
    pares = [i*j for i,j in zip(delta,delta[1:]) if i*j]
    base = dict(inicio=a, fin=fin, n=n, D=d/10, rango=r/10, rango_cierres=rc/10,
                extremo_desde_origen=max(abs(p-x[0]) for p in x)/10,
                recorrido_cierres=lc/10, recorrido_minimo=lmin/10,
                variacion=sqrt(sum(v*v for v in delta))/10, E_c=ec, E=e,
                tau_abs=tau, pendiente_abs=paso, velocidad=d/(10*n),
                alternancia=sum(p<0 for p in pares)/len(pares) if pares else None,
                inmoviles=delta.count(0)/n,
                concentracion=max(map(abs,delta))/lc if lc else None,
                giros_relativos=len(_giros(x,rc/4)) if rc else 0,
                excursion_alta=(max(x)-x[0])/10, excursion_baja=(x[0]-min(x))/10)
    if not d:
        return dict(base, M=None, M_inf=None, M_sup=None, B=None, T=None,
                    n_ef=None, pico=None, minuto_pico=None, permanencia=None, retencion=None, duracion_max=None,
                    minutos_en_retroceso=None, sin_recuperar=None, intervalo_20_80=None,
                    Q=0., U=0., U_con_M_inf=0., U_con_M_sup=0., puntos=0.)
    s = 1 if x[-1]>x[0] else -1
    z = [s*(p-x[0]) for p in x]
    pico = dd = max_t = t = 0
    avance, retro = [], []
    prev_alto = limite_inf = ancho = 0
    for j,(o,h,l,c) in enumerate(bloques,1):
        avance.append(max(0,z[j]-pico))
        pico = max(pico,z[j])
        retro.append(pico-z[j])
        dd = max(dd,retro[-1])
        t = t+1 if retro[-1] else 0
        max_t = max(max_t,t)
        zo = s*(o-x[0])
        bajo,alto = sorted((s*(l-x[0]), s*(h-x[0])))
        limite_inf = max(limite_inf,prev_alto-bajo,zo-bajo,alto-z[j])
        prev_alto = max(prev_alto,alto)
        ancho = max(ancho,alto-bajo)
    limite_sup = max(limite_inf,ancho)
    assert 0 <= dd <= limite_inf <= limite_sup and 0 <= e <= ec <= 1
    nef = pico**2/sum(g*g for g in avance)
    T = (nef-1)/(n-1)
    B = d/(d+dd)
    q = (e*B*T)**(1/3)
    u = (d/10)*q
    def distancia(m):
        return (d/10)*(e*(d/(d+m))*T)**(1/3)
    a20 = next(j for j,v in enumerate(z) if 5*v >= pico)
    a80 = next(j for j,v in enumerate(z) if 5*v >= 4*pico)
    k = z.index(pico)
    permanencia = (sum(2*v>=pico for v in z[k+1:])/(n-k)) if k<n else None
    return dict(base, M=dd/10, M_inf=limite_inf/10, M_sup=limite_sup/10,
                B=B, T=T, n_ef=nef, pico=pico/10, minuto_pico=k, permanencia=permanencia, retencion=d/pico,
                duracion_max=max_t, minutos_en_retroceso=sum(v>0 for v in retro),
                sin_recuperar=t>0, intervalo_20_80=a80-a20,
                Q=q, U=u, U_con_M_inf=distancia(limite_inf),
                U_con_M_sup=distancia(limite_sup), puntos=_forma(u))


def _perfil(b):
    _validar(b)
    if len(b)!=30:
        raise ValueError("Se requieren exactamente 30 velas M1")
    x = [b[0][0]]+[v[3] for v in b]
    ventanas = [_ventana(b,*w) for w in VENTANAS]
    g = ventanas[0]
    mejor = max(ventanas,key=lambda w:w['U'])
    locales = [w['U'] for w in ventanas[1:]]
    a, b2 = x[10]-x[0], x[30]-x[10]
    eps = (max(x)-min(x))/10
    if abs(a)<=eps:
        evolucion = "sin desplazamiento inicial claro"
    elif abs(b2)<=eps:
        evolucion = "saldo posterior reducido"
    elif a*b2>0:
        evolucion = "continuación neta"
    elif abs(a+b2)<=eps:
        evolucion = "regreso al origen"
    elif a*(a+b2)>0:
        evolucion = "retroceso parcial"
    else:
        evolucion = "reversión con cruce del origen"
    marcas = []
    if g['rango']==0:
        marcas.append('plana')
    if g['rango']>0 and g['rango_cierres']==0:
        marcas.append('solo excursiones intraminuto')
    if g['rango_cierres']>0 and g['D']<=0.2*g['rango_cierres']:
        marcas.append('saldo pequeño respecto al rango')
    if g['concentracion'] is not None and g['concentracion']>=0.8:
        marcas.append('impulso concentrado')
    if g['E_c']<=0.30 and g['tau_abs']<=0.35 and g['giros_relativos']>=3:
        marcas.append('vaivén frecuente')
    if g['D'] and g['E_c']>=0.60 and g['M']<=0.25*g['D'] and g['T']>=0.20:
        marcas.append('orden en cierres')
    if g['E_c']>0 and g['E'] < g['E_c']/2:
        marcas.append('cierres que ocultan oscilaciones')
    return dict(puntos=mejor['puntos'], puntos_globales=g['puntos'],
                U_max=mejor['U'], mejor_ventana=(mejor['inicio'],mejor['fin']) if mejor['U'] else None,
                puntos_locales_mediana=_forma(median(locales)),
                puntos_con_M_inf=_forma(max(w['U_con_M_inf'] for w in ventanas)),
                puntos_con_M_sup=_forma(max(w['U_con_M_sup'] for w in ventanas)),
                evolucion=evolucion, marcas=marcas,
                giros={k:_giros(x,10*k) for k in (1,2,4)}, ventanas=ventanas)


def horizonte(velas_pips):
    """Ventana completa aislada para 5, 15, 30, 60, 90 o 120 min. OHLC en pips relativos."""
    b=[tuple(_entero(p,10) for p in v) for v in velas_pips]
    _validar(b)
    if len(b) not in (5,15,30,60,90,120):
        raise ValueError("Horizonte fuera del diseño")
    return _ventana(b,0,len(b))


def contexto(actual, anteriores):
    """Rango relativo, solo con observaciones anteriores. No descarga ni lee una serie.

    anteriores: secuencia cronológica de 60 ternas completas de diccionarios de
    medir_apertura, en orden Tokio, Londres, Nueva York. Verificar fechas y plaza
    al prepararla. La comparación de rango y puntos usa días previos completos.
    """
    if len(anteriores)!=60 or any(len(t)!=3 for t in anteriores):
        raise ValueError("Se requieren 60 días previos completos con las tres plazas")
    def sello(r):
        return _utc(datetime.fromisoformat(r["t_utc"]))
    def lugar(t):
        for pos, plaza in enumerate(ZONAS):
            if ancla(plaza,t.date())==t:
                return pos
        raise ValueError("El instante no coincide con las anclas principales")
    ahora=sello(actual)
    pos=lugar(ahora)
    ultima=None
    for terna in anteriores:
        horas=list(map(sello,terna))
        fechas={t.date() for t in horas}
        if (len(fechas)!=1 or horas[0].date()>=ahora.date()
            or (ultima is not None and horas[0].date()<=ultima)
            or list(map(lugar,horas))!=[0,1,2]):
            raise ValueError("Revisar el orden de plazas, las fechas y la separación temporal")
        ultima=horas[0].date()
    def rango(r):
        return r['ventanas'][0]['rango']
    def percentil(v,serie):
        return 100*(sum(z<v for z in serie)+0.5*sum(z==v for z in serie))/len(serie)
    todos=[r for fila in anteriores for r in fila]
    propios=[fila[pos] for fila in anteriores]
    rp=percentil(rango(actual),list(map(rango,todos)))
    pp=percentil(actual['U_max'],[r['U_max'] for r in todos])
    ps=percentil(actual['U_max'],[r['U_max'] for r in propios])
    return dict(percentil_rango=rp, percentil_potencial=pp,
                percentil_en_plaza=ps, rango_comprimido=rp<=25,
                potencial_relativo_alto=actual['U_max']>0 and pp>=75,
                vaiven_amplio=rp>=75 and 'vaivén frecuente' in actual['marcas'])


def ejemplos():
    """Los enteros en las secuencias representan décimas de pip. Ningún dato de mercado."""
    def velas(p, mecha=0):
        return [(a/10,(max(a,b)+mecha)/10,(min(a,b)-mecha)/10,b/10)
                for a,b in zip(p,p[1:])]
    recta=[4*i for i in range(31)]
    etapas=[0]
    for v in [10,-5,10,-5,10]:
        for _ in range(6):
            etapas.append(etapas[-1]+v)
    return {
        "Progreso sostenido":velas(recta),
        "Descenso reflejado":velas([-p for p in recta]),
        "Salto y pausa":velas([0]+[120]*30),
        "Ida y vuelta ordenada":velas([12*min(i,20-i) if i<=20 else 0 for i in range(31)]),
        "Vaivén repetido":velas([120*(i%2) for i in range(31)]),
        "Avance con retrocesos":velas(etapas),
        "Mechas amplias":velas(recta,5),
        "Movimiento tardío":velas([12*max(0,i-20) for i in range(31)])
    }


if __name__=="__main__":
    print("Únicamente trayectorias artificiales. Los puntos no son probabilidades.")
    for nombre,datos in ejemplos().items():
        r=perfil(datos)
        print(f"{nombre:25}  global {r['puntos_globales']:5.1f}   presencia {r['puntos']:5.1f}")
