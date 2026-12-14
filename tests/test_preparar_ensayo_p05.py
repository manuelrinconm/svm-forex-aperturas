import unittest
import tempfile
from pathlib import Path
from caracterizacion.preparar_ensayo_p05 import entradas,resultados,FEATURES,ejecutar

def ejemplo():
    c=dict(fecha="2020-01-02",sesion="Tokio",
        apertura_utc="2020-01-02T00:00:00+00:00",
        fecha_utc="2020-01-02",prediccion_utc="2020-01-01T23:59:00+00:00",
        etiqueta_fin_utc="2020-01-02T00:30:00+00:00")
    for h in (30,60,120):
        c.update({f"pre{h}_validos":str(h),f"pre{h}_invalidos":"0",f"pre{h}_ausentes":"0"})
    c.update(post30_validos="30",post30_invalidos="0",post30_ausentes="0",elegible="1")
    x=dict(pre30_rango_vela_medio_pips="2",pre60_rango_vela_medio_pips="1",
        pre30_eficiencia=".4",pre30_posicion_cierre=".8")
    y=dict(d_pips="2",u_inf=".3",u_sup=".4")
    return c,x,y

class TestP05(unittest.TestCase):
    def test_separacion_futuro(self):
        c,x,y=ejemplo()
        a=entradas(c,x)
        c.update(post30_validos="0",post30_ausentes="30",elegible="0")
        y.update(d_pips="",u_inf="",u_sup="")
        self.assertEqual(a,entradas(c,x))
        self.assertEqual(resultados(c,y)["observable"],0)
        for k in ("d_pips","u_inf","u_sup","elegible","post30_validos"):
            self.assertNotIn(k,a)

    def test_ventana_corta(self):
        c,x,y=ejemplo()
        c.update(pre120_validos="119",pre120_ausentes="1")
        a=entradas(c,x)
        self.assertEqual(a["emision_teorica"],1)
        self.assertEqual(a["pre120_completa"],0)
        self.assertAlmostEqual(a["X30"],.6)
        self.assertGreater(a["R"],0)

    def test_falta_pre60(self):
        c,x,y=ejemplo()
        c.update(pre60_validos="59",pre60_ausentes="1",pre120_validos="119",pre120_ausentes="1")
        x["pre60_rango_vela_medio_pips"]=""
        a=entradas(c,x)
        self.assertEqual(a["emision_teorica"],0)
        self.assertTrue(all(a[k] is None for k in FEATURES))

    def test_cero_y_cotas(self):
        c,x,y=ejemplo()
        y.update(d_pips="0",u_inf="0",u_sup="0")
        self.assertEqual(resultados(c,y)["observable"],1)
        y["u_inf"]=".2"
        with self.assertRaises(ValueError):
            resultados(c,y)

    def test_reserva_y_reloj(self):
        c,x,y=ejemplo()
        c["apertura_utc"]="2025-01-02T00:00:00+00:00"
        with self.assertRaises(ValueError):
            entradas(c,x)
        c,x,y=ejemplo()
        c["prediccion_utc"]=c["apertura_utc"]
        with self.assertRaises(ValueError):
            entradas(c,x)

    def test_integracion_fuente_congelada(self):
        source=Path(__file__).resolve().parents[1]/"research/predictiva/p01"
        with tempfile.TemporaryDirectory() as tmp:
            salida=Path(tmp)/"ensayo"
            r=ejecutar(source,salida)
            self.assertEqual((r["agenda"],r["emision_teorica"],r["puntuables"]),(7044,7019,7013))
            self.assertEqual([f["test"]["puntuables"] for f in r["folds"]],[778,778,781,780,780,777,781])
            self.assertTrue(all(not f["purged_dates"] for f in r["folds"]))
            self.assertFalse(r["reloj_confirmado"])
            self.assertFalse(r["recepcion_historica_confirmada"])
            self.assertEqual(set(r["sha256_salidas"]),{"entradas.csv","objetivos.csv"})
