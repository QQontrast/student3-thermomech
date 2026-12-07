#!/usr/bin/env python3
"""A1: научная нотация в парсере + нормировка на эталонный масштаб."""
import io

p = 'scripts/make_report_tables.py'
s = io.open(p, encoding='utf-8').read()
a = s.index("for v in ('1D', '2D', '3D'):")
mark = "rows.append(('A1 ' + v, out, dev, st))"
b = s.index(mark, a) + len(mark)

new = '''NUM = r'([-+]?[0-9]*\\.?[0-9]+(?:[eE][-+]?[0-9]+)?)'
for v in ('1D', '2D', '3D'):
    out = run('python3 scripts/check_bar.py ' + v)
    m = re.search(r'=\\s*' + NUM + r'\\s+' + NUM + r'\\s+' + NUM, out)
    if m:
        got = [float(x) for x in m.groups()]
        scale = max(abs(e) for e in EXP[v])
        errs = [abs(g - e) / scale * 100 for g, e in zip(got, EXP[v])]
        zeros = [abs(g) for g, e in zip(got, EXP[v]) if e == 0]
        off = max(zeros) if zeros else 0.0
        dev = ('max %.2e%% от масштаба %.0f МПа (порог 1%%); '
               'поперечные <= %.2e МПа' % (max(errs), scale, off))
        st = 'PASS' if max(errs) <= 1 else 'FAIL'
    else:
        dev, st = 'нет данных', 'FAIL'
    rows.append(('A1 ' + v, out, dev, st))'''

io.open(p, 'w', encoding='utf-8', newline='\n').write(s[:a] + new + s[b:])
print('A1 parsing fixed')