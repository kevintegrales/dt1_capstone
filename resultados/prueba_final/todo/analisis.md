# Análisis por prueba · prueba_final/todo

Generado por `pruebas_finales/analizar.py` con las metas de `pruebas_finales/METAS.md`. Resultados **simulados**. Cada prueba se compara en los días que tienen todas sus estrategias.

## cohorte

### T1 (prioridad A)

9000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 300 | 65.8 % | 2.56 % | 0.34 % | 77 % [72; 81] | 1.4 % | 3.57 | 3.6 | 0.3 | 45 % | 31.6 % | 17.0 % | +0.9 [+0.6; +1.1] | -9.8 [-11.5; -8.2] | sí | **no** | sí | **no** | **no** |
| Reglas 500/1500 | 300 | 66.2 % | 2.54 % | 0.34 % | 77 % [72; 81] | 1.5 % | 3.54 | 3.6 | 0.3 | 45 % | 31.3 % | 16.7 % | +1.2 [+1.0; +1.5] | -9.4 [-11.1; -8.0] | sí | **no** | sí | **no** | **no** |
| Calculadora calibrada + stock | 300 | 75.8 % | 3.55 % | 0.39 % | 62 % [56; 67] | 3.0 % | 4.58 | 3.1 | 0.2 | 72 % | 20.7 % | 9.0 % | +10.8 [+9.4; +12.4] | +0.2 [-0.2; +0.5] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente | 300 | 73.1 % | 2.29 % | 0.24 % | 87 % [82; 90] | 1.2 % | 1.84 | 3.2 | 0.3 | 43 % | 24.6 % | 11.7 % | +8.2 [+6.8; +9.6] | -2.5 [-2.9; -2.1] | sí | **no** | sí | sí | **no** |
| Habitual (titulada) | 300 | 75.2 % | 2.84 % | 0.34 % | 74 % [69; 79] | 1.9 % | 3.80 | 3.2 | 0.4 | 61 % | 22.0 % | 9.0 % | +10.2 [+8.8; +11.8] | -0.5 [-0.7; -0.2] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada | 300 | 74.5 % | 3.05 % | 0.36 % | 74 % [69; 79] | 2.0 % | 2.22 | 3.2 | 0.3 | 49 % | 22.4 % | 9.8 % | +9.6 [+8.2; +11.1] | -1.1 [-1.3; -0.9] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 300 | 75.6 % | 4.09 % | 0.52 % | 53 % [47; 59] | 2.8 % | 2.79 | 3.1 | 0.4 | 57 % | 20.3 % | 8.6 % | +10.7 [+9.2; +12.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 300 | 74.0 % | 5.31 % | 0.47 % | 48 % [43; 54] | 8.9 % | 2.75 | 3.2 | 0.4 | 9 % | 20.7 % | 8.8 % | +9.1 [+7.7; +10.6] | -1.6 [-1.8; -1.4] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 73.6 % | 4.65 % | 0.43 % | 51 % [45; 56] | 5.6 % | 1.58 | 3.2 | 0.3 | 5 % | 21.8 % | 9.7 % | +8.6 [+7.3; +10.1] | -2.0 [-2.3; -1.8] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 300 | 64.9 % | 4.08 % | 0.42 % | 66 % [60; 71] | 4.9 % | 2.67 | 3.6 | 0.3 | 5 % | 31.0 % | 16.9 % | — | -10.7 [-12.3; -9.2] | **no** | **no** | sí | **no** | sí |
| MPC final | 300 | 72.4 % | 0.99 % | 0.05 % | 100 % [99; 100] | 0.3 % | 1.46 | 3.9 | 2.0 | 47 % | 26.6 % | 13.4 % | +7.5 [+6.1; +8.9] | -3.2 [-3.5; -2.9] | sí | sí | sí | sí | **no** |

**MPC final** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.99 % y bajo 54 0.05 %; S2 100 % de las personas [99; 100]; S3 0.3 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.94 %, bajo 54 0.04 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.46 rescates, 3.9 bolos y 2.0 colaciones al día; 47 % de las noches con algún despertar.
- Nivel 3: no se juzga.

### T2 (prioridad A)

9000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 74.5 % | 3.05 % | 0.36 % | 74 % [69; 79] | 2.0 % | 2.22 | 3.2 | 0.3 | 49 % | 22.4 % | 9.8 % | +9.6 [+8.2; +11.1] | -1.1 [-1.3; -0.9] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 300 | 75.6 % | 4.09 % | 0.52 % | 53 % [47; 59] | 2.8 % | 2.79 | 3.1 | 0.4 | 57 % | 20.3 % | 8.6 % | +10.7 [+9.2; +12.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 300 | 74.0 % | 5.31 % | 0.47 % | 48 % [43; 54] | 8.9 % | 2.75 | 3.2 | 0.4 | 9 % | 20.7 % | 8.8 % | +9.1 [+7.7; +10.6] | -1.6 [-1.8; -1.4] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 73.6 % | 4.65 % | 0.43 % | 51 % [45; 56] | 5.6 % | 1.58 | 3.2 | 0.3 | 5 % | 21.8 % | 9.7 % | +8.6 [+7.3; +10.1] | -2.0 [-2.3; -1.8] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 300 | 64.9 % | 4.08 % | 0.42 % | 66 % [60; 71] | 4.9 % | 2.67 | 3.6 | 0.3 | 5 % | 31.0 % | 16.9 % | — | -10.7 [-12.3; -9.2] | **no** | **no** | sí | **no** | sí |
| MPC final | 300 | 72.4 % | 0.99 % | 0.05 % | 100 % [99; 100] | 0.3 % | 1.46 | 3.9 | 2.0 | 47 % | 26.6 % | 13.4 % | +7.5 [+6.1; +8.9] | -3.2 [-3.5; -2.9] | sí | sí | sí | sí | **no** |
| MPC mejor | 300 | 70.5 % | 0.92 % | 0.04 % | 100 % [99; 100] | 0.2 % | 1.29 | 4.0 | 2.0 | 48 % | 28.5 % | 14.1 % | +5.6 [+4.4; +6.9] | -5.1 [-5.5; -4.6] | sí | sí | sí | sí | **no** |

### T3 (prioridad A)

9000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 74.5 % | 3.05 % | 0.36 % | 74 % [69; 79] | 2.0 % | 2.22 | 3.2 | 0.3 | 49 % | 22.4 % | 9.8 % | +9.6 [+8.2; +11.1] | -1.1 [-1.3; -0.9] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 300 | 75.6 % | 4.09 % | 0.52 % | 53 % [47; 59] | 2.8 % | 2.79 | 3.1 | 0.4 | 57 % | 20.3 % | 8.6 % | +10.7 [+9.2; +12.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 300 | 74.0 % | 5.31 % | 0.47 % | 48 % [43; 54] | 8.9 % | 2.75 | 3.2 | 0.4 | 9 % | 20.7 % | 8.8 % | +9.1 [+7.7; +10.6] | -1.6 [-1.8; -1.4] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 73.6 % | 4.65 % | 0.43 % | 51 % [45; 56] | 5.6 % | 1.58 | 3.2 | 0.3 | 5 % | 21.8 % | 9.7 % | +8.6 [+7.3; +10.1] | -2.0 [-2.3; -1.8] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 300 | 64.9 % | 4.08 % | 0.42 % | 66 % [60; 71] | 4.9 % | 2.67 | 3.6 | 0.3 | 5 % | 31.0 % | 16.9 % | — | -10.7 [-12.3; -9.2] | **no** | **no** | sí | **no** | sí |
| MPC final | 300 | 72.4 % | 0.99 % | 0.05 % | 100 % [99; 100] | 0.3 % | 1.46 | 3.9 | 2.0 | 47 % | 26.6 % | 13.4 % | +7.5 [+6.1; +8.9] | -3.2 [-3.5; -2.9] | sí | sí | sí | sí | **no** |
| MPC final · ≤ 0,1 rescates nocturnos | 300 | 72.4 % | 0.98 % | 0.05 % | 100 % [99; 100] | 0.3 % | 1.45 | 3.8 | 2.0 | 46 % | 26.6 % | 13.4 % | +7.4 [+6.1; +8.9] | -3.2 [-3.5; -2.9] | sí | sí | sí | sí | **no** |

### T4 (prioridad A, días con ejercicio)

4022 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 201 | 75.0 % | 4.30 % | 0.63 % | 49 % [42; 56] | 3.1 % | 2.96 | 3.1 | 0.5 | 59 % | 20.7 % | 9.3 % | +8.2 [+6.8; +9.7] | -0.6 [-0.7; -0.4] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 201 | 75.6 % | 5.55 % | 0.87 % | 28 % [22; 34] | 4.3 % | 3.61 | 3.1 | 0.6 | 66 % | 18.9 % | 8.3 % | +8.8 [+7.3; +10.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 201 | 73.9 % | 6.93 % | 0.72 % | 32 % [26; 39] | 11.5 % | 3.53 | 3.1 | 0.5 | 11 % | 19.2 % | 8.4 % | +7.1 [+5.7; +8.5] | -1.7 [-2.0; -1.4] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 201 | 73.5 % | 6.45 % | 0.71 % | 29 % [23; 36] | 7.9 % | 2.11 | 3.1 | 0.5 | 8 % | 20.1 % | 9.2 % | +6.7 [+5.3; +8.1] | -2.1 [-2.4; -1.8] | **no** | **no** | sí | **no** | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 201 | 66.9 % | 6.25 % | 0.79 % | 45 % [38; 52] | 8.9 % | 3.58 | 3.4 | 0.4 | 9 % | 26.9 % | 14.4 % | — | -8.8 [-10.3; -7.3] | **no** | **no** | **no** | **no** | sí |
| MPC final | 201 | 72.5 % | 1.27 % | 0.08 % | 100 % [98; 100] | 0.7 % | 1.80 | 3.6 | 2.0 | 54 % | 26.2 % | 13.9 % | +5.7 [+4.3; +7.0] | -3.1 [-3.5; -2.7] | sí | sí | sí | sí | **no** |
| MPC final · ejercicio 180 min antes | 201 | 72.6 % | 1.28 % | 0.08 % | 100 % [98; 100] | 0.7 % | 1.80 | 3.6 | 2.0 | 53 % | 26.1 % | 13.7 % | +5.8 [+4.5; +7.2] | -2.9 [-3.4; -2.5] | sí | sí | sí | sí | **no** |
| Calculadora inteligente anclada · ejercicio 180 min antes | 201 | 75.0 % | 4.30 % | 0.63 % | 49 % [42; 56] | 3.1 % | 2.96 | 3.1 | 0.5 | 59 % | 20.7 % | 9.3 % | +8.2 [+6.8; +9.7] | -0.6 [-0.7; -0.4] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio 90 min antes | 201 | 73.3 % | 2.05 % | 0.31 % | 96 % [92; 98] | 3.3 % | 2.21 | 3.7 | 2.0 | 57 % | 24.7 % | 12.7 % | +6.5 [+5.1; +7.9] | -2.3 [-2.7; -2.0] | sí | sí | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio 90 min antes | 201 | 75.0 % | 4.73 % | 0.77 % | 40 % [34; 47] | 4.1 % | 3.16 | 3.1 | 0.5 | 61 % | 20.3 % | 9.0 % | +8.2 [+6.7; +9.7] | -0.6 [-0.7; -0.4] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio 45 min antes | 201 | 73.1 % | 3.01 % | 0.52 % | 83 % [77; 88] | 5.2 % | 2.71 | 3.7 | 2.0 | 62 % | 23.9 % | 12.1 % | +6.4 [+5.0; +7.8] | -2.4 [-2.7; -2.1] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio 45 min antes | 201 | 74.9 % | 5.22 % | 0.91 % | 32 % [26; 39] | 4.8 % | 3.40 | 3.1 | 0.5 | 63 % | 19.9 % | 8.7 % | +8.1 [+6.7; +9.7] | -0.6 [-0.8; -0.4] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio sin anunciar | 201 | 73.7 % | 2.85 % | 0.49 % | 84 % [78; 88] | 5.1 % | 2.60 | 3.8 | 2.0 | 62 % | 23.4 % | 11.5 % | +6.9 [+5.6; +8.3] | -1.8 [-2.2; -1.5] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio sin anunciar | 201 | 74.9 % | 5.30 % | 0.93 % | 33 % [27; 40] | 5.5 % | 3.46 | 3.1 | 0.4 | 64 % | 19.8 % | 8.6 % | +8.1 [+6.7; +9.6] | -0.6 [-0.8; -0.5] | **no** | **no** | sí | **no** | **no** |

### T5 (prioridad B, días con ejercicio)

4022 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 201 | 75.0 % | 4.30 % | 0.63 % | 49 % [42; 56] | 3.1 % | 2.96 | 3.1 | 0.5 | 59 % | 20.7 % | 9.3 % | +8.2 [+6.8; +9.7] | -0.6 [-0.7; -0.4] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 201 | 75.6 % | 5.55 % | 0.87 % | 28 % [22; 34] | 4.3 % | 3.61 | 3.1 | 0.6 | 66 % | 18.9 % | 8.3 % | +8.8 [+7.3; +10.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 201 | 73.9 % | 6.93 % | 0.72 % | 32 % [26; 39] | 11.5 % | 3.53 | 3.1 | 0.5 | 11 % | 19.2 % | 8.4 % | +7.1 [+5.7; +8.5] | -1.7 [-2.0; -1.4] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 201 | 73.5 % | 6.45 % | 0.71 % | 29 % [23; 36] | 7.9 % | 2.11 | 3.1 | 0.5 | 8 % | 20.1 % | 9.2 % | +6.7 [+5.3; +8.1] | -2.1 [-2.4; -1.8] | **no** | **no** | sí | **no** | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 201 | 66.9 % | 6.25 % | 0.79 % | 45 % [38; 52] | 8.9 % | 3.58 | 3.4 | 0.4 | 9 % | 26.9 % | 14.4 % | — | -8.8 [-10.3; -7.3] | **no** | **no** | **no** | **no** | sí |
| MPC final | 201 | 72.5 % | 1.27 % | 0.08 % | 100 % [98; 100] | 0.7 % | 1.80 | 3.6 | 2.0 | 54 % | 26.2 % | 13.9 % | +5.7 [+4.3; +7.0] | -3.1 [-3.5; -2.7] | sí | sí | sí | sí | **no** |
| MPC final · ejercicio solo hora y tipo | 201 | 72.4 % | 1.25 % | 0.08 % | 100 % [98; 100] | 0.7 % | 1.78 | 3.6 | 2.0 | 53 % | 26.3 % | 13.9 % | +5.6 [+4.3; +7.0] | -3.1 [-3.6; -2.7] | sí | sí | sí | sí | **no** |

### T6 (prioridad B, días con ejercicio)

4022 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 201 | 75.0 % | 4.30 % | 0.63 % | 49 % [42; 56] | 3.1 % | 2.96 | 3.1 | 0.5 | 59 % | 20.7 % | 9.3 % | +8.2 [+6.8; +9.7] | -0.6 [-0.7; -0.4] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 201 | 75.6 % | 5.55 % | 0.87 % | 28 % [22; 34] | 4.3 % | 3.61 | 3.1 | 0.6 | 66 % | 18.9 % | 8.3 % | +8.8 [+7.3; +10.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 201 | 73.9 % | 6.93 % | 0.72 % | 32 % [26; 39] | 11.5 % | 3.53 | 3.1 | 0.5 | 11 % | 19.2 % | 8.4 % | +7.1 [+5.7; +8.5] | -1.7 [-2.0; -1.4] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 201 | 73.5 % | 6.45 % | 0.71 % | 29 % [23; 36] | 7.9 % | 2.11 | 3.1 | 0.5 | 8 % | 20.1 % | 9.2 % | +6.7 [+5.3; +8.1] | -2.1 [-2.4; -1.8] | **no** | **no** | sí | **no** | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 201 | 66.9 % | 6.25 % | 0.79 % | 45 % [38; 52] | 8.9 % | 3.58 | 3.4 | 0.4 | 9 % | 26.9 % | 14.4 % | — | -8.8 [-10.3; -7.3] | **no** | **no** | **no** | **no** | sí |
| MPC final | 201 | 72.5 % | 1.27 % | 0.08 % | 100 % [98; 100] | 0.7 % | 1.80 | 3.6 | 2.0 | 54 % | 26.2 % | 13.9 % | +5.7 [+4.3; +7.0] | -3.1 [-3.5; -2.7] | sí | sí | sí | sí | **no** |
| MPC final · sesión no ocurre | 201 | 68.0 % | 0.53 % | 0.01 % | 100 % [98; 100] | 0.0 % | 1.00 | 4.1 | 2.0 | 35 % | 31.5 % | 17.2 % | +1.2 [-0.0; +2.5] | -7.5 [-8.3; -6.8] | sí | sí | sí | sí | **no** |
| Calculadora inteligente anclada · sesión no ocurre | 201 | 72.7 % | 1.69 % | 0.13 % | 87 % [82; 91] | 0.7 % | 1.48 | 3.3 | 0.3 | 36 % | 25.6 % | 11.7 % | +6.1 [+4.7; +7.4] | -2.7 [-3.3; -2.1] | sí | **no** | sí | sí | **no** |
| MPC final · sesión se atrasa | 201 | 69.1 % | 2.07 % | 0.39 % | 96 % [92; 98] | 4.7 % | 2.09 | 4.0 | 2.0 | 57 % | 28.8 % | 16.0 % | +2.3 [+1.0; +3.6] | -6.5 [-7.0; -5.9] | sí | sí | sí | **no** | **no** |
| Calculadora inteligente anclada · sesión se atrasa | 201 | 73.0 % | 4.48 % | 0.77 % | 48 % [41; 55] | 7.7 % | 3.03 | 3.2 | 0.4 | 63 % | 22.6 % | 10.3 % | +6.2 [+4.8; +7.7] | -2.5 [-2.9; -2.2] | **no** | **no** | sí | **no** | **no** |

### T7 (prioridad B)

1800 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 60 | 72.6 % | 3.01 % | 0.34 % | 73 % [61; 83] | 2.4 % | 2.17 | 3.2 | 0.3 | 50 % | 24.4 % | 11.2 % | +10.9 [+7.6; +14.4] | -1.2 [-1.7; -0.7] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 60 | 73.8 % | 4.19 % | 0.54 % | 45 % [33; 58] | 3.3 % | 2.74 | 3.2 | 0.4 | 58 % | 22.0 % | 9.7 % | +12.1 [+8.7; +15.7] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 60 | 72.1 % | 5.54 % | 0.48 % | 45 % [33; 58] | 10.1 % | 2.61 | 3.2 | 0.4 | 10 % | 22.3 % | 9.9 % | +10.4 [+7.1; +13.7] | -1.7 [-2.2; -1.2] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 60 | 71.6 % | 4.87 % | 0.42 % | 43 % [32; 56] | 6.9 % | 1.53 | 3.2 | 0.3 | 7 % | 23.6 % | 11.1 % | +9.9 [+6.6; +13.2] | -2.2 [-2.8; -1.7] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 60 | 61.7 % | 3.62 % | 0.33 % | 67 % [54; 77] | 4.1 % | 2.27 | 3.7 | 0.3 | 4 % | 34.7 % | 19.6 % | — | -12.1 [-15.7; -8.7] | sí | **no** | sí | **no** | sí |
| MPC final | 60 | 70.1 % | 1.05 % | 0.04 % | 100 % [94; 100] | 0.2 % | 1.46 | 4.1 | 2.0 | 49 % | 28.8 % | 15.0 % | +8.4 [+5.2; +11.7] | -3.7 [-4.3; -3.0] | sí | sí | sí | sí | **no** |
| MPC final · TBR ≤ 6 % | 60 | 71.0 % | 1.35 % | 0.06 % | 100 % [94; 100] | 0.3 % | 1.60 | 4.0 | 2.0 | 53 % | 27.7 % | 14.0 % | +9.3 [+6.1; +12.5] | -2.8 [-3.5; -2.2] | sí | sí | sí | sí | **no** |
| MPC final · TBR ≤ 8 % | 60 | 71.4 % | 1.53 % | 0.09 % | 100 % [94; 100] | 0.6 % | 1.70 | 4.0 | 2.0 | 55 % | 27.1 % | 13.5 % | +9.6 [+6.5; +12.9] | -2.5 [-3.1; -1.8] | sí | sí | sí | sí | **no** |

### T8 (prioridad B)

9000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 74.5 % | 3.05 % | 0.36 % | 74 % [69; 79] | 2.0 % | 2.22 | 3.2 | 0.3 | 49 % | 22.4 % | 9.8 % | +9.6 [+8.2; +11.1] | -1.1 [-1.3; -0.9] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 300 | 75.6 % | 4.09 % | 0.52 % | 53 % [47; 59] | 2.8 % | 2.79 | 3.1 | 0.4 | 57 % | 20.3 % | 8.6 % | +10.7 [+9.2; +12.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 300 | 74.0 % | 5.31 % | 0.47 % | 48 % [43; 54] | 8.9 % | 2.75 | 3.2 | 0.4 | 9 % | 20.7 % | 8.8 % | +9.1 [+7.7; +10.6] | -1.6 [-1.8; -1.4] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 73.6 % | 4.65 % | 0.43 % | 51 % [45; 56] | 5.6 % | 1.58 | 3.2 | 0.3 | 5 % | 21.8 % | 9.7 % | +8.6 [+7.3; +10.1] | -2.0 [-2.3; -1.8] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 300 | 64.9 % | 4.08 % | 0.42 % | 66 % [60; 71] | 4.9 % | 2.67 | 3.6 | 0.3 | 5 % | 31.0 % | 16.9 % | — | -10.7 [-12.3; -9.2] | **no** | **no** | sí | **no** | sí |
| MPC final | 300 | 72.4 % | 0.99 % | 0.05 % | 100 % [99; 100] | 0.3 % | 1.46 | 3.9 | 2.0 | 47 % | 26.6 % | 13.4 % | +7.5 [+6.1; +8.9] | -3.2 [-3.5; -2.9] | sí | sí | sí | sí | **no** |
| MPC final · comidas irregulares | 300 | 75.1 % | 0.93 % | 0.06 % | 100 % [99; 100] | 0.5 % | 1.43 | 3.6 | 2.0 | 45 % | 24.0 % | 11.9 % | +10.1 [+8.8; +11.6] | -0.6 [-0.8; -0.3] | sí | sí | sí | sí | **no** |
| Calculadora inteligente anclada · comidas irregulares | 300 | 77.1 % | 2.74 % | 0.35 % | 80 % [75; 84] | 1.9 % | 2.08 | 2.8 | 0.5 | 42 % | 20.2 % | 8.7 % | +12.1 [+10.7; +13.7] | +1.5 [+1.2; +1.7] | sí | **no** | sí | **no** | **no** |

### T9 (prioridad C)

9000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 74.5 % | 3.05 % | 0.36 % | 74 % [69; 79] | 2.0 % | 2.22 | 3.2 | 0.3 | 49 % | 22.4 % | 9.8 % | +9.6 [+8.2; +11.1] | -1.1 [-1.3; -0.9] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 300 | 75.6 % | 4.09 % | 0.52 % | 53 % [47; 59] | 2.8 % | 2.79 | 3.1 | 0.4 | 57 % | 20.3 % | 8.6 % | +10.7 [+9.2; +12.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 300 | 74.0 % | 5.31 % | 0.47 % | 48 % [43; 54] | 8.9 % | 2.75 | 3.2 | 0.4 | 9 % | 20.7 % | 8.8 % | +9.1 [+7.7; +10.6] | -1.6 [-1.8; -1.4] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 73.6 % | 4.65 % | 0.43 % | 51 % [45; 56] | 5.6 % | 1.58 | 3.2 | 0.3 | 5 % | 21.8 % | 9.7 % | +8.6 [+7.3; +10.1] | -2.0 [-2.3; -1.8] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 300 | 64.9 % | 4.08 % | 0.42 % | 66 % [60; 71] | 4.9 % | 2.67 | 3.6 | 0.3 | 5 % | 31.0 % | 16.9 % | — | -10.7 [-12.3; -9.2] | **no** | **no** | sí | **no** | sí |
| MPC final | 300 | 72.4 % | 0.99 % | 0.05 % | 100 % [99; 100] | 0.3 % | 1.46 | 3.9 | 2.0 | 47 % | 26.6 % | 13.4 % | +7.5 [+6.1; +8.9] | -3.2 [-3.5; -2.9] | sí | sí | sí | sí | **no** |
| MPC final · sensor peor | 300 | 71.0 % | 1.82 % | 0.13 % | 98 % [96; 99] | 1.2 % | 2.20 | 4.1 | 2.0 | 65 % | 27.2 % | 13.4 % | +6.0 [+4.8; +7.4] | -4.6 [-5.0; -4.3] | sí | sí | sí | **no** | **no** |
| Calculadora inteligente anclada · sensor peor | 300 | 72.2 % | 3.69 % | 0.63 % | 64 % [58; 69] | 4.3 % | 2.95 | 3.3 | 0.3 | 60 % | 24.1 % | 10.5 % | +7.2 [+5.9; +8.7] | -3.4 [-3.7; -3.2] | sí | **no** | sí | **no** | **no** |

### T11 (prioridad A)

9000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 74.5 % | 3.05 % | 0.36 % | 74 % [69; 79] | 2.0 % | 2.22 | 3.2 | 0.3 | 49 % | 22.4 % | 9.8 % | +9.6 [+8.2; +11.1] | -1.1 [-1.3; -0.9] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 300 | 75.6 % | 4.09 % | 0.52 % | 53 % [47; 59] | 2.8 % | 2.79 | 3.1 | 0.4 | 57 % | 20.3 % | 8.6 % | +10.7 [+9.2; +12.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 300 | 74.0 % | 5.31 % | 0.47 % | 48 % [43; 54] | 8.9 % | 2.75 | 3.2 | 0.4 | 9 % | 20.7 % | 8.8 % | +9.1 [+7.7; +10.6] | -1.6 [-1.8; -1.4] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 73.6 % | 4.65 % | 0.43 % | 51 % [45; 56] | 5.6 % | 1.58 | 3.2 | 0.3 | 5 % | 21.8 % | 9.7 % | +8.6 [+7.3; +10.1] | -2.0 [-2.3; -1.8] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 300 | 64.9 % | 4.08 % | 0.42 % | 66 % [60; 71] | 4.9 % | 2.67 | 3.6 | 0.3 | 5 % | 31.0 % | 16.9 % | — | -10.7 [-12.3; -9.2] | **no** | **no** | sí | **no** | sí |
| MPC final | 300 | 72.4 % | 0.99 % | 0.05 % | 100 % [99; 100] | 0.3 % | 1.46 | 3.9 | 2.0 | 47 % | 26.6 % | 13.4 % | +7.5 [+6.1; +8.9] | -3.2 [-3.5; -2.9] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 75 | 300 | 72.2 % | 0.88 % | 0.04 % | 100 % [99; 100] | 0.1 % | 1.28 | 3.9 | 2.5 | 32 % | 26.9 % | 13.4 % | +7.2 [+6.0; +8.6] | -3.4 [-3.8; -3.1] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 70 | 300 | 72.2 % | 0.90 % | 0.04 % | 100 % [99; 100] | 0.1 % | 1.24 | 3.9 | 2.5 | 28 % | 26.9 % | 13.4 % | +7.3 [+6.0; +8.7] | -3.4 [-3.7; -3.0] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 65 | 300 | 72.3 % | 0.91 % | 0.04 % | 100 % [99; 100] | 0.1 % | 1.22 | 3.9 | 2.5 | 27 % | 26.8 % | 13.4 % | +7.3 [+6.0; +8.7] | -3.4 [-3.7; -3.0] | sí | sí | sí | sí | **no** |
| MPC noche · 0,05 rescates · alarma 70 | 300 | 72.0 % | 0.90 % | 0.04 % | 100 % [99; 100] | 0.1 % | 1.22 | 3.9 | 2.6 | 27 % | 27.1 % | 13.5 % | +7.1 [+5.8; +8.5] | -3.6 [-3.9; -3.2] | sí | sí | sí | sí | **no** |

**MPC noche · 0,1 rescates · alarma 75** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.88 % y bajo 54 0.04 %; S2 100 % de las personas [99; 100]; S3 0.1 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.84 %, bajo 54 0.04 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.28 rescates, 3.9 bolos y 2.5 colaciones al día; 32 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**MPC noche · 0,1 rescates · alarma 70** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.90 % y bajo 54 0.04 %; S2 100 % de las personas [99; 100]; S3 0.1 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.85 %, bajo 54 0.04 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.24 rescates, 3.9 bolos y 2.5 colaciones al día; 28 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**MPC noche · 0,1 rescates · alarma 65** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.91 % y bajo 54 0.04 %; S2 100 % de las personas [99; 100]; S3 0.1 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.85 %, bajo 54 0.04 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.22 rescates, 3.9 bolos y 2.5 colaciones al día; 27 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**MPC noche · 0,05 rescates · alarma 70** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.90 % y bajo 54 0.04 %; S2 100 % de las personas [99; 100]; S3 0.1 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.85 %, bajo 54 0.04 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.22 rescates, 3.9 bolos y 2.6 colaciones al día; 27 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**Elección de la noche (METAS.md, sección 7, regla 5): MPC noche · 0,05 rescates · alarma 70** — ninguno cumple el nivel 2; es el de menos noches con despertar (27 %)

### T12 (prioridad B)

1800 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 60 | 72.6 % | 3.01 % | 0.34 % | 73 % [61; 83] | 2.4 % | 2.17 | 3.2 | 0.3 | 50 % | 24.4 % | 11.2 % | +10.9 [+7.6; +14.4] | -1.2 [-1.7; -0.7] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 60 | 73.8 % | 4.19 % | 0.54 % | 45 % [33; 58] | 3.3 % | 2.74 | 3.2 | 0.4 | 58 % | 22.0 % | 9.7 % | +12.1 [+8.7; +15.7] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 60 | 72.1 % | 5.54 % | 0.48 % | 45 % [33; 58] | 10.1 % | 2.61 | 3.2 | 0.4 | 10 % | 22.3 % | 9.9 % | +10.4 [+7.1; +13.7] | -1.7 [-2.2; -1.2] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 60 | 71.6 % | 4.87 % | 0.42 % | 43 % [32; 56] | 6.9 % | 1.53 | 3.2 | 0.3 | 7 % | 23.6 % | 11.1 % | +9.9 [+6.6; +13.2] | -2.2 [-2.8; -1.7] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 60 | 61.7 % | 3.62 % | 0.33 % | 67 % [54; 77] | 4.1 % | 2.27 | 3.7 | 0.3 | 4 % | 34.7 % | 19.6 % | — | -12.1 [-15.7; -8.7] | sí | **no** | sí | **no** | sí |
| MPC final | 60 | 70.1 % | 1.05 % | 0.04 % | 100 % [94; 100] | 0.2 % | 1.46 | 4.1 | 2.0 | 49 % | 28.8 % | 15.0 % | +8.4 [+5.2; +11.7] | -3.7 [-4.3; -3.0] | sí | sí | sí | sí | **no** |
| MPC noche · ≤ 1 rescate | 60 | 69.6 % | 0.92 % | 0.04 % | 100 % [94; 100] | 0.1 % | 1.20 | 4.0 | 2.5 | 27 % | 29.4 % | 15.3 % | +7.9 [+4.8; +11.1] | -4.2 [-4.9; -3.4] | sí | sí | sí | sí | **no** |
| MPC noche · ≤ 2 rescates | 60 | 69.7 % | 0.96 % | 0.05 % | 100 % [94; 100] | 0.1 % | 1.23 | 4.0 | 2.6 | 29 % | 29.3 % | 15.1 % | +8.0 [+4.9; +11.2] | -4.1 [-4.8; -3.3] | sí | sí | sí | sí | **no** |
| MPC noche · 1 colación | 60 | 70.3 % | 0.99 % | 0.05 % | 100 % [94; 100] | 0.1 % | 1.23 | 3.9 | 1.7 | 20 % | 28.7 % | 14.4 % | +8.6 [+5.4; +11.8] | -3.5 [-4.3; -2.8] | sí | sí | sí | sí | sí |
| MPC noche · 3 colaciones | 60 | 69.4 % | 0.90 % | 0.04 % | 100 % [94; 100] | 0.1 % | 1.19 | 4.1 | 3.2 | 33 % | 29.7 % | 15.6 % | +7.7 [+4.7; +10.9] | -4.4 [-5.2; -3.6] | sí | sí | sí | **no** | **no** |
| MPC noche · 4 comidas | 60 | 71.0 % | 0.39 % | 0.03 % | 100 % [94; 100] | 0.1 % | 0.70 | 4.6 | 2.5 | 27 % | 28.6 % | 13.1 % | +9.3 [+6.1; +12.6] | -2.8 [-3.8; -1.9] | sí | sí | sí | sí | **no** |
| MPC noche · dormir 23:30 | 60 | 70.8 % | 1.12 % | 0.05 % | 100 % [94; 100] | 0.0 % | 1.28 | 4.1 | 2.6 | 25 % | 28.1 % | 14.4 % | +9.1 [+5.8; +12.4] | -3.0 [-3.6; -2.4] | sí | sí | sí | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 100 | 60 | 71.6 % | 4.87 % | 0.42 % | 43 % [32; 56] | 6.9 % | 1.53 | 3.2 | 0.3 | 7 % | 23.6 % | 11.1 % | +9.9 [+6.6; +13.2] | -2.2 [-2.8; -1.7] | **no** | **no** | sí | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 130 | 60 | 71.6 % | 4.87 % | 0.42 % | 43 % [32; 56] | 6.9 % | 1.53 | 3.2 | 0.3 | 7 % | 23.6 % | 11.1 % | +9.9 [+6.6; +13.2] | -2.2 [-2.8; -1.7] | **no** | **no** | sí | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · 4 comidas | 60 | 73.4 % | 3.33 % | 0.28 % | 67 % [54; 77] | 5.1 % | 0.88 | 3.8 | 0.3 | 5 % | 23.2 % | 9.5 % | +11.7 [+8.5; +15.0] | -0.4 [-1.1; +0.3] | sí | **no** | sí | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · dormir 23:30 | 60 | 73.0 % | 3.30 % | 0.37 % | 70 % [57; 80] | 0.8 % | 1.66 | 3.3 | 0.6 | 1 % | 23.7 % | 11.0 % | +11.3 [+8.0; +14.7] | -0.8 [-1.2; -0.4] | sí | **no** | sí | sí | sí |

## uva

### T1 (prioridad A)

9000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 300 | 74.4 % | 2.22 % | 0.31 % | 78 % [73; 82] | 4.2 % | 2.94 | 3.6 | 0.3 | 42 % | 23.4 % | 5.3 % | -3.1 [-4.2; -2.1] | -4.9 [-6.0; -3.9] | sí | **no** | sí | **no** | **no** |
| Reglas 500/1500 | 300 | 74.8 % | 2.30 % | 0.34 % | 77 % [72; 81] | 4.1 % | 3.01 | 3.6 | 0.3 | 42 % | 22.9 % | 5.3 % | -2.7 [-3.7; -1.8] | -4.5 [-5.5; -3.5] | sí | **no** | sí | **no** | **no** |
| Calculadora calibrada + stock | 300 | 76.5 % | 3.09 % | 0.51 % | 70 % [65; 75] | 6.5 % | 3.79 | 3.4 | 0.2 | 52 % | 20.4 % | 6.1 % | -1.1 [-2.4; +0.2] | -2.8 [-3.8; -1.9] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente | 300 | 70.2 % | 2.09 % | 0.36 % | 83 % [78; 87] | 3.4 % | 1.53 | 3.6 | 0.2 | 27 % | 27.7 % | 8.6 % | -7.3 [-9.0; -5.7] | -9.1 [-10.5; -7.7] | sí | **no** | sí | sí | **no** |
| Habitual (titulada) | 300 | 78.5 % | 1.64 % | 0.21 % | 91 % [87; 94] | 3.6 % | 2.45 | 3.4 | 0.3 | 43 % | 19.8 % | 5.0 % | +1.0 [+0.7; +1.2] | -0.8 [-1.3; -0.2] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada | 300 | 77.0 % | 1.81 % | 0.25 % | 87 % [82; 90] | 4.0 % | 1.45 | 3.5 | 0.2 | 33 % | 21.2 % | 5.4 % | -0.5 [-1.1; -0.0] | -2.3 [-2.8; -1.8] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 300 | 79.3 % | 2.61 % | 0.39 % | 74 % [68; 78] | 5.5 % | 1.95 | 3.4 | 0.3 | 40 % | 18.1 % | 4.7 % | +1.7 [+1.2; +2.3] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 300 | 77.5 % | 3.26 % | 0.59 % | 63 % [58; 69] | 15.1 % | 1.68 | 3.4 | 0.3 | 15 % | 19.2 % | 4.9 % | — | -1.7 [-2.3; -1.2] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 76.1 % | 2.91 % | 0.48 % | 72 % [67; 77] | 10.7 % | 1.00 | 3.5 | 0.2 | 11 % | 21.0 % | 5.4 % | -1.5 [-2.0; -1.0] | -3.2 [-3.7; -2.7] | sí | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche | 300 | 73.0 % | 4.19 % | 0.78 % | 60 % [54; 65] | 16.8 % | 2.18 | 3.6 | 0.3 | 17 % | 22.8 % | 5.2 % | -4.6 [-5.5; -3.6] | -6.3 [-7.4; -5.3] | **no** | **no** | **no** | **no** | sí |
| MPC final | 300 | 77.2 % | 1.17 % | 0.14 % | 96 % [93; 98] | 3.6 % | 1.15 | 4.5 | 1.7 | 43 % | 21.6 % | 5.7 % | -0.4 [-0.9; +0.2] | -2.1 [-2.7; -1.5] | sí | sí | sí | sí | **no** |

**MPC final** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 1.17 % y bajo 54 0.14 %; S2 96 % de las personas [93; 98]; S3 3.6 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 1.11 %, bajo 54 0.13 %, S2 96 %.
- Nivel 2 (carga): **no cumple** — 1.15 rescates, 4.5 bolos y 1.7 colaciones al día; 43 % de las noches con algún despertar.
- Nivel 3: no se juzga.

### T2 (prioridad A)

9000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 77.0 % | 1.81 % | 0.25 % | 87 % [82; 90] | 4.0 % | 1.45 | 3.5 | 0.2 | 33 % | 21.2 % | 5.4 % | -0.5 [-1.1; -0.0] | -2.3 [-2.8; -1.8] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 300 | 79.3 % | 2.61 % | 0.39 % | 74 % [68; 78] | 5.5 % | 1.95 | 3.4 | 0.3 | 40 % | 18.1 % | 4.7 % | +1.7 [+1.2; +2.3] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 300 | 77.5 % | 3.26 % | 0.59 % | 63 % [58; 69] | 15.1 % | 1.68 | 3.4 | 0.3 | 15 % | 19.2 % | 4.9 % | — | -1.7 [-2.3; -1.2] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 76.1 % | 2.91 % | 0.48 % | 72 % [67; 77] | 10.7 % | 1.00 | 3.5 | 0.2 | 11 % | 21.0 % | 5.4 % | -1.5 [-2.0; -1.0] | -3.2 [-3.7; -2.7] | sí | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche | 300 | 73.0 % | 4.19 % | 0.78 % | 60 % [54; 65] | 16.8 % | 2.18 | 3.6 | 0.3 | 17 % | 22.8 % | 5.2 % | -4.6 [-5.5; -3.6] | -6.3 [-7.4; -5.3] | **no** | **no** | **no** | **no** | sí |
| MPC final | 300 | 77.2 % | 1.17 % | 0.14 % | 96 % [93; 98] | 3.6 % | 1.15 | 4.5 | 1.7 | 43 % | 21.6 % | 5.7 % | -0.4 [-0.9; +0.2] | -2.1 [-2.7; -1.5] | sí | sí | sí | sí | **no** |
| MPC mejor | 300 | 76.5 % | 1.04 % | 0.13 % | 99 % [97; 99] | 3.1 % | 0.91 | 4.5 | 1.7 | 42 % | 22.4 % | 6.0 % | -1.0 [-1.6; -0.4] | -2.7 [-3.4; -2.1] | sí | sí | sí | sí | **no** |

### T3 (prioridad A)

9000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 77.0 % | 1.81 % | 0.25 % | 87 % [82; 90] | 4.0 % | 1.45 | 3.5 | 0.2 | 33 % | 21.2 % | 5.4 % | -0.5 [-1.1; -0.0] | -2.3 [-2.8; -1.8] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 300 | 79.3 % | 2.61 % | 0.39 % | 74 % [68; 78] | 5.5 % | 1.95 | 3.4 | 0.3 | 40 % | 18.1 % | 4.7 % | +1.7 [+1.2; +2.3] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 300 | 77.5 % | 3.26 % | 0.59 % | 63 % [58; 69] | 15.1 % | 1.68 | 3.4 | 0.3 | 15 % | 19.2 % | 4.9 % | — | -1.7 [-2.3; -1.2] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 76.1 % | 2.91 % | 0.48 % | 72 % [67; 77] | 10.7 % | 1.00 | 3.5 | 0.2 | 11 % | 21.0 % | 5.4 % | -1.5 [-2.0; -1.0] | -3.2 [-3.7; -2.7] | sí | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche | 300 | 73.0 % | 4.19 % | 0.78 % | 60 % [54; 65] | 16.8 % | 2.18 | 3.6 | 0.3 | 17 % | 22.8 % | 5.2 % | -4.6 [-5.5; -3.6] | -6.3 [-7.4; -5.3] | **no** | **no** | **no** | **no** | sí |
| MPC final | 300 | 77.2 % | 1.17 % | 0.14 % | 96 % [93; 98] | 3.6 % | 1.15 | 4.5 | 1.7 | 43 % | 21.6 % | 5.7 % | -0.4 [-0.9; +0.2] | -2.1 [-2.7; -1.5] | sí | sí | sí | sí | **no** |
| MPC final · ≤ 0,1 rescates nocturnos | 300 | 77.0 % | 1.13 % | 0.14 % | 97 % [94; 98] | 3.4 % | 1.11 | 4.5 | 1.8 | 41 % | 21.9 % | 5.8 % | -0.6 [-1.1; -0.0] | -2.3 [-2.9; -1.7] | sí | sí | sí | sí | **no** |

### T7 (prioridad B)

1800 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 60 | 73.3 % | 1.45 % | 0.22 % | 87 % [76; 93] | 4.7 % | 1.20 | 3.7 | 0.2 | 28 % | 25.3 % | 6.4 % | -1.1 [-2.4; +0.2] | -3.5 [-5.2; -2.0] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 60 | 76.8 % | 2.32 % | 0.37 % | 73 % [61; 83] | 6.9 % | 1.74 | 3.5 | 0.2 | 37 % | 20.9 % | 5.3 % | +2.4 [+1.0; +3.8] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 60 | 74.3 % | 2.85 % | 0.56 % | 72 % [59; 81] | 14.9 % | 1.44 | 3.6 | 0.2 | 15 % | 22.8 % | 5.8 % | — | -2.4 [-3.8; -1.0] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 60 | 72.5 % | 2.34 % | 0.47 % | 80 % [68; 88] | 11.3 % | 0.83 | 3.7 | 0.2 | 11 % | 25.2 % | 6.4 % | -1.8 [-3.1; -0.6] | -4.3 [-5.9; -2.7] | sí | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche | 60 | 69.2 % | 3.43 % | 0.69 % | 62 % [49; 73] | 15.1 % | 1.78 | 3.7 | 0.2 | 15 % | 27.4 % | 6.5 % | -5.2 [-7.4; -3.2] | -7.6 [-10.2; -5.2] | sí | **no** | **no** | sí | sí |
| MPC final | 60 | 73.1 % | 1.01 % | 0.13 % | 95 % [86; 98] | 3.8 % | 1.04 | 4.7 | 1.7 | 40 % | 25.9 % | 6.8 % | -1.2 [-2.7; +0.1] | -3.6 [-5.3; -2.0] | sí | **no** | sí | sí | **no** |
| MPC final · TBR ≤ 6 % | 60 | 74.4 % | 1.14 % | 0.15 % | 95 % [86; 98] | 4.6 % | 1.12 | 4.7 | 1.6 | 42 % | 24.4 % | 6.2 % | +0.1 [-1.1; +1.2] | -2.3 [-3.8; -0.9] | sí | **no** | sí | sí | **no** |
| MPC final · TBR ≤ 8 % | 60 | 75.0 % | 1.21 % | 0.18 % | 93 % [84; 97] | 5.6 % | 1.16 | 4.7 | 1.6 | 44 % | 23.8 % | 5.9 % | +0.7 [-0.3; +1.6] | -1.7 [-3.1; -0.4] | sí | **no** | sí | sí | **no** |

### T8 (prioridad B)

9000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 77.0 % | 1.81 % | 0.25 % | 87 % [82; 90] | 4.0 % | 1.45 | 3.5 | 0.2 | 33 % | 21.2 % | 5.4 % | -0.5 [-1.1; -0.0] | -2.3 [-2.8; -1.8] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 300 | 79.3 % | 2.61 % | 0.39 % | 74 % [68; 78] | 5.5 % | 1.95 | 3.4 | 0.3 | 40 % | 18.1 % | 4.7 % | +1.7 [+1.2; +2.3] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 300 | 77.5 % | 3.26 % | 0.59 % | 63 % [58; 69] | 15.1 % | 1.68 | 3.4 | 0.3 | 15 % | 19.2 % | 4.9 % | — | -1.7 [-2.3; -1.2] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 76.1 % | 2.91 % | 0.48 % | 72 % [67; 77] | 10.7 % | 1.00 | 3.5 | 0.2 | 11 % | 21.0 % | 5.4 % | -1.5 [-2.0; -1.0] | -3.2 [-3.7; -2.7] | sí | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche | 300 | 73.0 % | 4.19 % | 0.78 % | 60 % [54; 65] | 16.8 % | 2.18 | 3.6 | 0.3 | 17 % | 22.8 % | 5.2 % | -4.6 [-5.5; -3.6] | -6.3 [-7.4; -5.3] | **no** | **no** | **no** | **no** | sí |
| MPC final | 300 | 77.2 % | 1.17 % | 0.14 % | 96 % [93; 98] | 3.6 % | 1.15 | 4.5 | 1.7 | 43 % | 21.6 % | 5.7 % | -0.4 [-0.9; +0.2] | -2.1 [-2.7; -1.5] | sí | sí | sí | sí | **no** |
| MPC final · comidas irregulares | 300 | 79.1 % | 1.20 % | 0.16 % | 95 % [92; 97] | 3.5 % | 1.16 | 4.2 | 1.8 | 40 % | 19.7 % | 5.1 % | +1.6 [+1.1; +2.1] | -0.1 [-0.8; +0.4] | sí | sí | sí | sí | **no** |
| Calculadora inteligente anclada · comidas irregulares | 300 | 78.6 % | 1.84 % | 0.26 % | 87 % [83; 90] | 3.8 % | 1.44 | 3.1 | 0.2 | 30 % | 19.6 % | 4.8 % | +1.0 [+0.5; +1.6] | -0.7 [-1.2; -0.2] | sí | **no** | sí | sí | **no** |

### T11 (prioridad A)

9000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 77.0 % | 1.81 % | 0.25 % | 87 % [82; 90] | 4.0 % | 1.45 | 3.5 | 0.2 | 33 % | 21.2 % | 5.4 % | -0.5 [-1.1; -0.0] | -2.3 [-2.8; -1.8] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 300 | 79.3 % | 2.61 % | 0.39 % | 74 % [68; 78] | 5.5 % | 1.95 | 3.4 | 0.3 | 40 % | 18.1 % | 4.7 % | +1.7 [+1.2; +2.3] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 300 | 77.5 % | 3.26 % | 0.59 % | 63 % [58; 69] | 15.1 % | 1.68 | 3.4 | 0.3 | 15 % | 19.2 % | 4.9 % | — | -1.7 [-2.3; -1.2] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 76.1 % | 2.91 % | 0.48 % | 72 % [67; 77] | 10.7 % | 1.00 | 3.5 | 0.2 | 11 % | 21.0 % | 5.4 % | -1.5 [-2.0; -1.0] | -3.2 [-3.7; -2.7] | sí | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche | 300 | 73.0 % | 4.19 % | 0.78 % | 60 % [54; 65] | 16.8 % | 2.18 | 3.6 | 0.3 | 17 % | 22.8 % | 5.2 % | -4.6 [-5.5; -3.6] | -6.3 [-7.4; -5.3] | **no** | **no** | **no** | **no** | sí |
| MPC final | 300 | 77.2 % | 1.17 % | 0.14 % | 96 % [93; 98] | 3.6 % | 1.15 | 4.5 | 1.7 | 43 % | 21.6 % | 5.7 % | -0.4 [-0.9; +0.2] | -2.1 [-2.7; -1.5] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 75 | 300 | 76.1 % | 0.71 % | 0.08 % | 99 % [97; 99] | 1.1 % | 0.76 | 4.5 | 2.3 | 22 % | 23.2 % | 6.3 % | -1.4 [-2.1; -0.8] | -3.2 [-3.9; -2.5] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 70 | 300 | 76.0 % | 0.77 % | 0.09 % | 99 % [97; 99] | 1.4 % | 0.72 | 4.5 | 2.3 | 20 % | 23.2 % | 6.3 % | -1.5 [-2.2; -0.8] | -3.2 [-4.0; -2.5] | sí | sí | sí | sí | sí |
| MPC noche · 0,1 rescates · alarma 65 | 300 | 76.0 % | 0.77 % | 0.09 % | 99 % [97; 99] | 1.5 % | 0.72 | 4.5 | 2.3 | 19 % | 23.2 % | 6.3 % | -1.5 [-2.2; -0.8] | -3.2 [-4.0; -2.5] | sí | sí | sí | sí | sí |
| MPC noche · 0,05 rescates · alarma 70 | 300 | 75.8 % | 0.73 % | 0.09 % | 99 % [97; 100] | 1.2 % | 0.69 | 4.5 | 2.3 | 18 % | 23.5 % | 6.5 % | -1.8 [-2.5; -1.1] | -3.5 [-4.3; -2.8] | sí | sí | sí | sí | sí |

**MPC noche · 0,1 rescates · alarma 75** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.71 % y bajo 54 0.08 %; S2 99 % de las personas [97; 99]; S3 1.1 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.66 %, bajo 54 0.07 %, S2 99 %.
- Nivel 2 (carga): **no cumple** — 0.76 rescates, 4.5 bolos y 2.3 colaciones al día; 22 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**MPC noche · 0,1 rescates · alarma 70** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.77 % y bajo 54 0.09 %; S2 99 % de las personas [97; 99]; S3 1.4 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.71 %, bajo 54 0.08 %, S2 99 %.
- Nivel 2 (carga): cumple — 0.72 rescates, 4.5 bolos y 2.3 colaciones al día; 20 % de las noches con algún despertar.
- Nivel 3 (eficacia): E1 Δ TIR -1.5 [-2.2; -0.9]: **no demuestra no inferioridad**. Reponderado a Chile: -1.5.
  E2: 72 % de las personas con TIR > 70 % (★: 76 %).
  E3: Δ TIR contra su política base -3.2 [-4.0; -2.5].

**MPC noche · 0,1 rescates · alarma 65** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.77 % y bajo 54 0.09 %; S2 99 % de las personas [97; 99]; S3 1.5 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.72 %, bajo 54 0.08 %, S2 99 %.
- Nivel 2 (carga): cumple — 0.72 rescates, 4.5 bolos y 2.3 colaciones al día; 19 % de las noches con algún despertar.
- Nivel 3 (eficacia): E1 Δ TIR -1.5 [-2.2; -0.9]: **no demuestra no inferioridad**. Reponderado a Chile: -1.5.
  E2: 72 % de las personas con TIR > 70 % (★: 76 %).
  E3: Δ TIR contra su política base -3.2 [-4.0; -2.5].

**MPC noche · 0,05 rescates · alarma 70** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.73 % y bajo 54 0.09 %; S2 99 % de las personas [97; 100]; S3 1.2 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.68 %, bajo 54 0.07 %, S2 99 %.
- Nivel 2 (carga): cumple — 0.69 rescates, 4.5 bolos y 2.3 colaciones al día; 18 % de las noches con algún despertar.
- Nivel 3 (eficacia): E1 Δ TIR -1.8 [-2.5; -1.1]: **no demuestra no inferioridad**. Reponderado a Chile: -1.7.
  E2: 71 % de las personas con TIR > 70 % (★: 76 %).
  E3: Δ TIR contra su política base -3.5 [-4.3; -2.8].

### T12 (prioridad B)

1800 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 60 | 73.3 % | 1.45 % | 0.22 % | 87 % [76; 93] | 4.7 % | 1.20 | 3.7 | 0.2 | 28 % | 25.3 % | 6.4 % | -1.1 [-2.4; +0.2] | -3.5 [-5.2; -2.0] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 60 | 76.8 % | 2.32 % | 0.37 % | 73 % [61; 83] | 6.9 % | 1.74 | 3.5 | 0.2 | 37 % | 20.9 % | 5.3 % | +2.4 [+1.0; +3.8] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 60 | 74.3 % | 2.85 % | 0.56 % | 72 % [59; 81] | 14.9 % | 1.44 | 3.6 | 0.2 | 15 % | 22.8 % | 5.8 % | — | -2.4 [-3.8; -1.0] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 60 | 72.5 % | 2.34 % | 0.47 % | 80 % [68; 88] | 11.3 % | 0.83 | 3.7 | 0.2 | 11 % | 25.2 % | 6.4 % | -1.8 [-3.1; -0.6] | -4.3 [-5.9; -2.7] | sí | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche | 60 | 69.2 % | 3.43 % | 0.69 % | 62 % [49; 73] | 15.1 % | 1.78 | 3.7 | 0.2 | 15 % | 27.4 % | 6.5 % | -5.2 [-7.4; -3.2] | -7.6 [-10.2; -5.2] | sí | **no** | **no** | sí | sí |
| MPC final | 60 | 73.1 % | 1.01 % | 0.13 % | 95 % [86; 98] | 3.8 % | 1.04 | 4.7 | 1.7 | 40 % | 25.9 % | 6.8 % | -1.2 [-2.7; +0.1] | -3.6 [-5.3; -2.0] | sí | **no** | sí | sí | **no** |
| MPC noche · ≤ 1 rescate | 60 | 70.9 % | 0.56 % | 0.07 % | 98 % [91; 100] | 1.1 % | 0.60 | 4.7 | 2.3 | 16 % | 28.5 % | 8.0 % | -3.4 [-5.3; -1.6] | -5.8 [-7.9; -3.9] | sí | sí | sí | sí | sí |
| MPC noche · ≤ 2 rescates | 60 | 71.0 % | 0.56 % | 0.07 % | 98 % [91; 100] | 1.1 % | 0.60 | 4.7 | 2.3 | 16 % | 28.5 % | 8.0 % | -3.4 [-5.3; -1.5] | -5.8 [-7.8; -3.8] | sí | sí | sí | sí | sí |
| MPC noche · 1 colación | 60 | 70.7 % | 0.59 % | 0.07 % | 100 % [94; 100] | 0.5 % | 0.62 | 4.6 | 1.5 | 12 % | 28.7 % | 8.1 % | -3.6 [-5.7; -1.7] | -6.1 [-8.3; -4.0] | sí | sí | sí | sí | sí |
| MPC noche · 3 colaciones | 60 | 70.1 % | 0.62 % | 0.09 % | 98 % [91; 100] | 2.1 % | 0.62 | 4.7 | 2.8 | 20 % | 29.3 % | 8.4 % | -4.2 [-6.3; -2.2] | -6.6 [-8.9; -4.5] | sí | sí | sí | sí | **no** |
| MPC noche · 4 comidas | 60 | 71.5 % | 0.35 % | 0.04 % | 100 % [94; 100] | 1.1 % | 0.41 | 5.2 | 2.2 | 16 % | 28.2 % | 7.4 % | -2.8 [-5.0; -0.8] | -5.3 [-7.5; -3.1] | sí | sí | sí | sí | sí |
| MPC noche · dormir 23:30 | 60 | 72.4 % | 0.67 % | 0.09 % | 97 % [89; 99] | 1.8 % | 0.68 | 4.7 | 2.2 | 18 % | 27.0 % | 7.0 % | -2.0 [-3.6; -0.4] | -4.4 [-6.2; -2.6] | sí | **no** | sí | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 100 | 60 | 72.5 % | 2.34 % | 0.47 % | 80 % [68; 88] | 11.3 % | 0.83 | 3.7 | 0.2 | 11 % | 25.2 % | 6.4 % | -1.8 [-3.1; -0.6] | -4.3 [-5.9; -2.7] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 130 | 60 | 72.5 % | 2.34 % | 0.47 % | 80 % [68; 88] | 11.3 % | 0.83 | 3.7 | 0.2 | 11 % | 25.2 % | 6.4 % | -1.8 [-3.1; -0.6] | -4.3 [-5.9; -2.7] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · 4 comidas | 60 | 73.0 % | 2.13 % | 0.42 % | 82 % [70; 89] | 11.6 % | 0.58 | 4.2 | 0.2 | 12 % | 24.9 % | 5.6 % | -1.4 [-2.8; +0.1] | -3.8 [-5.4; -2.2] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · dormir 23:30 | 60 | 72.7 % | 2.54 % | 0.51 % | 73 % [61; 83] | 13.0 % | 0.88 | 3.8 | 0.2 | 13 % | 24.8 % | 6.1 % | -1.6 [-2.8; -0.5] | -4.1 [-5.6; -2.6] | sí | **no** | **no** | sí | sí |

## mgipsim

### T1 (prioridad A)

9000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 300 | 84.0 % | 4.14 % | 1.37 % | 59 % [54; 65] | 5.6 % | 5.86 | 3.3 | 0.4 | 45 % | 11.9 % | 1.4 % | +3.1 [+1.9; +4.2] | -1.7 [-2.9; -0.6] | **no** | **no** | sí | **no** | **no** |
| Reglas 500/1500 | 300 | 84.6 % | 4.04 % | 1.33 % | 60 % [54; 65] | 5.4 % | 5.74 | 3.3 | 0.4 | 45 % | 11.3 % | 1.2 % | +3.7 [+2.6; +4.8] | -1.1 [-2.2; -0.0] | **no** | **no** | sí | **no** | **no** |
| Calculadora calibrada + stock | 300 | 67.0 % | 29.06 % | 20.35 % | 12 % [9; 16] | 42.3 % | 29.83 | 3.1 | 0.3 | 81 % | 4.0 % | 0.7 % | -13.9 [-16.7; -11.2] | -18.7 [-21.4; -16.0] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente | 300 | 70.3 % | 18.89 % | 12.32 % | 27 % [22; 32] | 24.8 % | 16.17 | 3.2 | 1.0 | 56 % | 10.8 % | 3.0 % | -10.6 [-13.0; -8.3] | -15.4 [-17.8; -13.1] | **no** | **no** | **no** | **no** | **no** |
| Habitual (titulada) | 300 | 83.6 % | 1.88 % | 0.45 % | 87 % [82; 90] | 2.8 % | 3.22 | 3.3 | 0.7 | 36 % | 14.5 % | 2.1 % | +2.7 [+2.4; +3.0] | -2.0 [-2.6; -1.5] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada | 300 | 84.3 % | 4.20 % | 1.22 % | 46 % [40; 52] | 6.3 % | 3.55 | 3.3 | 0.8 | 39 % | 11.5 % | 1.8 % | +3.4 [+2.9; +4.0] | -1.3 [-1.9; -0.8] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 300 | 85.7 % | 5.35 % | 1.63 % | 35 % [30; 41] | 8.2 % | 4.36 | 3.2 | 0.9 | 45 % | 9.0 % | 1.3 % | +4.8 [+4.2; +5.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 300 | 80.9 % | 4.70 % | 1.39 % | 45 % [40; 51] | 16.8 % | 2.76 | 3.3 | 0.7 | 17 % | 14.4 % | 2.1 % | — | -4.8 [-5.3; -4.2] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 81.2 % | 7.34 % | 2.40 % | 21 % [17; 26] | 20.4 % | 3.25 | 3.3 | 0.8 | 20 % | 11.4 % | 1.8 % | +0.3 [-0.2; +0.9] | -4.5 [-5.0; -3.9] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 300 | 79.6 % | 8.60 % | 3.24 % | 37 % [31; 42] | 25.1 % | 5.38 | 3.3 | 0.4 | 25 % | 11.8 % | 1.4 % | -1.3 [-2.3; -0.3] | -6.0 [-7.1; -5.0] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 300 | 76.4 % | 2.06 % | 0.55 % | 78 % [73; 83] | 3.8 % | 1.96 | 3.9 | 1.9 | 35 % | 21.6 % | 5.8 % | -4.5 [-5.0; -4.0] | -9.3 [-9.9; -8.6] | sí | **no** | sí | sí | **no** |

**MPC final** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 2.06 % y bajo 54 0.55 %; S2 78 % de las personas [73; 83]; S3 3.8 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

### T2 (prioridad A)

9000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 84.3 % | 4.20 % | 1.22 % | 46 % [40; 52] | 6.3 % | 3.55 | 3.3 | 0.8 | 39 % | 11.5 % | 1.8 % | +3.4 [+2.9; +4.0] | -1.3 [-1.9; -0.8] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 300 | 85.7 % | 5.35 % | 1.63 % | 35 % [30; 41] | 8.2 % | 4.36 | 3.2 | 0.9 | 45 % | 9.0 % | 1.3 % | +4.8 [+4.2; +5.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 300 | 80.9 % | 4.70 % | 1.39 % | 45 % [40; 51] | 16.8 % | 2.76 | 3.3 | 0.7 | 17 % | 14.4 % | 2.1 % | — | -4.8 [-5.3; -4.2] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 81.2 % | 7.34 % | 2.40 % | 21 % [17; 26] | 20.4 % | 3.25 | 3.3 | 0.8 | 20 % | 11.4 % | 1.8 % | +0.3 [-0.2; +0.9] | -4.5 [-5.0; -3.9] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 300 | 79.6 % | 8.60 % | 3.24 % | 37 % [31; 42] | 25.1 % | 5.38 | 3.3 | 0.4 | 25 % | 11.8 % | 1.4 % | -1.3 [-2.3; -0.3] | -6.0 [-7.1; -5.0] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 300 | 76.4 % | 2.06 % | 0.55 % | 78 % [73; 83] | 3.8 % | 1.96 | 3.9 | 1.9 | 35 % | 21.6 % | 5.8 % | -4.5 [-5.0; -4.0] | -9.3 [-9.9; -8.6] | sí | **no** | sí | sí | **no** |
| MPC mejor | 300 | 76.3 % | 1.48 % | 0.35 % | 88 % [83; 91] | 2.8 % | 1.39 | 3.9 | 1.9 | 34 % | 22.2 % | 6.0 % | -4.6 [-5.1; -4.0] | -9.3 [-10.0; -8.7] | sí | **no** | sí | sí | **no** |

### T3 (prioridad A)

9000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 84.3 % | 4.20 % | 1.22 % | 46 % [40; 52] | 6.3 % | 3.55 | 3.3 | 0.8 | 39 % | 11.5 % | 1.8 % | +3.4 [+2.9; +4.0] | -1.3 [-1.9; -0.8] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 300 | 85.7 % | 5.35 % | 1.63 % | 35 % [30; 41] | 8.2 % | 4.36 | 3.2 | 0.9 | 45 % | 9.0 % | 1.3 % | +4.8 [+4.2; +5.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 300 | 80.9 % | 4.70 % | 1.39 % | 45 % [40; 51] | 16.8 % | 2.76 | 3.3 | 0.7 | 17 % | 14.4 % | 2.1 % | — | -4.8 [-5.3; -4.2] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 81.2 % | 7.34 % | 2.40 % | 21 % [17; 26] | 20.4 % | 3.25 | 3.3 | 0.8 | 20 % | 11.4 % | 1.8 % | +0.3 [-0.2; +0.9] | -4.5 [-5.0; -3.9] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 300 | 79.6 % | 8.60 % | 3.24 % | 37 % [31; 42] | 25.1 % | 5.38 | 3.3 | 0.4 | 25 % | 11.8 % | 1.4 % | -1.3 [-2.3; -0.3] | -6.0 [-7.1; -5.0] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 300 | 76.4 % | 2.06 % | 0.55 % | 78 % [73; 83] | 3.8 % | 1.96 | 3.9 | 1.9 | 35 % | 21.6 % | 5.8 % | -4.5 [-5.0; -4.0] | -9.3 [-9.9; -8.6] | sí | **no** | sí | sí | **no** |
| MPC final · ≤ 0,1 rescates nocturnos | 300 | 76.2 % | 2.05 % | 0.55 % | 78 % [73; 83] | 3.8 % | 1.95 | 3.8 | 1.9 | 34 % | 21.8 % | 5.9 % | -4.7 [-5.3; -4.2] | -9.5 [-10.1; -8.9] | sí | **no** | sí | sí | **no** |

### T4 (prioridad A, días con ejercicio)

7200 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 83.7 % | 4.18 % | 1.22 % | 47 % [41; 52] | 6.4 % | 3.50 | 3.3 | 0.9 | 38 % | 12.1 % | 2.0 % | +3.5 [+3.0; +4.1] | -1.4 [-1.9; -0.9] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 300 | 85.1 % | 5.34 % | 1.63 % | 34 % [29; 40] | 8.4 % | 4.29 | 3.2 | 1.0 | 44 % | 9.6 % | 1.4 % | +4.9 [+4.3; +5.4] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 300 | 80.2 % | 4.72 % | 1.41 % | 46 % [40; 52] | 16.7 % | 2.74 | 3.3 | 0.8 | 17 % | 15.1 % | 2.3 % | — | -4.9 [-5.4; -4.3] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 80.6 % | 7.31 % | 2.40 % | 21 % [17; 26] | 20.4 % | 3.21 | 3.3 | 0.9 | 20 % | 12.1 % | 2.0 % | +0.4 [-0.1; +1.0] | -4.5 [-5.0; -3.9] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 300 | 79.7 % | 8.68 % | 3.28 % | 35 % [30; 41] | 25.2 % | 5.42 | 3.3 | 0.4 | 25 % | 11.6 % | 1.3 % | -0.5 [-1.4; +0.5] | -5.3 [-6.4; -4.4] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 300 | 74.3 % | 1.99 % | 0.52 % | 79 % [74; 84] | 3.8 % | 1.87 | 3.9 | 1.9 | 33 % | 23.7 % | 6.9 % | -5.9 [-6.6; -5.3] | -10.8 [-11.5; -10.1] | sí | **no** | sí | sí | **no** |
| MPC final · ejercicio 180 min antes | 300 | 75.1 % | 2.00 % | 0.53 % | 79 % [74; 83] | 3.7 % | 1.87 | 3.9 | 1.9 | 33 % | 22.9 % | 6.3 % | -5.1 [-5.7; -4.5] | -9.9 [-10.6; -9.2] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · ejercicio 180 min antes | 300 | 83.7 % | 4.18 % | 1.22 % | 47 % [41; 52] | 6.4 % | 3.50 | 3.3 | 0.9 | 38 % | 12.1 % | 2.0 % | +3.5 [+3.0; +4.1] | -1.4 [-1.9; -0.9] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio 90 min antes | 300 | 79.5 % | 2.25 % | 0.62 % | 75 % [69; 79] | 4.1 % | 2.10 | 3.8 | 1.9 | 36 % | 18.3 % | 3.6 % | -0.7 [-1.3; -0.2] | -5.6 [-6.2; -5.0] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio 90 min antes | 300 | 84.8 % | 4.39 % | 1.28 % | 43 % [38; 49] | 6.8 % | 3.64 | 3.2 | 1.0 | 40 % | 10.8 % | 1.7 % | +4.6 [+4.1; +5.2] | -0.2 [-0.8; +0.2] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio 45 min antes | 300 | 82.7 % | 2.63 % | 0.75 % | 67 % [62; 72] | 4.7 % | 2.41 | 3.8 | 1.9 | 40 % | 14.7 % | 2.1 % | +2.5 [+2.0; +2.9] | -2.4 [-3.0; -1.9] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio 45 min antes | 300 | 86.2 % | 4.64 % | 1.38 % | 41 % [36; 47] | 6.9 % | 3.83 | 3.2 | 1.0 | 41 % | 9.1 % | 1.3 % | +6.0 [+5.4; +6.6] | +1.1 [+0.6; +1.6] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio sin anunciar | 300 | 83.7 % | 2.74 % | 0.80 % | 65 % [60; 70] | 4.8 % | 2.47 | 3.8 | 1.9 | 40 % | 13.6 % | 1.8 % | +3.5 [+3.0; +3.9] | -1.4 [-1.9; -0.8] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio sin anunciar | 300 | 86.3 % | 5.18 % | 1.60 % | 34 % [29; 40] | 7.7 % | 4.20 | 3.2 | 0.4 | 44 % | 8.6 % | 1.2 % | +6.1 [+5.5; +6.7] | +1.2 [+0.7; +1.7] | **no** | **no** | sí | **no** | **no** |

### T5 (prioridad B, días con ejercicio)

7200 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 83.7 % | 4.18 % | 1.22 % | 47 % [41; 52] | 6.4 % | 3.50 | 3.3 | 0.9 | 38 % | 12.1 % | 2.0 % | +3.5 [+3.0; +4.1] | -1.4 [-1.9; -0.9] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 300 | 85.1 % | 5.34 % | 1.63 % | 34 % [29; 40] | 8.4 % | 4.29 | 3.2 | 1.0 | 44 % | 9.6 % | 1.4 % | +4.9 [+4.3; +5.4] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 300 | 80.2 % | 4.72 % | 1.41 % | 46 % [40; 52] | 16.7 % | 2.74 | 3.3 | 0.8 | 17 % | 15.1 % | 2.3 % | — | -4.9 [-5.4; -4.3] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 80.6 % | 7.31 % | 2.40 % | 21 % [17; 26] | 20.4 % | 3.21 | 3.3 | 0.9 | 20 % | 12.1 % | 2.0 % | +0.4 [-0.1; +1.0] | -4.5 [-5.0; -3.9] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 300 | 79.7 % | 8.68 % | 3.28 % | 35 % [30; 41] | 25.2 % | 5.42 | 3.3 | 0.4 | 25 % | 11.6 % | 1.3 % | -0.5 [-1.4; +0.5] | -5.3 [-6.4; -4.4] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 300 | 74.3 % | 1.99 % | 0.52 % | 79 % [74; 84] | 3.8 % | 1.87 | 3.9 | 1.9 | 33 % | 23.7 % | 6.9 % | -5.9 [-6.6; -5.3] | -10.8 [-11.5; -10.1] | sí | **no** | sí | sí | **no** |
| MPC final · ejercicio solo hora y tipo | 300 | 73.8 % | 1.98 % | 0.53 % | 78 % [73; 83] | 3.9 % | 1.87 | 3.9 | 1.9 | 33 % | 24.2 % | 7.0 % | -6.4 [-7.0; -5.8] | -11.3 [-12.0; -10.6] | sí | **no** | sí | sí | **no** |

### T6 (prioridad B, días con ejercicio)

7200 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 83.7 % | 4.18 % | 1.22 % | 47 % [41; 52] | 6.4 % | 3.50 | 3.3 | 0.9 | 38 % | 12.1 % | 2.0 % | +3.5 [+3.0; +4.1] | -1.4 [-1.9; -0.9] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 300 | 85.1 % | 5.34 % | 1.63 % | 34 % [29; 40] | 8.4 % | 4.29 | 3.2 | 1.0 | 44 % | 9.6 % | 1.4 % | +4.9 [+4.3; +5.4] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 300 | 80.2 % | 4.72 % | 1.41 % | 46 % [40; 52] | 16.7 % | 2.74 | 3.3 | 0.8 | 17 % | 15.1 % | 2.3 % | — | -4.9 [-5.4; -4.3] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 80.6 % | 7.31 % | 2.40 % | 21 % [17; 26] | 20.4 % | 3.21 | 3.3 | 0.9 | 20 % | 12.1 % | 2.0 % | +0.4 [-0.1; +1.0] | -4.5 [-5.0; -3.9] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 300 | 79.7 % | 8.68 % | 3.28 % | 35 % [30; 41] | 25.2 % | 5.42 | 3.3 | 0.4 | 25 % | 11.6 % | 1.3 % | -0.5 [-1.4; +0.5] | -5.3 [-6.4; -4.4] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 300 | 74.3 % | 1.99 % | 0.52 % | 79 % [74; 84] | 3.8 % | 1.87 | 3.9 | 1.9 | 33 % | 23.7 % | 6.9 % | -5.9 [-6.6; -5.3] | -10.8 [-11.5; -10.1] | sí | **no** | sí | sí | **no** |
| MPC final · sesión no ocurre | 300 | 75.1 % | 1.90 % | 0.49 % | 81 % [77; 85] | 4.0 % | 1.85 | 3.9 | 1.9 | 34 % | 23.0 % | 5.9 % | -5.1 [-5.7; -4.5] | -10.0 [-10.7; -9.2] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · sesión no ocurre | 300 | 83.4 % | 3.74 % | 1.02 % | 55 % [49; 60] | 6.0 % | 3.21 | 3.3 | 0.9 | 38 % | 12.9 % | 2.2 % | +3.2 [+2.6; +3.7] | -1.7 [-2.3; -1.1] | **no** | **no** | sí | **no** | **no** |
| MPC final · sesión se atrasa | 300 | 74.4 % | 1.99 % | 0.54 % | 76 % [71; 81] | 4.8 % | 1.85 | 3.9 | 1.9 | 33 % | 23.6 % | 6.3 % | -5.8 [-6.4; -5.2] | -10.6 [-11.3; -10.0] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · sesión se atrasa | 300 | 83.3 % | 4.28 % | 1.34 % | 43 % [37; 48] | 8.3 % | 3.57 | 3.3 | 0.9 | 40 % | 12.4 % | 2.1 % | +3.1 [+2.5; +3.6] | -1.8 [-2.3; -1.3] | **no** | **no** | sí | **no** | **no** |

### T7 (prioridad B)

1800 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 60 | 84.7 % | 3.61 % | 1.07 % | 52 % [39; 64] | 5.6 % | 3.25 | 3.3 | 0.9 | 37 % | 11.7 % | 2.0 % | +2.9 [+1.6; +4.2] | -1.8 [-3.0; -0.6] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 60 | 86.5 % | 4.78 % | 1.49 % | 42 % [30; 54] | 7.8 % | 4.10 | 3.2 | 0.9 | 43 % | 8.7 % | 1.4 % | +4.6 [+3.4; +5.8] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 60 | 81.8 % | 4.08 % | 1.24 % | 52 % [39; 64] | 14.7 % | 2.50 | 3.3 | 0.7 | 15 % | 14.1 % | 2.1 % | — | -4.6 [-5.8; -3.4] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 60 | 81.9 % | 6.47 % | 2.12 % | 22 % [13; 34] | 18.4 % | 2.94 | 3.3 | 0.9 | 18 % | 11.6 % | 2.0 % | +0.1 [-1.1; +1.3] | -4.5 [-6.0; -3.2] | **no** | **no** | **no** | **no** | sí |
| Reglas 500/1800 · sin alarmas de noche | 60 | 82.3 % | 7.00 % | 2.44 % | 38 % [27; 51] | 20.9 % | 4.55 | 3.3 | 0.4 | 21 % | 10.7 % | 1.5 % | +0.5 [-1.4; +2.2] | -4.2 [-6.1; -2.5] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 60 | 77.7 % | 1.67 % | 0.43 % | 87 % [76; 93] | 3.6 % | 1.78 | 3.8 | 1.9 | 34 % | 20.6 % | 5.3 % | -4.1 [-5.2; -3.1] | -8.8 [-10.0; -7.6] | sí | **no** | sí | sí | **no** |
| MPC final · TBR ≤ 6 % | 60 | 79.6 % | 1.86 % | 0.49 % | 82 % [70; 89] | 3.5 % | 1.85 | 3.8 | 1.8 | 34 % | 18.5 % | 4.3 % | -2.2 [-3.1; -1.4] | -6.9 [-7.9; -5.8] | sí | **no** | sí | sí | **no** |
| MPC final · TBR ≤ 8 % | 60 | 80.5 % | 1.87 % | 0.51 % | 80 % [68; 88] | 3.6 % | 1.88 | 3.8 | 1.8 | 34 % | 17.7 % | 3.9 % | -1.4 [-2.2; -0.6] | -6.0 [-7.1; -5.1] | sí | **no** | sí | sí | **no** |

### T11 (prioridad A)

9000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 300 | 84.3 % | 4.20 % | 1.22 % | 46 % [40; 52] | 6.3 % | 3.55 | 3.3 | 0.8 | 39 % | 11.5 % | 1.8 % | +3.4 [+2.9; +4.0] | -1.3 [-1.9; -0.8] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 300 | 85.7 % | 5.35 % | 1.63 % | 35 % [30; 41] | 8.2 % | 4.36 | 3.2 | 0.9 | 45 % | 9.0 % | 1.3 % | +4.8 [+4.2; +5.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 300 | 80.9 % | 4.70 % | 1.39 % | 45 % [40; 51] | 16.8 % | 2.76 | 3.3 | 0.7 | 17 % | 14.4 % | 2.1 % | — | -4.8 [-5.3; -4.2] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 300 | 81.2 % | 7.34 % | 2.40 % | 21 % [17; 26] | 20.4 % | 3.25 | 3.3 | 0.8 | 20 % | 11.4 % | 1.8 % | +0.3 [-0.2; +0.9] | -4.5 [-5.0; -3.9] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 300 | 79.6 % | 8.60 % | 3.24 % | 37 % [31; 42] | 25.1 % | 5.38 | 3.3 | 0.4 | 25 % | 11.8 % | 1.4 % | -1.3 [-2.3; -0.3] | -6.0 [-7.1; -5.0] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 300 | 76.4 % | 2.06 % | 0.55 % | 78 % [73; 83] | 3.8 % | 1.96 | 3.9 | 1.9 | 35 % | 21.6 % | 5.8 % | -4.5 [-5.0; -4.0] | -9.3 [-9.9; -8.6] | sí | **no** | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 75 | 300 | 75.9 % | 1.88 % | 0.53 % | 80 % [75; 84] | 3.0 % | 1.76 | 3.9 | 2.4 | 29 % | 22.2 % | 6.1 % | -5.0 [-5.5; -4.5] | -9.8 [-10.5; -9.1] | sí | **no** | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 70 | 300 | 75.7 % | 2.02 % | 0.55 % | 79 % [74; 84] | 3.6 % | 1.71 | 3.9 | 2.4 | 26 % | 22.2 % | 6.1 % | -5.2 [-5.7; -4.6] | -9.9 [-10.6; -9.2] | sí | **no** | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 65 | 300 | 75.7 % | 2.05 % | 0.56 % | 79 % [74; 84] | 3.7 % | 1.70 | 3.9 | 2.4 | 26 % | 22.2 % | 6.1 % | -5.2 [-5.7; -4.7] | -9.9 [-10.6; -9.3] | sí | **no** | sí | sí | **no** |
| MPC noche · 0,05 rescates · alarma 70 | 300 | 75.3 % | 2.00 % | 0.55 % | 79 % [74; 84] | 3.5 % | 1.68 | 3.9 | 2.5 | 25 % | 22.7 % | 6.3 % | -5.6 [-6.1; -5.0] | -10.3 [-11.0; -9.7] | sí | **no** | sí | sí | **no** |

**MPC noche · 0,1 rescates · alarma 75** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 1.88 % y bajo 54 0.53 %; S2 80 % de las personas [75; 84]; S3 3.0 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

**MPC noche · 0,1 rescates · alarma 70** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 2.02 % y bajo 54 0.55 %; S2 79 % de las personas [74; 84]; S3 3.6 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

**MPC noche · 0,1 rescates · alarma 65** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 2.05 % y bajo 54 0.56 %; S2 79 % de las personas [74; 84]; S3 3.7 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

**MPC noche · 0,05 rescates · alarma 70** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 2.00 % y bajo 54 0.55 %; S2 79 % de las personas [74; 84]; S3 3.5 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

### T12 (prioridad B)

1800 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 60 | 84.7 % | 3.61 % | 1.07 % | 52 % [39; 64] | 5.6 % | 3.25 | 3.3 | 0.9 | 37 % | 11.7 % | 2.0 % | +2.9 [+1.6; +4.2] | -1.8 [-3.0; -0.6] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 60 | 86.5 % | 4.78 % | 1.49 % | 42 % [30; 54] | 7.8 % | 4.10 | 3.2 | 0.9 | 43 % | 8.7 % | 1.4 % | +4.6 [+3.4; +5.8] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 60 | 81.8 % | 4.08 % | 1.24 % | 52 % [39; 64] | 14.7 % | 2.50 | 3.3 | 0.7 | 15 % | 14.1 % | 2.1 % | — | -4.6 [-5.8; -3.4] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 60 | 81.9 % | 6.47 % | 2.12 % | 22 % [13; 34] | 18.4 % | 2.94 | 3.3 | 0.9 | 18 % | 11.6 % | 2.0 % | +0.1 [-1.1; +1.3] | -4.5 [-6.0; -3.2] | **no** | **no** | **no** | **no** | sí |
| Reglas 500/1800 · sin alarmas de noche | 60 | 82.3 % | 7.00 % | 2.44 % | 38 % [27; 51] | 20.9 % | 4.55 | 3.3 | 0.4 | 21 % | 10.7 % | 1.5 % | +0.5 [-1.4; +2.2] | -4.2 [-6.1; -2.5] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 60 | 77.7 % | 1.67 % | 0.43 % | 87 % [76; 93] | 3.6 % | 1.78 | 3.8 | 1.9 | 34 % | 20.6 % | 5.3 % | -4.1 [-5.2; -3.1] | -8.8 [-10.0; -7.6] | sí | **no** | sí | sí | **no** |
| MPC noche · ≤ 1 rescate | 60 | 77.3 % | 1.58 % | 0.42 % | 87 % [76; 93] | 3.3 % | 1.52 | 3.9 | 2.4 | 26 % | 21.1 % | 5.4 % | -4.5 [-5.6; -3.5] | -9.2 [-10.5; -7.9] | sí | **no** | sí | sí | **no** |
| MPC noche · ≤ 2 rescates | 60 | 77.5 % | 1.61 % | 0.42 % | 87 % [76; 93] | 3.3 % | 1.54 | 3.9 | 2.4 | 26 % | 20.9 % | 5.4 % | -4.4 [-5.4; -3.4] | -9.0 [-10.4; -7.7] | sí | **no** | sí | sí | **no** |
| MPC noche · 1 colación | 60 | 78.7 % | 1.68 % | 0.47 % | 78 % [66; 87] | 2.6 % | 1.60 | 3.8 | 1.6 | 22 % | 19.6 % | 4.7 % | -3.1 [-4.2; -2.1] | -7.8 [-9.1; -6.5] | sí | **no** | sí | sí | **no** |
| MPC noche · 3 colaciones | 60 | 76.8 % | 1.56 % | 0.41 % | 85 % [74; 92] | 3.9 % | 1.43 | 3.9 | 3.0 | 26 % | 21.6 % | 5.6 % | -5.0 [-6.1; -4.0] | -9.7 [-11.0; -8.3] | sí | **no** | sí | sí | **no** |
| MPC noche · 4 comidas | 60 | 77.7 % | 1.14 % | 0.29 % | 92 % [82; 96] | 3.2 % | 1.14 | 4.3 | 2.3 | 24 % | 21.1 % | 5.3 % | -4.1 [-5.1; -3.1] | -8.7 [-10.1; -7.4] | sí | **no** | sí | sí | **no** |
| MPC noche · dormir 23:30 | 60 | 78.5 % | 1.64 % | 0.44 % | 85 % [74; 92] | 3.2 % | 1.57 | 3.9 | 2.3 | 25 % | 19.8 % | 4.8 % | -3.3 [-4.2; -2.5] | -8.0 [-9.2; -6.8] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 100 | 60 | 81.9 % | 6.47 % | 2.12 % | 22 % [13; 34] | 18.4 % | 2.94 | 3.3 | 0.9 | 18 % | 11.6 % | 2.0 % | +0.1 [-1.1; +1.3] | -4.5 [-6.0; -3.2] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 130 | 60 | 81.9 % | 6.47 % | 2.12 % | 22 % [13; 34] | 18.4 % | 2.94 | 3.3 | 0.9 | 18 % | 11.6 % | 2.0 % | +0.1 [-1.1; +1.3] | -4.5 [-6.0; -3.2] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche · 4 comidas | 60 | 83.7 % | 4.79 % | 1.52 % | 42 % [30; 54] | 15.9 % | 2.07 | 3.8 | 0.8 | 16 % | 11.5 % | 2.0 % | +1.9 [+0.7; +3.2] | -2.8 [-4.3; -1.3] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche · dormir 23:30 | 60 | 82.7 % | 5.85 % | 1.93 % | 28 % [19; 41] | 14.9 % | 2.92 | 3.3 | 0.9 | 15 % | 11.4 % | 1.9 % | +0.9 [-0.3; +2.2] | -3.7 [-5.2; -2.4] | **no** | **no** | **no** | **no** | sí |
