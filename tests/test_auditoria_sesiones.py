import tempfile
import unittest
from datetime import date
from pathlib import Path
from caracterizacion.auditar_datos import auditar, sesiones

HEADER = "Time (EET),Open,High,Low,Close,Volume\n"
OHLC = ",1,10001,1,10003,1,10000,1,10002,8,62\n"
OTRO = ",1,20001,1,20003,1,20000,1,20002,8,62\n"

class AuditoriaTests(unittest.TestCase):
    def test_solapamiento_y_duplicados(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"bid.csv"
            p.write_text(HEADER+"2024.01.02 15:00:00"+OHLC+
                "2024.01.02 15:00:00"+OHLC+
                "2024.01.02 15:01:00"+OHLC+
                "2024.01.02 15:01:00"+OTRO+
                "2024.01.02 15:02:00,mal\n", encoding="utf-8")
            r = auditar(p,Path(tmp)/"out",date(2024,1,2),date(2024,1,2))
            self.assertEqual(r["archivo"]["total"]["minutos_validos"],1)
            self.assertEqual(r["archivo"]["total"]["minutos_invalidos"],2)
            self.assertEqual(r["archivo"]["total"]["filas_duplicadas"],2)
            for s in ("Londres","Nueva York"):
                self.assertEqual(r["por_sesion"][s]["minutos_validos"],1)
                self.assertEqual(r["por_sesion"][s]["minutos_invalidos"],2)
                self.assertEqual(r["por_sesion"][s]["minutos_ausentes"],537)
            self.assertEqual(r["por_sesion"]["Tokio"]["minutos_ausentes"],540)
    def test_reserva(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"bid.csv"
            p.write_text(HEADER+"2024.12.31 15:00:00"+OHLC+
                "2025.01.01 02:00:00,NO_INTERPRETAR\n", encoding="utf-8")
            r = auditar(p,Path(tmp)/"out",date(2024,12,31),date(2024,12,31))
            self.assertEqual(r["archivo"]["total"]["filas"],1)
            with self.assertRaises(ValueError):
                auditar(p,Path(tmp)/"out",date(2025,1,1),date(2025,1,1))
    def test_sesiones_invierno_verano(self):
        for d,l,n in [(date(2024,1,2),8,13),(date(2024,7,2),7,12)]:
            rs = sesiones(d,d)[d]
            self.assertEqual([r["apertura_utc"][11:13] for r in rs],["00",f"{l:02}",f"{n:02}"])
            self.assertTrue(all(r["esperados"]==540 for r in rs))

if __name__=="__main__":
    unittest.main()
