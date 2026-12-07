import numpy as np
def vals(p):
    b=open(p).read().split('internalField')[1].split('boundaryField')[0]
    if 'nonuniform' not in b: return np.array([float(b.split()[1].rstrip(';'))])
    return np.array([float(x) for x in b[b.index('(')+1:b.rindex(')')].split()])
for c in ('01_bending','02_ring_gradient','02_ring_gradient_psno','03_ring_free'):
    d='cases/'+c
    print(c,'max|T(1)-T(0)| =',abs(vals(d+'/1/T')-vals(d+'/0/T')).max())
