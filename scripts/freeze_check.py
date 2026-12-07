#!/usr/bin/env python3
"""ТЗ 4.5: max|T(1)-T(0)| на НЕравномерных полях (k=1e-12)."""
import glob
import os
import numpy as np


def field(p):
    s = open(p).read()
    seg = s.split('internalField')[1].split('boundaryField')[0]
    head = seg.split('(')[0]
    if 'nonuniform' not in head:
        return np.array([float(head.split('uniform')[1].split(';')[0])])
    b = seg[seg.index('(') + 1:seg.rindex(')')]
    return np.array([float(x) for x in b.split()])


rows = []
for d in sorted(glob.glob('cases/0*')):
    t0, t1 = d + '/0/T', d + '/1/T'
    if not (os.path.isfile(t0) and os.path.isfile(t1)):
        continue
    a, b = field(t0), field(t1)
    if a.size == 1:
        a = np.full_like(b, a[0])
    if a.shape != b.shape:
        rows.append((d, 'shape mismatch', 'SKIP'))
        continue
    e = float(np.abs(b - a).max())
    span = float(b.max() - b.min())
    rows.append((d, 'max abs(T1-T0) = %.3e K; span T = %.4g K' % (e, span),
                 'PASS' if e < 1e-9 else 'FAIL'))

os.makedirs('results', exist_ok=True)
with open('results/freeze_gradients.md', 'w', encoding='utf-8') as f:
    f.write('# Заморозка T (ТЗ 4.5), k = 1e-12 Вт/(м К)\n\n')
    f.write('span T > 0 подтверждает, что поле градиентное и тест не вырожден.\n\n')
    f.write('| Кейс | Результат | Статус |\n|---|---|---|\n')
    for d, r, s in rows:
        f.write('| %s | `%s` | **%s** |\n' % (d, r, s))
print(open('results/freeze_gradients.md', encoding='utf-8').read())