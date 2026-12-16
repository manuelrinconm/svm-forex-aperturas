"""R01 regression; invented data only. Written before the reader correction."""
import unittest
from datetime import date,datetime
from caracterizacion.calendario_c02 import cargar_zonas,UTC
from caracterizacion.lector_c023 import leer_acotado
from caracterizacion.integracion_c023 import fecha_tablas
from test_integracion_c023 import fixture,Guard,row

class R01Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z,_=cargar_zonas()
    def test_cierre_legacy_invalido_no_se_convierte_en_volumen(self):
        for price,reason in (
            ("1,10000,1,20000,0,90000,1,123456,0","PRECIO_PRECISION"),
            ("1,10000,1,20000,0,90000,1,30000,0","OHLC_INCOHERENTE"),
            ("1,10000,1,20000,0,90000,1,10000","ESTRUCTURA_CAMPOS"),
        ):
            with self.subTest(price=price):
                rows=[row("2019.03.18 02:%02d:00"%i,"1,10000,1,10000,1,10000,1,10000,0") for i in range(29)]
                rows.append(row("2019.03.18 02:29:00",price))
                raw,m=fixture(rows)
                m["dialecto"]="LEGACY_COMA_4_PARES_VOL_ENTERO"
                regs=dict(leer_acotado("artificial",m,self.z["Europe/Helsinki"],lambda *a,**kw:Guard(raw,len(raw))))
                q=fecha_tablas(date(2019,3,18),self.z,regs)
                t=datetime(2019,3,18,tzinfo=UTC)
                w=next(v for v in q["intervalo"] if v["inicio_utc"]==t and v["n"]==30)
                self.assertEqual((w["estado"],w["validos"],w["invalidos"],w["ausentes"]),("INCOMPLETA",29,1,0))
                self.assertFalse(any(v["intervalo_id"]==w["intervalo_id"] for v in q["metrica"]+q["episodio"]))
                self.assertEqual(len(q["incidencia"]),1)
                self.assertEqual(q["incidencia"][0]["motivo"],reason)
