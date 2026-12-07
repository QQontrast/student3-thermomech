#!/usr/bin/env python3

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


def field(p):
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
    return np.array([float(x) for x in m.group(1).strip('()').split()])


E, nu, al, dT = 210e9, .3, 12e-6, 100.
a, b = .275, .291
L = np.log(b / a)
q = a * a / (b * b - a * a)


def ref(rr, den):
    br = 1 - np.log(b / rr) - q * (1 + b * b / rr**2) * L
    return al * E * dT / (2 * den * L) * br / 1e6


d = sys.argv[1] if len(sys.argv) > 1 else 'cases/02_ring_gradient'
t = times(d)[-1]
C = field(t + '/C')
s = field(t + '/sigma')
r = np.hypot(C[:, 0], C[:, 1])
ph = np.arctan2(C[:, 1], C[:, 0])
st = (s[:, 0] * np.sin(ph)**2 - 2 * s[:, 1] * np.sin(ph) * np.cos(ph)
      + s[:, 3] * np.cos(ph)**2) / 1e6

print('case =', d)
print('| точка | r, м | расчёт | /(1-nu) | /1 | /(1-2nu) |')
print('|---|---|---|---|---|---|')
for nm, idx in (('bore', int(np.argmin(r))), ('outer', int(np.argmax(r)))):
    rr = r[idx]
    print('| %s | %.6f | %.1f | %.1f | %.1f | %.1f |'
          % (nm, rr, st[idx], ref(rr, 1 - nu), ref(rr, 1.), ref(rr, 1 - 2 * nu)))
print('| surface a | %.6f | — | %.1f | %.1f | %.1f |'
      % (a, ref(a, 1 - nu), ref(a, 1.), ref(a, 1 - 2 * nu)))
print('| surface b | %.6f | — | %.1f | %.1f | %.1f |'
      % (b, ref(b, 1 - nu), ref(b, 1.), ref(b, 1 - 2 * nu)))
for nm, idx in (('bore', int(np.argmin(r))), ('outer', int(np.argmax(r)))):
    rr = r[idx]
    print('%s: calc/plane-strain = %.4f, calc/plane-stress = %.4f, (1-nu) = %.3f'
          % (nm, st[idx] / ref(rr, 1 - nu), st[idx] / ref(rr, 1.), 1 - nu))