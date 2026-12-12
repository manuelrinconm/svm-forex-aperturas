import unittest
from collections import deque
from datetime import date,timedelta
from decimal import Decimal
from pathlib import Path
import tempfile

from construir_preapertura import FEATURES, calculo_pre, fila_pre, fechas_pre, iterar_previas
from potencial_eurusd import ancla, ZONAS


def recta():
    p=Decimal("1.10000");d=Decimal(".00001")
    return [(p+i*d,p+(i+1)*d,p+i*d,p+(i+1)*d) for i in range(121)]


class PreTests(unittest.TestCase):
    def test_corte(self):
        t=ancla("Londres",date(2016,1,4))
        f=fechas_pre(t)
        self.assertEqual(len(f),121)
        self.assertEqual(f[0],t-timedelta(minutes=122))
        self.assertEqual(f[-1],t-timedelta(minutes=2))
        self.assertNotIn(t-timedelta(minutes=1),f)

    def test_simetria(self):
        b=recta()
        a=Decimal("1.1")
        mirror=[(2*a-o,2*a-l,2*a-h,2*a-c) for o,h,l,c in b]
        hist=[.2+i/100 for i in range(60)]
        f,g=calculo_pre(b,hist),calculo_pre(mirror,hist)
        self.assertEqual(tuple(f),FEATURES)
        for k in FEATURES:
            self.assertAlmostEqual(f[k],g[k],places=8)
        self.assertAlmostEqual(f["F10"],1)
        self.assertAlmostEqual(f["F13"],0)

    def test_historia_y_etiqueta_independientes(self):
        t=ancla("Londres",date(2016,1,4));b=dict(zip(fechas_pre(t),recta()))
        h1={s:deque([.2+i/100 for i in range(60)],maxlen=60) for s in ZONAS}
        h2={s:deque([.2+i/100 for i in range(60)],maxlen=60) for s in ZONAS}
        e=dict(fecha="2016-01-04",sesion="Londres",t=t,Y=1)
        f=fila_pre(e,b,h1);g=fila_pre(dict(e,Y=0),b,h2)
        self.assertTrue(f["modelo_elegible"])
        for k in FEATURES:self.assertEqual(f[k],g[k])
        self.assertEqual(len(h1["Londres"]),60)

    def test_minuto_faltante_no_venta_ni_imputacion(self):
        t=ancla("Tokio",date(2016,1,4)); fs=fechas_pre(t)
        b=dict(zip(fs,recta()));del b[fs[0]]
        h={s:deque(maxlen=60) for s in ZONAS}
        r=fila_pre(dict(fecha="2016-01-04",sesion="Tokio",t=t,Y=1),b,h)
        self.assertFalse(r["modelo_elegible"])
        self.assertEqual(r["pre_minutos_faltantes"],1)
        self.assertIsNotNone(r["F01"])
        self.assertEqual(len(h["Tokio"]),1)
        self.assertIsNone(r["F13"])

    def test_60_previas_no_contar_actual(self):
        t=ancla("Tokio",date(2016,1,4));b=dict(zip(fechas_pre(t),recta()))
        h={s:deque([.1+i*.001 for i in range(59)],maxlen=60) for s in ZONAS}
        r=fila_pre(dict(fecha="2016-01-04",sesion="Tokio",t=t,Y=1),b,h)
        self.assertEqual(r["previas_validas"],59)
        self.assertIsNone(r["F03"])
        self.assertFalse(r["modelo_elegible"])
        self.assertEqual(len(h["Tokio"]),60)

    def test_stream_no_lee_ohlc_futuro(self):
        t=ancla("Londres",date(2016,1,4))
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"p.csv"
            path.write_text("Time (EET),Open,High,Low,Close,Volume\n2016.01.04 09:58:00,1,10000,1,10000,1,10000,1,10000,7\n2016.01.04 09:59:00,FUTURO_NO_INTERPRETAR\n")
            ev=[dict(t=t,fecha="2016-01-04",sesion="Londres",Y=1)]
            audit={};result=list(iterar_previas(path,ev,"Europe/Helsinki","inicio",audit))
            self.assertEqual(len(result),1)
            self.assertEqual(list(result[0][1]),[t-timedelta(minutes=2)])
            self.assertEqual(audit["minutos_retenidos"],1)

    def test_ambiguo_se_aisla_y_continua(self):
        t=ancla("Londres",date(2016,1,4))
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"p.csv"
            path.write_text("Time (EET),Open,High,Low,Close,Volume\n2016.01.04 09:55:00,1,10000,1,10000,1,10000,1,10000,7\n2016.01.04 09:56:00,1,1,1,1,1,1,1,1,8\n2016.01.04 09:57:00,1,10000,1,10000,1,10000,1,10000,7\n2016.01.04 09:58:00,1,10000,1,10000,1,10000,1,10000,7\n2016.01.04 09:59:00,FUTURO_NO_INTERPRETAR\n")
            ev=[dict(t=t,fecha="2016-01-04",sesion="Londres",Y=1)]
            audit={};result=list(iterar_previas(path,ev,"Europe/Helsinki","inicio",audit))
            self.assertEqual(len(result[0][1]),3)
            self.assertNotIn(t-timedelta(minutes=4),result[0][1])
            self.assertEqual(audit["minutos_ambiguos"],1)
            self.assertEqual(audit["incidencias"][0]["interpretaciones"],2)
            self.assertFalse(fila_pre(ev[0],result[0][1],{s:deque(maxlen=60) for s in ZONAS})["modelo_elegible"])

    def test_cuarentena_anula_duplicado_valido(self):
        t=ancla("Londres",date(2016,1,4))
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"p.csv"
            path.write_text("Time (EET),Open,High,Low,Close,Volume\n2016.01.04 09:58:00,1,10000,1,10000,1,10000,1,10000,7\n2016.01.04 09:58:00,1,1,1,1,1,1,1,1,8\n2016.01.04 09:58:00,1,10000,1,10000,1,10000,1,10000,7\n")
            ev=[dict(t=t,fecha="2016-01-04",sesion="Londres",Y=0)]
            audit={};result=list(iterar_previas(path,ev,"Europe/Helsinki","inicio",audit))
            self.assertEqual(len(result[0][1]),0)
            self.assertEqual(audit["minutos_retenidos"],0)
            self.assertEqual(audit["minutos_cuarentena"],1)

    def test_plano(self):
        p=Decimal("1.10000")
        f=calculo_pre([(p,p,p,p)]*121,[])
        self.assertEqual(f["F10"],0)
        self.assertIsNone(f["F06"])
        self.assertIsNone(f["F11"])
        self.assertIsNone(f["F12"])


if __name__=="__main__":
    unittest.main()
