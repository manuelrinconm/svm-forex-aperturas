import unittest
from datetime import date,timedelta
from potencial_eurusd import ZONAS, ancla
from resumir_anual import clasificar, estadisticas, seleccion_visual


def eventos_simulados(n, incompleto=None):
    """Puntuaciones artificiales mínimas; prueban la cronología, no el mercado."""
    result=[]; d=date(2016,1,4); i=0
    while i<n:
        if d.weekday()<5:
            for s in ZONAS:
                t=ancla(s,d).isoformat()
                row=dict(fecha=d.isoformat(),sesion=s,t_utc=t,t_colombia=t,faltantes=0,estado="medido")
                if incompleto==i and s=="Tokio":
                    row.update(estado="no_observable",faltantes=30)
                else:
                    u=i+1
                    row["resultado"]=dict(t_utc=t,U_max=u,puntos=100*u/(10+u),puntos_globales=100*u/(10+u),ventanas=[dict(rango=u,D=u)],mejor_ventana=(0,30),evolucion="artificial",marcas=[])
                result.append(row)
            i+=1
        d+=timedelta(days=1)
    return result


class ResumenTests(unittest.TestCase):
    def test_60_fechas_sin_etiquetas(self):
        c=clasificar(eventos_simulados(60))
        self.assertEqual(len(c),180)
        self.assertTrue(all(r["Y"] is None for r in c))
        self.assertEqual(c[-1]["fechas_previas_completas"],59)

    def test_fecha_61_todas_misma_referencia(self):
        c=clasificar(eventos_simulados(62))
        self.assertTrue(all(r["fechas_previas_completas"]==60 and r["Y"]==1 and r["percentil_potencial"]==100 for r in c[180:]))
        self.assertEqual(estadisticas(c)["clasificados"],6)
        self.assertEqual(len({r["fecha"] for r in c if r["Y"]==1}),2)

    def test_dias_parciales_no_calientan(self):
        c=clasificar(eventos_simulados(62,incompleto=0))
        self.assertTrue(all(r["Y"] is None for r in c[:183]))
        self.assertTrue(all(r["Y"]==1 for r in c[183:]))
        self.assertEqual(estadisticas(c)["no_observables"],1)

    def test_cero_no_es_alto(self):
        data=eventos_simulados(61)
        for r in data[-3:]:
            r["resultado"]["U_max"]=0
            r["resultado"]["puntos"]=0
        self.assertTrue(all(r["Y"]==0 for r in clasificar(data)[-3:]))

    def test_causalidad(self):
        data=eventos_simulados(62)
        before=clasificar(data[:183])
        after=clasificar(data)
        self.assertEqual(before,after[:183])

    def test_muestra_visual_sin_repeticiones(self):
        data=eventos_simulados(10)
        cases,visual=seleccion_visual(data,clasificar(data),n=3)
        self.assertEqual(len(visual),9)
        self.assertEqual(len({(r["fecha"],r["sesion"]) for r in cases}),9)

if __name__=="__main__":
    unittest.main()
