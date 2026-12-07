#!/usr/bin/env python3
"""Аудит перед пушем по 17 пунктам руководителя. Только чтение."""
import glob
import os
import re
import subprocess


def rd(p):
    try:
        return open(p, encoding='utf-8', errors='replace').read()
    except OSError:
        return ''


TEXT = {}
PATS = ['README.md', 'Allrun', 'Allclean', 'doc/**/*.md', 'issues/**/*.md',
        'results/**/*', 'scripts/*.py', 'cases/*/Allrun',
        'cases/*/system/*', 'cases/*/run_*/system/*']
for pat in PATS:
    for p in glob.glob(pat, recursive=True):
        if os.path.isfile(p) and os.path.getsize(p) < 2000000 and 'audit_prepush' not in p:
            TEXT[p] = rd(p)


def find(rx, where=None):
    out = []
    for p, s in TEXT.items():
        if where and not re.search(where, p):
            continue
        for i, ln in enumerate(s.splitlines(), 1):
            if re.search(rx, ln):
                out.append('%s:%d' % (p, i))
                break
    return out


rows = []


def add(n, label, hits):
    rows.append((n, label, 'OK' if hits else 'НЕТ', '; '.join(hits[:2]) or '-'))


add(1, 'question-01 RESOLVED', find(r'RESOLVED', r'question-01'))
add(2, 'изгиб: модуль / относительный прогиб',
    find(r'abs\(|max\|Dz\||относительн', r'check_verif|results/'))
add(3, 'тождество 193.846', find(r'193\.84'))
add(4, 'приведение delta_d к r=a', find(r'r=a|r_cell|приведен'))
add(5, 'аналитика плоской деформации', find(r'calc/plane-strain|a3_branches'))
add(6, 'исходники calculateStress', find(r'calculateStress'))
add(7, 'свип корректоров + compact A/B',
    find(r'20000|10000') and find(r'compactNormalStress'))
add(8, 'лог PCG / z-мода', find(r'PCG'))
add(9, 'заморозка T на градиентах', find(r'freeze|заморозк'))
add(10, 'writePrecision >= 10', find(r'writePrecision\s+(1[0-9]|[2-9][0-9])'))
add(11, 'A5-int и A5-point', find(r'A5-int|A5-point'))
add(12, 'Allclean + коды возврата',
    find(r'set -e|exit 1|rc=', r'Allrun') +
    (['Allclean'] if os.path.isfile('Allclean') else []))
add(13, 'симлинк material убран',
    [] if os.path.islink('material') else ['material: не симлинк'])
add(14, 'численная сортировка + sqrt радиус',
    find(r'key=lambda|key=int|sorted\(.*key') + find(r'sqrt|hypot', r'make_verif'))
add(15, 'issue FIP seam + регрессия', find(r'seam|шов|шва', r'issues/|scripts/'))
add(16, 'CE/Ms + Andrews / EN 1011', find(r'Andrews|EN 1011'))
add(17, 'переплан недели 3/4/5', find(r'неделя 3|неделя 4|неделя 5'))

print('| п | проверка | статус | где найдено |')
print('|---|---|---|---|')
for n, l, s, e in rows:
    print('| %s | %s | %s | %s |' % (n, l, s, e.replace('|', '/')))

print('\n--- diff копий FIP-скриптов (п.13) ---')
for f in ('km.py', 'ovality.py', 'map_thermal.py'):
    a, b = 'FIP-1.0/scripts/' + f, 'scripts/' + f
    if not os.path.exists(b):
        print(f, ': копии нет, запускается из FIP -> OK')
    else:
        d = subprocess.run(['diff', '-u', a, b], capture_output=True,
                           text=True).stdout
        n = len([l for l in d.splitlines()
                 if l[:1] in '+-' and not l.startswith(('+++', '---'))])
        print(f, ': строк различий =', n)

print('\n--- старые формулировки (п.17), глазами ---')
for rx in (r'A2[–-]A4 FAIL', r'ограничение стокового решателя',
           r'не сходится к мягкой', r'требуется уровень B', r'pending',
           r'A6[–-]A13', r'PASS 0\.00%'):
    h = find(rx)
    if h:
        print(rx, '->', '; '.join(h[:6]))

print('\n--- git ---')
for c in ('git status --short', 'git ls-files | grep -c "^cases/"',
          'git ls-files | grep -cE "\\.npz$|/1/|polyMesh"',
          'git log --oneline | head -8'):
    print('$', c)
    print(subprocess.run(c, shell=True, capture_output=True,
                         text=True).stdout.strip())

print('\n--- FIP ---')
print(subprocess.run('python3 FIP-1.0/check/verify_fip.py | tail -2',
                     shell=True, capture_output=True, text=True).stdout.strip())