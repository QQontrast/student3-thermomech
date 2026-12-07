#!/usr/bin/env python3
"""п.5: честный паттерн аудита + проводка контрпримера в Allrun."""
import io


def rd(p):
    return io.open(p, encoding='utf-8').read()


def wr(p, s):
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)


p = 'scripts/audit_prepush.py'
s = rd(p)
old = "find(r'313\\.8|288\\.5|плоской деформации')"
assert old in s, 'audit marker not found'
wr(p, s.replace(old, "find(r'calc/plane-strain|a3_branches')"))
print('audit p5 fixed')

p = 'Allrun'
s = rd(p)
o = 'bash cases/02_ring_gradient_psno/Allrun\n'
assert o in s, 'Allrun psno not found'
s = s.replace(o, o + 'bash cases/02_ring_gradient_psyes/Allrun\n')
o2 = 'python3 scripts/freeze_check.py > results/freeze_gradients.log 2>&1\n'
assert o2 in s, 'Allrun freeze not found'
s = s.replace(o2,
              'python3 scripts/freeze_check.py > results/freeze_gradients.md 2>&1\n'
              'python3 scripts/a3_branches.py cases/02_ring_gradient '
              '> results/a3_branches.md 2>&1\n'
              'python3 scripts/a3_branches.py cases/02_ring_gradient_psyes '
              '>> results/a3_branches.md 2>&1\n')
wr(p, s)
print('Allrun wired')