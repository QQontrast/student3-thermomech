# Таблица верификации — фактические прогоны (ТЗ 8.1, 12)

| Код | Вывод проверки | Отклонение / порог | Статус |
|---|---|---|---|
| A1 1D | `1D sigma_xx,yy,zz MPa = -251.999999481727 8.638012839555757e-07 8.638011178970412e-07` | max 3.43e-07% от масштаба 252 МПа (порог 1%); поперечные <= 8.64e-07 МПа | **PASS** |
| A1 2D | `2D sigma_xx,yy,zz MPa = -360.00000081139007 -360.00000081139007 -1.8932440881724385e-06` | max 5.26e-07% от масштаба 360 МПа (порог 1%); поперечные <= 1.89e-06 МПа | **PASS** |
| A1 3D | `3D sigma_xx,yy,zz MPa = -630.0 -630.0 -630.0` | max 0.00e+00% от масштаба 630 МПа (порог 1%); поперечные <= 0.00e+00 МПа | **PASS** |
| A2 | `A2 delta_tip mm = 0.3724  (ref 0.375) \| max sigmaEq MPa = 4.044  (<=5)` | delta 0.7% (порог 2%); sigma 4.0 МПа (порог 5) | **PASS** |
| A3 | `A3 bore MPa = -181.0  ref -179.3 \| outer = 169.1  ref 164.8` | bore 0.9%, outer 2.6% (порог 3%) | **PASS** |
| A4 | `A4 delta_d mm = 0.6600  (ref 0.660) \| max sigmaEq MPa = 0.032  (<=2)` | delta_d 0.00% (порог 1%); sigma 0.0 МПа (порог 2) | **PASS** |
| A5-int | `t=   0.0 s \| forward@nodes=1.68e-03 K \| rel_max=0.6556 rel_int=0.0043 \| worst r=0.2755 phi=0.0 z=0.020 T_in=2007.2 T_back=883.4` | rel_int 0.43% (порог 2%) | **PASS** |
| A5-int | `t=   7.0 s \| forward@nodes=1.99e-03 K \| rel_max=0.2773 rel_int=0.0019 \| worst r=0.2750 phi=15.0 z=0.020 T_in=573.8 T_back=496.0` | rel_int 0.19% (порог 2%) | **PASS** |
| A5-int | `t=  30.0 s \| forward@nodes=9.34e-03 K \| rel_max=0.6471 rel_int=0.0042 \| worst r=0.2755 phi=30.0 z=0.020 T_in=1211.5 T_back=617.3` | rel_int 0.42% (порог 2%) | **PASS** |
| A5-int | `t= 200.0 s \| forward@nodes=1.04e-05 K \| rel_max=0.6471 rel_int=0.0043 \| worst r=0.2755 phi=30.0 z=0.020 T_in=294.2 T_back=293.5` | rel_int 0.43% (порог 2%) | **PASS** |
| A5-int max | `worst rel_int = 0.0043` | порог 2% | **PASS** |
| A5-point (fixture peak) | `worst rel_max = 0.6556` | порог 2%; пик недоразрешён входной сеткой | **FAIL** |
| A5-point (smooth) | `A5 smooth pointwise rel max = 5.949e-05 (<=0.02) ; PASS` | поточечно <=2% | **PASS** |
| C17 | `unit test ovality: 1.200e-04 expected 1.200e-04 -> PASS` | юнит-тест 4A | **PASS** |
| T freeze (4.5) | `max\|T-100\| = 0 K (min 100, max 100)` | поле T не эволюционировало | **PASS** |
| FIP integrity | `FIP RESULT: OK` | манифест без изменений | **PASS** |

Расхождения >1% объяснены в doc/report.md (раздел 4) и issues/question-01-solver-limitation.md.
