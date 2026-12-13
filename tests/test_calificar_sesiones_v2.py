import unittest
from fractions import Fraction
import numpy as np
from caracterizacion.calificar_sesiones_v2 import forma, medir, rango, domina, calibrar

class V2Tests(unittest.TestCase):
    def test_mediana_exacta(self):
        d=np.array([2,1,3,0]);m=np.array([1,1,3,-1])
        self.assertEqual(forma(d,m)[0],Fraction(1,2))
        self.assertEqual(forma(np.array([1,2]),np.array([2,1]))[0],Fraction(1,2))
        self.assertEqual(rango(Fraction(1,2),[Fraction(0),Fraction(1,2),Fraction(1,2),Fraction(1)]),(50,2))
    def test_plano(self):
        r=medir(np.array([[0,-1,0,0,0,0,-1,-1]]),540)
        self.assertEqual((r['D_pips'],r['U_inf'],r['masa_cero'],r['soporte_conjunto']),(0,0,1,0))
        self.assertIsNone(r['m_sup_mediana_pips'])
    def test_cotas_y_reflejo(self):
        v=np.array([[30,0,900,1,30,70,10,50]])
        r=medir(v,540)
        self.assertEqual((r['U_inf'],r['U_sup'],r['U_cierres']),(Fraction(3,8),Fraction(3,4),Fraction(1)))
        v[:,3]*=-1;q=medir(v,540)
        self.assertEqual(r['U_inf'],q['U_inf']);self.assertEqual(q['apertura_signo'],-1)
    def test_invalido(self):
        with self.assertRaises(ValueError): medir(np.array([[30,20,900,1,30,70,10,50]]),540)
        with self.assertRaises(ValueError): medir(np.array([[0,-1,0,1,0,0,-1,-1]]),540)
    def test_calibracion_cruzada(self):
        rows=[dict(fecha=f,sesion='Tokio',h=30,D_pips=d,U_inf=Fraction(l,10),U_sup=Fraction(u,10),U_cierres=Fraction(1))
              for f,d,l,u in [('2016-01-04',1,2,8),('2017-01-04',2,4,9),('2024-01-04',3,5,7)]]
        r=calibrar(rows)[2]
        self.assertEqual((r['p_D'],r['p_fino_inf'],r['p_fino_sup'],r['n_ref']),(100,0,100,2))
    def test_dominancia(self):
        a=dict(D_pips=3,U_inf=Fraction(8,10),U_sup=Fraction(9,10))
        b=dict(D_pips=2,U_inf=Fraction(6,10),U_sup=Fraction(8,10))
        c=dict(D_pips=1,U_inf=Fraction(4,10),U_sup=Fraction(6,10))
        self.assertTrue(domina(a,b) and domina(b,c) and domina(a,c))
        self.assertFalse(domina(a,a));self.assertFalse(domina(b,a))
        x=dict(D_pips=4,U_inf=Fraction(1,10),U_sup=Fraction(2,10))
        self.assertFalse(domina(x,a));self.assertFalse(domina(a,x))
if __name__=='__main__': unittest.main()
