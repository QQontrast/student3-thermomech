#!/usr/bin/env python3
"""A2: диагностика изгиба. Профиль Dz(x) по средней линии, жёсткий сдвиг отделён.
Печать: min/max/max|Dz|, offset c0, kappa, delta_tip, R^2, профиль по x.
"""
import glob
import re
import sys
import numpy as np


def times(d):
    out = []
    for p in glob.glob(d + '/*'):
        try:
            out.append((float(p.rsplit('/', 1)[-1]), p))
        except ValueError:
            pass
    return [p for _, p in sorted(out)]


def field(p, n=None):
    txt = open(p).read()
    txt = re.sub(r'/\*.*?\*/', '', txt, flags=re.S)
    txt = re.sub(r'//[^\n]*', '', txt)
    seg = txt.split('internalField', 1)[1].split('boundaryField', 1)[0]
    m = re.search(r'List<(\w+)>', seg)
    nc = {'scalar': 1, 'vector': 3, 'symmTensor': 6}.get(m.group(1), 1) if m else 1
    if 'nonuniform' in seg:
        body = seg[seg.index('(') + 1:seg.rindex(')')]
        if nc > 1:
            return np.array([[float(x) for x in r.split()]
                             for r in re.findall(r'\(([^)]*)\)', body)])
        return np.array([float(x) for x in body.split()])
    m = re.search(r'uniform\s*(\([^)]*\)|[-+0-9.eE]+)', seg)
    v = [float(x) for x in m.group(1).strip('()').split()]
    if n is None:
        return np.array(v)
    return np.tile(v, (n, 1)) if nc > 1 else np.full(n, v[0])


d = sys.argv[1] if len(sys.argv) > 1 else 'cases/01_bending'
ts = times(d)
if not ts or ts[-1].rsplit('/', 1)[-1] == '0':
    raise SystemExit('NO SOLUTION ' + d)
t = ts[-1]
C = field(t + '/C')
D = field(t + '/D', len(C))
dz = D[:, 2]
L = 0.1  # длина консоли, ТЗ 4.2

print('case %s  time %s  cells %d' % (d, t.rsplit('/', 1)[-1], len(C)))
print('Dz: min %.6f mm  max %.6f mm  max|Dz| %.6f mm'
      % (dz.min() * 1e3, dz.max() * 1e3, np.abs(dz).max() * 1e3))

zm = 0.5 * (C[:, 2].min() + C[:, 2].max())
ym = 0.5 * (C[:, 1].min() + C[:, 1].max())
m = ((np.abs(C[:, 2] - zm) < np.ptp(C[:, 2]) * 0.06)
     & (np.abs(C[:, 1] - ym) < np.ptp(C[:, 1]) * 0.06))
x, z = C[m, 0], dz[m]

A2 = np.column_stack([np.ones(x.size), x * x])
(c0b, c2b), *_ = np.linalg.lstsq(A2, z, rcond=None)
A3 = np.column_stack([np.ones(x.size), x, x * x])
coef, *_ = np.linalg.lstsq(A3, z, rcond=None)
c0, c1, c2 = coef
fit = A3 @ coef
r2 = 1 - np.sum((z - fit) ** 2) / max(np.sum((z - z.mean()) ** 2), 1e-30)

print('mid-plane cells %d, x in [%.4f, %.4f] m' % (x.size, x.min(), x.max()))
print('offset c0 = %.6f mm (жёсткая z-трансляция, в прогиб НЕ входит)' % (c0 * 1e3))
print('slope c1 = %.6e  curvature c2 = %.6e 1/m' % (c1, c2))
print('kappa = 2*c2 = %.6f 1/m   R^2 = %.6f' % (2 * c2, r2))
print('delta_tip (3-param) = %.4f mm' % (abs(c2) * L * L * 1e3))
print('delta_tip (2-param, как в check_verif) = %.4f mm' % (abs(c2b) * L * L * 1e3))
print('profile Dz(x) - c0, mm:')
for xi in np.linspace(x.min(), x.max(), 6):
    j = int(np.argmin(np.abs(x - xi)))
    print('  x=%.4f  Dz-c0=%+.6f  fit-c0=%+.6f'
          % (x[j], (z[j] - c0) * 1e3, (fit[j] - c0) * 1e3))