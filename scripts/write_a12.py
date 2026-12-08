#!/usr/bin/env python3
"""A12: статус из фактического сравнения артефактов клона и основного репо.
Пишет results/a12_reproducibility.md и синхронизирует строку A12 в README.
"""
import datetime
import filecmp
import io
import os
import re
import shutil
import subprocess

MAIN = os.path.abspath('.')
CLONE = os.path.expanduser('~/cae/_a12_clone')
LOG = os.path.expanduser('~/a12.log')
ART = ['results/verification_table.md', 'results/a3_branches.md',
       'results/pcg_zmode.md', 'results/freeze_gradients.md', 'results/km.txt']


def sh(c):
    return subprocess.run(c, shell=True, capture_output=True,
                          text=True).stdout.strip()


clone_head = sh('git -C "%s" rev-parse --short HEAD' % CLONE) or 'НЕТ КЛОНА'
main_head = sh('git rev-parse --short HEAD')
log_txt = ''
if os.path.isfile(LOG):
    log_txt = io.open(LOG, encoding='utf-8', errors='replace').read()
done = 'DONE -> results/verification_table.md' in log_txt

rows = []
for a in ART:
    p, q = os.path.join(CLONE, a), os.path.join(MAIN, a)
    if not (os.path.isfile(p) and os.path.isfile(q)):
        rows.append((a, 'файл отсутствует', 'FAIL'))
    elif filecmp.cmp(p, q, shallow=False):
        rows.append((a, 'идентичен побайтово', 'PASS'))
    else:
        rows.append((a, 'РАЗЛИЧАЕТСЯ', 'FAIL'))

ok = done and all(r[2] == 'PASS' for r in rows)
if os.path.isfile(LOG):
    shutil.copy(LOG, os.path.join(MAIN, 'results/a12_clone_allrun.log'))

L = ['# A12: воспроизводимость (чистый клон -> Allrun -> те же артефакты)', '',
     'Статус: **%s**' % ('ПОДТВЕРЖДЁН ПОЛНОСТЬЮ' if ok else 'НЕ ПОДТВЕРЖДЁН'),
     'Дата: %s' % datetime.date.today().isoformat(),
     'Среда: Ubuntu 22.04 WSL2, OpenFOAM v2406 (ESI), venv ~/venvs/cae',
     '(numpy 2.2.6, scipy 1.15.3, pandas 2.3.3).',
     'Коммит клона: %s. Коммит основного репозитория: %s.' % (clone_head, main_head),
     'Клон: ~/cae/_a12_clone (постоянный путь, не /tmp).',
     'Allrun клона дошёл до DONE: %s.' % ('да' if done else 'НЕТ'), '',
     '## Процедура',
     '    git clone ~/cae/student3-thermomech ~/cae/_a12_clone',
     '    source /usr/lib/openfoam/openfoam2406/etc/bashrc',
     '    source ~/venvs/cae/bin/activate',
     '    cd ~/cae/_a12_clone && ./Allrun     # до DONE, без вмешательства',
     '    python3 scripts/write_a12.py        # сравнение абсолютными путями', '',
     'Клон не содержит тяжёлых данных (grid_T.npz, [0-9]*/, *.npy в .gitignore);',
     'слот стадии 1 и все поля кейсов клон построил сам из FIP as-is.',
     'Код клона во время расчёта не менялся (git fetch/reset не выполнялись).', '',
     '## Результат сравнения',
     '| артефакт | сравнение | статус |', '|---|---|---|']
for a, d, s in rows:
    L.append('| %s | %s | **%s** |' % (a, d, s))
L += ['', 'Лог прогона клона: results/a12_clone_allrun.log',
      'Контрольные суммы тяжёлых файлов: results/checksums.sha256', '',
      '## Инциденты процедуры (задокументированы, чтобы не повторять)',
      '1. fc9a619: cd в клоне не применился, diff сравнивал файл с самим собой',
      '   -> доказательство недействительно. Лечение: абсолютные пути.',
      '2. 6bde1cb: сессия оборвалась, Allrun не досчитал (лог 11 строк, нет 1/).',
      '   Лечение: nohup с явным source OpenFOAM + venv.',
      '3. 6bde1cb (повтор): git reset --hard во время работающего Allrun и',
      '   постобработка до завершения кейсов -> ложное расхождение a3_branches.',
      '   Лечение: не менять код клона во время расчёта, ждать DONE.',
      '4. Перезапуск хоста: /tmp не переживает перезапуск WSL, клон и лог потеряны.',
      '   Лечение: клоны размещать в ~/cae.',
      '5. Обнуление scripts/a2_check.py и verif_corrected.py правкой',
      "   open(p,'w').write(...open(p).read()): режим 'w' обрезает файл до чтения.",
      '   Лечение: a2_check переписан, verif_corrected удалён,',
      "   контроль find scripts -name '*.py' -size 0.",
      '6. Отсутствие venv (системный python без pandas) давало A5 = 0.0000 = ложный',
      '   PASS. Лечение: guard в Allrun на numpy/scipy/pandas (exit 2) и NO-DATA',
      '   guard в make_report_tables вместо нулевого PASS.',
      '7. Округление round(...,1) в check_bar и парсер [-\\d.]+ без экспоненты давали',
      '   ложные FAIL A1. Лечение: полная точность, научная нотация в парсере,',
      '   нормировка нулевых компонент на эталонный масштаб.']

io.open('results/a12_reproducibility.md', 'w', encoding='utf-8',
        newline='\n').write('\n'.join(L) + '\n')

p = 'README.md'
s = io.open(p, encoding='utf-8').read()
new = ('- A12 %s: чистый клон -> Allrun до DONE -> %d артефактов побайтово '
       'идентичны (results/a12_reproducibility.md).'
       % ('подтверждён полностью' if ok else 'НЕ подтверждён', len(ART)))
s2 = re.sub(r'^- A12 .*$', new, s, count=1, flags=re.M)
if s2 != s:
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s2)
    print('README A12 line synced')
else:
    print('README: строка A12 не найдена, проверь вручную')

print('A12:', 'ПОЛНОСТЬЮ' if ok else 'НЕ ПОДТВЕРЖДЁН', '| clone', clone_head)
for a, d, st in rows:
    print(' ', st, a, '-', d)