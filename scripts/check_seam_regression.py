import sys, numpy as np
sys.path.insert(0,'scripts')
import map_thermal as mt
r=0.275+np.arange(25)*0.00025; ph=np.deg2rad(np.arange(72)*5.0); z=np.arange(21)*0.002
R,P,Z=np.meshgrid(r,ph,z,indexing='ij')
T=(300+100*(R-0.275)/0.006+10*np.cos(P)).ravel()
f=mt.ring_interp(T)
eps=1e-6; rr=r[[0,-1]]; zz=np.full(2,0.02)
a=f(np.column_stack([rr*np.cos(eps), rr*np.sin(eps), zz]))
b=f(np.column_stack([rr*np.cos(-eps), rr*np.sin(-eps), zz]))
d=np.max(np.abs(a-b))
print('seam phi=0 continuity max|f(0+)-f(0-)| = %.3e K'%d)
print('PASS' if d<1e-6 else 'FAIL')