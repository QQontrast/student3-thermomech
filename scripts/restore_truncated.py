#!/usr/bin/env python3

import subprocess


def sh(c):
    return subprocess.run(c, shell=True, capture_output=True, text=True).stdout


for f in ('scripts/a2_check.py', 'scripts/verif_corrected.py'):
    commits = sh('git log --format=%%h -- %s' % f).split()
    found = None
    for c in commits:
        blob = subprocess.run(['git', 'show', '%s:%s' % (c, f)],
                              capture_output=True, text=True).stdout
        if len(blob.strip()) > 50:
            found = (c, blob)
            break
    if found:
        open(f, 'w', encoding='utf-8', newline='\n').write(found[1])
        print('restored', f, 'from', found[0], len(found[1]), 'bytes')
    else:
        print('NO NON-EMPTY VERSION:', f, '-> удалить или переписать')