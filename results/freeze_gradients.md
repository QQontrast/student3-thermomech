# Заморозка T (ТЗ 4.5), k = 1e-12 Вт/(м К)

span T > 0 подтверждает, что поле градиентное и тест не вырожден.

| Кейс | Результат | Статус |
|---|---|---|
| cases/01_bending | `max abs(T1-T0) = 0.000e+00 K; span T = 96.88 K` | **PASS** |
| cases/01_bending_cnYes | `max abs(T1-T0) = 0.000e+00 K; span T = 93.75 K` | **PASS** |
| cases/01_bending_ps | `max abs(T1-T0) = 0.000e+00 K; span T = 93.75 K` | **PASS** |
| cases/02_ring_gradient | `max abs(T1-T0) = 0.000e+00 K; span T = 95.5 K` | **PASS** |
| cases/02_ring_gradient_psno | `max abs(T1-T0) = 0.000e+00 K; span T = 95.5 K` | **PASS** |
| cases/02_ring_gradient_psyes | `max abs(T1-T0) = 0.000e+00 K; span T = 95.5 K` | **PASS** |
| cases/03_ring_free | `max abs(T1-T0) = 0.000e+00 K; span T = 0 K` | **PASS** |

