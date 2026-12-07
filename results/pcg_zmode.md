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
case cases/01_bending  time 1  cells 64000
Dz: min -0.247704 mm  max 0.126778 mm  max|Dz| 0.247704 mm
mid-plane cells 800, x in [0.0005, 0.0995] m
offset c0 = 0.123604 mm (жёсткая z-трансляция, в прогиб НЕ входит)
slope c1 = -9.547901e-08  curvature c2 = -3.723952e-02 1/m
kappa = 2*c2 = -0.074479 1/m   R^2 = 0.999999
delta_tip (3-param) = 0.3724 mm
delta_tip (2-param, как в check_verif) = 0.3724 mm
profile Dz(x) - c0, mm:
  x=0.0005  Dz-c0=+0.000093  fit-c0=-0.000009
  x=0.0205  Dz-c0=-0.015548  fit-c0=-0.015652
  x=0.0405  Dz-c0=-0.060982  fit-c0=-0.061086
  x=0.0595  Dz-c0=-0.131739  fit-c0=-0.131843
  x=0.0795  Dz-c0=-0.235269  fit-c0=-0.235371
  x=0.0995  Dz-c0=-0.368572  fit-c0=-0.368690
```

Вывод: в текущей конфигурации падения PCG нет. Ранее наблюдавшийся сбой
относился к протухшему временному каталогу; лечение — Allclean и очистка
[0-9]* в per-case Allrun (п.12). Симлинк/пин для z не требуется.
