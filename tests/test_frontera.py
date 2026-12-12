import unittest
from revisar_frontera import seleccionar, construir_informes
from potencial_eurusd import ZONAS
from analizar_aperturas import grafico


def datos():
    filas=[]
    for plaza in ZONAS:
        for i,p in enumerate([50,70,74.2,74.9,75,75.3,79,99,None]):
            filas.append(dict(fecha=f"2016-07-{i+1:02}",sesion=plaza,t_utc=f"2016-07-{i+1:02}T00:00:00+00:00",Y=None if p is None else int(p>=75),percentil_potencial=p))
    return filas


class FronteraTests(unittest.TestCase):
    def test_muestreo_equilibrado(self):
        c,cov=seleccionar(datos(),n=2)
        self.assertEqual(len(c),12)
        self.assertEqual(len(cov),6)
        self.assertTrue(all(r["seleccionados"]==2 for r in cov))
        for s in ZONAS:
            self.assertEqual(sorted(r["percentil_potencial"] for r in c if r["sesion"]==s),[74.2,74.9,75,75.3])

    def test_determinista_y_sin_repeticiones(self):
        a,_=seleccionar(datos())
        b,_=seleccionar(datos())
        self.assertEqual(a,b)
        self.assertEqual(len({(r["fecha"],r["sesion"]) for r in a}),len(a))

    def test_escasez_de_un_lado(self):
        a,c=seleccionar([r for r in datos() if r["Y"]==0])
        self.assertTrue(all(r["Y"]==0 for r in a))
        self.assertTrue(all(r["seleccionados"]==0 for r in c if r["Y"]==1))

    def test_grafico_ciego(self):
        r=dict(ohlc_relativo_pips=[[0,1,-1,.5]]*30,resultado=dict(mejor_ventana=[5,15]))
        self.assertNotIn("#dcefe5",grafico(r,resaltar=False,limites=(-2,2)))
        self.assertIn("#dcefe5",grafico(r,resaltar=True,limites=(-2,2)))

    def test_informe_ciego_sin_resultado(self):
        c=dict(caso="C01",fecha="2016-07-01",sesion="Tokio",Y=1,percentil_potencial=75.12,presencia_puntos=32.33,global_puntos=12.34,rango_pips=12.3,mejor_tramo="5-15")
        r=dict(fecha=c["fecha"],sesion=c["sesion"],ohlc_relativo_pips=[[0,1,-1,.5]]*30,resultado=dict(mejor_ventana=[5,15]))
        blind,reveal=construir_informes([c],[r])
        for v in ("2016-07-01","Tokio","75.12","32.33","12.34","#dcefe5"):
            self.assertNotIn(v,blind)
            self.assertIn(v,reveal)


if __name__=="__main__":
    unittest.main()
