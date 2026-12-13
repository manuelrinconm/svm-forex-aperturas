import csv
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path

from caracterizacion.auditar_datos import auditar
from caracterizacion.caracterizar_sesiones import medir, movimientos, retrocesos, leer_dias, cuantiles

def barras(cierres, apertura=110000):
    r=[]
    for c in cierres:
        r.append((apertura,max(apertura,c),min(apertura,c),c))
        apertura=c
    return r

class CaracterizacionTests(unittest.TestCase):
    def test_excursiones_y_apertura(self):
        b=barras([109980,110020,110100,110070])
        r=medir(b)
        self.assertEqual(r["excursion_alcista_pips"],10)
        self.assertEqual(r["excursion_bajista_pips"],2)
        self.assertEqual(r["excursion_contraria_pct"],20)
        self.assertEqual(r["rango_pips"],12)
        self.assertEqual(r["desplazamiento_neto_pips"],7)
        self.assertEqual(r["minuto_maximo"],3)
        self.assertEqual(r["minuto_minimo"],1)
        self.assertEqual(r["cruces_apertura"],1)
        self.assertEqual(r["pct_cierres_arriba"],75)
        self.assertEqual(r["retroceso_alcista_max_pips"],3)
        self.assertEqual(r["secuencia_extremos"],"minimo_maximo")
        self.assertEqual(r["recorrido_cierres_pips"],17)
        self.assertAlmostEqual(r["eficiencia_cierres"],7/17)

    def test_reflejo(self):
        b=barras([109980,110020,110100,110070])
        bb=[(220000-o,220000-l,220000-h,220000-c) for o,h,l,c in b]
        a,c=medir(b),medir(bb)
        self.assertEqual(c["direccion_mayor_excursion"],"bajista")
        self.assertEqual(a["excursion_contraria_pct"],c["excursion_contraria_pct"])
        self.assertEqual(a["eficiencia_cierres"],c["eficiencia_cierres"])
        self.assertEqual(a["retroceso_alcista_max_pips"],c["retroceso_bajista_max_pips"])

    def test_mechas_y_empate(self):
        r=medir([(110000,110050,109950,110000)])
        self.assertEqual(r["direccion_mayor_excursion"],"empate")
        self.assertIsNone(r["excursion_contraria_pct"])
        self.assertIsNone(r["eficiencia_cierres"])
        self.assertEqual(r["eficiencia_ohlc_cota_superior"],0)
        self.assertEqual(r["recorrido_min_ohlc_pips"],20)
        self.assertEqual(r["secuencia_extremos"],"misma_vela_indeterminado")

    def test_giros_y_censura(self):
        m=movimientos([0,10,30,20,0,20,40],1)
        self.assertEqual([r["direccion"] for r in m],["alcista","bajista","alcista"])
        self.assertEqual([r["estado"] for r in m],["frontera_inicial","confirmado","censurado_final"])
        self.assertEqual(m[0]["minuto_fin"],2)
        self.assertEqual(m[0]["minuto_confirmacion_fin"],3)
        self.assertIsNone(m[-1]["minuto_confirmacion_fin"])
        self.assertEqual(movimientos([0,2,3,4],1),[])

    def test_recuperacion(self):
        r=retrocesos([0,20,10,20,0],1)
        self.assertEqual(r["episodios"],2)
        self.assertEqual(r["abiertos"],1)
        self.assertEqual(r["max_pips"],2)
        self.assertEqual(r["mediana_recuperacion_min"],1)

    def test_hash_y_reserva(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bid.csv"
            p.write_text("Time (EET),Open,High,Low,Close,Volume\n"
                "2024.12.31 15:00:00,1,10001,1,10003,1,10000,1,10002,8,62\n"
                "2025.01.01 02:00:00,NO_INTERPRETAR\n",encoding="utf-8")
            a=auditar(p,Path(d)/"aud",date(2024,12,31),date(2024,12,31))
            dias=list(leer_dias(p,a["meta"]))
            self.assertEqual(len(dias),1)
            self.assertEqual(list(dias[0][1].values()),[(110001,110003,110000,110002)])
            a["meta"]["sha256_prefijo"]="incorrecto"
            with self.assertRaises(ValueError):
                list(leer_dias(p,a["meta"]))

    def test_cuantiles(self):
        self.assertEqual(cuantiles([None,0,10])["mediana"],5)
        self.assertEqual(cuantiles([None]),{"n":0})

if __name__=="__main__":
    unittest.main()
