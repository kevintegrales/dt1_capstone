# Fase 3: variantes del MPC y del mundo de prueba

Generado por `archivo/scripts/fase3.py`. Resultados **simulados** en el mundo de Deichmann (6 pacientes, 5 tipos de día), días de **ajuste**. Cada estrategia vive los mismos días; la diferencia de tiempo en rango es pareada y su intervalo remuestrea pacientes completos. ★ es la mejor calculadora del bloque: la de más tiempo en rango entre las que cumplen bajo 70 ≤ 4 % y bajo 54 ≤ 1 % en esos mismos días.

Metas: «sí» si además el peor paciente queda bajo 4 %; «promedio» si solo el promedio cumple. Carga realista: ≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día en promedio.

## Mundo de prueba de siempre (τs = 10 min, ruido × 1,25)

300 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 66.8 % | 3.1 % (5.7) | 0.38 % | 30.0 % | 3.9 | 0.3 | 3.7 | -3.8 [-12.6; +2.5] | promedio | no |
| Reglas 500/1500 | 66.9 % | 3.2 % (5.8) | 0.40 % | 29.9 % | 3.9 | 0.3 | 3.7 | -3.7 [-12.2; +2.4] | promedio | no |
| Calculadora calibrada + stock | 72.1 % | 4.7 % (7.0) | 0.55 % | 23.2 % | 5.3 | 0.1 | 3.4 | +1.5 [+0.3; +2.7] | no | no |
| Calculadora inteligente ★ | 70.6 % | 3.5 % (4.7) | 0.38 % | 25.9 % | 2.4 | 0.3 | 3.3 | — | promedio | no |
| MPC mejor | 67.2 % | 1.0 % (1.4) | 0.02 % | 31.8 % | 1.6 | 2.0 | 4.4 | -3.4 [-6.2; -0.3] | sí | sí |

## Sensor con retardo de 5 min · noche tranquila

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 67.9 % | 3.3 % (6.6) | 0.28 % | 28.8 % | 3.7 | 0.4 | 3.3 | -3.5 [-12.5; +2.9] | promedio | no |
| Reglas 500/1500 | 68.1 % | 3.2 % (6.2) | 0.30 % | 28.7 % | 3.7 | 0.4 | 3.3 | -3.3 [-11.9; +2.5] | promedio | no |
| Calculadora calibrada + stock | 73.4 % | 4.7 % (6.9) | 0.54 % | 21.9 % | 5.3 | 0.1 | 3.1 | +2.0 [+0.5; +3.3] | no | no |
| Calculadora inteligente ★ | 71.4 % | 3.6 % (5.1) | 0.36 % | 25.0 % | 2.4 | 0.3 | 3.1 | — | promedio | no |
| MPC mejor | 67.1 % | 0.8 % (1.1) | 0.02 % | 32.1 % | 1.5 | 2.0 | 3.8 | -4.3 [-6.8; -1.4] | sí | sí |

## Sensor con retardo de 15 min · noche tranquila

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 64.9 % | 4.2 % (6.2) | 0.68 % | 31.0 % | 4.1 | 0.3 | 3.5 | -0.6 [-1.7; +0.1] | no | no |
| Reglas 500/1500 ★ | 65.5 % | 4.1 % (6.4) | 0.73 % | 30.4 % | 4.1 | 0.3 | 3.5 | — | no | no |
| Calculadora calibrada + stock | 70.5 % | 6.0 % (8.0) | 1.09 % | 23.6 % | 5.5 | 0.1 | 3.2 | +5.0 [+0.2; +12.5] | no | no |
| Calculadora inteligente | 70.0 % | 4.6 % (7.0) | 0.69 % | 25.4 % | 2.4 | 0.3 | 3.2 | +4.5 [-0.8; +12.0] | no | no |
| MPC mejor | 66.8 % | 1.9 % (3.0) | 0.11 % | 31.3 % | 1.6 | 2.0 | 3.7 | +1.3 [-3.6; +7.4] | sí | sí |

## Sensor con retardo de 20 min

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 ★ | 64.2 % | 4.9 % (7.7) | 0.90 % | 31.0 % | 4.3 | 0.2 | 3.9 | — | no | no |
| Reglas 500/1500 | 64.3 % | 4.9 % (7.9) | 0.89 % | 30.8 % | 4.3 | 0.2 | 3.9 | +0.1 [-0.2; +0.4] | no | no |
| Calculadora calibrada + stock | 69.0 % | 6.9 % (9.0) | 1.36 % | 24.0 % | 5.6 | 0.2 | 3.5 | +4.8 [+0.4; +11.6] | no | no |
| Calculadora inteligente | 68.8 % | 5.2 % (8.6) | 1.00 % | 26.0 % | 2.5 | 0.3 | 3.3 | +4.6 [-0.4; +12.2] | no | no |
| MPC mejor | 66.3 % | 2.6 % (3.5) | 0.27 % | 31.1 % | 1.9 | 2.0 | 4.5 | +2.1 [-2.9; +8.8] | sí | sí |

## Sensor con menos ruido (× 0,75) · noche tranquila

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 ★ | 68.8 % | 3.4 % (6.4) | 0.37 % | 27.8 % | 3.1 | 0.3 | 3.3 | — | promedio | no |
| Reglas 500/1500 | 68.6 % | 3.4 % (5.9) | 0.35 % | 28.0 % | 3.1 | 0.3 | 3.3 | -0.2 [-0.6; +0.3] | promedio | no |
| Calculadora calibrada + stock | 74.1 % | 4.9 % (6.8) | 0.52 % | 21.0 % | 4.5 | 0.2 | 3.1 | +5.3 [+0.3; +13.3] | no | no |
| Calculadora inteligente | 72.8 % | 5.0 % (6.5) | 0.64 % | 22.2 % | 2.4 | 0.4 | 3.0 | +4.0 [-2.3; +13.1] | no | no |
| MPC mejor | 69.7 % | 1.2 % (1.5) | 0.02 % | 29.1 % | 1.2 | 2.0 | 3.4 | +0.9 [-5.9; +9.3] | sí | sí |

## Sensor con más ruido (× 1,75)

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 ★ | 64.8 % | 3.9 % (6.0) | 0.68 % | 31.3 % | 4.8 | 0.3 | 4.1 | — | promedio | no |
| Reglas 500/1500 | 65.1 % | 4.1 % (6.2) | 0.63 % | 30.8 % | 4.9 | 0.3 | 4.1 | +0.3 [-0.3; +1.0] | no | no |
| Calculadora calibrada + stock | 69.7 % | 5.6 % (7.9) | 1.14 % | 24.7 % | 6.5 | 0.1 | 3.8 | +5.0 [-0.1; +12.3] | no | no |
| Calculadora inteligente | 68.2 % | 4.1 % (6.9) | 0.72 % | 27.7 % | 2.8 | 0.3 | 3.5 | +3.4 [-2.4; +11.7] | no | no |
| MPC mejor | 64.8 % | 1.4 % (2.1) | 0.08 % | 33.8 % | 2.1 | 2.0 | 4.7 | +0.0 [-4.7; +5.5] | sí | no |

## Sensor con retardo de 20 min y ruido × 1,75

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 62.6 % | 5.2 % (8.4) | 1.00 % | 32.3 % | 5.1 | 0.2 | 4.2 | -4.2 [-11.6; +1.2] | no | no |
| Reglas 500/1500 | 62.5 % | 5.3 % (8.2) | 1.01 % | 32.1 % | 5.1 | 0.2 | 4.2 | -4.2 [-11.0; +1.1] | no | no |
| Calculadora calibrada + stock | 67.4 % | 6.9 % (9.0) | 1.65 % | 25.7 % | 6.5 | 0.1 | 3.8 | +0.6 [-0.7; +2.5] | no | no |
| Calculadora inteligente ★ | 66.8 % | 4.7 % (7.6) | 0.94 % | 28.5 % | 2.9 | 0.2 | 3.6 | — | no | no |
| MPC mejor | 63.8 % | 2.4 % (3.1) | 0.32 % | 33.7 % | 2.2 | 2.0 | 4.9 | -3.0 [-6.6; +1.1] | sí | no |

## Tipos de rescate

2 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 69.7 % | 0.0 % (0.0) | 0.00 % | 30.3 % | 1.5 | 0.0 | 3.5 | -3.5 [-7.0; +0.0] | sí | sí |
| Reglas 500/1500 | 69.7 % | 0.0 % (0.0) | 0.00 % | 30.3 % | 1.5 | 0.0 | 3.5 | -3.5 [-7.0; +0.0] | sí | sí |
| Calculadora calibrada + stock ★ | 73.2 % | 0.0 % (0.0) | 0.00 % | 26.8 % | 2.0 | 0.0 | 3.5 | — | sí | sí |
| Calculadora inteligente | 71.6 % | 0.0 % (0.0) | 0.00 % | 28.4 % | 0.5 | 0.0 | 3.5 | -1.6 [-3.1; -0.1] | sí | sí |
| MPC mejor | 63.4 % | 0.0 % (0.0) | 0.00 % | 36.6 % | 2.0 | 2.0 | 5.5 | -9.9 [-11.2; -8.5] | sí | sí |
| Calculadora inteligente · rescate 10 g | 71.8 % | 0.0 % (0.0) | 0.00 % | 28.2 % | 0.5 | 0.0 | 3.5 | -1.4 [-4.6; +1.8] | sí | sí |
| MPC mejor · rescate 10 g | 65.1 % | 0.0 % (0.0) | 0.00 % | 34.9 % | 2.0 | 2.0 | 5.0 | -8.1 [-10.3; -5.8] | sí | sí |
| MPC mejor · rescate fijo 10 g | 71.2 % | 0.0 % (0.0) | 0.00 % | 28.8 % | 2.0 | 2.0 | 4.5 | -2.0 [-3.1; -0.8] | sí | sí |
| Calculadora inteligente · rescate 20 g | 63.2 % | 0.0 % (0.0) | 0.00 % | 36.8 % | 1.5 | 0.0 | 4.5 | -10.0 [-16.7; -3.3] | sí | sí |
| MPC mejor · rescate 20 g | 63.4 % | 0.0 % (0.0) | 0.00 % | 36.6 % | 2.0 | 2.0 | 5.5 | -9.9 [-11.2; -8.5] | sí | sí |
| MPC mejor · rescate fijo 20 g | 66.1 % | 0.0 % (0.0) | 0.00 % | 33.9 % | 2.0 | 2.0 | 5.0 | -7.1 [-12.8; -1.3] | sí | sí |
| Calculadora inteligente · rescate 0,3 g/kg | 72.5 % | 0.0 % (0.0) | 0.00 % | 27.5 % | 1.5 | 0.0 | 3.5 | -0.7 [-3.3; +1.8] | sí | sí |
| MPC mejor · rescate 0,3 g/kg | 62.5 % | 0.0 % (0.0) | 0.00 % | 37.5 % | 2.0 | 2.0 | 5.5 | -10.8 [-11.2; -10.3] | sí | sí |
| MPC mejor · rescate fijo 0,3 g/kg | 71.0 % | 0.0 % (0.0) | 0.00 % | 29.0 % | 2.0 | 2.0 | 5.0 | -2.2 [-3.1; -1.3] | sí | sí |
| Calculadora inteligente · rescate 15 g, 1 lectura | 71.9 % | 0.0 % (0.0) | 0.00 % | 28.1 % | 1.0 | 0.0 | 3.5 | -1.3 [-4.6; +2.0] | sí | sí |
| MPC mejor · rescate 15 g, 1 lectura | 67.8 % | 0.0 % (0.0) | 0.00 % | 32.2 % | 2.0 | 2.0 | 5.0 | -5.4 [-5.6; -5.2] | sí | sí |
| Calculadora inteligente · rescate 15 g, 2 lecturas | 72.7 % | 0.0 % (0.0) | 0.00 % | 27.3 % | 1.0 | 0.0 | 3.5 | -0.5 [-3.1; +2.2] | sí | sí |
| MPC mejor · rescate 15 g, 2 lecturas | 68.6 % | 0.0 % (0.0) | 0.00 % | 31.4 % | 2.0 | 2.0 | 4.5 | -4.6 [-8.0; -1.2] | sí | sí |
| MPC mejor · rescate fijo 15 g | 68.4 % | 0.0 % (0.0) | 0.00 % | 31.6 % | 2.0 | 2.0 | 4.5 | -4.8 [-8.5; -1.1] | sí | sí |

## Tipos de rescate · noche tranquila

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 66.5 % | 3.6 % (5.5) | 0.49 % | 29.9 % | 3.9 | 0.3 | 3.4 | -4.9 [-13.6; +1.5] | promedio | no |
| Reglas 500/1500 | 66.5 % | 3.7 % (5.7) | 0.49 % | 29.8 % | 3.9 | 0.3 | 3.4 | -4.9 [-13.3; +1.3] | promedio | no |
| Calculadora calibrada + stock | 72.2 % | 5.2 % (6.8) | 0.75 % | 22.7 % | 5.5 | 0.1 | 3.2 | +0.7 [-0.9; +2.2] | no | no |
| Calculadora inteligente | 70.8 % | 4.0 % (6.3) | 0.46 % | 25.2 % | 2.4 | 0.3 | 3.1 | -0.7 [-1.0; -0.3] | no | no |
| MPC mejor | 67.4 % | 1.2 % (1.6) | 0.02 % | 31.4 % | 1.6 | 2.0 | 3.6 | -4.0 [-6.8; -0.9] | sí | sí |
| Calculadora inteligente · rescate 10 g | 70.4 % | 4.2 % (6.7) | 0.52 % | 25.4 % | 2.5 | 0.3 | 3.1 | -1.0 [-2.6; +0.1] | no | no |
| MPC mejor · rescate 10 g | 67.2 % | 1.2 % (1.6) | 0.02 % | 31.6 % | 1.6 | 2.0 | 3.6 | -4.2 [-7.5; -0.9] | sí | sí |
| MPC mejor · rescate fijo 10 g | 70.5 % | 1.3 % (2.4) | 0.07 % | 28.2 % | 1.8 | 2.0 | 3.6 | -0.9 [-3.8; +2.0] | sí | sí |
| Calculadora inteligente · rescate 20 g | 67.3 % | 3.9 % (5.2) | 0.47 % | 28.8 % | 2.2 | 0.2 | 3.2 | -4.2 [-7.8; -1.4] | promedio | no |
| MPC mejor · rescate 20 g | 67.3 % | 1.2 % (1.7) | 0.02 % | 31.5 % | 1.6 | 2.0 | 3.6 | -4.1 [-7.3; -0.7] | sí | sí |
| MPC mejor · rescate fijo 20 g | 68.0 % | 1.2 % (1.9) | 0.03 % | 30.8 % | 1.7 | 2.0 | 3.6 | -3.5 [-6.6; -0.1] | sí | sí |
| Calculadora inteligente · rescate 0,3 g/kg | 70.5 % | 4.6 % (6.7) | 0.61 % | 24.9 % | 2.7 | 0.3 | 3.1 | -1.0 [-2.1; -0.1] | no | no |
| MPC mejor · rescate 0,3 g/kg | 67.5 % | 1.2 % (1.6) | 0.02 % | 31.3 % | 1.6 | 2.0 | 3.6 | -3.9 [-6.9; -0.7] | sí | sí |
| MPC mejor · rescate fijo 0,3 g/kg | 70.3 % | 1.3 % (2.4) | 0.07 % | 28.4 % | 1.7 | 2.0 | 3.6 | -1.1 [-3.6; +1.2] | sí | sí |
| Calculadora inteligente · rescate 15 g, 1 lectura ★ | 71.4 % | 2.8 % (4.2) | 0.29 % | 25.8 % | 2.9 | 0.3 | 3.1 | — | promedio | no |
| MPC mejor · rescate 15 g, 1 lectura | 70.0 % | 1.3 % (2.0) | 0.01 % | 28.7 % | 2.1 | 2.0 | 3.6 | -1.4 [-4.0; +1.1] | sí | no |
| Calculadora inteligente · rescate 15 g, 2 lecturas | 70.6 % | 3.3 % (5.3) | 0.41 % | 26.2 % | 2.5 | 0.3 | 3.1 | -0.9 [-1.7; -0.1] | promedio | no |
| MPC mejor · rescate 15 g, 2 lecturas | 68.0 % | 1.2 % (1.5) | 0.02 % | 30.9 % | 1.7 | 2.0 | 3.6 | -3.5 [-6.2; -0.4] | sí | sí |
| MPC mejor · rescate fijo 15 g | 69.5 % | 1.2 % (1.8) | 0.04 % | 29.3 % | 1.7 | 2.0 | 3.6 | -2.0 [-4.3; +0.6] | sí | sí |

## Rescate de cantidad fija con límite de 6 % · noche tranquila

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 ★ | 66.5 % | 3.6 % (5.5) | 0.49 % | 29.9 % | 3.9 | 0.3 | 3.4 | — | promedio | no |
| Reglas 500/1500 | 66.5 % | 3.7 % (5.7) | 0.49 % | 29.8 % | 3.9 | 0.3 | 3.4 | -0.0 [-0.4; +0.4] | promedio | no |
| Calculadora calibrada + stock | 72.2 % | 5.2 % (6.8) | 0.75 % | 22.7 % | 5.5 | 0.1 | 3.2 | +5.6 [+0.2; +13.7] | no | no |
| Calculadora inteligente | 70.8 % | 4.0 % (6.3) | 0.46 % | 25.2 % | 2.4 | 0.3 | 3.1 | +4.3 [-2.4; +12.9] | no | no |
| MPC mejor | 67.4 % | 1.2 % (1.6) | 0.02 % | 31.4 % | 1.6 | 2.0 | 3.6 | +0.9 [-5.4; +8.6] | sí | sí |
| MPC mejor · rescate fijo 10 g | 70.5 % | 1.3 % (2.4) | 0.07 % | 28.2 % | 1.8 | 2.0 | 3.6 | +4.0 [-2.5; +11.6] | sí | sí |
| MPC mejor · rescate fijo 15 g | 69.5 % | 1.2 % (1.8) | 0.04 % | 29.3 % | 1.7 | 2.0 | 3.6 | +3.0 [-3.2; +11.5] | sí | sí |
| MPC mejor · TBR ≤ 6 % por decisión | 69.0 % | 1.5 % (2.2) | 0.05 % | 29.5 % | 1.8 | 2.0 | 3.6 | +2.5 [-3.1; +9.6] | sí | sí |
| MPC mejor · TBR ≤ 6 % y rescate fijo 10 g | 71.8 % | 1.7 % (2.5) | 0.10 % | 26.5 % | 2.1 | 2.0 | 3.6 | +5.3 [-1.7; +13.2] | sí | no |
| MPC mejor · TBR ≤ 6 % y rescate fijo 15 g | 70.8 % | 1.7 % (2.8) | 0.09 % | 27.5 % | 2.0 | 2.0 | 3.5 | +4.3 [-1.7; +12.6] | sí | sí |

## El MPC sabe que la hora de dormir es su última decisión · noche tranquila

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 ★ | 66.5 % | 3.6 % (5.5) | 0.49 % | 29.9 % | 3.9 | 0.3 | 3.4 | — | promedio | no |
| Reglas 500/1500 | 66.5 % | 3.7 % (5.7) | 0.49 % | 29.8 % | 3.9 | 0.3 | 3.4 | -0.0 [-0.4; +0.4] | promedio | no |
| Calculadora calibrada + stock | 72.2 % | 5.2 % (6.8) | 0.75 % | 22.7 % | 5.5 | 0.1 | 3.2 | +5.6 [+0.2; +13.7] | no | no |
| Calculadora inteligente | 70.8 % | 4.0 % (6.3) | 0.46 % | 25.2 % | 2.4 | 0.3 | 3.1 | +4.3 [-2.4; +12.9] | no | no |
| MPC final | 69.5 % | 1.2 % (1.8) | 0.04 % | 29.3 % | 1.7 | 2.0 | 3.6 | +3.0 [-3.2; +11.5] | sí | sí |
| MPC final · última decisión con escudo suelto | 69.5 % | 1.2 % (1.8) | 0.04 % | 29.3 % | 1.7 | 2.0 | 3.6 | +3.0 [-3.2; +11.5] | sí | sí |
| MPC final · ≤ 0,3 rescates nocturnos esperados | 69.5 % | 1.2 % (1.8) | 0.04 % | 29.3 % | 1.7 | 2.0 | 3.6 | +3.0 [-3.2; +11.7] | sí | sí |
| MPC final · ≤ 0,1 rescates nocturnos esperados | 69.5 % | 1.2 % (1.8) | 0.04 % | 29.3 % | 1.7 | 2.0 | 3.5 | +3.0 [-3.2; +11.6] | sí | sí |
| MPC final · escudo suelto y ≤ 0,3 rescates nocturnos | 69.5 % | 1.2 % (1.8) | 0.04 % | 29.3 % | 1.7 | 2.0 | 3.6 | +3.0 [-3.2; +11.7] | sí | sí |

| Estrategia | Rescates nocturnos/día | Días con algún rescate nocturno |
|---|---|---|
| Reglas 500/1800 | 1.18 | 61 % |
| Reglas 500/1500 | 1.14 | 60 % |
| Calculadora calibrada + stock | 1.90 | 91 % |
| Calculadora inteligente | 0.74 | 58 % |
| MPC final | 0.66 | 56 % |
| MPC final · última decisión con escudo suelto | 0.66 | 56 % |
| MPC final · ≤ 0,3 rescates nocturnos esperados | 0.64 | 54 % |
| MPC final · ≤ 0,1 rescates nocturnos esperados | 0.62 | 52 % |
| MPC final · escudo suelto y ≤ 0,3 rescates nocturnos | 0.64 | 54 % |

## Cuántas veces se despierta la persona, con y sin planificación nocturna · noche tranquila

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente ★ | 70.8 % | 4.0 % (6.3) | 0.46 % | 25.2 % | 2.4 | 0.3 | 3.1 | — | no | no |
| MPC final | 69.5 % | 1.2 % (1.8) | 0.04 % | 29.3 % | 1.7 | 2.0 | 3.6 | -1.3 [-3.5; +1.2] | sí | sí |
| MPC final · última decisión con escudo suelto | 69.5 % | 1.2 % (1.8) | 0.04 % | 29.3 % | 1.7 | 2.0 | 3.6 | -1.3 [-3.5; +1.2] | sí | sí |
| MPC final · ≤ 0,3 rescates nocturnos esperados | 69.5 % | 1.2 % (1.8) | 0.04 % | 29.3 % | 1.7 | 2.0 | 3.6 | -1.3 [-3.5; +1.2] | sí | sí |
| MPC final · ≤ 0,1 rescates nocturnos esperados | 69.5 % | 1.2 % (1.8) | 0.04 % | 29.3 % | 1.7 | 2.0 | 3.5 | -1.3 [-3.5; +1.2] | sí | sí |
| MPC final · escudo suelto y ≤ 0,3 rescates nocturnos | 69.5 % | 1.2 % (1.8) | 0.04 % | 29.3 % | 1.7 | 2.0 | 3.6 | -1.3 [-3.5; +1.2] | sí | sí |

| Estrategia | Rescates nocturnos/día | Días con algún rescate nocturno |
|---|---|---|
| Calculadora inteligente | 0.74 | 58 % |
| MPC final | 0.66 | 56 % |
| MPC final · última decisión con escudo suelto | 0.66 | 56 % |
| MPC final · ≤ 0,3 rescates nocturnos esperados | 0.64 | 54 % |
| MPC final · ≤ 0,1 rescates nocturnos esperados | 0.62 | 52 % |
| MPC final · escudo suelto y ≤ 0,3 rescates nocturnos | 0.64 | 54 % |

Noche (22:30 a 6:00). Despertar: cualquier alarma, termine o no en rescate. «Decisión distinta»: noches en que la decisión de la hora de dormir (bolo o colación) difiere de la del MPC final el mismo día.

| Estrategia | Despertares/noche | Noches con algún despertar | Δ despertares vs MPC final [IC 95 %] | Rescates nocturnos/noche | Decisión distinta | Bolo al dormir (U) | Colación al dormir (g) | Bajo 70 de noche | Glucosa mínima de noche |
|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente | 0.74 | 58 % | +0.08 [-0.04; +0.20] | 0.74 | — | 0.00 | 4.4 | 2.8 % | 80 |
| MPC final | 0.67 | 56 % | — | 0.66 | — | 0.17 | 0.0 | 1.0 % | 87 |
| MPC final · última decisión con escudo suelto | 0.67 | 56 % | +0.00 [+0.00; +0.00] | 0.66 | 0 % | 0.17 | 0.0 | 1.0 % | 87 |
| MPC final · ≤ 0,3 rescates nocturnos esperados | 0.66 | 54 % | -0.01 [-0.03; +0.00] | 0.64 | 4 % | 0.12 | 0.0 | 0.8 % | 87 |
| MPC final · ≤ 0,1 rescates nocturnos esperados | 0.63 | 52 % | -0.03 [-0.08; +0.00] | 0.62 | 7 % | 0.07 | 0.0 | 0.8 % | 88 |
| MPC final · escudo suelto y ≤ 0,3 rescates nocturnos | 0.66 | 54 % | -0.01 [-0.03; +0.00] | 0.64 | 4 % | 0.12 | 0.0 | 0.8 % | 87 |

## Tope de rescates al día

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 66.8 % | 3.6 % (5.5) | 0.49 % | 29.6 % | 4.0 | 0.3 | 3.7 | -2.0 [-9.8; +2.7] | promedio | no |
| Reglas 500/1500 | 66.7 % | 3.8 % (5.7) | 0.49 % | 29.6 % | 4.0 | 0.3 | 3.8 | -2.1 [-9.6; +2.5] | promedio | no |
| Calculadora calibrada + stock | 72.3 % | 5.2 % (6.8) | 0.75 % | 22.5 % | 5.5 | 0.1 | 3.4 | +3.5 [+2.1; +5.3] | no | no |
| Calculadora inteligente | 70.8 % | 4.0 % (6.3) | 0.46 % | 25.2 % | 2.4 | 0.3 | 3.3 | +2.0 [-0.1; +5.2] | no | no |
| MPC mejor | 67.5 % | 1.2 % (1.6) | 0.02 % | 31.3 % | 1.7 | 2.0 | 4.2 | -1.3 [-4.3; +1.9] | sí | sí |
| Calculadora inteligente · ≤ 0 rescates | 67.1 % | 2.7 % (4.1) | 0.35 % | 30.3 % | 1.8 | 0.3 | 3.5 | -1.6 [-3.8; -0.1] | promedio | sí |
| Calculadora inteligente · ≤ 1 rescates ★ | 68.7 % | 2.7 % (4.1) | 0.35 % | 28.6 % | 1.9 | 0.3 | 3.5 | — | promedio | sí |
| Calculadora inteligente · ≤ 3 rescates | 71.3 % | 4.9 % (6.6) | 0.62 % | 23.8 % | 2.8 | 0.4 | 3.3 | +2.6 [+0.5; +5.7] | no | no |
| MPC mejor · ≤ 0 rescates | 66.8 % | 1.0 % (1.6) | 0.05 % | 32.3 % | 1.5 | 2.0 | 4.1 | -2.0 [-5.1; +1.3] | sí | sí |
| MPC mejor · ≤ 1 rescates | 67.6 % | 1.1 % (1.7) | 0.01 % | 31.3 % | 1.7 | 2.0 | 4.2 | -1.1 [-4.3; +2.1] | sí | sí |
| MPC mejor · ≤ 2 rescates | 67.6 % | 1.2 % (1.6) | 0.02 % | 31.2 % | 1.7 | 2.0 | 4.2 | -1.2 [-4.3; +2.1] | sí | sí |
| MPC mejor · ≤ 3 rescates | 67.6 % | 1.3 % (1.6) | 0.02 % | 31.0 % | 1.7 | 2.0 | 4.3 | -1.1 [-4.1; +2.1] | sí | sí |

## Ventana de futuro del MPC

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 ★ | 66.8 % | 3.6 % (5.5) | 0.49 % | 29.6 % | 4.0 | 0.3 | 3.7 | — | promedio | no |
| Reglas 500/1500 | 66.7 % | 3.8 % (5.7) | 0.49 % | 29.6 % | 4.0 | 0.3 | 3.8 | -0.1 [-0.6; +0.4] | promedio | no |
| Calculadora calibrada + stock | 72.3 % | 5.2 % (6.8) | 0.75 % | 22.5 % | 5.5 | 0.1 | 3.4 | +5.5 [+0.3; +13.5] | no | no |
| Calculadora inteligente | 70.8 % | 4.0 % (6.3) | 0.46 % | 25.2 % | 2.4 | 0.3 | 3.3 | +4.0 [-2.4; +12.6] | no | no |
| MPC mejor | 67.5 % | 1.2 % (1.6) | 0.02 % | 31.3 % | 1.7 | 2.0 | 4.2 | +0.7 [-5.3; +8.0] | sí | sí |
| MPC mejor · horizonte 3 h | 68.1 % | 3.0 % (4.5) | 0.27 % | 29.0 % | 2.6 | 2.0 | 4.2 | +1.3 [-4.3; +8.1] | promedio | no |
| MPC mejor · horizonte 4 h | 68.2 % | 1.7 % (3.0) | 0.09 % | 30.1 % | 1.9 | 2.0 | 4.0 | +1.5 [-4.4; +8.5] | sí | sí |
| MPC mejor · horizonte 7 h | 67.2 % | 1.3 % (1.6) | 0.02 % | 31.5 % | 1.7 | 2.0 | 4.2 | +0.5 [-5.3; +7.5] | sí | sí |
| MPC mejor · horizonte 3 h + cola | 62.3 % | 0.9 % (1.4) | 0.02 % | 36.8 % | 1.3 | 2.0 | 3.8 | -4.4 [-10.2; +3.1] | sí | sí |

## Comidas anticipadas, comidas de siempre

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 ★ | 66.8 % | 3.6 % (5.5) | 0.49 % | 29.6 % | 4.0 | 0.3 | 3.7 | — | promedio | no |
| Reglas 500/1500 | 66.7 % | 3.8 % (5.7) | 0.49 % | 29.6 % | 4.0 | 0.3 | 3.8 | -0.1 [-0.6; +0.4] | promedio | no |
| Calculadora calibrada + stock | 72.3 % | 5.2 % (6.8) | 0.75 % | 22.5 % | 5.5 | 0.1 | 3.4 | +5.5 [+0.3; +13.5] | no | no |
| Calculadora inteligente | 70.8 % | 4.0 % (6.3) | 0.46 % | 25.2 % | 2.4 | 0.3 | 3.3 | +4.0 [-2.4; +12.6] | no | no |
| MPC mejor | 67.5 % | 1.2 % (1.6) | 0.02 % | 31.3 % | 1.7 | 2.0 | 4.2 | +0.7 [-5.3; +8.0] | sí | sí |
| MPC mejor · comidas anticipadas | 66.9 % | 1.6 % (1.9) | 0.03 % | 31.4 % | 1.8 | 2.0 | 4.4 | +0.2 [-5.1; +6.7] | sí | sí |

## Versiones menos conservadoras del MPC

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 ★ | 66.8 % | 3.6 % (5.5) | 0.49 % | 29.6 % | 4.0 | 0.3 | 3.7 | — | promedio | no |
| Reglas 500/1500 | 66.7 % | 3.8 % (5.7) | 0.49 % | 29.6 % | 4.0 | 0.3 | 3.8 | -0.1 [-0.6; +0.4] | promedio | no |
| Calculadora calibrada + stock | 72.3 % | 5.2 % (6.8) | 0.75 % | 22.5 % | 5.5 | 0.1 | 3.4 | +5.5 [+0.3; +13.5] | no | no |
| Calculadora inteligente | 70.8 % | 4.0 % (6.3) | 0.46 % | 25.2 % | 2.4 | 0.3 | 3.3 | +4.0 [-2.4; +12.6] | no | no |
| MPC mejor | 67.5 % | 1.2 % (1.6) | 0.02 % | 31.3 % | 1.7 | 2.0 | 4.2 | +0.7 [-5.3; +8.0] | sí | sí |
| MPC mejor · TBR ≤ 6 % por decisión | 69.2 % | 1.5 % (2.2) | 0.05 % | 29.2 % | 1.9 | 2.0 | 4.2 | +2.5 [-3.1; +9.8] | sí | sí |
| MPC mejor · TBR ≤ 8 % por decisión | 70.4 % | 1.9 % (2.3) | 0.04 % | 27.7 % | 2.1 | 2.0 | 4.2 | +3.6 [-2.0; +10.6] | sí | no |
| MPC mejor · confianza 80 % | 67.8 % | 1.2 % (1.5) | 0.03 % | 31.0 % | 1.7 | 2.0 | 4.2 | +1.0 [-5.0; +8.4] | sí | sí |
| MPC mejor · escudo suelto | 67.9 % | 1.2 % (1.4) | 0.02 % | 31.0 % | 1.6 | 2.0 | 4.7 | +1.1 [-5.4; +9.2] | sí | sí |
| MPC mejor · TBR ≤ 6 %, confianza 80 % y escudo suelto | 70.0 % | 1.5 % (2.9) | 0.05 % | 28.4 % | 1.9 | 2.0 | 4.8 | +3.3 [-2.5; +10.9] | sí | sí |
| MPC R1 realista | 68.8 % | 2.2 % (3.0) | 0.10 % | 28.9 % | 2.2 | 3.0 | 4.4 | +2.1 [-3.6; +9.8] | sí | no |
| MPC mejor · TBR ≤ 7 % por decisión | 69.9 % | 1.7 % (2.2) | 0.04 % | 28.4 % | 2.0 | 2.0 | 4.1 | +3.1 [-2.8; +10.6] | sí | no |
| MPC mejor · TBR ≤ 10 % por decisión | 70.3 % | 2.1 % (2.5) | 0.05 % | 27.7 % | 2.1 | 2.0 | 4.2 | +3.5 [-1.8; +10.1] | sí | no |
| MPC mejor · TBR ≤ 8 % y escudo suelto | 70.3 % | 2.1 % (2.6) | 0.05 % | 27.6 % | 2.1 | 2.0 | 4.8 | +3.6 [-2.1; +11.1] | sí | no |
| MPC mejor · TBR ≤ 6 % y horizonte 4 h | 70.0 % | 2.2 % (3.6) | 0.11 % | 27.8 % | 2.2 | 2.0 | 4.2 | +3.2 [-2.1; +10.1] | sí | no |
| MPC mejor · TBR ≤ 7 % y escudo suelto | 70.0 % | 1.8 % (2.3) | 0.07 % | 28.2 % | 2.1 | 2.0 | 4.7 | +3.3 [-2.6; +11.2] | sí | no |

## Sin revisiones mientras la persona duerme

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 ★ | 66.8 % | 3.6 % (5.5) | 0.49 % | 29.6 % | 4.0 | 0.3 | 3.7 | — | promedio | no |
| Reglas 500/1500 | 66.7 % | 3.8 % (5.7) | 0.49 % | 29.6 % | 4.0 | 0.3 | 3.8 | -0.1 [-0.6; +0.4] | promedio | no |
| Calculadora calibrada + stock | 72.3 % | 5.2 % (6.8) | 0.75 % | 22.5 % | 5.5 | 0.1 | 3.4 | +5.5 [+0.3; +13.5] | no | no |
| Calculadora inteligente | 70.8 % | 4.0 % (6.3) | 0.46 % | 25.2 % | 2.4 | 0.3 | 3.3 | +4.0 [-2.4; +12.6] | no | no |
| MPC mejor | 67.5 % | 1.2 % (1.6) | 0.02 % | 31.3 % | 1.7 | 2.0 | 4.2 | +0.7 [-5.3; +8.0] | sí | sí |
| MPC mejor · TBR ≤ 6 % por decisión | 69.2 % | 1.5 % (2.2) | 0.05 % | 29.2 % | 1.9 | 2.0 | 4.2 | +2.5 [-3.1; +9.8] | sí | sí |
| Calculadora inteligente · noche tranquila | 70.8 % | 4.0 % (6.3) | 0.46 % | 25.2 % | 2.4 | 0.3 | 3.1 | +4.0 [-2.4; +12.6] | no | no |
| MPC mejor · noche tranquila | 67.4 % | 1.2 % (1.6) | 0.02 % | 31.4 % | 1.6 | 2.0 | 3.6 | +0.7 [-5.4; +8.2] | sí | sí |
| MPC mejor · TBR ≤ 6 % por decisión · noche tranquila | 69.0 % | 1.5 % (2.2) | 0.05 % | 29.5 % | 1.8 | 2.0 | 3.6 | +2.2 [-3.1; +9.3] | sí | sí |

## Comidas anticipadas, comidas corridas (±40 min) u omitidas (12 %)

90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 70.9 % | 3.1 % (5.6) | 0.43 % | 25.9 % | 3.6 | 0.4 | 3.3 | -2.3 [-9.2; +2.4] | promedio | no |
| Reglas 500/1500 | 70.7 % | 3.2 % (5.3) | 0.45 % | 26.1 % | 3.7 | 0.4 | 3.4 | -2.5 [-9.2; +2.1] | promedio | no |
| Calculadora calibrada + stock | 75.0 % | 4.4 % (5.7) | 0.61 % | 20.6 % | 5.1 | 0.3 | 3.1 | +1.8 [+0.6; +2.8] | no | no |
| Calculadora inteligente ★ | 73.2 % | 3.6 % (5.4) | 0.42 % | 23.2 % | 2.3 | 0.6 | 2.9 | — | promedio | no |
| MPC mejor | 69.8 % | 1.6 % (2.5) | 0.00 % | 28.6 % | 1.6 | 2.0 | 4.1 | -3.4 [-6.0; -0.5] | sí | sí |
| MPC mejor · comidas anticipadas | 68.4 % | 1.2 % (1.8) | 0.00 % | 30.3 % | 1.7 | 2.0 | 4.1 | -4.8 [-6.9; -2.0] | sí | sí |
