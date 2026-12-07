# question-02 / FIP bug: периодический шов phi в map_thermal.ring_interp
Файл FIP-1.0/scripts/map_thermal.py (и копия в scripts/): обёртка шва резала ось r
вместо phi: `A = np.concatenate([A, A[:1,:,:]], axis=1)` даёт (1,72,21) и не
конкатенируется с (25,72,21) по axis=1 -> падение, а не тихая ошибка.
Правильно: `A[:, :1, :]`. Тот же файл у студентов 1 и 2 -> общий issue на FIP.
Исправлено в рабочей копии scripts/map_thermal.py; FIP не изменён.
Регрессия: scripts/check_seam_regression.py (непрерывность на phi=0).
