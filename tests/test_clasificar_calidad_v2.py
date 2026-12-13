import unittest
from fractions import Fraction as F
from caracterizacion.clasificar_calidad_v2 import categoria, rango, ejes, base, posiciones

class CalidadTests(unittest.TestCase):
    def test_consenso(self):
        self.assertEqual(categoria(F(9,10),F(7,10),F(1)), 'alta')
        self.assertEqual(categoria(F(1,2),F(2,5),F(3,5)), 'media')
        self.assertEqual(categoria(F(1,5),F(0),F(1,4)), 'baja')
    def test_conflicto(self):
        self.assertEqual(categoria(F(9,10),F(0),F(3,5)), 'mixta')
    def test_incertidumbre(self):
        self.assertEqual(categoria(F(9,10),F(1,2),F(9,10)), 'indeterminada')
    def test_limites(self):
        self.assertEqual(categoria(F(2,3),F(2,3),F(2,3)), 'alta')
        self.assertEqual(categoria(F(1,3),F(1,3),F(1,3)), 'media')
        with self.assertRaises(ValueError): categoria(F(1),F(1),F(0))
    def test_rango(self):
        self.assertEqual(rango(F(1,3),[F(0),F(1,3),F(1,3),F(1)]),F(1,2))
    def test_referencia_cruzada(self):
        b=base([(F(1),F(1,5),F(4,5)),(F(2),F(2,5),F(9,10))])
        self.assertEqual(posiciones((F(3),F(1,2),F(7,10)),b),(F(1),F(0),F(1)))
    def test_apertura(self):
        r={'apertura_d_pips':'5.0','apertura_m_sup_pips':'5.0','apertura_m_inf_pips':'0.0'}
        self.assertEqual(ejes(r,'apertura'),(F(5),F(1,2),F(1)))
        self.assertEqual(ejes({'apertura_d_pips':'0'},'apertura'),(F(0),F(0),F(0)))
if __name__=='__main__': unittest.main()
