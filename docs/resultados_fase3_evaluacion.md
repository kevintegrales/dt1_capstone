# Fase 3: variantes del MPC y del mundo de prueba

Generado por `scripts/fase3.py`. Resultados **simulados** en el mundo de Deichmann (6 pacientes, 5 tipos de día), días de **evaluacion**. Cada estrategia vive los mismos días; la diferencia de tiempo en rango es pareada y su intervalo remuestrea pacientes completos. ★ es la mejor calculadora del bloque: la de más tiempo en rango entre las que cumplen bajo 70 ≤ 4 % y bajo 54 ≤ 1 % en esos mismos días.

Metas: «sí» si además el peor paciente queda bajo 4 %; «promedio» si solo el promedio cumple. Carga realista: ≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día en promedio.

## Rescate de cantidad fija con límite de 6 % · noche tranquila

180 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 66.6 % | 3.3 % (7.7) | 0.53 % | 30.1 % | 3.8 | 0.3 | 3.5 | -3.1 [-11.0; +2.4] | promedio | no |
| Reglas 500/1500 | 66.6 % | 3.3 % (7.7) | 0.54 % | 30.0 % | 3.8 | 0.3 | 3.5 | -3.1 [-10.8; +2.2] | promedio | no |
| Calculadora calibrada + stock | 71.4 % | 4.9 % (8.0) | 0.67 % | 23.7 % | 5.0 | 0.2 | 3.2 | +1.6 [+0.0; +3.1] | no | no |
| Calculadora inteligente ★ | 69.8 % | 3.6 % (5.4) | 0.51 % | 26.6 % | 2.2 | 0.3 | 3.2 | — | promedio | no |
| MPC mejor | 67.0 % | 1.3 % (2.6) | 0.01 % | 31.7 % | 1.5 | 2.0 | 4.0 | -2.8 [-5.8; +0.3] | sí | sí |
| MPC mejor · rescate fijo 10 g | 69.9 % | 1.5 % (2.7) | 0.03 % | 28.5 % | 1.8 | 2.0 | 3.9 | +0.2 [-1.5; +1.9] | sí | sí |
| MPC mejor · rescate fijo 15 g | 69.3 % | 1.4 % (2.7) | 0.02 % | 29.4 % | 1.6 | 2.0 | 3.9 | -0.5 [-2.1; +1.2] | sí | sí |
| MPC mejor · TBR ≤ 6 % por decisión | 68.6 % | 1.7 % (2.6) | 0.03 % | 29.7 % | 1.8 | 2.0 | 4.0 | -1.2 [-3.6; +1.4] | sí | sí |
| MPC mejor · TBR ≤ 6 % y rescate fijo 10 g | 71.3 % | 1.9 % (3.4) | 0.03 % | 26.8 % | 2.1 | 2.0 | 3.9 | +1.5 [-0.1; +3.2] | sí | no |
| MPC mejor · TBR ≤ 6 % y rescate fijo 15 g | 70.4 % | 1.8 % (2.7) | 0.03 % | 27.8 % | 1.9 | 2.0 | 3.9 | +0.6 [-0.7; +2.0] | sí | sí |

## Candidatas a versión final

180 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 66.9 % | 3.3 % (7.7) | 0.53 % | 29.8 % | 3.8 | 0.3 | 3.8 | -3.0 [-10.9; +2.5] | promedio | no |
| Reglas 500/1500 | 67.0 % | 3.3 % (7.7) | 0.54 % | 29.6 % | 3.9 | 0.3 | 3.8 | -3.0 [-10.5; +2.3] | promedio | no |
| Calculadora calibrada + stock | 71.7 % | 4.9 % (8.0) | 0.67 % | 23.4 % | 5.0 | 0.2 | 3.4 | +1.7 [+0.1; +3.1] | no | no |
| Calculadora inteligente ★ | 70.0 % | 3.6 % (5.4) | 0.51 % | 26.4 % | 2.2 | 0.3 | 3.3 | — | promedio | no |
| MPC mejor | 67.2 % | 1.3 % (2.6) | 0.01 % | 31.4 % | 1.5 | 2.0 | 4.5 | -2.8 [-5.8; +0.4] | sí | sí |
| MPC mejor · TBR ≤ 6 % por decisión | 68.8 % | 1.7 % (2.6) | 0.03 % | 29.5 % | 1.8 | 2.0 | 4.4 | -1.2 [-3.7; +1.6] | sí | sí |
| MPC mejor · TBR ≤ 8 % por decisión | 69.4 % | 2.3 % (3.6) | 0.10 % | 28.3 % | 2.0 | 2.0 | 4.4 | -0.5 [-2.6; +1.5] | sí | no |
| MPC mejor · TBR ≤ 6 %, confianza 80 % y escudo suelto | 69.0 % | 1.8 % (2.9) | 0.04 % | 29.2 % | 1.9 | 2.0 | 4.9 | -1.0 [-3.4; +1.7] | sí | sí |
