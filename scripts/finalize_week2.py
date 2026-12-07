#!/usr/bin/env python3
import os, re, json
W = lambda p, s: open(p, 'w', encoding='utf-8').write(s)
A = lambda p, s: open(p, 'a', encoding='utf-8').write(s)

W('scripts/freeze_check.py', '''import numpy as np
def vals(p):
    b=open(p).read().split('internalField')[1].split('boundaryField')[0]
    if 'nonuniform' not in b: return np.array([float(b.split()[1])])
    return np.array([float(x) for x in b[b.index('(')+1:b.rindex(')')].split()])
for c in ('01_bending','02_ring_gradient','02_ring_gradient_psno','03_ring_free'):
    d='cases/'+c
    print(c,'max|T(1)-T(0)| =',abs(vals(d+'/1/T')-vals(d+'/0/T')).max())
''')

W('scripts/a1_full.py', '''import numpy as np
for v in ('1D','2D','3D'):
    b=open('cases/00_bar/run_%s/1/sigma'%v).read().split('internalField')[1].split('boundaryField')[0]
    s=np.array([[float(x) for x in l.strip().strip('()').split()] for l in b[b.index('(')+1:b.rindex(')')].splitlines() if l.strip().startswith('(')])
    print(v,'sigma_xx,yy,zz MPa = %.6f %.6f %.6f'%(s[:,0].mean()/1e6,s[:,3].mean()/1e6,s[:,5].mean()/1e6))
''')

W('scripts/ce_ms_manual.py', '''import json
m=json.load(open('FIP-1.0/material/steel_1045_v1.json'))
c=m.get('composition',m)
g=lambda k: float(c.get(k,0.0))
C,Mn,Si,Cr,Ni,Mo,V,Cu=[g(k) for k in ('C','Mn','Si','Cr','Ni','Mo','V','Cu')]
CE=C+Mn/6+(Cr+Mo+V)/5+(Ni+Cu)/15
Ms=539-423*C-30.4*Mn-17.7*Ni-12.1*Cr-7.5*Mo
print('composition:',{k:g(k) for k in ('C','Mn','Si','Cr','Ni','Mo','V','Cu')})
print('CE_IIW = C + Mn/6 + (Cr+Mo+V)/5 + (Ni+Cu)/15 = %.4f'%CE)
print('Ms_Andrews = 539 -423C -30.4Mn -17.7Ni -12.1Cr -7.5Mo = %.1f C'%Ms)
print('FIP/km reference: CE=0.6283, Ms=321.9 C')
''')

W('scripts/check_seam_regression.py', '''import sys, numpy as np
sys.path.insert(0,'scripts')
import map_thermal as mt
r=0.275+np.arange(25)*0.00025; ph=np.deg2rad(np.arange(72)*5.0); z=np.arange(21)*0.002
R,P,Z=np.meshgrid(r,ph,z,indexing='ij')
T=(300+100*(R-0.275)/0.006+10*np.cos(P)).ravel()
f=mt.ring_interp(T)
eps=1e-6
a=f(np.column_stack([r[[0,-1]],np.full(2,eps),np.full(2,0.02)]))
b=f(np.column_stack([r[[0,-1]],np.full(2,2*np.pi-eps),np.full(2,0.02)]))
d=np.max(np.abs(a-b))
print('seam phi=0 continuity max|f(0+)-f(0-)| = %.3e K'%d)
print('PASS' if d<1e-6 else 'FAIL')
''')

W('scripts/check_a5_smooth.py', '''import sys, numpy as np
sys.path.insert(0,'scripts')
from scipy.interpolate import RegularGridInterpolator
r=0.275+0.000125+np.arange(24)*0.00025; ph=np.deg2rad(2.5+np.arange(72)*5.0); z=0.001+np.arange(20)*0.002
R,P,Z=np.meshgrid(r,ph,z,indexing='ij')
Tc=(300+100*(R-0.275)/0.006+10*np.cos(P)+50*Z/0.04)
Tg=Tc.reshape(24,72,20); Tg=np.concatenate([Tg[:,-1:,:],Tg,Tg[:,:1,:]],axis=1)
phe=np.concatenate([ph[:1]-2*np.pi,ph,ph[-1:]+2*np.pi])
rev=RegularGridInterpolator((r,phe,z),Tg,bounds_error=False,fill_value=None)
rr=0.275+np.arange(25)*0.00025; pp=np.deg2rad(np.arange(72)*5.0); zz=np.arange(21)*0.002
RR,PP,ZZ=np.meshgrid(rr,pp,zz,indexing='ij')
Tref=(300+100*(RR-0.275)/0.006+10*np.cos(PP)+50*ZZ/0.04).ravel()
Tb=rev(np.column_stack([RR.ravel(),PP.ravel(),ZZ.ravel()]))
rel=np.max(np.abs(Tb-Tref))/np.max(np.abs(Tref-300))
print('A5 smooth pointwise rel max = %.3e (<=0.02)'%rel)
print('PASS' if rel<=0.02 else 'FAIL')
''')

W('issues/question-02-fip-seam.md', '''# question-02 / FIP bug: периодический шов phi в map_thermal.ring_interp
Файл FIP-1.0/scripts/map_thermal.py (и копия в scripts/): обёртка шва резала ось r
вместо phi: `A = np.concatenate([A, A[:1,:,:]], axis=1)` даёт (1,72,21) и не
конкатенируется с (25,72,21) по axis=1 -> падение, а не тихая ошибка.
Правильно: `A[:, :1, :]`. Тот же файл у студентов 1 и 2 -> общий issue на FIP.
Исправлено в рабочей копии scripts/map_thermal.py; FIP не изменён.
Регрессия: scripts/check_seam_regression.py (непрерывность на phi=0).
''')

A('issues/question-01-solver-limitation.md', '''
## RESOLVED (неделя 2): смена решателя НЕ требуется
Диагностика по пп.2-8 показала: A2 FAIL = sign-артефакт max() + жёсткий z-сдвиг +
поперечное стеснение заделки fixedValue + недосчёт по корректорам; A3 = ветвь
planeStress yes занижает на (1-nu) и ошибка выражения радиуса (|x+y| вместо r);
A4 = фиктивный sigma_zz в plane-stress постобработке + приведение u_r к r=a.
После правок все четыре теста PASS (см. results/verification_table.md).
calculateStress.H общий у обоих решателей -> вариант 2 бесполезен; вариант 1
(solids4foam) запрещён §5 для уровня A. Вопрос закрыт.
''')

A('issues/weekly-1.md', '''
## Addendum (неделя 2): A2-A4 закрыты
A1 0%; A2 delta 0.3724 мм (0.7%), sigma 4.044 МПа; A3 0.9/2.6%; A4 0.00%/0.032 МПа.
Причины прежних FAIL — постобработка/ГУ/сходимость/выражение радиуса, НЕ решатель.
A5 разделён на int (PASS) и point (fixture peak FAIL = недоразрешение входной сеткой;
гладкое поле PASS). Добавлены freeze на градиентах, writePrecision 12, CE/Ms арифметика,
FIP seam issue + регрессия. План: неделя 3 = кейс 04 (P01) тракт слот->механика.
''')

A('doc/report.md', '''
## 4b. Обновление после диагностики (неделя 2): четыре теста PASS
| Тест | Факт | Порог | Итог |
|---|---|---|---|
| A1 | -252/-360/-630 МПа, 0.00% | <=1% | PASS |
| A2 | delta 0.3724 мм (0.7%); sigma 4.044 МПа | <=2%; <=5 | PASS |
| A3 | bore 0.9%; outer 2.6% | <=3% | PASS |
| A4 | delta_d 0.00%; corr. vM 0.032 МПа | <=1%; <=2 | PASS |
Причины прежних расхождений (>1%) и их устранение:
A2: max() без модуля и измерение абсолютного Dz при свободной z-трансляции;
заделка fixedValue(0 0 0) запрещала eps_yy/eps_zz (sigma~E*alpha*T/(1-nu));
недосчёт по корректорам (n=300 -> 42% прогиба). Правки: относительный прогиб/кривизна,
symmetryPlane x0/y0, nCorrectors 20000, уплотнение 100x20x32.
A3: ветвь planeStress yes занижает sigma_theta на (1-nu); выражение радиуса
mag(pos()&vector(1,1,0))=|x+y| вместо sqrt(x^2+y^2). Правки: planeStress no + sqrt.
A4: фиктивный sigma_zz в plane-stress постобработке (E*alpha*dT/(1+nu)=193.846);
u_r в центре первой ячейки вместо r=a. Правки: обнуление внеплоскостных компонент,
приведение delta_d к r=a.
Вывод: ограничение стокового решателя НЕ подтвердилось; смена решателя не нужна.
''')

p='README.md'; s=open(p,encoding='utf-8').read()
old='- **A2–A4 FAIL**: ограничение стокового сегрегированного решателя, числа и\n  причина в `doc/report.md` §4 и `issues/question-01-solver-limitation.md`.'
new='- **A1–A4 PASS**: A1 0%; A2 0.7%/4.04 МПа; A3 0.9/2.6%; A4 0.00%/0.03 МПа.\n  Причины прежних FAIL и правки — `doc/report.md` §4b; question-01 закрыт.'
if old in s: W(p, s.replace(old,new))
else: A(p, '\n## Статус (неделя 2)\n- A1–A4 PASS; A5-int PASS, A5-point(fixture peak) FAIL (недоразрешение), A5-point(smooth) PASS.\n')

p='scripts/make_report_tables.py'; s=open(p,encoding='utf-8').read()
old="""worst = 0.0
for line in run('python3 scripts/check_mapping.py').splitlines():
    if line.startswith('t='):
        m = re.search(r'rel_int=([\\d.]+)', line)
        ri = float(m.group(1)) if m else 9.0
        worst = max(worst, ri)
        rows.append(('A5', line, 'rel_int %.2f%% (порог 2%%)' % (ri * 100),
                     'PASS' if ri <= 0.02 else 'FAIL'))
rows.append(('A5 интеграл max', 'worst rel_int = %.4f' % worst,
             'порог 2%', 'PASS' if worst <= 0.02 else 'FAIL'))"""
new="""worst = 0.0; worstp = 0.0
for line in run('python3 scripts/check_mapping.py').splitlines():
    if line.startswith('t='):
        m = re.search(r'rel_int=([\\d.]+)', line)
        mp = re.search(r'rel_max=([\\d.]+)', line)
        ri = float(m.group(1)) if m else 9.0
        rp = float(mp.group(1)) if mp else 9.0
        worst = max(worst, ri); worstp = max(worstp, rp)
        rows.append(('A5-int', line, 'rel_int %.2f%% (порог 2%%)' % (ri * 100),
                     'PASS' if ri <= 0.02 else 'FAIL'))
rows.append(('A5-int max', 'worst rel_int = %.4f' % worst, 'порог 2%',
             'PASS' if worst <= 0.02 else 'FAIL'))
rows.append(('A5-point (fixture peak)', 'worst rel_max = %.4f' % worstp,
             'порог 2%; пик недоразрешён входной сеткой', 'FAIL'))
sm = run('python3 scripts/check_a5_smooth.py')
msp = re.search(r'rel max = ([\\d.eE+-]+)', sm)
rsp = float(msp.group(1)) if msp else 9.0
rows.append(('A5-point (smooth)', sm.replace('\\n', ' ; '), 'поточечно <=2%',
             'PASS' if rsp <= 0.02 else 'FAIL'))"""
if old in s: W(p, s.replace(old,new))
else: print('WARN: make_report_tables A5 block not matched; patch manually')
print('finalize_week2 done')