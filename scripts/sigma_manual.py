import sys, glob, numpy as np
def times(d):
    t=[]
    for p in glob.glob(d+'/*'):
        b=p.rsplit('/',1)[-1]
        try: t.append((float(b),p))
        except ValueError: pass
    return [p for _,p in sorted(t)]
def scal(p):
    b=open(p).read().split('internalField')[1].split('boundaryField')[0]
    b=b[b.index('(')+1:b.rindex(')')]
    return np.array([float(x) for x in b.split()])
def rows(p):
    b=open(p).read().split('internalField')[1].split('boundaryField')[0]
    b=b[b.index('(')+1:b.rindex(')')]
    return np.array([[float(x) for x in l.strip().strip('()').split()] for l in b.strip().splitlines() if l.strip().startswith('(')])
d=sys.argv[1]; t=times(d)[-1]
gp=[p for p in glob.glob(t+'/*') if 'grad' in p.rsplit('/',1)[-1]][0]
g=rows(gp); T=scal(t+'/T'); s=rows(t+'/sigma')
exx,eyy,ezz=g[:,0],g[:,4],g[:,8]
exy=.5*(g[:,1]+g[:,3]); exz=.5*(g[:,2]+g[:,6]); eyz=.5*(g[:,5]+g[:,7])
tr=exx+eyy+ezz
E,nu,al=210e9,.3,12e-6; mu=E/2/(1+nu)
def vm(a,b,c,xy,yz,xz): return np.sqrt(.5*((a-b)**2+(b-c)**2+(c-a)**2)+3*(xy**2+yz**2+xz**2))
for mode in ('3D','PS'):
    lam=nu*E/((1+nu)*(1-2*nu)) if mode=='3D' else nu*E/((1+nu)*(1-nu))
    tK=E/(1-2*nu) if mode=='3D' else E/(1-nu)
    th=tK*al*T
    sx=2*mu*exx+lam*tr-th; sy=2*mu*eyy+lam*tr-th; sz=2*mu*ezz+lam*tr-th
    print('%s: max|sxx|=%.3f max|szz|=%.3f maxVM=%.3f MPa'%(mode,abs(sx).max()/1e6,abs(sz).max()/1e6,vm(sx,sy,sz,2*mu*exy,2*mu*eyz,2*mu*exz).max()/1e6))
print('written: max|sxx|=%.3f max|szz|=%.3f maxVM=%.3f MPa'%(abs(s[:,0]).max()/1e6,abs(s[:,5]).max()/1e6,vm(s[:,0],s[:,3],s[:,5],s[:,1],s[:,4],s[:,2]).max()/1e6))