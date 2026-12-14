import unittest
import lzma
import struct
from datetime import date,datetime,timedelta,timezone
from caracterizacion.contrastar_reloj import decodificar,clave_local,comparar

class TestContrasteReloj(unittest.TestCase):
    def test_bi5(self):
        d=date(2024,7,8)
        b=lzma.compress(struct.pack(">5If",3600,108000,108002,107999,108003,1.0))
        t=datetime(2024,7,8,1,tzinfo=timezone.utc)
        self.assertEqual(decodificar(b,d),{t:(108000,108003,107999,108002)})
    def test_bi5_invalido(self):
        b=lzma.compress(struct.pack(">5If",61,108000,108002,107999,108003,1.0))
        with self.assertRaises(ValueError):
            decodificar(b,date(2024,7,8))
    def test_zona_y_sello(self):
        t=datetime(2024,3,11,12,tzinfo=timezone.utc)
        self.assertEqual(clave_local(t,"EET_EU","inicio"),t)
        self.assertEqual(clave_local(t,"EET_EU","cierre"),t+timedelta(minutes=1))
        self.assertEqual(clave_local(t,"EET_DST_US","inicio"),t+timedelta(hours=1))
    def test_comparacion(self):
        t=datetime(2024,7,8,12,tzinfo=timezone.utc)
        p=(108000,108003,107999,108002)
        self.assertEqual(comparar({t:p},{t:p},set(),"EET_EU","inicio")["exactas"],1)
        self.assertEqual(comparar({t:p},{t:p},set(),"EET_EU","cierre")["ausentes"],1)
