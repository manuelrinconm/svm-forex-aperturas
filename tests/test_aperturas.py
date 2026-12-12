"""Pruebas sin datos de mercado: la geometría y cobertura."""
import unittest
from datetime import date, timedelta
from decimal import Decimal
import tempfile
from pathlib import Path

from potencial_eurusd import ancla, ejemplos, perfil, medir_apertura
from analizar_aperturas import analizar, leer_csv

class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.r={k:perfil(v) for k,v in ejemplos().items()}

    def test_ascendente_y_descendente(self):
        a,b=self.r["Progreso sostenido"],self.r["Descenso reflejado"]
        self.assertAlmostEqual(a["puntos"], 54.5454545)
        self.assertEqual(a["puntos"], b["puntos"])

    def test_reversion(self):
        r=self.r["Ida y vuelta ordenada"]
        self.assertAlmostEqual(r["puntos"],54.5454545)
        self.assertEqual(r["puntos_globales"],0)

    def test_ruido(self):
        self.assertEqual(self.r["Vaivén repetido"]["puntos"],0)

    def test_salto(self):
        self.assertEqual(self.r["Salto y pausa"]["puntos"],0)

    def test_retrocesos(self):
        self.assertAlmostEqual(self.r["Avance con retrocesos"]["puntos"],39.03,places=2)

    def test_mechas(self):
        self.assertLess(self.r["Mechas amplias"]["puntos"], self.r["Progreso sostenido"]["puntos"])

    def test_tardio(self):
        r=self.r["Movimiento tardío"]
        self.assertEqual(r["mejor_ventana"],(20,30))
        self.assertGreater(r["puntos"],r["puntos_globales"])

    def test_invariantes(self):
        for r in self.r.values():
            self.assertGreaterEqual(r["puntos"],r["puntos_globales"])
            self.assertGreaterEqual(r["puntos"],r["puntos_con_M_inf"])
            self.assertGreaterEqual(r["puntos_con_M_inf"],r["puntos_con_M_sup"])
            self.assertGreaterEqual(r["puntos"],0)
            self.assertLess(r["puntos"],100)

    def test_hueco(self):
        with self.assertRaises(ValueError):
            perfil(ejemplos()["Progreso sostenido"][:-1])

    def test_ohlc_invalido(self):
        with self.assertRaises(ValueError):
            perfil([(1,0,2,1)]*30)

    def test_horarios_invierno_verano(self):
        self.assertEqual(ancla("Londres",date(2015,2,5)).hour,8)
        self.assertEqual(ancla("Londres",date(2015,7,6)).hour,7)
        self.assertEqual(ancla("Nueva York",date(2015,2,5)).hour,13)
        self.assertEqual(ancla("Nueva York",date(2015,7,6)).hour,12)

    def test_evento_no_observable(self):
        rows=analizar({},date(2015,2,5),date(2015,2,5))
        self.assertEqual(len(rows),3)
        self.assertTrue(all(r["estado"]=="no_observable" for r in rows))
        self.assertTrue(all(r["faltantes"]==30 for r in rows))

    def test_evento_real_formato_artificial(self):
        t=ancla("Tokio",date(2015,2,5))
        p=Decimal("1.12000")
        bars={t+timedelta(minutes=i):(p,p,p,p) for i in range(30)}
        r=analizar(bars,date(2015,2,5),date(2015,2,5))
        self.assertEqual(r[0]["resultado"]["puntos"],0)
        self.assertEqual(r[1]["estado"],"no_observable")

    def test_csv_coma(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"x.csv"
            f.write_text("Time (EET),Open,High,Low,Close,Volume\n2015.02.05 04:40:00,1,13557,1,13557,1,13552,1,13552,7,23\n2015.02.05 04:41:00,1,13557,1,13557,1,13552,1,13552,8\n")
            b,dups=leer_csv(f,"eet-coma","Europe/Helsinki","inicio")
            self.assertEqual(len(b),2)
            t,v=next(iter(b.items()))
            self.assertEqual((t.hour,t.minute),(2,40))
            self.assertEqual(v[3],Decimal("1.13552"))
            self.assertEqual(dups,0)

if __name__=="__main__":
    unittest.main()
