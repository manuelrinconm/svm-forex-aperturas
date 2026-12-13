import csv
import tempfile
import unittest
from datetime import date,timedelta
from pathlib import Path
import numpy as np
from evaluar_preapertura import (PLAZAS,FEATURES,cargar,corte,preparar,matriz,predecir,b0,
                                  evaluar,paired_bootstrap,ajustar_logistica)
from potencial_eurusd import ancla


def sinteticos():
    """Datos artificiales: F04 predice por construcción; no son datos financieros."""
    rng=np.random.default_rng(2718);rows=[]
    for year in range(2016,2025):
        d=date(year,1,4);days=0
        while days<25:
            if d.weekday()<5:
                for s in PLAZAS:
                    features={f:float(rng.normal()) for f in FEATURES}
                    y=int(features["F04"]+rng.normal(scale=.25)>.3)
                    rows.append(dict(fecha=d.isoformat(),year=year,sesion=s,t=ancla(s,d),y=y,x=features))
                days+=1
            d+=timedelta(days=1)
    return rows


class ModelTests(unittest.TestCase):
    def test_corte_solo_pasado(self):
        tr,va=corte(sinteticos(),2020)
        self.assertEqual(max(r["year"] for r in tr),2019)
        self.assertTrue(all(r["year"]==2020 for r in va))
        self.assertLess(max(r["t"] for r in tr)+timedelta(minutes=30),min(r["t"] for r in va)-timedelta(minutes=122))

    def test_transformacion_sin_datos_futuros(self):
        tr,va=corte(sinteticos(),2020);p,n=preparar(tr,FEATURES)
        for r in va:r["x"]["F01"]=1e9
        p2,n2=preparar(tr,FEATURES)
        self.assertEqual(p,p2);self.assertEqual(n,n2)
        self.assertGreater(np.max(matriz(va,p)),1e7)

    def test_imputacion_desde_entrenamiento(self):
        tr,va=corte(sinteticos(),2020);tr[0]["x"]["F11"]=np.nan;va[0]["x"]["F11"]=np.nan
        p,n=preparar(tr,FEATURES)
        x=matriz(va,p)
        self.assertTrue(np.isfinite(x).all());self.assertIn("F11_ausente",n)
        self.assertEqual(x[0,n.index("F11_ausente")],1)

    def test_objetivo_logistico(self):
        x=np.array([[-2.],[-1.],[1.],[2.]])
        y=np.array([0,0,1,1])
        for alpha in [0,.5,1]:
            i,b=ajustar_logistica(x,y,.01,alpha)
            self.assertAlmostEqual(i,0,places=5)
            self.assertGreater(b[0],0)

    def test_etiqueta_de_prueba_no_cambia_prediccion(self):
        tr,va=corte(sinteticos(),2020)
        p,_=predecir(tr,va,FEATURES,.01,.5)
        for r in va:r["y"]=1-r["y"]
        q,_=predecir(tr,va,FEATURES,.01,.5)
        np.testing.assert_array_equal(p,q)

    def test_frecuencia_sesion(self):
        tr,va=corte(sinteticos(),2020)
        p,tasas=b0(tr,va)
        self.assertEqual(p[0],tasas[va[0]["sesion"]])
        self.assertEqual(len(p),len(va))

    def test_reserva_rechazada_incluso_no_elegible(self):
        with tempfile.TemporaryDirectory() as d:
            file=Path(d)/"x.csv"
            keys=["fecha","sesion","t_utc","corte_utc","ultima_barra_admisible","pre_minutos_faltantes","previas_validas","Y","modelo_elegible",*FEATURES]
            with file.open("w",newline="") as f:
                w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerow(dict(fecha="2025-01-02",modelo_elegible="False"))
            with self.assertRaisesRegex(ValueError,"reservado"):cargar(file)

    def test_walkforward_sintetico(self):
        preds,r=evaluar(sinteticos(),n_boot=100,verbose=False)
        self.assertEqual(len(preds),375)
        self.assertEqual({p["anio"] for p in preds},set(range(2020,2025)))
        self.assertGreater(r["contraste_primario"]["delta"],.01)
        self.assertLess(r["brier_macro_anio_sesion"]["M"],r["brier_macro_anio_sesion"]["B1"])
        for x in preds:
            self.assertTrue(0<=x["M"]<=1)
        self.assertEqual(r["contraste_primario"],paired_bootstrap(preds,n_boot=100))


if __name__=="__main__":
    unittest.main()
