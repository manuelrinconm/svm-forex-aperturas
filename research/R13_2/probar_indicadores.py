import numpy as np
from estudiar_direccion import indicators,tf_bars,M
rng=np.random.default_rng(82);n=200
c=100000+np.cumsum(rng.integers(-15,16,n)).astype(float)
o=np.r_[c[0],c[:-1]];h=np.maximum(o,c)+rng.integers(0,11,n);l=np.minimum(o,c)-rng.integers(0,11,n)
e=(np.arange(n)+1)*M*5
x=indicators(e,o,h,l,c,5)
y=indicators(e[:150],o[:150],h[:150],l[:150],c[:150],5)
for k in x:np.testing.assert_allclose(x[k][:150],y[k],rtol=0,atol=0,equal_nan=True)
z=indicators(e,200000-o,200000-l,200000-h,200000-c,5)
for k in ['mom_rsi14','mom_macd','mom_macd_hist','mom_roc3','mom_roc6','mom_roc12','trend_DIbalance','pos_bb20','pos_don10','pos_don20','pos_don50','pos_break10','shape_body5','shape_wick14','shape_up5','shape_eff14','trend_slope10','trend_distEMA50']:
    np.testing.assert_allclose(x[k],-z[k],rtol=1e-8,atol=1e-8,equal_nan=True,err_msg=k)
for k in ['vol_atr14','vol_atr56','vol_ratio','vol_compress','trend_ADX','shape_alt5']:
    np.testing.assert_allclose(x[k],z[k],rtol=1e-8,atol=1e-8,equal_nan=True,err_msg=k)
np.testing.assert_allclose(x['trend_plusDI'],z['trend_minusDI'],rtol=1e-8,atol=1e-8,equal_nan=True)
# 15 M1, omit one minute in middle bar. No reconstruction or artificial bar.
t=np.arange(15)*M;v=np.tile([100,102,99,101],(15,1));keep=np.arange(15)!=7
e,*_=tf_bars(t[keep],v[keep],5);assert e.tolist()==[5*M,15*M]
print('PASS: causalidad por prefijo, simetría de indicadores, intercambio DI y exclusión de barra incompleta.')
