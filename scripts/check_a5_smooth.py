import sys, numpy as np
sys.path.insert(0,'scripts')
from scipy.interpolate import RegularGridInterpolator
r=0.275+0.000125+np.arange(24)*0.00025; ph=np.deg2rad(2.5+np.arange(72)*5.0); z=0.001+np.arange(20)*0.002
R,P,Z=np.meshgrid(r,ph,z,indexing='ij')
Tc=(300+100*(R-0.275)/0.006+10*np.cos(P)+50*Z/0.04)
Tg=Tc.reshape(24,72,20); Tg=np.concatenate([Tg[:,-1:,:],Tg,Tg[:,:1,:]],axis=1)
phe=np.concatenate([ph[:1]-2*np.pi,ph,ph[-1:]+2*np.pi])
rev=RegularGridInterpolator((r,phe,z),Tg,bounds_error=False,fill_value=None)
rr=0.275+np.arange(25)*0.00025; pp=np.deg2rad(np.arange(72)*5.0); zz=np.arange(21)*0.002
RR,PP,ZZ=np.meshgrid(rr,pp,zz,indexing='ij')
Tref=(300+100*(RR-0.275)/0.006+10*np.cos(PP)+50*ZZ/0.04).ravel()
Tb=rev(np.column_stack([RR.ravel(),PP.ravel(),ZZ.ravel()]))
rel=np.max(np.abs(Tb-Tref))/np.max(np.abs(Tref-300))
print('A5 smooth pointwise rel max = %.3e (<=0.02)'%rel)
print('PASS' if rel<=0.02 else 'FAIL')
