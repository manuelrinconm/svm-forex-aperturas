import unittest
import numpy as np
from forma import intensity,midrank,transport,scenarios,score,weekly_boot,base

class TestForma(unittest.TestCase):
    def setUp(self):
        q=np.tile(np.repeat([10.,40.],32),2)
        u=np.r_[np.full(64,.2),np.full(64,.8)]
        self.raw=np.c_[(1+u)*q/2,(1-u)*q/2]
        self.x=np.zeros((128,5))
        self.x[64:,0]=2.;self.x[64:,3]=.8
        self.z=self.x[-1].copy()
    def test_intensity_zero(self):
        np.testing.assert_array_equal(intensity(np.array([[0.,0.],[3.,1.],[0.,4.]])),[0,.5,1])
    def test_tied_midrank(self):
        np.testing.assert_array_equal(midrank(np.array([2.,1.,2.,3.])),[.5,.125,.5,.875])
    def test_magnitude_invariant(self):
        v,a=transport(self.raw,self.x,self.z,3.)
        self.assertEqual(a,2)
        np.testing.assert_allclose(v.sum(1),(self.raw*3).sum(1))
        self.assertTrue(np.all(v>=0))
        self.assertTrue(np.any(intensity(v)>intensity(self.raw)+1e-12))
    def test_magnitude_strata(self):
        # Shape depends on state AND range: low/high groups transform in opposing directions.
        raw=self.raw.copy()
        raw[96:]=raw[96:,::-1]
        raw[96:,0]=20;raw[96:,1]=20
        v,a=transport(raw,self.x,self.z,1)
        self.assertEqual(a,2)
        np.testing.assert_allclose(v.sum(1),raw.sum(1))
        self.assertGreater(intensity(v)[0],intensity(raw)[0])
        self.assertLess(intensity(v)[32],intensity(raw)[32])
    def test_identity_no_state_difference(self):
        raw=np.tile([[6.,4.],[30.,10.]],(64,1))
        x=np.zeros((128,5)); v,a=transport(raw,x,x[0],2)
        np.testing.assert_allclose(v,raw*2)
    def test_unsupported_bin(self):
        raw=np.r_[np.tile([[6.,4.]],(127,1)),[[30.,10.]]]
        v,a=transport(raw,self.x,self.z,2)
        self.assertEqual(a,1);np.testing.assert_array_equal(v[-1],raw[-1]*2)
    def test_zero_pairs(self):
        raw=self.raw.copy();raw[0]=0
        v,a=transport(raw,self.x,self.z,1)
        np.testing.assert_array_equal(v[0],[0,0])
    def test_reflection_invariance(self):
        xr=self.x.copy();xr[:,2:]*=-1;zr=self.z.copy();zr[2:]*=-1
        v,a=transport(self.raw,self.x,self.z,1)
        vr,ar=transport(self.raw[:,::-1],xr,zr,1)
        self.assertEqual(a,ar);np.testing.assert_allclose(v,vr[:,::-1])
    def test_symmetric_mass(self):
        a,m=scenarios(self.raw,self.x,self.z,1,2)
        for v,w in m.values():
            n=len(v)//2;np.testing.assert_allclose(v[:n],v[n:,::-1])
            np.testing.assert_allclose(w[:n],w[n:]);self.assertAlmostEqual(w.sum(),1)
    def test_same_sum_crps(self):
        a,m=scenarios(self.raw,self.x,self.z,1,2)
        y=np.array([11.,25.]);p=np.array([3.,2.,1.]);t=base.project(y,p)
        v,w=m["COND_SHAPE"];g,wg=m["GEOM_R50"]
        self.assertAlmostEqual(score(v,w,p,y,t)["crps"],score(g,wg,p,y,t)["crps"])
    def test_score_perfect(self):
        v=np.array([[8.,3.]]);p=np.array([2.,2.,0.])
        s=score(v,np.ones(1),p,v[0],base.project(v[0],p))
        self.assertAlmostEqual(s["future_joint"],0.);self.assertAlmostEqual(s["joint"],0.);self.assertAlmostEqual(s["shape_crps"],0.)
    def test_weekly_boot_ratio(self):
        w=np.arange(4);x=np.array([.9,1.8,2.7,3.6]);r=x/.9
        lo,hi=weekly_boot(x,r,w,4,2,n=1000)
        self.assertAlmostEqual(lo,.1);self.assertAlmostEqual(hi,.1)
if __name__=="__main__":unittest.main(verbosity=2)
