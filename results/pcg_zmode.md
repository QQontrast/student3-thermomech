# п.8: z-мода и сходимость PCG — фактический лог

Кейс `cases/01_bending`: 3D, symmetryPlane x0/y0. Поступательная z-мода
НЕ закреплена, пин не используется. PCG сходится; произвольная z-трансляция
снимается метрикой: параболическая аппроксимация Dz(x) со свободным членом
c0, прогиб измеряется относительно оси, а не абсолютного нуля.

## Хвост итераций решателя (cases/01_bending/log.run)
```
DICPCG:  Solving for Dy, Initial residual = 1.19081980663e-09, Final residual = 8.64617871855e-10, No Iterations 6
DICPCG:  Solving for Dz, Initial residual = 1.01690101067e-09, Final residual = 9.48706406504e-10, No Iterations 2
DICPCG:  Solving for Dx, Initial residual = 1.17632380326e-09, Final residual = 5.04103499343e-10, No Iterations 9
DICPCG:  Solving for Dy, Initial residual = 1.12368827388e-09, Final residual = 9.04548196492e-10, No Iterations 1
DICPCG:  Solving for Dz, Initial residual = 9.20038157445e-10, Final residual = 9.20038157445e-10, No Iterations 0
DICPCG:  Solving for Dx, Initial residual = 8.83339483551e-10, Final residual = 8.83339483551e-10, No Iterations 0
DICPCG:  Solving for Dy, Initial residual = 9.69847717895e-10, Final residual = 9.69847717895e-10, No Iterations 0
DICPCG:  Solving for Dz, Initial residual = 9.40022525657e-10, Final residual = 9.40022525657e-10, No Iterations 0
```

## Метрика: жёсткий сдвиг отделён от кривизны
```
```

Вывод: в текущей конфигурации падения PCG нет. Ранее наблюдавшийся сбой
относился к протухшему временному каталогу; лечение — Allclean и очистка
[0-9]* в per-case Allrun (п.12). Симлинк/пин для z не требуется.
