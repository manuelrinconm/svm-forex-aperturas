import unittest
import numpy as np
from caracterizacion.piloto_p062 import fit,predict,objective

class PilotTests(unittest.TestCase):
    def setUp(self):
        rng=np.random.default_rng(606)
        self.x=rng.uniform(.01,1,(120,4))
        self.y=(self.x[:,0]+self.x[:,2]>.9).astype(int)
    def test_gradient(self):
        A=np.column_stack([np.ones(120),self.x])
        b=np.arange(5)*.1
        _,g=objective(b,A,self.y)
        for j in range(5):
            delta=np.eye(5)[j]*1e-6
            fd=(objective(b+delta,A,self.y)[0]-objective(b-delta,A,self.y)[0])/2e-6
            self.assertAlmostEqual(g[j],fd,places=7)
    def test_models(self):
        for m in ("P0","P1","P2","P3"):
            f=fit(self.x,self.y,m)
            p=predict(f,self.x)
            self.assertTrue(np.all((p>0)&(p<1)))
            self.assertEqual(len(p),120)
            if m in ("P2","P3"): self.assertLessEqual(f["grad_max"],1e-7)
    def test_jeffreys_and_fallback(self):
        x=np.ones((20,4));y=np.zeros(20)
        f=fit(x,y,"P1")
        self.assertTrue(np.allclose(predict(f,x),.5/21))
        with self.assertRaises(RuntimeError): fit(x,y,"P3")
    def test_future_features_no_refit(self):
        f=fit(self.x,self.y,"P3")
        a=predict(f,self.x[:4])
        b=predict(f,np.vstack([self.x[:4],np.ones((4,4))*1e3]))
        np.testing.assert_allclose(a,b[:4])
