import unittest
from collections import deque
from datetime import datetime,timezone,timedelta
from caracterizacion.preparar_estructura import fechas,estructura,fila

T=datetime(2024,6,3,12,tzinfo=timezone.utc)

class TestEstructura(unittest.TestCase):
    def test_corte(self):
        self.assertEqual(fechas(T,121)[0],T-timedelta(minutes=122))
        self.assertEqual(fechas(T,121)[-1],T-timedelta(minutes=2))

    def test_monotona(self):
        b=[(100000+i,100001+i,100000+i,100001+i) for i in range(30)]
        r=estructura(b)
        # Cota conservadora V2 incluye el rango intravela de un tick.
        self.assertAlmostEqual(r["pre30_forma_inf"],30/31)
        self.assertEqual(r["pre30_retroceso_sup_pips"],0.1)
        self.assertEqual(r["pre30_forma_sup"],1.)
        self.assertAlmostEqual(r["pre30_concentracion_actividad"],1/6)
        self.assertEqual(r["pre30_persistencia_5m"],1.)

    def test_plana(self):
        r=estructura([(100000,100000,100000,100000)]*30)
        self.assertEqual(r["pre30_forma_inf"],0.)
        self.assertIsNone(r["pre30_retroceso_inf_pips"])
        self.assertIsNone(r["pre30_concentracion_actividad"])

    def test_invariancia_futuro(self):
        b={q:(100000,100003,99999,100002) for q in fechas(T,121)}
        h=lambda:{"Tokio":deque([0.1]*60,maxlen=60)}
        a=fila(T.date(),"Tokio",T,b,set(),h())
        b[T-timedelta(minutes=1)]=(200000,200001,199999,200001)
        b[T]=(200000,200002,199999,200002)
        self.assertEqual(a,fila(T.date(),"Tokio",T,b,set(),h()))

    def test_cobertura_parcial(self):
        b={q:(100000,100003,99999,100002) for q in fechas(T,31)}
        h={"Tokio":deque(maxlen=60)}
        a=fila(T.date(),"Tokio",T,b,set(),h)
        self.assertIsNotNone(a["F01"])
        self.assertIsNone(a["F03"])
        self.assertIsNone(a["F13"])
        self.assertIsNotNone(a["pre30_forma_inf"])
        self.assertEqual(len(h["Tokio"]),1)
