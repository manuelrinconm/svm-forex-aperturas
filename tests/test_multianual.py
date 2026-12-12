import tempfile
import unittest
from datetime import date,datetime,timezone,timedelta
from decimal import Decimal
from pathlib import Path
from analizar_multianual import ventanas, leer_ventanas, precios_eet, resumen_periodo
from potencial_eurusd import ancla
from resumir_anual import clasificar
from test_resumen import eventos_simulados


class MultiTests(unittest.TestCase):
    def test_ventanas(self):
        w=ventanas(date(2016,1,4),date(2016,1,4))
        self.assertEqual(len(w),90)
        self.assertIn(datetime(2016,1,4,8,tzinfo=timezone.utc),w)
        self.assertNotIn(datetime(2016,1,4,8,30,tzinfo=timezone.utc),w)

    def test_lector_restringido_y_sin_leer_fila_reservada(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"prices.csv"
            p.write_text("Time (EET),Open,High,Low,Close,Volume\n2016.01.04 01:59:00,precio_no_usado\n2016.01.04 02:00:00,1,13557,1,13557,1,13552,1,13552,7,23\n2016.01.04 02:01:00,precio_no_usado\n2025.01.01 00:00:00,precio_reservado\n")
            wanted={datetime(2016,1,4,0,tzinfo=timezone.utc)}
            bars,audit=leer_ventanas(p,"eet-coma","Europe/Helsinki","inicio",wanted)
            self.assertEqual(len(bars),1)
            self.assertEqual(audit["filas_leidas"],2)
            self.assertEqual(list(bars.values())[0][3],Decimal("1.13552"))
            self.assertEqual(audit["minutos_retenidos"],1)

    def test_precio_igual_a_uno(self):
        vals=precios_eet(["t","1","1","00001","0","99999","1","123"],2)
        self.assertEqual(vals,(Decimal("1"),Decimal("1.00001"),Decimal(".99999"),Decimal("1")))

    def test_orden_exportacion_coma(self):
        vals=precios_eet(["t","1","13557","1","13557","1","13552","1","13552","8"],2)
        self.assertEqual(vals[0],Decimal("1.13557"))
        self.assertEqual(vals[3],Decimal("1.13552"))

    def test_no_reset_entre_anios(self):
        data=eventos_simulados(62)
        # Traslada 62 fechas hábiles para que las últimas crucen al año siguiente.
        ds=[]; d=date(2016,10,10)
        while len(ds)<62:
            if d.weekday()<5:ds.append(d)
            d+=timedelta(days=1)
        for i,r in enumerate(data):
            fecha=ds[i//3]
            r["fecha"]=fecha.isoformat()
            r["t_utc"]=ancla(r["sesion"],fecha).isoformat()
            r["resultado"]["t_utc"]=r["t_utc"]
        rows=clasificar(data)
        result=resumen_periodo(rows)
        self.assertEqual(result["total"]["clasificados"],6)
        self.assertGreater(result["por_anio"]["2017"]["total"]["clasificados"],0)
        self.assertEqual(result["desarrollo_2016_2019"]["clasificados"],6)


if __name__=="__main__":
    unittest.main()
