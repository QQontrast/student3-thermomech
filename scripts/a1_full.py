import numpy as np
for v in ('1D','2D','3D'):
    b=open('cases/00_bar/run_%s/1/sigma'%v).read().split('internalField')[1].split('boundaryField')[0]
    s=np.array([[float(x) for x in l.strip().strip('()').split()] for l in b[b.index('(')+1:b.rindex(')')].splitlines() if l.strip().startswith('(')])
    print(v,'sigma_xx,yy,zz MPa = %.6f %.6f %.6f'%(s[:,0].mean()/1e6,s[:,3].mean()/1e6,s[:,5].mean()/1e6))
