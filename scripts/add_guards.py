#!/usr/bin/env python3
"""Allrun: проверка окружения. Таблица: NO DATA вместо нулевого PASS."""
import io

p = 'Allrun'
s = io.open(p, encoding='utf-8').read()
a = 'mkdir -p results\n'
assert a in s, 'Allrun anchor'
guard = ("command -v blockMesh >/dev/null 2>&1 || "
         "{ echo 'FAIL: OpenFOAM env not sourced'; exit 3; }\n"
         "python3 -c 'import numpy, scipy, pandas' || "
         "{ echo 'FAIL: python deps missing (activate venv)'; exit 2; }\n")
if 'python deps missing' not in s:
    s = s.replace(a, a + guard)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
    print('Allrun guards added')
else:
    print('Allrun guards already present')

p = 'scripts/make_report_tables.py'
s = io.open(p, encoding='utf-8').read()
a = "os.makedirs('results', exist_ok=True)"
assert a in s, 'table anchor'
guard = (
    "if not any(r[0] == 'A5-int' and r[1].startswith('t=') for r in rows):\n"
    "    rows = [r for r in rows if not r[0].startswith('A5')]\n"
    "    rows.append(('A5-int', 'NO DATA: check_mapping.py не выдал снимков',\n"
    "                 'проверить окружение (pandas) и слот', 'FAIL'))\n\n")
if 'NO DATA: check_mapping' not in s:
    s = s.replace(a, guard + a)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
    print('A5 NO-DATA guard added')
else:
    print('A5 guard already present')