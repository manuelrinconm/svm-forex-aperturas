import unittest
from datetime import date, datetime, timedelta, timezone
from caracterizacion.preparar_aperturas import agenda, previa, minutos, construir_evento, objetivo, variables

T=datetime(2024,6,3,12,tzinfo=timezone.utc)

class TestPrepararAperturas(unittest.TestCase):
    def test_agenda(self):
        self.assertEqual(len(list(agenda())),7044)
        with self.assertRaises(ValueError):
            list(agenda(date(2025,1,1),date(2025,1,2)))

    def test_corte(self):
        for h in (30,60,120):
            ts=previa(T,h)
            self.assertEqual(len(ts),h)
            self.assertEqual(ts[-1],T-timedelta(minutes=2))
            self.assertEqual(ts[0],T-timedelta(minutes=h+1))
            self.assertFalse(set(ts)&set(minutos(T,30)))

    def test_independencia(self):
        bars={t:(100000,100002,99999,100001) for t in previa(T,120)}
        for t in minutos(T,30):
            bars[t]=(100000,100010,99999,100009)
        a,x,y=construir_evento(T.date(),"Nueva York",T,bars,set())
        for t in minutos(T,30):
            bars[t]=(100000,100020,99999,100019)
        b,z,q=construir_evento(T.date(),"Nueva York",T,bars,set())
        self.assertEqual(x,z)
        self.assertNotEqual(y,q)
        self.assertEqual(a["elegible"],1)

    def test_faltantes_independientes(self):
        bars={t:(100000,100001,99999,100000) for t in minutos(T,30)}
        c,x,y=construir_evento(T.date(),"Nueva York",T,bars,set())
        self.assertEqual(c["elegible"],0)
        self.assertEqual(c["post30_validos"],30)
        self.assertEqual(y["d_pips"],0)
        self.assertEqual(y["u_inf"],0)
        self.assertIsNone(y["m_inf_pips"])
        self.assertNotIn("pre30_neto_pips",x)

    def test_forma(self):
        b=[(100000+i,100001+i,100000+i,100001+i) for i in range(30)]
        y=objetivo(b)
        self.assertEqual(y["d_pips"],3)
        self.assertEqual(y["u_sup"],1)
        self.assertLessEqual(y["u_inf"],y["u_sup"])
        self.assertEqual(y["signo_diagnostico"],1)

    def test_ventana_plana(self):
        x=variables([(100000,100000,100000,100000)]*30)
        self.assertEqual(x["eficiencia"],0)
        self.assertEqual(x["posicion_cierre"],0.5)
        self.assertEqual(x["volatilidad_pips"],0)

if __name__=="__main__":
    unittest.main()
