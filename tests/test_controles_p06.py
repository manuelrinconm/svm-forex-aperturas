import unittest
from datetime import date,timedelta,datetime
from fractions import Fraction
from caracterizacion.contrato_p06 import anchor,iso,Selector,inputs,UTC,MIN,METHODS
from caracterizacion.controles_p06 import event,key,purged_fit,join_common,summarize,identification

def ev(d,p):
    return event(p,anchor(d,p)[0])

class ControlsTests(unittest.TestCase):
    def test_purge_whole_utc_day_for_late_label(self):
        a=ev(date(2018,12,28),"Tokio")
        b=ev(date(2018,12,31),"Tokio")
        c=ev(date(2018,12,31),"Londres")
        v=ev(date(2019,1,1),"Tokio")
        out=purged_fit([a,b,c],[v],{key(a):a["end"],key(b):b["end"],key(c):v["t"]})
        self.assertEqual(out["purged_dates"],["2018-12-31"])
        self.assertEqual(out["keep"],[key(a)])

    def test_maturity_and_missing(self):
        a=ev(date(2018,12,31),"Nueva York")
        v=ev(date(2019,1,1),"Tokio")
        self.assertEqual(purged_fit([a],[v],{key(a):None})["keep"],[])
        with self.assertRaises(ValueError):
            purged_fit([a],[v],{key(a):a["cut"]})
        self.assertEqual(purged_fit([a],[v],{key(a):v["cut"]})["keep"],[key(a)])

    def test_no_duplicate_or_shared_day(self):
        a=ev(date(2018,12,31),"Tokio")
        v=ev(date(2018,12,31),"Londres")
        with self.assertRaises(ValueError):
            purged_fit([a],[v],{key(a):a["end"]})
        v=ev(date(2019,1,1),"Tokio")
        with self.assertRaises(ValueError):
            purged_fit([a,a],[v],{key(a):a["end"]})

    def test_common_emissions_and_seals(self):
        t,c,end=anchor(date(2018,1,2),"Tokio")
        s=Selector()
        f=inputs(1,1,.4,.6)
        em={m:s.emit("Tokio",m,t,.3,.4,c,f) for m in METHODS}
        row=join_common(em,(1,1),iso(end))
        self.assertFalse(row["eligible"])
        self.assertEqual(summarize([row])["n_probability"],1)
        self.assertEqual(summarize([row])["n_selection"],0)
        with self.assertRaises(ValueError):
            join_common({m:r for m,r in em.items() if m!="P0"},(1,1),iso(end))
        with self.assertRaises(ValueError):
            join_common(em,(1,1),iso(end-MIN))
        with self.assertRaises(ValueError):
            join_common({**em,"P3":{**em["P3"],"p_inf":.99}},(1,1),iso(end))

    def test_four_gains_and_budget(self):
        rows=[]
        for i in range(10):
            y=int(i in (0,2))
            rows.append(dict(key=("Tokio",str(i)),day="2018-01-01",eligible=True,y=(y,y),
                             p={"P0":.2,"P1":.2,"P2":.2,"P3":.8 if y else .1},
                             s={"P2":i in (0,1),"P3":i in (0,2)}))
        r=summarize(rows)
        self.assertTrue(r["comparable"])
        self.assertEqual(r["ppv"],{"P2":.5,"P3":1.})
        self.assertAlmostEqual(r["G"][0],.5)
        self.assertAlmostEqual(r["G"][1],.8)
        self.assertGreater(r["G"][2],0)
        self.assertGreater(r["G"][3],0)
        self.assertAlmostEqual(r["theta"][0],.45)
        self.assertFalse(summarize([])["comparable"])
        with self.assertRaises(ValueError):
            summarize(rows+rows[:1])

    def test_shared_ambiguity_and_missing(self):
        rows=[dict(key=("Tokio","a"),eligible=True,y=(0,1),s={"P2":True,"P3":True}),
              dict(key=("Tokio","b"),eligible=True,y=(1,1),s={"P2":False,"P3":True}),
              dict(key=("Tokio","c"),eligible=True,y=(0,0),s={"P2":True,"P3":False})]
        self.assertEqual(identification(rows),(Fraction(1,2),Fraction(1,2)))
        rows[1]["y"]=None
        self.assertEqual(identification(rows,include_missing=True),(Fraction(0),Fraction(1,2)))
        self.assertIsNone(identification([]))
