#!/usr/bin/env python3
import os, re, subprocess, sys
d = 'cases/01_bending'
H = 'FoamFile{version 2.0; format ascii; class %s; object %s;}\n'
SYM = {'x0', 'y0'}
D = H % ('volVectorField', 'D') + 'dimensions [0 1 0 0 0 0 0];\ninternalField uniform (0 0 0);\nboundaryField{\n'
T = H % ('volScalarField', 'T') + 'dimensions [0 0 0 1 0 0 0];\ninternalField uniform 0;\nboundaryField{\n'
for f in ['x0', 'x1', 'y0', 'y1', 'z0', 'z1']:
    if f in SYM:
        D += f'{f}{{type symmetryPlane;}}\n'
        T += f'{f}{{type symmetryPlane;}}\n'
    else:
        D += f'{f}{{type tractionDisplacement;traction uniform (0 0 0);pressure uniform 0;value uniform (0 0 0);}}\n'
        T += f'{f}{{type zeroGradient;}}\n'
open(d + '/0/D', 'w').write(D + '}\n')
open(d + '/0/T', 'w').write(T + '}\n')
print('0/D, 0/T переписаны; symmetryPlane на x0,y0 для ОБАИХ полей')
os.chdir(d)
print('--- setExprFieldsDict ---'); print(open('system/setExprFieldsDict').read())
for t in os.listdir('.'):
    if t != '0' and re.fullmatch(r'[0-9]+(\.[0-9]+)?', t):
        subprocess.run(['rm', '-rf', t])
subprocess.run(['rm', '-rf', 'constant/polyMesh', 'postProcessing'])
for step, cmd, log in [('blockMesh', ['blockMesh'], 'log.blockMesh'),
                       ('setExprFields', ['setExprFields'], 'log.set'),
                       ('solver', ['solidDisplacementFoam'], 'log.run'),
                       ('centres', ['postProcess','-func','writeCellCentres','-latestTime'], 'log.cc')]:
    with open(log, 'w') as fh:
        rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT).returncode
    if rc != 0:
        print(f'### {step} FAILED'); print(open(log).read()[-1800:]); sys.exit(1)
    print(f'{step} OK')
b = open('constant/polyMesh/boundary').read()
i = b.find('x0'); print('--- mesh x0 ---'); print(b[i:i+120])
print([l.strip() for l in open('log.run') if 'Max sigmaEq' in l][-1:])