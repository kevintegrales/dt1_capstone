# Experimento «base»

Generado por `scripts/control_mpc/bench.py`. Resultados **simulados**. Cada estrategia vive los mismos días; la diferencia de tiempo en rango es pareada y su intervalo remuestrea pacientes completos. ★ es la mejor calculadora de ese mundo: la de más tiempo en rango entre las que cumplen bajo 70 ≤ 4 % y bajo 54 ≤ 1 %.

Metas: «sí» si además el peor paciente queda bajo 4 %; «promedio» si solo el promedio cumple. Carga realista: ≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día en promedio.

## Mundo de Deichmann

300 días de evaluacion en 6 pacientes.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 66.4 % | 3.1 % (7.4) | 0.48 % | 30.6 % | 3.8 | 0.3 | 3.8 | -3.1 [-11.5; +2.6] | promedio | no |
| Reglas 500/1500 | 66.5 % | 3.2 % (7.4) | 0.50 % | 30.3 % | 3.8 | 0.3 | 3.8 | -3.0 [-11.0; +2.6] | promedio | no |
| Calculadora calibrada + stock | 71.2 % | 4.6 % (7.6) | 0.58 % | 24.2 % | 5.0 | 0.2 | 3.4 | +1.6 [-0.1; +3.4] | no | no |
| Calculadora inteligente ★ | 69.5 % | 3.5 % (5.3) | 0.42 % | 27.0 % | 2.3 | 0.3 | 3.3 | — | promedio | no |
| MPC R1 (M30) | 73.7 % | 2.7 % (3.5) | 0.18 % | 23.7 % | 3.6 | 2.7 | 4.7 | +4.1 [+2.2; +6.1] | sí | no |
| MPC R1 realista | 68.7 % | 2.5 % (3.0) | 0.13 % | 28.8 % | 2.1 | 3.0 | 4.6 | -0.8 [-3.1; +1.5] | sí | no |
| MPC conservadora realista | 66.3 % | 1.2 % (2.1) | 0.02 % | 32.5 % | 1.4 | 3.0 | 4.5 | -3.2 [-6.8; +0.2] | sí | sí |
| MPC mejor | 66.6 % | 1.4 % (2.4) | 0.01 % | 32.0 % | 1.6 | 2.0 | 4.5 | -2.9 [-6.2; +0.3] | sí | sí |

## UVA/Padova

150 días de evaluacion en 15 pacientes.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 79.6 % | 1.5 % (4.5) | 0.12 % | 18.9 % | 2.2 | 0.3 | 3.8 | -1.2 [-3.4; +1.1] | promedio | no |
| Reglas 500/1500 | 79.4 % | 1.7 % (4.3) | 0.20 % | 18.9 % | 2.5 | 0.3 | 3.8 | -1.4 [-3.9; +1.2] | promedio | no |
| Calculadora calibrada + stock | 81.3 % | 4.5 % (10.1) | 0.86 % | 14.2 % | 5.1 | 0.1 | 3.4 | +0.5 [-5.2; +5.3] | no | no |
| Calculadora inteligente | 75.9 % | 1.4 % (10.1) | 0.16 % | 22.7 % | 1.0 | 0.2 | 3.6 | -4.8 [-11.9; +0.9] | promedio | sí |
| Habitual (titulada) ★ | 80.8 % | 1.9 % (5.9) | 0.30 % | 17.4 % | 2.6 | 0.2 | 3.6 | — | promedio | no |
| MPC R1 (M30) | 84.9 % | 3.9 % (6.7) | 0.61 % | 11.2 % | 4.1 | 2.7 | 5.4 | +4.1 [+1.1; +7.7] | promedio | no |
| MPC R1 realista | 81.0 % | 3.7 % (7.1) | 0.63 % | 15.4 % | 2.2 | 3.0 | 5.2 | +0.2 [-2.8; +4.0] | promedio | no |
| MPC conservadora realista | 84.1 % | 2.4 % (6.6) | 0.34 % | 13.5 % | 1.5 | 3.0 | 5.1 | +3.4 [+0.2; +6.9] | promedio | sí |
| MPC mejor | 84.8 % | 2.6 % (5.8) | 0.34 % | 12.7 % | 1.8 | 2.0 | 5.0 | +4.0 [+0.6; +7.9] | promedio | sí |
