#!/usr/bin/env python3
"""п.17/п.16: согласование документов. Каждая замена с assert."""
import io


def rd(p):
    return io.open(p, encoding='utf-8').read()


def wr(p, s):
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)


def cut(s, start, end_marker):
    a = s.index(start)
    b = s.index(end_marker, a + len(start))
    return a, b


# --- README ---
p = 'README.md'
s = rd(p)
a = s.index('- A1 PASS 0%:')
b = s.index('\n', s.index('- Не сделано: A6-A13'))
new = """- A1 PASS: -252 / -360 / -630 МПа, отклонение < 1e-6 % (writePrecision 12,
  полная точность в results/verification_table.md).
- A2 PASS: delta 0.3724 мм (0.7% <= 2%), sigmaEq 4.044 МПа (<= 5).
- A3 PASS: bore 0.9%, outer 2.6% (<= 3%).
- A4 PASS: delta_d 0.6600 мм (0.00% <= 1%), sigmaEq 0.032 МПа (<= 2).
  Причины прежних FAIL — постобработка и ГУ, не решатель; см. doc/report.md 4/4b
  и issues/question-01-solver-limitation.md (RESOLVED).
- Заморозка T (4.5): max|T(1)-T(0)| = 0 на равномерном И градиентных полях
  (results/freeze_gradients.md).
- Слот стадии 1: R01 (66,37800), P01 (71,72900), Кельвины.
- A5-int PASS <= 0.43% (порог 2%). A5-point на пике заглушки FAIL
  (недоразрешение входной сетки: шаг phi 24 мм против пятна 3 мм);
  A5-point на гладком поле 5.9e-05 PASS.
- C17 PASS: юнит-тест овальности 1.2e-4 = 4A.
- A12 подтверждён: чистый клон -> Allrun -> идентичные таблицы.
- Не сделано: A6-A11, A13, уровни B/C. План — issues/weekly-1.md."""
wr(p, s[:a] + new + s[b:])
print('README ok')

# --- weekly-1 ---
p = 'issues/weekly-1.md'
s = rd(p)
m = '## Не сделано / ограничение (8.1)'
a = s.index(m)
b = s.find('\n## ', a + len(m))
b = len(s) if b == -1 else b
new = """## Не сделано / остаток (8.1)
A2-A4 закрыты (PASS). Прежние FAIL вызваны постобработкой и ГУ, а не решателем:
знак прогиба (max вместо max|.|) и жёсткий z-сдвиг в метрике; поперечное
стеснение заделки fixedValue; недосчёт по корректорам; ветвь planeStress;
выражение радиуса; фиктивный sigma_zz в plane-stress постобработке.
Разбор: doc/report.md 4 и 4b; question-01 — RESOLVED, смена решателя не нужна.
Остаток: A5-point на пике заглушки FAIL (недоразрешение входной сетки) —
задокументировано, тракт проверен на гладком поле; A6-A11, A13, B/C не начаты."""
wr(p, s[:a] + new + s[b:])
print('weekly-1 ok')

# --- report §4 ---
p = 'doc/report.md'
s = rd(p)
a, b = cut(s, 'Фактические числа: results/verification_table.md.', '\n## 5.')
new = """Фактические числа: results/verification_table.md (writePrecision 12).
Пороги: A1<=1%; A2<=2% и <=5 МПа; A3<=3%; A4<=1% и <=2 МПа.
- A1 PASS: −252 / −360 / −630 МПа; поперечные компоненты ~8.6e-07 МПа
  (шум решателя), отклонение < 1e-6 %.
- A2 PASS: delta_tip 0.3724 мм против 0.375 (0.7%); sigmaEq 4.044 МПа (<=5).
- A3 PASS: bore 0.9%, outer 2.6% (<=3%), сравнение в центрах ячеек.
- A4 PASS: delta_d 0.6600 мм против 0.660 (0.00%); sigmaEq 0.032 МПа (<=2).
- Заморозка T (4.5): k=1e-12, max|T(1)−T(0)| = 0 на градиентных полях
  (results/freeze_gradients.md), не только на равномерном баре.

### Причины прежних расхождений (8.1) — установлены, решатель не менялся
1. Знак: метрика брала max(Dz), а не max|Dz|; конец идёт вниз, Dz<0.
2. Жёсткий z-сдвиг тела включался в прогиб; метрика сделана относительной.
3. Заделка fixedValue стесняла поперечную деформацию -> sigma ~ E*alpha*T/(1−nu);
   заменено на symmetryPlane x0/y0.
4. Недосчёт по числу корректоров (n=300 давал ~42% прогиба).
5. Ветвь planeStress yes занижала sigma_theta в (1−nu)=0.70 раз.
6. Выражение радиуса mag(pos() & vector(1,1,0)) = |x+y|, не r; исправлено на sqrt.
7. Фиктивный sigma_zz: тождество E*alpha*dT/(1+nu) = 193.846 МПа против
   записанных 193.852 (0.003%) — несогласованность постобработки, не решения.
Подробные таблицы, свип корректоров и A/B compactNormalStress — раздел 4b.
Допущение: упругость «по построению» (стоковый решатель без пластичности,
условие sigma_y = 5000 МПа выполняется автоматически).
Таблица A0: results/a0_tables.md."""
wr(p, s[:a] + new + s[b:])
print('report 4 ok')

# --- a0_tables: снять pending ---
p = 'results/a0_tables.md'
s = rd(p)
m = '## Карта материала'
a = s.index(m)
new = """## Карта материала (закрыто)
Значения FIP 2.1. CE_IIW и Ms_Andrews посчитаны вручную по составу, арифметика
и сверка с Andrews (1965) и EN 1011-2 — doc/report.md раздел 2.
Контроль: CE_IIW = 0.6283, Ms = 321.9 C (совпадает с FIP-1.0/scripts/km.py).
Прочие свойства сверены с ASM Handbook Vol.4; Koistinen–Marburger (1959)
используется для f_M(T).
"""
wr(p, s[:a] + new)
print('a0_tables ok')