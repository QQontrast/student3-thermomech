import sys, glob, numpy as np
def times(d):
    t=[]
    for p in glob.glob(d+'/*'):
        b=p.rsplit('/',1)[-1]
        try: t.append((float(b),p))
        except ValueError: pass
    return [p for _,p in sorted(t)]
def lat(d):
    t=times(d)[-1]
    if t.rsplit('/',1)[-1]=='0': raise SystemExit('NO SOLUTION: latest time is 0 (solver failed)')
    return t
def rows(p):
    b=open(p).read().split('internalField')[1].split('boundaryField')[0]; b=b[b.index('(')+1:b.rindex(')')]
    return np.array([[float(x) for x in l.strip('() \n').split()] for l in b.strip().splitlines() if l.strip().startswith('(')])
def C(d): return rows(lat(d)+'/C')
E,nu,al,dT=210e9,0.3,12e-6,100.0
a,b=0.275,0.291
mode,d=sys.argv[1],sys.argv[2]
c=C(d); t=lat(d)
if mode=='bend':
    D=rows(t+'/D')
    zm=(c[:,2].min()+c[:,2].max())/2; ym=(c[:,1].min()+c[:,1].max())/2
    rz=c[:,2].max()-c[:,2].min(); ry=c[:,1].max()-c[:,1].min()
    m=(abs(c[:,2]-zm)<rz*0.06)&(abs(c[:,1]-ym)<ry*0.06)
    x=c[m,0]; dz=D[m,2]; o=np.argsort(x)
    print('min Dz %.6f max Dz %.6f max|Dz| %.6f mm'%(dz.min()*1e3,dz.max()*1e3,abs(dz).max()*1e3))
    print('tip Dz %.6f mm (ref -0.375)'%(dz[o][-1]*1e3))
    for i in o[::max(1,len(o)//8)]: print('  x=%.4f Dz=%.6f'%(x[i],dz[i]*1e3))
elif mode=='free':
    D=rows(t+'/D'); s=rows(t+'/sigma')
    r=np.hypot(c[:,0],c[:,1]); ph=np.arctan2(c[:,1],c[:,0])
    ur=D[:,0]*np.cos(ph)+D[:,1]*np.sin(ph)
    k=np.sum(ur*r)/np.sum(r*r)
    print('delta_d@r=a %.6f mm (ref 0.660); raw first-cell %.6f'%(2*k*a*1e3,2*ur[np.argmin(r)]*1e3))
    e=k; ez=0.0
    ps=E/(1-nu**2)*(e+nu*e)-E*al*dT/(1-nu)
    mu=E/2/(1+nu); lam=nu*E/(1+nu)/(1-2*nu); K=E/3/(1-2*nu)
    s3=2*mu*e+lam*2*e-3*K*al*dT
    print('eps_rr=%.2e eps_zz=%.1e | sigma_ps_xx=%.3f sigma_3D_xx=%.3f MPa'%(e,ez,ps/1e6,s3/1e6))
    print('written sigma_xx=%.3f sigma_zz=%.3f MPa | identity E*a*dT/(1+nu)=%.3f'%(s[:,0].mean()/1e6,s[:,5].mean()/1e6,E*al*dT/(1+nu)/1e6))
elif mode=='grad':
    s=rows(t+'/sigma'); r=np.hypot(c[:,0],c[:,1]); ph=np.arctan2(c[:,1],c[:,0])
    st=s[:,0]*np.sin(ph)**2-2*s[:,1]*np.sin(ph)*np.cos(ph)+s[:,3]*np.cos(ph)**2
    L=np.log(b/a)
    for name,mask in (('bore',r<a+(b-a)*0.1),('outer',r>b-(b-a)*0.1)):
        rr=r[mask].mean(); calc=st[mask].mean()
        ps=al*E*dT/(2*(1-nu)*L)*(1-np.log(b/rr)-a*a/(b*b-a*a)*(1+b*b/rr**2)*L)
        pe=al*E*dT/(2*(1-2*nu)*L)*(1-np.log(b/rr)-a*a/(b*b-a*a)*(1+b*b/rr**2)*L)
        print('%s r=%.6f calc=%.1f  ps_an=%.1f (ratio %.3f)  pstrain_an=%.1f (ratio %.3f)'%(name,rr,calc/1e6,ps/1e6,calc/ps,pe/1e6,calc/pe))