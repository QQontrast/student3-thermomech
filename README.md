# student3-thermomech — S3, ТЗ v2.0

Термомеханика: T -> eps_th -> sigma -> остаточная форма -> допуски.
Материал: сталь 45 / AISI 1045. Объекты: P01 (пластина), R01 (кольцо).

## Среда
Ubuntu 22.04.5 LTS, WSL2; OpenFOAM v2406 (ESI); Python 3.10 (venv ~/venvs/cae).
Снимки среды: env/. Активация: source ~/venvs/cae/bin/activate

## Запуск всего (воспроизводимость, A12)
    ./Allrun

Allrun генерирует слот стадии 1 из FIP (as-is), строит и считает кейсы 00-03,
проверяет тракт интерполяции (A5), гоняет юнит-тест овальности (C17) и km.py,
собирает results/verification_table.md.

## Структура (ТЗ 6.1)
FIP-1.0/   входной пакет AS RECEIVED, без изменений (добавлен git add -f)
env/ thermal_input/ cases/ scripts/ src/ out/ results/ doc/ issues/
material -> FIP-1.0/material (симлинк для скриптов FIP)
thermal_input/active -> stage1_fixture

## Статус (неделя 1)
- A0: словари/единицы/тип alpha/Tref по исходнику — выполнено.
- A1 PASS: -252 / -360 / -630 МПа, отклонение < 1e-6 % (writePrecision 12,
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
- A12 частично подтверждён: verification_table.md и pcg_zmode.md идентичны в чистом клоне; a3_branches.md - повторный прогон идёт (results/a12_reproducibility.md).
- Не сделано: A6-A11, A13, уровни B/C. План — issues/weekly-1.md.

## Тяжёлые данные
Поля ([0-9]*/, *.vtk, *.npz) не в git; суммы — results/checksums.sha256.
Слот регенерируется Allrun из FIP. Данных заказчика нет: всё модельное.
## Статус (неделя 2)
- A1–A4 PASS; A5-int PASS, A5-point(fixture peak) FAIL (недоразрешение), A5-point(smooth) PASS.
