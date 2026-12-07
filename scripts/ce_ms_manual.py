import json
m = json.load(open('FIP-1.0/material/steel_1045_v1.json'))
c = m['composition_wt_percent']
C,Mn,Si,Cr,Ni,Mo,V,Cu = (c[k] for k in ('C','Mn','Si','Cr','Ni','Mo','V','Cu'))
print('composition wt%:', {k:c[k] for k in ('C','Mn','Si','Cr','Ni','Mo','V','Cu')})
t1,t2,t3,t4 = C, Mn/6.0, (Cr+Mo+V)/5.0, (Ni+Cu)/15.0
CE = t1+t2+t3+t4
print('CE_IIW = %.4f(C) + %.4f(Mn/6) + %.4f((Cr+Mo+V)/5) + %.4f((Ni+Cu)/15) = %.4f'%(t1,t2,t3,t4,CE))
a,b,d,e,f = 423*C, 30.4*Mn, 17.7*Ni, 12.1*Cr, 7.5*Mo
Ms = 539-a-b-d-e-f
print('Ms_Andrews = 539 - %.2f(C) - %.2f(Mn) - %.2f(Ni) - %.2f(Cr) - %.2f(Mo) = %.1f C'%(a,b,d,e,f,Ms))
print('FIP derived: CE=%.4f  Ms=%.1f C'%(m['derived']['CE_IIW'], m['derived']['Ms_andrews_degC']))
print('match:', abs(CE-m['derived']['CE_IIW'])<5e-4 and abs(Ms-m['derived']['Ms_andrews_degC'])<0.05)