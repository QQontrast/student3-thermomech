import sys, glob, re, numpy as np
def times(d):
    out=[]
    for p in glob.glob(d+'/*'):
        try: out.append((float(p.rsplit('/',1)[-1]),p))
        except ValueError: pass
    return [p for _,p in sorted(out)]
def lat(d):
    t=times(d)[-1]
    if t.rsplit('/',1)[-1]=='0': raise SystemExit('NO SOLUTION '+d)
    return t
def field(p,n=None):
    txt=open(p).read(); txt=re.sub(r'/\*.*?\*/','',txt,flags=re.S); txt=re.sub(r'//[^\n]*','',txt)
    seg=txt.split('internalField',1)[1].split('boundaryField',1)[0]
    m=re.search(r'List<(\w+)>',seg); nc={'scalar':1,'vector':3,'symmTensor':6,'tensor':9}.get(m.group(1),1) if m else 1
    if 'nonuniform' in seg:
        body=seg[seg.index('(')+1:seg.rindex(')')]
        if nc>1: return np.array([[float(x) for x in r.split()] for r in re.findall(r'\(([^)]*)\)',body)])
        return np.array([float(x) for x in body.split()])
    m=re.search(r'uniform\s*(\([^)]*\)|[-+0-9.eE]+)',seg); v=[float(x) for x in m.group(1).strip('()').split()]
    if n is None: return np.array(v)
    return np.tile(v,(n,1)) if nc>1 else np.full(n,v[0])
def vm(s):
    xx,xy,xz,yy,yz,zz=[s[:,i] for i in range(6)]
    return np.sqrt(.5*((xx-yy)**2+(yy-zz)**2+(zz-xx)**2)+3*(xy**2+yz**2+xz**2))
E,nu,al,dT=210e9,.3,12e-6,100.; a,b=.275,.291
w=sys.argv[1]
if w=='bending':
    t=lat('cases/01_bending'); C=field(t+'/C'); D=field(t+'/D',len(C)); s=field(t+'/sigma',len(C))
    zm=(C[:,2].min()+C[:,2].max())/2; ym=(C[:,1].min()+C[:,1].max())/2
    m=(abs(C[:,2]-zm)<np.ptp(C[:,2])*.06)&(abs(C[:,1]-ym)<np.ptp(C[:,1])*.06)
    x=C[m,0]; dz=D[m,2]; A=np.column_stack([np.ones(x.size),x*x])
    (c0,cc),*_=np.linalg.lstsq(A,dz,rcond=None)
    print('A2 delta_tip mm = %.4f  (ref 0.375) | max sigmaEq MPa = %.3f  (<=5)'%(abs(cc)*.01*1e3, vm(s).max()/1e6))
elif w=='grad':
    t=lat('cases/02_ring_gradient'); C=field(t+'/C'); s=field(t+'/sigma',len(C))
    r=np.hypot(C[:,0],C[:,1]); ph=np.arctan2(C[:,1],C[:,0])
    st=s[:,0]*np.sin(ph)**2-2*s[:,1]*np.sin(ph)*np.cos(ph)+s[:,3]*np.cos(ph)**2
    L=np.log(b/a); q=a*a/(b*b-a*a); o=[]
    for nm,idx in (('bore',int(np.argmin(r))),('outer',int(np.argmax(r)))):
        rr=r[idx]; ref=al*E*dT/(2*(1-nu)*L)*(1-np.log(b/rr)-q*(1+b*b/rr**2)*L)
        o.append((st[idx]/1e6, ref/1e6))
    print('A3 bore MPa = %.1f  ref %.1f | outer = %.1f  ref %.1f'%(o[0][0],o[0][1],o[1][0],o[1][1]))
else:
    t=lat('cases/03_ring_free'); C=field(t+'/C'); D=field(t+'/D',len(C)); s=field(t+'/sigma',len(C))
    r=np.hypot(C[:,0],C[:,1]); ph=np.arctan2(C[:,1],C[:,0])
    ur=D[:,0]*np.cos(ph)+D[:,1]*np.sin(ph); k=np.sum(ur*r)/np.sum(r*r)
    s2=s.copy(); s2[:,5]=0; s2[:,2]=0; s2[:,4]=0
    print('A4 delta_d mm = %.4f  (ref 0.660) | max sigmaEq MPa = %.3f  (<=2)'%(2*k*a*1e3, vm(s2).max()/1e6))