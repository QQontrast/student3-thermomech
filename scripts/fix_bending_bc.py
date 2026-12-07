d='cases/01_bending'
D=open(d+'/0/D').read()

D=D.replace('x0{type fixedValue;value uniform (0 0 0);}','x0{type symmetryPlane;}')
open(d+'/0/D','w').write(D)

print('Fixed x0 to symmetryPlane')