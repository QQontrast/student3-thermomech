# A12: воспроизводимость (чистый клон -> Allrun -> те же артефакты)

Статус: **ПОДТВЕРЖДЁН ПОЛНОСТЬЮ**
Дата: 2026-12-08
Среда: Ubuntu 22.04 WSL2, OpenFOAM v2406 (ESI), venv ~/venvs/cae
(numpy 2.2.6, scipy 1.15.3, pandas 2.3.3).
Коммит клона: 64bbebb. Коммит основного репозитория: 725bd1f.
Клон: ~/cae/_a12_clone (постоянный путь, не /tmp).
Allrun клона дошёл до DONE: да.

## Процедура
    git clone ~/cae/student3-thermomech ~/cae/_a12_clone
    source /usr/lib/openfoam/openfoam2406/etc/bashrc
    source ~/venvs/cae/bin/activate
    cd ~/cae/_a12_clone && ./Allrun     # до DONE, без вмешательства
    python3 scripts/write_a12.py        # сравнение абсолютными путями

Клон не содержит тяжёлых данных (grid_T.npz, [0-9]*/, *.npy в .gitignore);
слот стадии 1 и все поля кейсов клон построил сам из FIP as-is.
Код клона во время расчёта не менялся (git fetch/reset не выполнялись).

## Результат сравнения
| артефакт | сравнение | статус |
|---|---|---|
| results/verification_table.md | идентичен побайтово | **PASS** |
| results/a3_branches.md | идентичен побайтово | **PASS** |
| results/pcg_zmode.md | идентичен побайтово | **PASS** |
| results/freeze_gradients.md | идентичен побайтово | **PASS** |
| results/km.txt | идентичен побайтово | **PASS** |

Лог прогона клона: results/a12_clone_allrun.log
Контрольные суммы тяжёлых файлов: results/checksums.sha256

## Инциденты процедуры (задокументированы, чтобы не повторять)
1. fc9a619: cd в клоне не применился, diff сравнивал файл с самим собой
   -> доказательство недействительно. Лечение: абсолютные пути.
2. 6bde1cb: сессия оборвалась, Allrun не досчитал (лог 11 строк, нет 1/).
   Лечение: nohup с явным source OpenFOAM + venv.
3. 6bde1cb (повтор): git reset --hard во время работающего Allrun и
   постобработка до завершения кейсов -> ложное расхождение a3_branches.
   Лечение: не менять код клона во время расчёта, ждать DONE.
4. Перезапуск хоста: /tmp не переживает перезапуск WSL, клон и лог потеряны.
   Лечение: клоны размещать в ~/cae.
5. Обнуление scripts/a2_check.py и verif_corrected.py правкой
   open(p,'w').write(...open(p).read()): режим 'w' обрезает файл до чтения.
   Лечение: a2_check переписан, verif_corrected удалён,
   контроль find scripts -name '*.py' -size 0.
6. Отсутствие venv (системный python без pandas) давало A5 = 0.0000 = ложный
   PASS. Лечение: guard в Allrun на numpy/scipy/pandas (exit 2) и NO-DATA
   guard в make_report_tables вместо нулевого PASS.
7. Округление round(...,1) в check_bar и парсер [-\d.]+ без экспоненты давали
   ложные FAIL A1. Лечение: полная точность, научная нотация в парсере,
   нормировка нулевых компонент на эталонный масштаб.
