"""Auditoría de contrato C02-R. Sólo datos generados en memoria o temporales.

Ejecutar desde la raíz de una copia dispersa, con PYTHONPATH=.
Los contraejemplos se registran como DESVIACION. Un error no cuenta como éxito.
"""

import calendar
import copy
import csv
import hashlib
import io
import json
import math
import platform
import random
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, localcontext
from importlib.resources import files
from itertools import groupby, pairwise, permutations, product
from pathlib import Path
from threading import Event
from unittest.mock import patch

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import tzdata

from analizar_multianual import precios_eet
from caracterizacion import calendario_c02 as cal
from caracterizacion import estadistica_c023 as es
from caracterizacion import integracion_c023 as it
from caracterizacion import lector_c023 as le
from caracterizacion import medicion_c02 as med
from caracterizacion import publicacion_c023 as pu
from caracterizacion.caracterizar_sesiones import medir
from caracterizacion.perfiles_sesion import ventanas
from caracterizacion.preparar_aperturas import objetivo

REV = "01d735c67bf33534adcaf70a6f3a2ea4ccc9b2ba"
SEM = 20261215
UTC = timezone.utc
MIN = timedelta(minutes=1)
DIA = timedelta(days=1)
D = date(2019, 3, 18)
T = datetime(2019, 3, 18, tzinfo=UTC)
HEAD = "Time (EET),Open,High,Low,Close,Volume"
C01 = Path("docs/caracterizacion_integral_c01/ANEXOS")
Z, HASHES = cal.cargar_zonas()
HEL = Z["Europe/Helsinki"]
R = []


def sha(b):
    return hashlib.sha256(b).hexdigest()


def caso(i, req, exige, ok, observado):
    assert i not in {r["id"] for r in R}
    R.append(
        dict(
            id=i,
            requisito=req,
            esperado=exige,
            estado="CONFORME" if ok else "DESVIACION",
            observado=observado,
        )
    )


def rechaza(fn, ex=(ValueError, OverflowError)):
    try:
        fn()
    except ex:
        return True
    return False


def salida(v):
    if isinstance(v, np.generic):
        return v.item()
    raise TypeError(type(v).__name__)


def domingos(y, m):
    return [
        date(y, m, j)
        for j in range(1, calendar.monthrange(y, m)[1] + 1)
        if date(y, m, j).weekday() == 6
    ]


def agenda():
    # Reglas civiles del piloto, sin zoneinfo, sin cargar el CSV como oráculo.
    ds = [date(2016, 1, 1) + i * DIA for i in range(1461)]
    ref = list(
        csv.DictReader((C01 / "calendario_2016_2019.csv").read_text().splitlines())
    )
    ctrl = json.loads((C01 / "control.json").read_text())
    hh = {
        k: sha(files("tzdata.zoneinfo").joinpath(*k.split("/")).read_bytes())
        for k in ctrl["tzif_sha256"]
    }
    caso(
        "A01",
        "T01",
        "TZif y CSV idénticos a C01",
        hh == HASHES == ctrl["tzif_sha256"]
        and sha((C01 / "calendario_2016_2019.csv").read_bytes())
        == ctrl["calendario_sha256"]
        and tzdata.__version__ == ctrl["tzdata"]
        and tzdata.IANA_VERSION == ctrl["iana"],
        hh,
    )
    lab = [d for d in ds if d.weekday() < 5]
    assert [r["fecha"] for r in ref] == [d.isoformat() for d in lab]
    c = {
        e: dict(
            fechas=0,
            desfases=0,
            anclas=0,
            fases=0,
            union=0,
            compartidos=0,
            positivas=0,
            vacias=0,
            principales=0,
            intervalos=0,
        )
        for e in ("BASE", "LD16")
    }
    mezclados = 0
    for d, r in zip(lab, ref, strict=True):
        y = d.year
        eu = int(domingos(y, 3)[-1] < d < domingos(y, 10)[-1])
        us = int(domingos(y, 3)[1] < d < domingos(y, 11)[0])
        tf = datetime(d.year, d.month, d.day, tzinfo=UTC)
        u = 480 - 60 * eu
        v = 780 - 60 * us

        def reloj(x):
            return tf + x * MIN

        union = set()
        for e, ld in (("BASE", 540), ("LD16", 480)):
            j = cal.construir_fecha(d, Z, e)
            q = c[e]
            q["fechas"] += 1
            q["desfases"] += int(eu != us)
            expected = {
                "TK": (0, 540, u, 540),
                "LD": (u, u + ld, v, 60 * eu),
                "NY": (v, v + 540, u + ld, -300 + 60 * us),
            }
            roles = {(a["sujeto"], a["funcion"]): a for a in j["vinculos"]}
            assert len(roles) == len(j["vinculos"]) == 29 and len(j["jornadas"]) == 3
            for a in j["jornadas"]:
                p = a["plaza"]
                x, f, h, offset = expected[p]
                n = f - x
                assert (a["T"], a["E"]) == (reloj(x), reloj(f))
                assert a["offset_inicio_min"] == a["offset_fin_min"] == offset
                assert (
                    a["D"] == d
                    and a["dia_iso"] == d.isoweekday()
                    and a["lunes"] == (d.weekday() == 0)
                    and a["viernes"] == (d.weekday() == 4)
                )
                assert a["festivo"] is None and a["fuente_festivo"] is None
                if e == "BASE":
                    assert r[p.lower() + "_utc"] == reloj(x).strftime("%H:%M") and r[
                        p.lower() + "_fin_utc"
                    ] == reloj(f).strftime("%H:%M")
                    assert (
                        int(r[p.lower() + "_par_min"]) == h - x
                        and int(r[p.lower() + "_offset_min"]) == offset
                    )
                elif p == "NY":
                    assert int(r["ny_par_ld16_min"]) == h - x
                for label, k in {
                    "COMPLETA": n,
                    "PARCIAL": h - x,
                    "C30": 30,
                    **{"P" + str(b): n * b // 100 for b in (25, 50, 75, 100)},
                }.items():
                    lnk = roles[p, label]
                    assert (
                        lnk["intervalo"],
                        lnk["n"],
                        lnk["hito"],
                        lnk["minuto_inicio"],
                        lnk["minuto_fin"],
                        lnk["fraccion"],
                    ) == ((reloj(x), reloj(x + k)), k, reloj(x + k), 0, k, k / n)
                q["anclas"] += 1
                q["principales"] += 2
            # Partición independiente expresada en minutos desde medianoche UTC.
            cortes = [0, u, 540, v, u + ld, v + 540]
            for a, ((x, y), s) in enumerate(
                zip(
                    pairwise(cortes), ["TK", "TK+LD", "LD", "LD+NY", "NY"], strict=True
                ),
                1,
            ):
                w = roles[s, f"FASE_{a:02d}"]
                assert w["intervalo"] == (reloj(x), reloj(y)) and w["n"] == y - x
                assert (w["minuto_inicio"], w["minuto_fin"]) == (0, y - x)
                q["fases"] += 1
                q["union"] += y - x
                if "+" in s:
                    assert roles[s, "INTERSECCION"]["intervalo"] == w["intervalo"]
                    q["positivas"] += 1
                    q["compartidos"] += y - x
            assert (
                roles["TK+NY", "INTERSECCION"]["intervalo"] is None
                and roles["TK+NY", "INTERSECCION"]["estado"] == "NO_APLICA"
            )
            q["vacias"] += 1
            assert (
                roles["NY", "PARCIAL"]["intervalo"]
                == roles["LD+NY", "FASE_04"]["intervalo"]
            )
            phys = {t["intervalo"] for t in roles.values()} - {None}
            assert sorted(phys) == j["intervalos"]
            q["intervalos"] += len(phys)
            union.update(phys)
        mezclados += len(union)
        assert int(r["union_min"]) == v + 540
        assert [int(r[k]) for k in ("tk_ld_min", "ld_ny_min", "tk_ny_min")] == [
            540 - u,
            u + 540 - v,
            0,
        ]
        tab = it.fecha_tablas(d, Z, {})
        assert {
            (v["inicio_utc"], v["fin_utc"]) for v in tab["intervalo"]
        } == union and len(tab["intervalo"]) == len(union)
    for i, e in enumerate(c, 2):
        q = c[e]
        caso(
            f"A0{i}",
            "T01-T04",
            e + " civil, hitos, alias y fases",
            (q["fechas"], q["union"], q["compartidos"], q["desfases"])
            == (1043, 1335960, 353700 - (62580 if e == "LD16" else 0), 65),
            q,
        )
    caso(
        "A04",
        "T01/T04/T12",
        "Sin doble cuenta en ambas agendas",
        mezclados < sum(v["intervalos"] for v in c.values()),
        {
            "unicos": mezclados,
            "alias_entre_escenarios": sum(v["intervalos"] for v in c.values())
            - mezclados,
        },
    )
    we = sum(
        not any(cal.construir_fecha(d, Z).values()) for d in ds if d.weekday() >= 5
    )
    test = all(
        rechaza(lambda d=d: cal.construir_fecha(d, {}))
        for d in [date(2015, 12, 31), date(2020, 1, 1), T]
    )
    test &= all(
        rechaza(lambda d=d: cal.instante(d, 1, Z["Europe/London"]))
        for d in [date(2019, 3, 31), date(2019, 10, 27)]
    )
    caso(
        "A05",
        "T03",
        "Rechazo de fecha fuera de rango, hora no unívoca y fines de semana vacíos",
        test and we == 418,
        we,
    )
    a = (T, T + 30 * MIN)
    caso(
        "A06",
        "T04",
        "Sin hitos exteriores, contactos ni fracciones de minuto",
        all(cal.parcial(a, h) is None for h in (T - MIN, T, T + 30 * MIN, T + 31 * MIN))
        and cal.interseccion(a, (a[1], a[1] + MIN)) is None
        and rechaza(lambda: cal.minutos(T, T + timedelta(seconds=1))),
        "2 extremos y 2 exteriores",
    )
    return lab, mezclados


def rutas(b):
    rutas = [
        [((a, alto, bajo, c) if orden else (a, bajo, alto, c)) for orden in [0, 1]]
        for a, alto, bajo, c in b
    ]
    for combo in product(*rutas):
        x = sum(combo, ())
        dif = [p - q for i, p in enumerate(x) for q in x[i:]]
        yield max(dif), -min(dif), sum(abs(p - q) for p, q in pairwise(x))


def prof(x):
    return [max(x[: i + 1]) - p for i, p in enumerate(x)]


def episodios(x, s):
    q = prof(x if s == "D" else [-i for i in x])
    ep = []
    for activo, bloque in groupby(range(1, len(x)), key=lambda i: q[i] > 0):
        if not activo:
            continue
        ids = list(bloque)
        h = max(ids, key=q.__getitem__)
        fin = ids[-1] == len(x) - 1
        ep.append(
            dict(
                sentido=s,
                ordinal=len(ep) + 1,
                inicio=ids[0],
                ultimo=ids[-1],
                profundidad_indice=h,
                profundidad_ticks=q[h],
                duracion=len(ids),
                recuperacion=None if fin else ids[-1] + 1,
                censurado=fin,
                motivo="CENSURA_FINAL" if fin else None,
            )
        )
    return ep


def referencia(b):
    # Los dos órdenes canónicos alcanzan las cotas. Las 2^n combinaciones se
    # contrastan además por enumeración en la prueba B01.
    alta = [p for a, h, lw, c in b for p in (a, h, lw, c)]
    baja = [p for a, h, lw, c in b for p in (a, lw, h, c)]

    def movimientos(x):
        p = q = x[0]
        dd = uu = 0
        for y in x:
            dd = max(dd, p - y)
            uu = max(uu, y - q)
            p = max(p, y)
            q = min(q, y)
        return dd, uu

    ds, ui = movimientos(alta)
    di, us = movimientos(baja)
    O = b[0][0]  # noqa: E741 (notación de apertura en C01)
    Z0 = b[-1][-1]
    x = [O] + [a[3] for a in b]
    n = len(b)
    H0 = max(alta)
    L = min(alta)
    delta = Z0 - O
    d = abs(delta)
    s = int(delta > 0) - int(delta < 0)
    A = H0 - O
    B = O - L
    R0 = H0 - L
    dc, uc = movimientos(x)
    saltos = [a - p for p, (a, *_) in zip(x, b)]

    def largo(z):
        return sum(abs(q - p) for p, q in pairwise(z))

    V = largo(x)
    Vmin = sum(map(abs, saltos)) + sum(
        min(largo((a, h, lw, c)), largo((a, lw, h, c))) for a, h, lw, c in b
    )
    Q = sum((y - x0) ** 2 for x0, y in pairwise(x))

    def div(a, b0):
        return a / b0 if b0 else None

    def extremos(i, e):
        pos = [j for j, v in enumerate(b, 1) if v[i] == e]
        return pos[0], pos[-1], len(pos)

    up, dn = sum(x0 > O for x0 in x[1:]), sum(x0 < O for x0 in x[1:])
    cambios = sum((p - O) * (q - O) < 0 for p, q in pairwise([u for u in x if u != O]))
    eps = episodios(x, "D") + episodios(x, "U")
    vals = dict(
        n=n,
        O=O,
        Z=Z0,
        H=H0,
        L=L,
        delta=delta,
        d=d,
        s=s,
        A=A,
        B=B,
        R=R0,
        GH=H0 - Z0,
        GL=Z0 - L,
        pos=div(Z0 - L, R0),
        balance=div(A - B, R0),
        D_c=dc,
        U_c=uc,
        D_inf=di,
        D_sup=ds,
        U_inf=ui,
        U_sup=us,
        ancho_D=ds - di,
        ancho_U=us - ui,
        V=V,
        Vmin=Vmin,
        ef=div(d, V),
        ef_max=div(d, Vmin),
        n_saltos=len(saltos) - saltos.count(0),
        salto_abs=sum(map(abs, saltos)),
        Q=Q,
        vol=math.sqrt(Q / 100),
        vol_m1=math.sqrt(Q / (100 * n)),
        RV_log=math.fsum(math.log1p((y - u) / u) ** 2 for u, y in pairwise(x)),
        arriba=up,
        abajo=dn,
        igual=n - up - dn,
        frac_arriba=up / n,
        frac_abajo=dn / n,
        frac_igual=(n - up - dn) / n,
        cruces=cambios,
        vel_neta=delta / n / 10,
        vel_abs=d / n / 10,
        ritmo=V / n / 10,
        n_ep_D=sum(e["sentido"] == "D" for e in eps),
        n_ep_U=sum(e["sentido"] == "U" for e in eps),
    )
    for m, j, w in (("H", 1, H0), ("L", 2, L)):
        vals.update(zip(["i" + m + "1", "i" + m + "2", "n" + m], extremos(j, w)))
    F = max((p - O) * s for p in alta) if s else None
    M = (dc, di, ds) if s > 0 else (uc, ui, us)
    vals.update(
        F=F,
        C_op=R0 - F if s else None,
        M_c=M[0] if s else None,
        M_inf=M[1] if s else None,
        M_sup=M[2] if s else None,
        G=F - d if s else None,
        conservacion=d / F if s else None,
    )
    null = {
        k: (
            "DENOMINADOR_CERO"
            if k in ("ef", "ef_max", "pos", "balance")
            else "SIN_SIGNO"
        )
        for k, val in vals.items()
        if val is None
    }
    return vals, null, eps


def ejemplo(rng, n):
    b = []
    z = 100000
    for i in range(n):
        o = z + rng.choice([-4, 0, 0, 0, 5])
        z = o + rng.randrange(-10, 11)
        b.append((o, max(o, z) + rng.randrange(5), min(o, z) - rng.randrange(5), z))
    return b


def control(b):
    r = med.medir_intervalo(b)
    v = r["metrica"]
    m, nu, ep = referencia(b)
    assert set(m) == set(v) and nu == r["nulos"] and ep == r["episodios"]
    for k, val in v.items():
        assert type(val) is type(m[k])
        assert (
            math.isclose(val, m[k], rel_tol=1e-12, abs_tol=1e-12)
            if type(val) is float
            else val == m[k]
        ), (k, val, m[k])
    return v


def matematica():
    rng = random.Random(SEM)
    barras = [
        (a, h, lw, c)
        for a, h, lw, c in product((7, 10, 15), repeat=4)
        if lw <= a <= h and lw <= c <= h
    ]
    casos = paths = 0
    for n in [1, 2, 3]:
        for seq in product(barras, repeat=n):
            v = control(seq)
            ca, al, vs = zip(*rutas(seq))
            assert (min(ca), max(ca), min(al), max(al), min(vs)) == tuple(
                v[k] for k in ["D_inf", "D_sup", "U_inf", "U_sup", "Vmin"]
            )
            casos += 1
            paths += len(vs)
    caso(
        "B01",
        "T05/T08",
        "Cotas alcanzables, Vmin y referencia escalar en malla no equidistante",
        casos == 8420 and paths == 65640,
        dict(series=casos, rutas=paths, campos=len(v)),
    )
    parciales = 0
    for n in [1, 2, 4, 7, 30, 60, 120, 135, 180, 240, 270, 300, 405, 420, 480, 540]:
        for _ in range(10):
            b = ejemplo(rng, n)
            a = control(b)
            tras = control([tuple(v + 137 for v in r) for r in b])
            inv = control(
                [(300000 - o, 300000 - lw, 300000 - h, 300000 - c) for o, h, lw, c in b]
            )
            assert all(
                a[k] == tras[k] for k in a.keys() - {"O", "H", "L", "Z", "RV_log"}
            )
            assert (
                a["delta"] == -inv["delta"]
                and a["D_inf"] == inv["U_inf"]
                and a["M_sup"] == inv["M_sup"]
            )
            assert a["conservacion"] == inv["conservacion"]
            parciales += 1
    caso(
        "B02",
        "T05-T07",
        "Campos, índices, reflexión, traslado, episodios y nulos",
        parciales == 160,
        dict(originales=parciales, con_transformaciones=3 * parciales, semilla=SEM),
    )
    for b in [
        [(10, 10, 10, 10)] * 3,
        [(10, 30, 3, 10)] * 2,
        [
            (10, 15, 10, 15),
            (15, 15, 12, 12),
            (12, 15, 12, 12),
            (12, 15, 12, 15),
            (15, 15, 10, 10),
        ],
    ]:
        control(b)
    caso(
        "B03",
        "T05",
        "Cero, plano, empate de profundidad y última recuperación censurada",
        True,
        3,
    )
    for n in (30, 540):
        for _ in range(24):
            b = ejemplo(rng, n)
            a = med.medir_intervalo(b)["metrica"]
            s = a["s"]
            w = ventanas(b, n)[0]
            leg = medir(b)
            assert tuple(w[[0, 1, 3, 4, 5, 6, 7]]) == (
                a["d"],
                a["M_c"] if s else -1,
                s,
                a["V"],
                a["Vmin"],
                a["M_inf"] if s else -1,
                a["M_sup"] if s else -1,
            )
            for m, t in [
                ("delta", "desplazamiento_neto_pips"),
                ("R", "rango_pips"),
                ("A", "excursion_alcista_pips"),
                ("B", "excursion_bajista_pips"),
                ("V", "recorrido_cierres_pips"),
                ("D_c", "retroceso_alcista_max_pips"),
                ("U_c", "retroceso_bajista_max_pips"),
            ]:
                assert a[m] / 10 == leg[t]
            if n == 30:
                y = objetivo(b)
                assert (y["d_pips"], y["signo_diagnostico"]) == (a["d"] / 10, s)
                assert (y["u_inf"], y["u_sup"]) == tuple(
                    a["d"] / (a["d"] + a[p]) if s else 0.0 for p in ["M_sup", "M_inf"]
                )
    caso(
        "B04",
        "T15",
        "Paridad sintética con ventanas y medir, objetivo sólo C30",
        True,
        {"C30": 24, "C540": 24},
    )
    v = math.isqrt(2**63 - 1)
    ok = med.medir_intervalo([(1, 1 + v, 1, 1 + v)])["metrica"]["Q"] == v * v
    ok &= all(
        rechaza(lambda s=s: med.medir_intervalo(s))
        for s in [
            [(1, 2 + v, 1, 2 + v)],
            [(1, 2**63, 1, 1)],
            [(1, 2, 1, False)],
            [(1, 2, 1, 1.5)],
            [(1, 2, 1, 3)],
            [],
        ]
    )
    caso(
        "B05",
        "T05/T13",
        "Control exacto de int64 e inválidos",
        ok,
        {"mayor_d_con_Q_admisible": v},
    )
    x = 10**16
    rv = med.medir_intervalo([(x, x + 1, x, x + 1)])["metrica"]["RV_log"]
    with localcontext() as ctx:
        ctx.prec = 55
        ref = float((Decimal(x + 1).ln() - Decimal(x).ln()) ** 2)
    caso(
        "B06",
        "T05",
        "RV log estrictamente positiva para un tick a nivel int64 admisible",
        rv > 0,
        dict(inicio=x, d=1, calculada=rv, alta_precision=ref),
    )


FILA = "2019.03.18 02:00:00,1.1,1.2,0.9,1.1,0"


def datos(filas=(), inicio=D, fin=D + DIA):
    raw = (HEAD + "\n" + "".join(x + "\n" for x in filas)).encode()
    return raw, dict(
        permiso="C02.3_SINTETICO",
        tipo="SINTETICO",
        zona="Europe/Helsinki",
        sello="inicio",
        reloj_confirmado=False,
        recepcion_historica_confirmada=False,
        identidad="artificial",
        procedencia="generador C02-R",
        cabecera=HEAD,
        bytes=len(raw),
        sha256=sha(raw),
        registro_final_integro=True,
        inicio=inicio.isoformat(),
        fin_exclusivo=fin.isoformat(),
    )


def interpretar(rows, z=HEL):
    raw, m = datos(rows)
    return list(le.leer_acotado("ficticio", m, z, lambda *a, **k: io.BytesIO(raw)))


def lector(p):
    raw, m = datos([FILA])
    aperturas = []

    def nunca(*a, **k):
        aperturas.append(1)
        raise AssertionError("Apertura imprevista")

    variants = [
        None,
        {},
        dict(m, permiso="otro"),
        dict(m, tipo="REAL"),
        dict(m, registro_final_integro=False),
        dict(m, identidad=" "),
        dict(m, procedencia=""),
        dict(m, cabecera="x"),
        dict(m, sha256="x"),
        dict(m, bytes=True),
        dict(m, zona="UTC"),
        dict(m, sello="fin"),
        dict(m, fin_exclusivo="2020-01-02"),
    ]
    assert all(
        rechaza(lambda v=v: list(le.leer_acotado("nada", v, HEL, nunca)))
        for v in variants
    )
    assert rechaza(
        lambda: pu.publicar_sintetico(p / "inexistente", m, p / "invalido", "zzz")
    )
    caso(
        "C01",
        "T09",
        "Manifiesto incompatible o revisión mal formada se detienen antes de leer",
        not aperturas,
        len(variants) + 1,
    )
    assert le.BLOQUE == 2**20
    n = 3 * le.BLOQUE + 177
    s = b"X" * (n - 1) + b"\n"
    fichero = p / "inventado.bin"
    fichero.write_bytes(s + b"CENTINELA")
    llamadas = []

    class Monitor(io.FileIO):
        def read(self, nreq=-1):
            assert nreq > 0 and self.tell() + nreq <= n
            b = super().read(nreq)
            llamadas.append((nreq, self.tell()))
            return b

    def abrir(ruta, modo, buffering):
        assert buffering == 0 and modo == "rb"
        return Monitor(ruta, modo)

    le.copiar_prefijo(fichero, p / "copia", dict(m, bytes=n, sha256=sha(s)), abrir)
    caso(
        "C02",
        "T09",
        "Lectura sin búfer de tres bloques y resto, sin sondeo posterior",
        len(llamadas) == 4 and llamadas[-1][1] == n and (p / "copia").read_bytes() == s,
        llamadas,
    )
    with tempfile.TemporaryDirectory(dir=p) as w:
        with patch.object(tempfile, "tempdir", w):
            for data, mm in [
                (raw[:-1], m),
                (raw, dict(m, sha256="0" * 64)),
                (raw, dict(m, bytes=len(raw) - 1, sha256=sha(raw[:-1]))),
            ]:
                assert rechaza(
                    lambda: list(
                        le.leer_acotado(
                            "artificial", mm, HEL, lambda *a, **k: io.BytesIO(data)
                        )
                    )
                )
                assert not list(Path(w).iterdir())

            class Fallo(io.BytesIO):
                def read(self, *args):
                    raise InterruptedError("corte sintético")

            assert rechaza(
                lambda: list(le.leer_acotado("s", m, HEL, lambda *a, **k: Fallo(raw))),
                InterruptedError,
            )
            assert not list(Path(w).iterdir())
            g = le.leer_acotado("s", m, HEL, lambda *a, **k: io.BytesIO(raw))
            next(g)
            g.close()
            assert not list(Path(w).iterdir())
    caso(
        "C03",
        "T09",
        "Limpieza en el lector acotado con truncamiento, hash, corte, interrupción y cierre explícito",
        True,
        5,
    )
    tmp = p / "directa"
    fallo = rechaza(
        lambda: le.copiar_prefijo(
            "x", tmp, dict(m, sha256="0" * 64), lambda *a, **k: io.BytesIO(raw)
        )
    )
    caso(
        "C04",
        "T09",
        "El auxiliar de copia aislado no deja bytes tras fallar",
        fallo and not tmp.exists(),
        dict(rechazo=fallo, queda_copia=tmp.exists()),
    )
    raw2, m2 = datos(
        [FILA.replace("2019.03.18 02:00", "2020.01.01 01:59")],
        date(2019, 12, 31),
        date(2020, 1, 1),
    )
    borde = FILA.replace("2019.03.18 02:00", "2020.01.01 02:00").encode() + b"\n"

    class Tope(io.BytesIO):
        def read(self, n=-1):
            assert 0 <= n <= len(raw2) - self.tell()
            return super().read(n)

    got = list(le.leer_acotado("x", m2, HEL, lambda *a, **k: Tope(raw2 + borde)))
    assert got[0][0] == datetime(2019, 12, 31, 23, 59, tzinfo=UTC)
    assert rechaza(
        lambda: list(
            le.leer_acotado(
                "x",
                dict(m2, sha256=sha(raw2 + borde), bytes=len(raw2 + borde)),
                HEL,
                lambda *a, **k: io.BytesIO(raw2 + borde),
            )
        )
    )
    caso(
        "C05",
        "T10",
        "Último minuto UTC incluido, siguiente excluido",
        True,
        got[0][0].isoformat(),
    )
    horas = [
        "2019.03.31 03:05:00",
        "2019.10.27 03:05:00",
        "2019.02.29 02:00:00",
        "2019.03.18 02:00:01",
    ]
    assert all(rechaza(lambda x=x: le.sello_utc(x, HEL)) for x in horas)
    assert all(
        rechaza(lambda x=x: interpretar(x))
        for x in [
            [FILA.replace("02:00", "02:01"), FILA],
            [""],
            ["fecha,invalida"],
            [FILA + '"' + ',"' + "sinfin"],
        ]
    )
    assert le.sello_utc("2019.07.01 03:00:00", HEL) == datetime(2019, 7, 1, tzinfo=UTC)
    caso(
        "C06",
        "T10/T11",
        "Rechazar ambigüedad, inexistencia, desorden y CSV roto. Verano UTC+3",
        True,
        9,
    )
    t1 = interpretar([FILA])[0][0]
    t2 = interpretar([FILA], UTC)[0][0]
    caso(
        "C07",
        "T09/T10",
        "La API de lectura debe ligar el reloj a sus bytes verificados",
        t1 == t2,
        dict(helsinki=t1.isoformat(), sustituto=t2.isoformat()),
    )
    assert rechaza(lambda: le.tick("1.123456"))
    precio = [
        "1.1,1.2,0.9,1.1,999",
        '"1,1","1,20","0,90000","1,10","ignorado"',
        "1,10000,1,20000,0,90000,1,10000,0,5",
    ]
    y = [le.ohlc(next(csv.reader(["t," + a]))) for a in precio]
    assert all(i == (110000, 120000, 90000, 110000) for i in y)
    assert all(
        rechaza(lambda x=x: le.tick(x))
        for x in ["1e0", "-1", "0", "1.123456", "1.1.1", "NaN", "Inf"]
    )
    caso(
        "C08",
        "T11",
        "Separación de formatos válidos y revelación de seis decimales en formato normal",
        True,
        y,
    )
    ejemplos = [
        "1,10000,1,20000,0,90000,1,123456,0",
        "1,10000,1,20000,0,90000,1,30000,0",
        "1,10000,1,20000,0,90000,1,10000",
    ]

    def parse(line):
        return interpretar(["2019.03.18 02:00:00," + line])[0][1]["barra"]

    out = [parse(a) for a in ejemplos]
    legacy = [
        tuple(int(x * 100000) for x in precios_eet(["t"] + a.split(","), 1))
        for a in ejemplos
    ]
    caso(
        "C09",
        "T11",
        "Sin reinterpretar un cierre de seis decimales, incoherente o sin volumen bajo formato de origen conocido",
        not any(out),
        dict(filas=ejemplos, leido=out, legado=legacy),
    )
    amb = parse("1,10000,1,20000,0,90000,1,10000,0")
    caso("C10", "T11", "Varias interpretaciones válidas se aíslan", amb is None, amb)
    # Precio de cierre intencionadamente inválido en el minuto 30, no hay precio correcto imputable.
    filas = [FILA.replace("02:00:", f"02:{i:02d}:") for i in range(29)] + [
        "2019.03.18 02:29:00," + ejemplos[0]
    ]
    q = it.fecha_tablas(D, Z, dict(interpretar(filas)))
    w = next(v for v in q["intervalo"] if v["inicio_utc"] == T and v["n"] == 30)
    mm = next((a for a in q["metrica"] if a["intervalo_id"] == w["intervalo_id"]), {})
    caso(
        "C11",
        "T11/T12",
        "Evitar publicar C30 si el último cierre del formato declarado por el generador es inválido",
        not mm,
        dict(estado=w["estado"], d_ticks=mm.get("d"), cierre=mm.get("Z")),
    )
    filas = [
        FILA,
        FILA,
        FILA.replace(",1.1,", ",1.15,"),
        FILA.replace(",1.1,", ",x,", 1),
    ]
    res = [v[0][1] for v in [interpretar(seq) for seq in permutations(filas)]]
    assert interpretar([FILA, FILA])[0][1]["duplicados"] == 1
    caso(
        "C12",
        "T11",
        "Un minuto inválido en cualquier permutación",
        len(set(map(str, res))) == 1 and res[0]["barra"] is None,
        dict(permutaciones=len(res), salida=res[0]),
    )
    nuevo = raw.replace(b"1.1,1.2", b"1.0,1.2")
    assert len(nuevo) == len(raw)
    original = le.copiar_prefijo

    def deteriorar(origen, archivo, *args):
        original(origen, archivo, *args)
        Path(archivo).write_bytes(nuevo)

    with patch.object(le, "copiar_prefijo", deteriorar):
        lect = list(le.leer_acotado("s", m, HEL, lambda *a, **k: io.BytesIO(raw)))
    caso(
        "C13",
        "T09",
        "La copia que efectivamente se interpreta coincide con el flujo verificado",
        lect[0][1]["barra"][0] == 110000,
        dict(entrada=110000, apertura_tras_fallo_inyectado=lect[0][1]["barra"][0]),
    )
    accepts = not rechaza(
        lambda: le.validar_manifiesto(
            dict(m, reloj_confirmado=0, recepcion_historica_confirmada=0)
        )
    )
    caso(
        "C14",
        "T09",
        "Booleanos estrictos en el manifiesto",
        not accepts,
        {"admite_ceros_numericos": accepts},
    )


def registros(b, t=T):
    return {
        t + i * MIN: dict(barra=v, filas=1, duplicados=0, motivos=[])
        for i, v in enumerate(b)
    }


def metricas(t):
    return {r["intervalo_id"]: r for r in t["metrica"]}


def integracion():
    b = ejemplo(random.Random(SEM + 1), 1260)
    tab = it.fecha_tablas(D, Z, registros(b))
    met = metricas(tab)
    assert len(met) == len(tab["intervalo"])
    total = 0
    for w in tab["intervalo"]:
        start = (w["inicio_utc"] - T) // MIN
        end = start + w["n"]
        rec = control(b[start:end])
        m = met[w["intervalo_id"]]
        assert all(m[k] == rec[k] for k in rec)
        if end < len(b):
            vv = registros(
                b[:end] + [(240000, 240001, 239999, 240000)] * (len(b) - end)
            )
            m2 = metricas(it.fecha_tablas(D, Z, vv))[w["intervalo_id"]]
            assert m2 == m
            total += 1
    caso(
        "D01",
        "T08/T12",
        "Inicio propio y prefijos invariantes tras cambiar las barras posteriores",
        True,
        dict(intervalos=len(met), con_sufijo=total),
    )
    for hueco in [0, 29, 30, 479, 480, 719, 720, 1019, 1259]:
        regs = registros(b)
        regs.pop(T + hueco * MIN)
        out = it.fecha_tablas(D, Z, regs)
        for v in out["intervalo"]:
            falta = v["inicio_utc"] <= T + hueco * MIN < v["fin_utc"]
            assert (
                v["ausentes"] == int(falta) == v["hueco_max"]
                and v["invalidos"] == 0
                and v["validos"] == v["n"] - int(falta)
            )
            assert (v["intervalo_id"] in metricas(out)) != falta
    vac = it.fecha_tablas(date(2019, 3, 22), Z, {})
    assert len(vac["jornada"]) == 6 and len(vac["vinculo"]) == 58 and not vac["metrica"]
    caso(
        "D02", "T12", "Nueve huecos en límites e intersecciones y fecha vacía", True, 9
    )
    regs = registros(b)
    regs[T + 720 * MIN] = dict(
        barra=None,
        filas=3,
        duplicados=2,
        motivos=["PRECIO_FORMATO", "DUPLICADO_CONFLICTIVO"],
    )
    del regs[T + 721 * MIN]
    v = it.fecha_tablas(D, Z, regs)
    assert (
        len(v["incidencia"]) == 3
        and len({a["minuto_utc"] for a in v["incidencia"]}) == 1
    )
    affected = [a for a in v["intervalo"] if a["invalidos"]]
    assert all(
        a["duplicados"] == 2 and a["ausentes"] == 1 and a["hueco_max"] == 2
        for a in affected
    )
    caso(
        "D03",
        "T11/T12",
        "Dos motivos y duplicados no multiplican el minuto",
        bool(affected),
        dict(afectados=len(affected), filas_incidencia=3, minutos=1),
    )
    p1 = [(100, 110, 100, 110)]
    p2 = [(120, 122, 120, 122)]
    x, y, t = [med.medir_intervalo(w)["metrica"] for w in (p1, p2, p1 + p2)]
    g = y["O"] - x["Z"]
    c = p2[0][-1] - p2[0][0]
    assert t["V"] == x["V"] + y["V"] - abs(c) + abs(g + c)
    assert t["Q"] == x["Q"] + y["Q"] - c * c + (g + c) ** 2
    campos = set(tab["metrica"][0])
    caso(
        "D04",
        "T08",
        "Publicar cambio entre fases y cuerpo inicial o vista equivalente",
        "cuerpo_inicial" in campos and "frontera" in tab,
        dict(
            salto=g,
            cuerpo=c,
            Q_suma=x["Q"] + y["Q"],
            Q_conjunta=t["Q"],
            V_suma=x["V"] + y["V"],
            V_conjunta=t["V"],
        ),
    )

    def variantes():
        yield "sin_jornadas", lambda a: a["jornada"].clear()
        yield (
            "falta_vinculo_P100",
            lambda a: a["vinculo"].remove(
                next(r for r in a["vinculo"] if r["funcion"] == "P100")
            ),
        )
        yield "validos_negativos", lambda a: a["intervalo"][0].update(validos=-1)
        yield (
            "clave_fisica_desligada",
            lambda a: a["intervalo"][0].update(inicio_utc=T + MIN),
        )
        yield "sin_episodios", lambda a: a["episodio"].clear()
        yield (
            "motivo_desconocido",
            lambda a: a["metrica"][0].update(pos=None, nulos={"pos": "SIN_CAUSA"}),
        )
        yield "fecha_distinta", lambda a: a["jornada"][0].update(D=D + DIA)

    aceptadas = []
    for nombre, op in variantes():
        t = copy.deepcopy(tab)
        op(t)
        if not rechaza(lambda: it.validar_tablas(t)):
            aceptadas.append(nombre)
    caso(
        "D05",
        "T12/T13",
        "Rechazar tablas mutiladas aunque los IDs restantes existan",
        not aceptadas,
        aceptadas,
    )
    caso(
        "D06",
        "T13",
        "Claves repetidas y huérfanos rechazados",
        all(
            rechaza(lambda k=k: it.validar_tablas({**tab, k: tab[k] + [tab[k][0]]}))
            for k in ["vinculo", "metrica", "jornada", "intervalo", "episodio"]
        )
        and rechaza(lambda: it.validar_tablas({**tab, "metrica": []})),
        6,
    )


def publicacion(p):
    def linea(t):
        return t.astimezone(HEL).strftime("%Y.%m.%d %H:%M:%S") + ",1,1,1,1,0"

    inicio = date(2018, 12, 31)
    r, m = datos(
        [linea(datetime(2018, 12, 31, tzinfo=UTC) + i * MIN) for i in range(30)],
        inicio,
        date(2019, 1, 3),
    )
    src = p / "generado"
    src.write_bytes(r)

    def run(dest, itera=it.iterar_fechas, meta=m, rev=REV):
        return pu.publicar_sintetico(src, meta, p / dest, rev, iterador=itera)

    u = run("bueno")
    v = run("replica")
    assert u == v and pu.verificar_publicacion(p / "bueno") == u
    tables = pu.esquemas()
    assert tables["jornada"].field("D").type == pa.date32()
    assert tables["intervalo"].field("inicio_utc").type == pa.timestamp("us", tz="UTC")
    assert (
        tables["metrica"].field("O").type == pa.int64()
        and tables["metrica"].field("vol").type == pa.float64()
    )
    assert tables["metrica"].field("n").type == pa.int32()
    lecturas = 0
    for k, sc in tables.items():
        rr = []
        for anio in [2018, 2019]:
            t = pq.read_table(p / "bueno" / str(anio) / (k + ".parquet"))
            assert t.schema == sc
            rr += t.to_pylist()
            lecturas += 1
        assert len(rr) == u["conteos"][k]
        claves = [tuple(r[x] for x in it.CLAVES[k]) for r in rr]
        assert sorted(set(claves)) == claves
        if k == "metrica":
            assert len(rr) == 1 and rr[0]["Q"] == 0
            assert (
                json.loads(rr[0]["nulos"])["F"] == "SIN_SIGNO" and rr[0]["pos"] is None
            )
    caso(
        "P01",
        "T13",
        "Dos años, tablas vacías tipadas, nulos, filas, orden e igualdad de dos publicaciones",
        True,
        dict(archivos=lecturas, filas=u["conteos"], run_id=u["run_id"]),
    )

    def corta(*a):
        yield next(it.iterar_fechas(*a))
        raise InterruptedError("interrupción artificial")

    assert rechaza(lambda: run("cortado", corta), InterruptedError)
    assert not (p / "cortado").exists() and not list(p.glob(".cortado*"))
    assert rechaza(lambda: run("bueno"), FileExistsError)
    ruta = p / "replica/2019/metrica.parquet"
    ruta.write_bytes(ruta.read_bytes() + b"CORRUPCION")
    assert rechaza(lambda: pu.verificar_publicacion(p / "replica"))
    caso(
        "P02",
        "T13",
        "Destino existente, excepción controlada y corrupción de archivo se detectan",
        True,
        3,
    )
    activo = Event()
    seguir = Event()

    def espera(*a):
        activo.set()
        if not seguir.wait(10):
            raise TimeoutError("sin segundo escritor")
        yield from it.iterar_fechas(*a)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futuro = pool.submit(run, "concurrente", espera)
        try:
            assert activo.wait(10)
            assert rechaza(lambda: run("concurrente"), FileExistsError)
        finally:
            seguir.set()
        assert futuro.result() == u
    caso(
        "P03",
        "T13",
        "Dos escritores cooperantes, bloqueo real y un único resultado",
        not list(p.glob(".concurrente*")),
        dict(escritores=2, publicaciones=1),
    )

    def mal(tipo):
        def produce(*args):
            dias = list(it.iterar_fechas(*args))
            if tipo == "repetir":
                dias.insert(1, dias[0])
            if tipo == "omitir":
                dias.pop()
            if tipo == "desorden":
                dias[1], dias[2] = dias[2], dias[1]
            if tipo == "fuera":
                extra = date(2019, 1, 3)
                dias.append((extra, it.fecha_tablas(extra, Z, {})))
            if tipo == "vacio":
                dias.clear()
            yield from dias

        return produce

    problemas = {}
    for variante in ["repetir", "omitir", "desorden", "fuera", "vacio"]:
        try:
            z = run(variante, mal(variante))
            assert pu.verificar_publicacion(p / variante) == z
            problemas[variante] = dict(
                jornadas=z["conteos"]["jornada"],
                id_igual=z["run_id"] == u["run_id"],
                archivos=len(z["salidas"]),
            )
        except (ValueError, FileExistsError):
            pass
    caso(
        "P04",
        "T12/T13",
        "El publicador debe rechazar una agenda alterada por el productor de lotes",
        not problemas,
        problemas,
    )
    destino = p / "bueno"
    archivo = destino / "manifiesto.json"
    original = archivo.read_text()
    pasan = []
    for campo in ("conteos", "run_id", "tzif", "entrada", "revision"):
        mm = json.loads(original)
        if campo == "conteos":
            mm[campo]["metrica"] = 999
        elif campo == "entrada":
            mm[campo]["fin_exclusivo"] = "2019-01-01"
        else:
            mm[campo] = "simulado"
        archivo.write_text(json.dumps(mm))
        if not rechaza(lambda: pu.verificar_publicacion(destino)):
            pasan.append(campo)
    archivo.write_text(original)
    caso(
        "P05",
        "T13",
        "Reconciliar metadatos con las filas e identidad al releer",
        not pasan,
        pasan,
    )
    original_writer = pq.ParquetWriter

    class EscrituraParcial:
        def __init__(self, path, sc, **kwargs):
            self.real = original_writer(path, sc, **kwargs)
            self.falla = path.name == "metrica.parquet"

        def write_table(self, t):
            if not self.falla:
                self.real.write_table(t)

        def close(self):
            self.real.close()

    with patch.object(pq, "ParquetWriter", EscrituraParcial):
        z = run("sin_lote")
    ver = pu.verificar_publicacion(p / "sin_lote")
    reales = sum(
        pq.ParquetFile(y).metadata.num_rows
        for y in (p / "sin_lote").glob("*/metrica.parquet")
    )
    caso(
        "P06",
        "T13",
        "Detectar lote omitido antes de renombrar",
        ver["conteos"]["metrica"] == reales,
        dict(
            declaradas=z["conteos"]["metrica"], reales=reales, verificacion_acepta=True
        ),
    )
    extra = run("extra", meta=dict(m, campo_no_previsto="MARCA_PRIVADA_ARTIFICIAL"))
    caso(
        "P07",
        "T09/T13",
        "No copiar metadatos libres a un manifiesto exportable",
        "MARCA_PRIVADA_ARTIFICIAL" not in json.dumps(extra),
        {"campo_extra_preservado": "campo_no_previsto" in extra["entrada"]},
    )

    class CierreRoto(EscrituraParcial):
        def close(self):
            self.real.close()
            if self.falla:
                raise OSError("cierre artificial fallido")

    with patch.object(pq, "ParquetWriter", CierreRoto):
        assert rechaza(lambda: run("interrumpido"), OSError)
    restos = dict(
        lock=(p / ".interrumpido.lock").exists(),
        staging=bool(list(p.glob(".interrumpido.tmp-*"))),
        publicado=(p / "interrumpido").exists(),
    )
    caso(
        "P08",
        "T13",
        "Sin temporales ni bloqueo tras fallo persistente al cerrar escritores",
        not any(restos.values()),
        restos,
    )
    mrow = pq.read_table(p / "bueno/2018/metrica.parquet").to_pylist()[0]
    mrow["nulos"] = json.loads(mrow["nulos"])
    assert all(
        rechaza(lambda a=a: pu.tabla_arrow("metrica", [dict(mrow, vol=a)], tables))
        for a in [float("inf"), float("nan")]
    )
    assert rechaza(lambda: pu.tabla_arrow("metrica", [dict(mrow, O=1.25)], tables))
    caso(
        "P09",
        "T13",
        "Campos float no finitos y ticks fraccionarios rechazados",
        True,
        3,
    )
    zz = run("revision", rev="0" * 40)
    caso(
        "P10",
        "T09/T13",
        "Revisión vinculada al código usado y alcance de identidad verificable",
        zz["revision"] == REV,
        {
            "acepta_revision_nula": zz["revision"] == "0" * 40,
            "claves_en_manifiesto": "claves" in zz,
            "numpy_en_manifiesto": "numpy" in zz,
        },
    )


def estadistica(fechas):
    assert es.cuantil7([], 0.5) is None and es.cuantil7([8], 0.75) == 8
    assert es.cuantil7([1, 5], 0.25) == 2 and es.cuantil7([4, 0, 0, 4], 0.5) == 2
    rng = random.Random(SEM)
    for _ in range(100):
        a = [rng.randrange(-10, 11) for _ in range(rng.randrange(1, 70))]
        for h in (0, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 1):
            assert math.isclose(
                es.cuantil7(a, h),
                np.quantile(a, h, method="linear"),
                abs_tol=1e-12,
                rel_tol=1e-12,
            )
    for x in [float("nan"), float("inf"), float("-inf")]:
        assert rechaza(lambda: es.cuantil7([x], 0.5)) and rechaza(
            lambda: es.cuantil7([1], x)
        )
    caso(
        "E01",
        "T14",
        "Cuantiles tipo 7 n=0,1,2, empates, 800 comparaciones y no finitos",
        True,
        800,
    )
    x = es.cuantil7([-1e308, 1e308], 0.5)
    caso("E02", "T14", "Salida finita si la mediana exacta es cero", x == 0, str(x))
    v = []
    m = []
    for i, d in enumerate(fechas[:5]):
        for p in ("TK", "NY"):
            k = p + str(i)
            v.append(
                dict(D=d, escenario="BASE", sujeto=p, funcion="C30", intervalo_id=k)
            )
            if (i, p) not in [(1, "TK"), (2, "NY")]:
                m.append(dict(intervalo_id=k, d=None if (i, p) == (4, "NY") else 2 * i))

    def obs(v0, m0, p="TK"):
        return es.observaciones(v0, m0, "BASE", p, "C30", "d")

    left = obs(v, m)
    right = obs(v, m, "NY")
    common = [k for k in left if left[k] is not None and right[k] is not None]
    assert common == [fechas[0], fechas[3]]
    assert (
        rechaza(lambda: obs(v + [v[0]], m))
        and rechaza(lambda: obs(v + [dict(v[0], D=fechas[6])], m))
        and rechaza(lambda: obs(v, m + [m[0]]))
    )
    caso(
        "E03",
        "T14",
        "Máscaras de dos vistas y rechazo de alias duplicados",
        len(left) == len(right) == 5,
        dict(
            agenda=5,
            disponibles_TK=4,
            disponibles_NY=3,
            pares=len(common),
            metodo="intersección manual",
        ),
    )
    d = obs([dict(v[0], D="incorrecta")], m)
    caso(
        "E04",
        "T14",
        "No aceptar fecha inválida como clave de vista",
        not d,
        dict(acepta_texto=bool(d)),
    )
    a = obs(v, m)
    b = obs(
        v,
        [r for r in m if r["intervalo_id"] != "TK0"]
        + [dict(intervalo_id="TK0", d=None)],
    )
    caso(
        "E05",
        "T14",
        "Separar ausente, métrica nula y no aplicable en denominadores",
        a[fechas[1]] != b[fechas[0]],
        {
            "sin_fila": a[fechas[1]],
            "nulo": b[fechas[0]],
            "requiere_union_externa": True,
        },
    )
    stats = {}
    for L in [5, 10, 20]:
        B = 2000
        sem = SEM + L
        ids, h = es.indices_bloques(fechas, L, B, sem)
        assert ids.dtype == np.dtype("<i4") and ids.shape == (B, len(fechas))
        g = np.random.Generator(np.random.PCG64(sem))
        ref = np.empty_like(ids)
        lens = [sum(t.year == y for t in fechas) for y in range(2016, 2020)]
        for rep in range(B):
            inicio = 0
            for tam in lens:
                comienzos = g.integers(0, tam - L + 1, size=(tam + L - 1) // L)
                sec = (comienzos[:, None] + np.arange(L)).ravel()[:tam] + inicio
                fin = inicio + tam
                assert sec.min() >= inicio and sec.max() < fin
                ref[rep, inicio:fin] = sec
                inicio = fin
        assert np.array_equal(ids, ref) and sha(ref.astype("<i4").tobytes()) == h
        i = np.arange(len(fechas))
        masks = np.vstack([i % 7 != 0, i % 5 != 1, i % 3 != 1]).T
        datos0 = np.column_stack([i, i * 2, i * 3])[ids]
        assert np.all(datos0[:, :, 2] == datos0[:, :, 0] * 3)
        assert np.array_equal(masks[ids][:, :, 1], datos0[:, :, 0] % 5 != 1)
        stats[L] = dict(B=B, semilla=sem, sha256=h)
    caso(
        "E06",
        "T14",
        "Índices anuales contiguos sin envolver y máscaras comunes",
        True,
        stats,
    )
    malos = [
        fechas[1:5] + fechas[6:10],
        fechas[:2] * 2,
        fechas[:3][::-1],
        [date(2019, 3, 17)],
        [],
    ]
    assert all(rechaza(lambda f=f: es.indices_bloques(f, 1, 1, 42)) for f in malos)
    assert rechaza(lambda: es.indices_bloques(fechas[:3], 4, 1, 42))
    caso(
        "E07",
        "T14",
        "Rechazo de huecos internos, año corto, duplicados, desorden, fines de semana y vacío",
        True,
        6,
    )
    trunc = es.indices_bloques(fechas[1:], 10, 2, 42)[0]
    caso(
        "E08",
        "T14",
        "Contrastar extremos de la agenda contra el dominio completo solicitado",
        trunc.shape[1] == len(fechas),
        dict(esperadas=len(fechas), aceptadas=trunc.shape[1]),
    )


def main():
    if not __debug__:
        raise ValueError("Ejecutar sin -O")
    assert not Path("research").exists(), "Requiere copia dispersa"
    t = time.perf_counter()
    dias, unicos = agenda()
    matematica()
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        lector(p)
        integracion()
        publicacion(p)
    estadistica(dias)
    r = dict(
        revision=REV,
        semilla=SEM,
        entorno=dict(
            python=platform.python_version(),
            plataforma=platform.system(),
            arquitectura=platform.machine(),
            tzdata=tzdata.__version__,
            iana=tzdata.IANA_VERSION,
            numpy=np.__version__,
            pyarrow=pa.__version__,
        ),
        segundos=round(time.perf_counter() - t, 3),
        grupos=len(R),
        conformes=sum(v["estado"] == "CONFORME" for v in R),
        desviaciones=sum(v["estado"] == "DESVIACION" for v in R),
        unicos=unicos,
        resultados=R,
    )
    print(json.dumps(r, default=salida, ensure_ascii=False, indent=2, allow_nan=False))
    return 1 if r["desviaciones"] else 0


if __name__ == "__main__":
    sys.exit(main())
