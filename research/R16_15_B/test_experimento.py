import unittest
import numpy as np
from experimento import conditional_factor, scenarios, prefix, project, four, crps, unsigned_weights, weekly_boot

class TestScale(unittest.TestCase):
    def setUp(self):
        self.x=np.zeros((128,5))
        self.x[:,0]=np.r_[np.zeros(64), np.ones(64)*3]
        self.raw=np.r_[np.tile([[2.,6.]],(64,1)),np.tile([[8.,24.]],(64,1))]
        self.z=np.array([3.,0.,0.,0.,0.])
        self.p=np.array([3.,1.,2.])
    def test_state_scale(self):
        k=conditional_factor(self.x[:,0],3,self.raw.sum(1))
        self.assertAlmostEqual(k,np.sqrt(32/20))
        self.assertLess(conditional_factor(self.x[:,0],0,self.raw.sum(1)),1)
    def test_no_conditional_effect(self):
        self.assertEqual(conditional_factor(self.x[:,0],3,np.ones(128)),1)
    def test_history_min(self):
        self.assertIsNone(conditional_factor(np.zeros(29),0,np.ones(29)))
    def test_zero_denominator(self):
        self.assertIsNone(conditional_factor(np.zeros(40),0,np.zeros(40)))
    def test_masses_and_shape(self):
        k,m=scenarios(self.p,self.x,self.z,self.raw,1.,2.)
        v,w=m["COND_SCALE"]; g,wg=m["GEOM_R50"]
        np.testing.assert_array_equal(v,k*g)
        np.testing.assert_array_equal(w,wg)
        self.assertAlmostEqual(w.sum(),1.)
        np.testing.assert_allclose(v[:,0]/v.sum(1),g[:,0]/g.sum(1))
        self.assertAlmostEqual(float(w@(v[:,0]>v[:,1])),.5)
    def test_reference_scale(self):
        k,m=scenarios(self.p,self.x,self.z,self.raw,1.,2.)
        d,_=m["DIST_ATR"];g,_=m["GEOM_R50"]
        np.testing.assert_array_equal(d,g/2)
    def test_unsigned_symmetry(self):
        x=self.x.copy(); x[:,2]=np.linspace(-2,1,len(x))
        z=self.z.copy(); z[2]=1
        w=unsigned_weights(x,z);np.testing.assert_allclose(w[:len(x)],w[len(x):])
        z[2:]*=-1; np.testing.assert_allclose(w,unsigned_weights(x,z))
    def test_reflection(self):
        k,m=scenarios(self.p,self.x,self.z,self.raw,1.,2.)
        v,w=m["COND_SCALE"];q=four(project(v,self.p),w)
        rp=self.p[[1,0,2]].copy();rp[2]*=-1
        qr=four(project(v,rp),w)
        np.testing.assert_allclose(q,qr[:,[0,2,1,3]])
        np.testing.assert_allclose(q.sum(1),1)
    def test_known_floor(self):
        v=np.array([[2.,5.],[5.,2.]])
        q=four(project(v,np.array([10.,3.,0.])),np.array([.5,.5]))
        self.assertAlmostEqual(q[0,1]+q[0,3],1.)
    def test_crps_exact(self):
        v=np.array([1.,3.,8.]);w=np.array([.2,.3,.5]); y=4.
        expected=w@np.abs(v-y)-.5*np.sum(w[:,None]*w[None,:]*np.abs(v[:,None]-v))
        self.assertAlmostEqual(crps(v,w,y),expected)
        self.assertAlmostEqual(crps(np.array([1.]),np.array([1.]),1.),0.)
    def test_prefix_isolation(self):
        b=np.array([[100,105,98,103],[103,110,100,106],[106,107,90,92]],dtype=np.int64)
        p,x=prefix(b[:2],1.);b[2]+=1000;pp,xx=prefix(b[:2],1.)
        np.testing.assert_array_equal(p,pp);np.testing.assert_array_equal(x,xx)
    def test_boot_ratio_and_repeatability(self):
        a=np.array([.9,1.8,2.7,3.6]);y=np.array([1.,2.,3.,4.]);weeks=np.arange(4)
        lo,hi=weekly_boot(a,y,weeks,4,2,n=1000)
        self.assertAlmostEqual(lo,.1);self.assertAlmostEqual(hi,.1)
        self.assertEqual((lo,hi),weekly_boot(a,y,weeks,4,2,n=1000))
if __name__=="__main__":unittest.main(verbosity=2)
