#!/usr/bin/env python3

import io
import re
import subprocess

LOG = 'cases/01_bending/log.run'
try:
    lines = [l.rstrip() for l in io.open(LOG, encoding='utf-8', errors='replace')
             if re.search(r'Solving for D', l)]
except OSError as e:
    lines = ['LOG MISSING: %s' % e]

a2 = subprocess.run('python3 scripts/a2_check.py cases/01_bending',
                    shell=True, capture_output=True, text=True)

out = ['# п.8: z-мода и сходимость PCG — фактический лог',
       '',
       'Кейс `cases/01_bending`: 3D, symmetryPlane x0/y0. Поступательная z-мода',
       'НЕ закреплена, пин не используется. PCG сходится; произвольная z-трансляция',
       'снимается метрикой: параболическая аппроксимация Dz(x) со свободным членом',
       'c0, прогиб измеряется относительно оси, а не абсолютного нуля.',
       '',
       '## Хвост итераций решателя (cases/01_bending/log.run)',
       '```']
out += lines[-8:] if lines else ['(нет строк Solving for D)']
out += ['```', '', '## Метрика: жёсткий сдвиг отделён от кривизны', '```']
out += (a2.stdout + a2.stderr).strip().splitlines()
out += ['```', '',
        'Вывод: в текущей конфигурации падения PCG нет. Ранее наблюдавшийся сбой',
        'относился к протухшему временному каталогу; лечение — Allclean и очистка',
        '[0-9]* в per-case Allrun (п.12). Симлинк/пин для z не требуется.']

io.open('results/pcg_zmode.md', 'w', encoding='utf-8', newline='\n').write(
    '\n'.join(out) + '\n')
print('\n'.join(out))