# Expansión del oráculo: MPC actual y fronteras

Generado por `scripts/control_mpc/oraculo_expansion.py`. Resultados **simulados** en el mundo de prueba (6 pacientes × 5 tipos de día × 3 días = 90 días, semillas de evaluación). Diferencias pareadas con IC del 95 % remuestreando pacientes.

## 1. Oráculo con el MPC actual

| Estrategia | TIR | Bajo 70 | Bajo 54 | Sobre 180 | Rescates/día | Δ TIR vs O0 [IC 95 %] |
|---|---|---|---|---|---|---|
| Calculadora en el gemelo (calc-O0) | 72,6 | 4,6 | 0,72 | 22,8 | 5,0 | 3,1 [1,3; 5,2] |
| Calculadora en el paciente real (calc-O1) | 72,7 | 4,3 | 0,72 | 23,1 | 4,5 | 3,2 [1,9; 4,8] |
| MPC final-O0 | 69,4 | 1,7 | 0,03 | 28,8 | 1,6 | — |
| MPC final-O1 | 70,9 | 1,0 | 0,01 | 28,1 | 1,5 | 1,5 [0,3; 2,9] |
| MPC final-O2 | 72,9 | 0,8 | 0,01 | 26,3 | 1,6 | 3,5 [2,0; 4,6] |
| MPC final-O3 | 74,0 | 1,8 | 0,10 | 24,2 | 2,0 | 4,6 [3,4; 5,7] |

Δ TIR contra la calculadora en el gemelo: MPC final-O0: -3,1 [-5,2; -1,3]; MPC final-O1: -1,7 [-3,2; -0,2]; MPC final-O2: 0,3 [-1,7; 2,3]; MPC final-O3: 1,4 [-0,2; 2,9]

### Mismos 30 días que el oráculo original

| Nivel | MPC de M26 (original): TIR / bajo 70 | MPC final: TIR / bajo 70 |
|---|---|---|
| O0 | 72,1 / 0,7 | 69,9 / 1,9 |
| O1 | 71,9 / 0,4 | 71,0 / 1,4 |
| O2 | 73,5 / 0,8 | 72,1 / 0,8 |
| O3 | 73,7 / 0,5 | 73,6 / 1,8 |

Control: calc-O0 original 72,8 % y aquí 72,8 % de TIR en esos 30 días (deben coincidir: mismas semillas y calculadora).

## 2. Fronteras TIR – tiempo bajo 70

| Curva | Parámetro | TIR | Bajo 70 | Bajo 54 | Rescates/día |
|---|---|---|---|---|---|
| MPC final · gemelo (O0) | TBR ≤ 2 % | 66,7 | 1,0 | 0,02 | 1,4 |
| MPC final · gemelo (O0) | TBR ≤ 4 % | 69,4 | 1,7 | 0,03 | 1,6 |
| MPC final · gemelo (O0) | TBR ≤ 8 % | 71,2 | 2,7 | 0,22 | 2,2 |
| MPC final · gemelo (O0) | TBR ≤ 12 % | 72,4 | 2,6 | 0,22 | 2,4 |
| MPC final · oráculo (O1) | TBR ≤ 2 % | 67,9 | 0,4 | 0,01 | 1,3 |
| MPC final · oráculo (O1) | TBR ≤ 4 % | 70,9 | 1,0 | 0,01 | 1,5 |
| MPC final · oráculo (O1) | TBR ≤ 8 % | 73,1 | 2,2 | 0,12 | 1,9 |
| MPC final · oráculo (O1) | TBR ≤ 12 % | 73,5 | 2,8 | 0,13 | 2,1 |
| Calculadora · gemelo (calc-O0) | dosis ×0.8 | 71,7 | 3,4 | 0,66 | 3,9 |
| Calculadora · gemelo (calc-O0) | dosis ×0.9 | 72,0 | 4,0 | 0,63 | 4,5 |
| Calculadora · gemelo (calc-O0) | dosis ×1 | 72,6 | 4,6 | 0,72 | 5,0 |
| Calculadora · gemelo (calc-O0) | dosis ×1.1 | 72,7 | 5,5 | 0,91 | 5,6 |
| Calculadora · gemelo (calc-O0) | dosis ×1.25 | 73,4 | 6,4 | 1,25 | 6,6 |
| Calculadora · paciente real (calc-O1) | dosis ×0.8 | 70,4 | 3,7 | 0,46 | 3,5 |
| Calculadora · paciente real (calc-O1) | dosis ×0.9 | 71,7 | 4,1 | 0,54 | 3,9 |
| Calculadora · paciente real (calc-O1) | dosis ×1 | 72,7 | 4,3 | 0,72 | 4,5 |
| Calculadora · paciente real (calc-O1) | dosis ×1.1 | 73,5 | 4,6 | 0,69 | 4,7 |
| Calculadora · paciente real (calc-O1) | dosis ×1.25 | 74,2 | 5,2 | 0,72 | 5,4 |

### Fronteras al mismo riesgo

TIR que logra cada frontera con un tiempo bajo 70 dado: interpolación lineal entre sus puntos (envolvente creciente, sin extrapolar). IC del 95 % por bootstrap de pacientes (se recalcula la curva completa en cada réplica; «réplicas» cuenta las que quedan dentro del rango de las dos curvas). Las curvas del MPC llegan hasta ≈ 2,8 % bajo 70 y las de la calculadora parten en ≈ 3,4 %: no se solapan.

| Comparación | Bajo 70 | TIR A | TIR B | A − B [IC 95 %] | Réplicas |
|---|---|---|---|---|---|
| MPC final · oráculo (O1) − MPC final · gemelo (O0) | 1,5 % | 71,9 | 68,5 | 3,4 [0,8; 5,6] | 483 |
| MPC final · oráculo (O1) − MPC final · gemelo (O0) | 2,0 % | 72,8 | 70,3 | 2,5 [0,0; 5,2] | 444 |
| MPC final · oráculo (O1) − MPC final · gemelo (O0) | 2,5 % | 73,3 | 72,0 | 1,3 [-0,3; 4,5] | 316 |
| Calculadora · paciente real (calc-O1) − Calculadora · gemelo (calc-O0) | 4,0 % | 71,5 | 72,0 | -0,5 [-1,7; 1,7] | 372 |
| Calculadora · paciente real (calc-O1) − Calculadora · gemelo (calc-O0) | 4,5 % | 73,2 | 72,5 | 0,7 [-1,4; 1,8] | 400 |

### MPC contra la calculadora, punto a punto

Diferencias pareadas (MPC − calculadora) en los mismos 90 días.

| MPC | Calculadora | Δ TIR [IC 95 %] | Δ bajo 70 [IC 95 %] | Δ rescates/día [IC 95 %] |
|---|---|---|---|---|
| MPC final-O0 · TBR 12 % | calc-O0 · dosis ×1 | -0,2 [-2,2; 1,9] | -2,0 [-3,3; -0,9] | -2,6 [-4,0; -1,3] |
| MPC final-O0 · TBR 12 % | calc-O0 · dosis ×0.8 | 0,7 [-0,8; 2,4] | -0,8 [-2,3; 0,7] | -1,5 [-2,7; -0,5] |
| MPC final-O0 | calc-O0 · dosis ×0.8 | -2,2 [-3,5; -1,2] | -1,6 [-3,3; -0,0] | -2,3 [-3,4; -1,2] |
| MPC final-O1 · TBR 12 % | calc-O1 · dosis ×1 | 0,8 [-0,8; 2,3] | -1,5 [-3,0; 0,0] | -2,4 [-3,4; -1,5] |
| MPC final-O1 · TBR 8 % | calc-O1 · dosis ×1 | 0,5 [-1,0; 1,8] | -2,1 [-3,3; -1,3] | -2,6 [-3,7; -1,6] |

![Fronteras](figuras/oraculo_fronteras.png)
