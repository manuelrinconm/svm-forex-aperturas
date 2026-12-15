import unittest
import numpy as np
from caracterizacion.viabilidad_p063a import metrics,blocks,wilson,dates,simulate

class ViabilidadTests(unittest.TestCase):
    def test_metrics(self):
        a=np.tile([100,20,20,100,15,20,20,3,5,100,1,2],(3,1))
        g,q=metrics(a)
        np.testing.assert_allclose(g,np.tile([.1,.1,.01,.02],(3,1)))
        self.assertTrue(q.all())
    def test_blocks(self):
        np.testing.assert_array_equal(blocks(np.arange(4),3),[3,6,5,4])
    def test_constant(self):
        a=np.tile([100,20,20,100,15,20,20,3,5,100,1,2],(8,3,1)).astype(float)
        out,q=simulate([a,a],5,np.random.default_rng(3),10)
        np.testing.assert_allclose(out,0,atol=1e-12)
        self.assertTrue(q.all())
    def test_wilson(self):
        lo,hi=wilson(8000,10000)
        self.assertLess(lo,.8);self.assertGreater(hi,.8)
        self.assertEqual(len(dates(2018)),261)
