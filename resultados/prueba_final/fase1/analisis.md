# Análisis por prueba · final/fase1

Generado por `pruebas_finales/analizar.py` con las metas de `pruebas_finales/METAS.md`. Resultados **simulados**. Cada prueba se compara en los días que tienen todas sus estrategias.

## cohorte

### T1 (prioridad A)

3000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 100 | 60.3 % | 2.01 % | 0.25 % | 84 % [76; 90] | 1.3 % | 2.83 | 3.8 | 0.3 | 40 % | 37.7 % | 21.5 % | +0.6 [+0.2; +1.0] | -12.5 [-15.5; -9.5] | sí | **no** | sí | **no** | **no** |
| Reglas 500/1500 | 100 | 60.7 % | 1.99 % | 0.25 % | 84 % [76; 90] | 1.3 % | 2.82 | 3.8 | 0.3 | 39 % | 37.3 % | 21.1 % | +1.0 [+0.6; +1.4] | -12.0 [-15.0; -9.2] | sí | **no** | sí | **no** | **no** |
| Calculadora calibrada + stock | 100 | 72.7 % | 3.41 % | 0.37 % | 62 % [52; 71] | 3.1 % | 4.31 | 3.1 | 0.2 | 73 % | 23.9 % | 10.9 % | +13.0 [+10.2; +15.9] | -0.1 [-0.6; +0.5] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente | 100 | 69.8 % | 2.28 % | 0.22 % | 90 % [83; 94] | 1.2 % | 1.74 | 3.2 | 0.2 | 44 % | 27.9 % | 14.0 % | +10.1 [+7.6; +12.8] | -2.9 [-3.6; -2.2] | sí | **no** | sí | sí | **no** |
| Habitual (titulada) | 100 | 72.2 % | 2.94 % | 0.36 % | 74 % [65; 82] | 2.0 % | 3.79 | 3.3 | 0.4 | 64 % | 24.8 % | 10.9 % | +12.5 [+9.9; +15.4] | -0.5 [-1.0; -0.1] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada | 100 | 71.5 % | 3.12 % | 0.36 % | 73 % [64; 81] | 2.4 % | 2.14 | 3.3 | 0.3 | 49 % | 25.4 % | 11.9 % | +11.8 [+9.1; +14.6] | -1.2 [-1.6; -0.9] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 100 | 72.7 % | 4.17 % | 0.53 % | 49 % [39; 59] | 3.5 % | 2.75 | 3.2 | 0.4 | 58 % | 23.1 % | 10.6 % | +13.0 [+10.2; +16.0] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 100 | 71.0 % | 5.82 % | 0.51 % | 40 % [31; 50] | 10.4 % | 2.73 | 3.3 | 0.4 | 10 % | 23.2 % | 10.6 % | +11.2 [+8.7; +14.0] | -1.8 [-2.2; -1.4] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 70.5 % | 4.92 % | 0.43 % | 42 % [33; 52] | 6.4 % | 1.52 | 3.3 | 0.3 | 6 % | 24.6 % | 11.8 % | +10.8 [+8.2; +13.5] | -2.3 [-2.7; -1.8] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 100 | 59.7 % | 3.30 % | 0.31 % | 73 % [64; 81] | 4.4 % | 2.09 | 3.8 | 0.3 | 4 % | 37.0 % | 21.4 % | — | -13.0 [-16.0; -10.2] | sí | **no** | sí | **no** | sí |
| MPC final | 100 | 69.0 % | 1.03 % | 0.05 % | 100 % [96; 100] | 0.2 % | 1.45 | 4.1 | 2.0 | 49 % | 30.0 % | 15.9 % | +9.3 [+6.8; +11.9] | -3.7 [-4.3; -3.2] | sí | sí | sí | sí | **no** |

**MPC final** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 1.03 % y bajo 54 0.05 %; S2 100 % de las personas [96; 100]; S3 0.2 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.99 %, bajo 54 0.04 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.45 rescates, 4.1 bolos y 2.0 colaciones al día; 49 % de las noches con algún despertar.
- Nivel 3: no se juzga.

### T2 (prioridad A)

3000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 71.5 % | 3.12 % | 0.36 % | 73 % [64; 81] | 2.4 % | 2.14 | 3.3 | 0.3 | 49 % | 25.4 % | 11.9 % | +11.8 [+9.1; +14.6] | -1.2 [-1.6; -0.9] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 100 | 72.7 % | 4.17 % | 0.53 % | 49 % [39; 59] | 3.5 % | 2.75 | 3.2 | 0.4 | 58 % | 23.1 % | 10.6 % | +13.0 [+10.2; +16.0] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 100 | 71.0 % | 5.82 % | 0.51 % | 40 % [31; 50] | 10.4 % | 2.73 | 3.3 | 0.4 | 10 % | 23.2 % | 10.6 % | +11.2 [+8.7; +14.0] | -1.8 [-2.2; -1.4] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 70.5 % | 4.92 % | 0.43 % | 42 % [33; 52] | 6.4 % | 1.52 | 3.3 | 0.3 | 6 % | 24.6 % | 11.8 % | +10.8 [+8.2; +13.5] | -2.3 [-2.7; -1.8] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 100 | 59.7 % | 3.30 % | 0.31 % | 73 % [64; 81] | 4.4 % | 2.09 | 3.8 | 0.3 | 4 % | 37.0 % | 21.4 % | — | -13.0 [-16.0; -10.2] | sí | **no** | sí | **no** | sí |
| MPC final | 100 | 69.0 % | 1.03 % | 0.05 % | 100 % [96; 100] | 0.2 % | 1.45 | 4.1 | 2.0 | 49 % | 30.0 % | 15.9 % | +9.3 [+6.8; +11.9] | -3.7 [-4.3; -3.2] | sí | sí | sí | sí | **no** |
| MPC mejor | 100 | 66.8 % | 0.97 % | 0.04 % | 100 % [96; 100] | 0.2 % | 1.28 | 4.2 | 2.0 | 49 % | 32.3 % | 16.8 % | +7.1 [+4.8; +9.5] | -6.0 [-6.7; -5.2] | sí | sí | sí | sí | **no** |

### T3 (prioridad A)

3000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 71.5 % | 3.12 % | 0.36 % | 73 % [64; 81] | 2.4 % | 2.14 | 3.3 | 0.3 | 49 % | 25.4 % | 11.9 % | +11.8 [+9.1; +14.6] | -1.2 [-1.6; -0.9] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 100 | 72.7 % | 4.17 % | 0.53 % | 49 % [39; 59] | 3.5 % | 2.75 | 3.2 | 0.4 | 58 % | 23.1 % | 10.6 % | +13.0 [+10.2; +16.0] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 100 | 71.0 % | 5.82 % | 0.51 % | 40 % [31; 50] | 10.4 % | 2.73 | 3.3 | 0.4 | 10 % | 23.2 % | 10.6 % | +11.2 [+8.7; +14.0] | -1.8 [-2.2; -1.4] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 70.5 % | 4.92 % | 0.43 % | 42 % [33; 52] | 6.4 % | 1.52 | 3.3 | 0.3 | 6 % | 24.6 % | 11.8 % | +10.8 [+8.2; +13.5] | -2.3 [-2.7; -1.8] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 100 | 59.7 % | 3.30 % | 0.31 % | 73 % [64; 81] | 4.4 % | 2.09 | 3.8 | 0.3 | 4 % | 37.0 % | 21.4 % | — | -13.0 [-16.0; -10.2] | sí | **no** | sí | **no** | sí |
| MPC final | 100 | 69.0 % | 1.03 % | 0.05 % | 100 % [96; 100] | 0.2 % | 1.45 | 4.1 | 2.0 | 49 % | 30.0 % | 15.9 % | +9.3 [+6.8; +11.9] | -3.7 [-4.3; -3.2] | sí | sí | sí | sí | **no** |
| MPC final · ≤ 0,1 rescates nocturnos | 100 | 69.0 % | 1.03 % | 0.05 % | 100 % [96; 100] | 0.2 % | 1.44 | 4.1 | 2.0 | 48 % | 30.0 % | 15.9 % | +9.3 [+6.8; +11.9] | -3.7 [-4.3; -3.2] | sí | sí | sí | sí | **no** |

### T4 (prioridad A, días con ejercicio)

1366 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 67 | 71.9 % | 4.16 % | 0.61 % | 51 % [39; 62] | 4.1 % | 2.76 | 3.2 | 0.4 | 59 % | 24.0 % | 11.5 % | +10.6 [+8.2; +13.2] | -0.7 [-1.0; -0.3] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 67 | 72.6 % | 5.47 % | 0.86 % | 25 % [16; 37] | 5.7 % | 3.45 | 3.2 | 0.5 | 66 % | 22.0 % | 10.4 % | +11.3 [+8.7; +14.0] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 67 | 70.8 % | 7.37 % | 0.78 % | 24 % [15; 35] | 13.3 % | 3.40 | 3.2 | 0.5 | 13 % | 21.8 % | 10.3 % | +9.5 [+7.2; +12.1] | -1.7 [-2.3; -1.2] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 67 | 70.3 % | 6.58 % | 0.69 % | 24 % [15; 35] | 8.4 % | 1.95 | 3.2 | 0.4 | 8 % | 23.1 % | 11.3 % | +9.0 [+6.7; +11.6] | -2.2 [-2.8; -1.7] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 67 | 61.7 % | 4.73 % | 0.56 % | 58 % [46; 69] | 7.3 % | 2.62 | 3.6 | 0.3 | 7 % | 33.5 % | 19.1 % | — | -11.3 [-14.0; -8.7] | **no** | **no** | sí | **no** | sí |
| MPC final | 67 | 68.8 % | 1.24 % | 0.07 % | 100 % [95; 100] | 0.5 % | 1.70 | 3.9 | 2.0 | 54 % | 30.0 % | 16.5 % | +7.6 [+5.2; +10.1] | -3.7 [-4.5; -3.0] | sí | sí | sí | sí | **no** |
| MPC final · ejercicio 180 min antes | 67 | 69.0 % | 1.26 % | 0.07 % | 100 % [95; 100] | 0.5 % | 1.70 | 3.9 | 2.0 | 54 % | 29.7 % | 16.3 % | +7.8 [+5.4; +10.3] | -3.5 [-4.3; -2.7] | sí | sí | sí | sí | **no** |
| Calculadora inteligente anclada · ejercicio 180 min antes | 67 | 71.9 % | 4.16 % | 0.61 % | 51 % [39; 62] | 4.1 % | 2.76 | 3.2 | 0.4 | 59 % | 24.0 % | 11.5 % | +10.6 [+8.2; +13.2] | -0.7 [-1.0; -0.3] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio 90 min antes | 67 | 69.9 % | 2.04 % | 0.27 % | 94 % [86; 98] | 3.4 % | 2.11 | 3.9 | 2.0 | 58 % | 28.1 % | 15.2 % | +8.6 [+6.2; +11.1] | -2.7 [-3.3; -2.1] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio 90 min antes | 67 | 71.9 % | 4.58 % | 0.75 % | 40 % [29; 52] | 5.3 % | 2.99 | 3.2 | 0.4 | 61 % | 23.5 % | 11.1 % | +10.7 [+8.2; +13.3] | -0.6 [-1.0; -0.3] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio 45 min antes | 67 | 69.8 % | 3.03 % | 0.48 % | 90 % [80; 95] | 5.2 % | 2.61 | 4.0 | 2.0 | 62 % | 27.1 % | 14.5 % | +8.6 [+6.2; +11.2] | -2.7 [-3.2; -2.2] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio 45 min antes | 67 | 71.9 % | 5.05 % | 0.87 % | 30 % [20; 42] | 5.9 % | 3.21 | 3.2 | 0.5 | 63 % | 23.1 % | 10.8 % | +10.6 [+8.2; +13.3] | -0.6 [-1.0; -0.3] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio sin anunciar | 67 | 70.3 % | 2.89 % | 0.46 % | 88 % [78; 94] | 5.1 % | 2.52 | 4.0 | 2.0 | 62 % | 26.8 % | 13.9 % | +9.0 [+6.7; +11.6] | -2.2 [-2.8; -1.7] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio sin anunciar | 67 | 71.8 % | 5.13 % | 0.88 % | 30 % [20; 42] | 6.5 % | 3.28 | 3.2 | 0.4 | 65 % | 23.0 % | 10.7 % | +10.6 [+8.1; +13.3] | -0.7 [-1.0; -0.4] | **no** | **no** | sí | **no** | **no** |

### T5 (prioridad B, días con ejercicio)

1366 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 67 | 71.9 % | 4.16 % | 0.61 % | 51 % [39; 62] | 4.1 % | 2.76 | 3.2 | 0.4 | 59 % | 24.0 % | 11.5 % | +10.6 [+8.2; +13.2] | -0.7 [-1.0; -0.3] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 67 | 72.6 % | 5.47 % | 0.86 % | 25 % [16; 37] | 5.7 % | 3.45 | 3.2 | 0.5 | 66 % | 22.0 % | 10.4 % | +11.3 [+8.7; +14.0] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 67 | 70.8 % | 7.37 % | 0.78 % | 24 % [15; 35] | 13.3 % | 3.40 | 3.2 | 0.5 | 13 % | 21.8 % | 10.3 % | +9.5 [+7.2; +12.1] | -1.7 [-2.3; -1.2] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 67 | 70.3 % | 6.58 % | 0.69 % | 24 % [15; 35] | 8.4 % | 1.95 | 3.2 | 0.4 | 8 % | 23.1 % | 11.3 % | +9.0 [+6.7; +11.6] | -2.2 [-2.8; -1.7] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 67 | 61.7 % | 4.73 % | 0.56 % | 58 % [46; 69] | 7.3 % | 2.62 | 3.6 | 0.3 | 7 % | 33.5 % | 19.1 % | — | -11.3 [-14.0; -8.7] | **no** | **no** | sí | **no** | sí |
| MPC final | 67 | 68.8 % | 1.24 % | 0.07 % | 100 % [95; 100] | 0.5 % | 1.70 | 3.9 | 2.0 | 54 % | 30.0 % | 16.5 % | +7.6 [+5.2; +10.1] | -3.7 [-4.5; -3.0] | sí | sí | sí | sí | **no** |
| MPC final · ejercicio solo hora y tipo | 67 | 68.7 % | 1.21 % | 0.07 % | 100 % [95; 100] | 0.5 % | 1.66 | 3.9 | 2.0 | 53 % | 30.1 % | 16.6 % | +7.5 [+5.2; +10.0] | -3.8 [-4.6; -3.0] | sí | sí | sí | sí | **no** |

### T6 (prioridad B, días con ejercicio)

1366 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 67 | 71.9 % | 4.16 % | 0.61 % | 51 % [39; 62] | 4.1 % | 2.76 | 3.2 | 0.4 | 59 % | 24.0 % | 11.5 % | +10.6 [+8.2; +13.2] | -0.7 [-1.0; -0.3] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 67 | 72.6 % | 5.47 % | 0.86 % | 25 % [16; 37] | 5.7 % | 3.45 | 3.2 | 0.5 | 66 % | 22.0 % | 10.4 % | +11.3 [+8.7; +14.0] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 67 | 70.8 % | 7.37 % | 0.78 % | 24 % [15; 35] | 13.3 % | 3.40 | 3.2 | 0.5 | 13 % | 21.8 % | 10.3 % | +9.5 [+7.2; +12.1] | -1.7 [-2.3; -1.2] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 67 | 70.3 % | 6.58 % | 0.69 % | 24 % [15; 35] | 8.4 % | 1.95 | 3.2 | 0.4 | 8 % | 23.1 % | 11.3 % | +9.0 [+6.7; +11.6] | -2.2 [-2.8; -1.7] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 67 | 61.7 % | 4.73 % | 0.56 % | 58 % [46; 69] | 7.3 % | 2.62 | 3.6 | 0.3 | 7 % | 33.5 % | 19.1 % | — | -11.3 [-14.0; -8.7] | **no** | **no** | sí | **no** | sí |
| MPC final | 67 | 68.8 % | 1.24 % | 0.07 % | 100 % [95; 100] | 0.5 % | 1.70 | 3.9 | 2.0 | 54 % | 30.0 % | 16.5 % | +7.6 [+5.2; +10.1] | -3.7 [-4.5; -3.0] | sí | sí | sí | sí | **no** |
| MPC final · sesión no ocurre | 67 | 63.5 % | 0.55 % | 0.01 % | 100 % [95; 100] | 0.1 % | 1.01 | 4.5 | 2.0 | 36 % | 36.0 % | 20.6 % | +2.3 [+0.1; +4.5] | -9.0 [-10.3; -7.7] | sí | sí | sí | sí | **no** |
| Calculadora inteligente anclada · sesión no ocurre | 67 | 68.4 % | 1.79 % | 0.14 % | 82 % [71; 89] | 0.8 % | 1.45 | 3.4 | 0.3 | 38 % | 29.8 % | 14.4 % | +7.3 [+5.0; +9.7] | -4.0 [-5.0; -3.0] | sí | **no** | sí | sí | **no** |
| MPC final · sesión se atrasa | 67 | 65.3 % | 2.06 % | 0.37 % | 97 % [90; 99] | 4.9 % | 2.02 | 4.3 | 2.0 | 58 % | 32.7 % | 19.0 % | +4.0 [+1.7; +6.3] | -7.3 [-8.2; -6.4] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · sesión se atrasa | 67 | 69.4 % | 4.39 % | 0.76 % | 51 % [39; 62] | 8.7 % | 2.86 | 3.3 | 0.4 | 64 % | 26.2 % | 12.8 % | +8.2 [+5.9; +10.7] | -3.0 [-3.6; -2.5] | **no** | **no** | **no** | **no** | **no** |

### T7 (prioridad B)

600 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 20 | 72.3 % | 3.45 % | 0.41 % | 60 % [39; 78] | 3.3 % | 2.39 | 3.2 | 0.3 | 53 % | 24.3 % | 11.6 % | +10.9 [+6.5; +15.8] | -1.1 [-2.0; -0.4] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 20 | 73.4 % | 4.35 % | 0.56 % | 40 % [22; 61] | 4.0 % | 2.93 | 3.2 | 0.4 | 61 % | 22.2 % | 10.5 % | +12.1 [+7.6; +16.9] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 20 | 71.0 % | 7.09 % | 0.63 % | 35 % [18; 57] | 14.0 % | 2.98 | 3.2 | 0.4 | 14 % | 21.9 % | 10.1 % | +9.7 [+5.5; +14.2] | -2.4 [-3.3; -1.5] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 20 | 70.6 % | 5.97 % | 0.52 % | 30 % [15; 52] | 9.2 % | 1.68 | 3.2 | 0.3 | 9 % | 23.5 % | 11.5 % | +9.2 [+4.9; +13.9] | -2.9 [-3.7; -2.0] | **no** | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 20 | 61.4 % | 3.54 % | 0.28 % | 70 % [48; 85] | 4.7 % | 2.24 | 3.7 | 0.2 | 4 % | 35.1 % | 20.5 % | — | -12.1 [-16.9; -7.6] | sí | **no** | sí | **no** | sí |
| MPC final | 20 | 69.4 % | 1.07 % | 0.05 % | 100 % [84; 100] | 0.2 % | 1.55 | 4.0 | 2.0 | 50 % | 29.5 % | 16.3 % | +8.1 [+4.0; +12.5] | -4.0 [-5.1; -2.8] | sí | **no** | sí | sí | **no** |
| MPC final · TBR ≤ 6 % | 20 | 70.3 % | 1.48 % | 0.07 % | 100 % [84; 100] | 0.3 % | 1.70 | 4.0 | 2.0 | 55 % | 28.2 % | 15.2 % | +8.9 [+4.8; +13.4] | -3.2 [-4.0; -2.2] | sí | **no** | sí | sí | **no** |
| MPC final · TBR ≤ 8 % | 20 | 70.8 % | 1.60 % | 0.10 % | 100 % [84; 100] | 0.5 % | 1.80 | 4.0 | 2.0 | 56 % | 27.6 % | 14.7 % | +9.4 [+5.2; +13.9] | -2.6 [-3.5; -1.8] | sí | **no** | sí | sí | **no** |

### T8 (prioridad B)

3000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 71.5 % | 3.12 % | 0.36 % | 73 % [64; 81] | 2.4 % | 2.14 | 3.3 | 0.3 | 49 % | 25.4 % | 11.9 % | +11.8 [+9.1; +14.6] | -1.2 [-1.6; -0.9] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 100 | 72.7 % | 4.17 % | 0.53 % | 49 % [39; 59] | 3.5 % | 2.75 | 3.2 | 0.4 | 58 % | 23.1 % | 10.6 % | +13.0 [+10.2; +16.0] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 100 | 71.0 % | 5.82 % | 0.51 % | 40 % [31; 50] | 10.4 % | 2.73 | 3.3 | 0.4 | 10 % | 23.2 % | 10.6 % | +11.2 [+8.7; +14.0] | -1.8 [-2.2; -1.4] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 70.5 % | 4.92 % | 0.43 % | 42 % [33; 52] | 6.4 % | 1.52 | 3.3 | 0.3 | 6 % | 24.6 % | 11.8 % | +10.8 [+8.2; +13.5] | -2.3 [-2.7; -1.8] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 100 | 59.7 % | 3.30 % | 0.31 % | 73 % [64; 81] | 4.4 % | 2.09 | 3.8 | 0.3 | 4 % | 37.0 % | 21.4 % | — | -13.0 [-16.0; -10.2] | sí | **no** | sí | **no** | sí |
| MPC final | 100 | 69.0 % | 1.03 % | 0.05 % | 100 % [96; 100] | 0.2 % | 1.45 | 4.1 | 2.0 | 49 % | 30.0 % | 15.9 % | +9.3 [+6.8; +11.9] | -3.7 [-4.3; -3.2] | sí | sí | sí | sí | **no** |
| MPC final · comidas irregulares | 100 | 71.8 % | 0.99 % | 0.06 % | 100 % [96; 100] | 0.3 % | 1.42 | 3.9 | 2.0 | 47 % | 27.2 % | 14.2 % | +12.1 [+9.6; +14.9] | -0.9 [-1.5; -0.4] | sí | sí | sí | sí | **no** |
| Calculadora inteligente anclada · comidas irregulares | 100 | 74.3 % | 2.81 % | 0.37 % | 81 % [72; 87] | 2.1 % | 2.03 | 2.9 | 0.4 | 44 % | 22.9 % | 10.4 % | +14.6 [+11.9; +17.6] | +1.6 [+1.2; +2.0] | sí | **no** | sí | **no** | **no** |

### T9 (prioridad C)

3000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 71.5 % | 3.12 % | 0.36 % | 73 % [64; 81] | 2.4 % | 2.14 | 3.3 | 0.3 | 49 % | 25.4 % | 11.9 % | +11.8 [+9.1; +14.6] | -1.2 [-1.6; -0.9] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 100 | 72.7 % | 4.17 % | 0.53 % | 49 % [39; 59] | 3.5 % | 2.75 | 3.2 | 0.4 | 58 % | 23.1 % | 10.6 % | +13.0 [+10.2; +16.0] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 100 | 71.0 % | 5.82 % | 0.51 % | 40 % [31; 50] | 10.4 % | 2.73 | 3.3 | 0.4 | 10 % | 23.2 % | 10.6 % | +11.2 [+8.7; +14.0] | -1.8 [-2.2; -1.4] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 70.5 % | 4.92 % | 0.43 % | 42 % [33; 52] | 6.4 % | 1.52 | 3.3 | 0.3 | 6 % | 24.6 % | 11.8 % | +10.8 [+8.2; +13.5] | -2.3 [-2.7; -1.8] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 100 | 59.7 % | 3.30 % | 0.31 % | 73 % [64; 81] | 4.4 % | 2.09 | 3.8 | 0.3 | 4 % | 37.0 % | 21.4 % | — | -13.0 [-16.0; -10.2] | sí | **no** | sí | **no** | sí |
| MPC final | 100 | 69.0 % | 1.03 % | 0.05 % | 100 % [96; 100] | 0.2 % | 1.45 | 4.1 | 2.0 | 49 % | 30.0 % | 15.9 % | +9.3 [+6.8; +11.9] | -3.7 [-4.3; -3.2] | sí | sí | sí | sí | **no** |
| MPC final · sensor peor | 100 | 67.5 % | 1.95 % | 0.17 % | 97 % [92; 99] | 1.3 % | 2.17 | 4.4 | 2.0 | 66 % | 30.5 % | 15.9 % | +7.8 [+5.4; +10.4] | -5.2 [-5.8; -4.6] | sí | sí | sí | **no** | **no** |
| Calculadora inteligente anclada · sensor peor | 100 | 68.9 % | 3.85 % | 0.64 % | 58 % [48; 67] | 4.9 % | 2.85 | 3.4 | 0.3 | 61 % | 27.2 % | 12.8 % | +9.2 [+6.6; +12.0] | -3.8 [-4.3; -3.4] | sí | **no** | sí | **no** | **no** |

### T11 (prioridad A)

3000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 71.5 % | 3.12 % | 0.36 % | 73 % [64; 81] | 2.4 % | 2.14 | 3.3 | 0.3 | 49 % | 25.4 % | 11.9 % | +11.8 [+9.1; +14.6] | -1.2 [-1.6; -0.9] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 100 | 72.7 % | 4.17 % | 0.53 % | 49 % [39; 59] | 3.5 % | 2.75 | 3.2 | 0.4 | 58 % | 23.1 % | 10.6 % | +13.0 [+10.2; +16.0] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 100 | 71.0 % | 5.82 % | 0.51 % | 40 % [31; 50] | 10.4 % | 2.73 | 3.3 | 0.4 | 10 % | 23.2 % | 10.6 % | +11.2 [+8.7; +14.0] | -1.8 [-2.2; -1.4] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 70.5 % | 4.92 % | 0.43 % | 42 % [33; 52] | 6.4 % | 1.52 | 3.3 | 0.3 | 6 % | 24.6 % | 11.8 % | +10.8 [+8.2; +13.5] | -2.3 [-2.7; -1.8] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 100 | 59.7 % | 3.30 % | 0.31 % | 73 % [64; 81] | 4.4 % | 2.09 | 3.8 | 0.3 | 4 % | 37.0 % | 21.4 % | — | -13.0 [-16.0; -10.2] | sí | **no** | sí | **no** | sí |
| MPC final | 100 | 69.0 % | 1.03 % | 0.05 % | 100 % [96; 100] | 0.2 % | 1.45 | 4.1 | 2.0 | 49 % | 30.0 % | 15.9 % | +9.3 [+6.8; +11.9] | -3.7 [-4.3; -3.2] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 75 | 100 | 68.7 % | 0.89 % | 0.05 % | 100 % [96; 100] | 0.1 % | 1.24 | 4.1 | 2.5 | 31 % | 30.4 % | 16.0 % | +9.0 [+6.6; +11.6] | -4.0 [-4.6; -3.4] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 70 | 100 | 68.8 % | 0.91 % | 0.05 % | 100 % [96; 100] | 0.1 % | 1.20 | 4.1 | 2.5 | 27 % | 30.2 % | 16.0 % | +9.1 [+6.7; +11.7] | -3.9 [-4.5; -3.3] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 65 | 100 | 68.9 % | 0.91 % | 0.05 % | 100 % [96; 100] | 0.1 % | 1.18 | 4.1 | 2.5 | 26 % | 30.2 % | 15.9 % | +9.2 [+6.7; +11.8] | -3.9 [-4.5; -3.3] | sí | sí | sí | sí | **no** |
| MPC noche · 0,05 rescates · alarma 70 | 100 | 68.6 % | 0.91 % | 0.05 % | 100 % [96; 100] | 0.1 % | 1.18 | 4.1 | 2.6 | 26 % | 30.5 % | 16.0 % | +8.9 [+6.4; +11.5] | -4.1 [-4.8; -3.5] | sí | sí | sí | sí | **no** |

**MPC noche · 0,1 rescates · alarma 75** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.89 % y bajo 54 0.05 %; S2 100 % de las personas [96; 100]; S3 0.1 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.86 %, bajo 54 0.04 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.24 rescates, 4.1 bolos y 2.5 colaciones al día; 31 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**MPC noche · 0,1 rescates · alarma 70** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.91 % y bajo 54 0.05 %; S2 100 % de las personas [96; 100]; S3 0.1 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.87 %, bajo 54 0.05 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.20 rescates, 4.1 bolos y 2.5 colaciones al día; 27 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**MPC noche · 0,1 rescates · alarma 65** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.91 % y bajo 54 0.05 %; S2 100 % de las personas [96; 100]; S3 0.1 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.87 %, bajo 54 0.04 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.18 rescates, 4.1 bolos y 2.5 colaciones al día; 26 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**MPC noche · 0,05 rescates · alarma 70** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.91 % y bajo 54 0.05 %; S2 100 % de las personas [96; 100]; S3 0.1 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.87 %, bajo 54 0.05 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.18 rescates, 4.1 bolos y 2.6 colaciones al día; 26 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**Elección de la noche (METAS.md, sección 7, regla 5): MPC noche · 0,05 rescates · alarma 70** — ninguno cumple el nivel 2; es el de menos noches con despertar (26 %)

### T12 (prioridad B)

600 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 20 | 72.3 % | 3.45 % | 0.41 % | 60 % [39; 78] | 3.3 % | 2.39 | 3.2 | 0.3 | 53 % | 24.3 % | 11.6 % | +10.9 [+6.5; +15.8] | -1.1 [-2.0; -0.4] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 20 | 73.4 % | 4.35 % | 0.56 % | 40 % [22; 61] | 4.0 % | 2.93 | 3.2 | 0.4 | 61 % | 22.2 % | 10.5 % | +12.1 [+7.6; +16.9] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 20 | 71.0 % | 7.09 % | 0.63 % | 35 % [18; 57] | 14.0 % | 2.98 | 3.2 | 0.4 | 14 % | 21.9 % | 10.1 % | +9.7 [+5.5; +14.2] | -2.4 [-3.3; -1.5] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 20 | 70.6 % | 5.97 % | 0.52 % | 30 % [15; 52] | 9.2 % | 1.68 | 3.2 | 0.3 | 9 % | 23.5 % | 11.5 % | +9.2 [+4.9; +13.9] | -2.9 [-3.7; -2.0] | **no** | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 20 | 61.4 % | 3.54 % | 0.28 % | 70 % [48; 85] | 4.7 % | 2.24 | 3.7 | 0.2 | 4 % | 35.1 % | 20.5 % | — | -12.1 [-16.9; -7.6] | sí | **no** | sí | **no** | sí |
| MPC final | 20 | 69.4 % | 1.07 % | 0.05 % | 100 % [84; 100] | 0.2 % | 1.55 | 4.0 | 2.0 | 50 % | 29.5 % | 16.3 % | +8.1 [+4.0; +12.5] | -4.0 [-5.1; -2.8] | sí | **no** | sí | sí | **no** |
| MPC noche · ≤ 1 rescate | 20 | 68.8 % | 0.92 % | 0.05 % | 100 % [84; 100] | 0.2 % | 1.26 | 4.0 | 2.5 | 28 % | 30.3 % | 16.8 % | +7.4 [+3.4; +11.7] | -4.6 [-5.9; -3.4] | sí | **no** | sí | sí | **no** |
| MPC noche · ≤ 2 rescates | 20 | 69.0 % | 0.97 % | 0.05 % | 100 % [84; 100] | 0.2 % | 1.30 | 4.0 | 2.6 | 30 % | 30.1 % | 16.5 % | +7.6 [+3.6; +12.0] | -4.5 [-5.7; -3.2] | sí | **no** | sí | sí | **no** |
| MPC noche · 1 colación | 20 | 69.4 % | 0.95 % | 0.06 % | 100 % [84; 100] | 0.0 % | 1.26 | 3.9 | 1.7 | 19 % | 29.6 % | 15.8 % | +8.1 [+3.9; +12.6] | -4.0 [-5.3; -2.7] | sí | **no** | sí | sí | **no** |
| MPC noche · 3 colaciones | 20 | 68.6 % | 0.89 % | 0.05 % | 100 % [84; 100] | 0.2 % | 1.26 | 4.0 | 3.2 | 34 % | 30.5 % | 17.0 % | +7.3 [+3.3; +11.5] | -4.8 [-6.0; -3.5] | sí | **no** | sí | **no** | **no** |
| MPC noche · 4 comidas | 20 | 70.1 % | 0.41 % | 0.02 % | 100 % [84; 100] | 0.2 % | 0.73 | 4.6 | 2.6 | 27 % | 29.5 % | 14.3 % | +8.7 [+4.5; +13.4] | -3.4 [-4.9; -1.8] | sí | **no** | sí | sí | **no** |
| MPC noche · dormir 23:30 | 20 | 70.3 % | 1.20 % | 0.06 % | 100 % [84; 100] | 0.0 % | 1.37 | 4.0 | 2.6 | 27 % | 28.5 % | 15.6 % | +8.9 [+4.6; +13.5] | -3.1 [-4.1; -2.2] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 100 | 20 | 70.6 % | 5.97 % | 0.52 % | 30 % [15; 52] | 9.2 % | 1.68 | 3.2 | 0.3 | 9 % | 23.5 % | 11.5 % | +9.2 [+4.9; +13.9] | -2.9 [-3.7; -2.0] | **no** | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 130 | 20 | 70.6 % | 5.97 % | 0.52 % | 30 % [15; 52] | 9.2 % | 1.68 | 3.2 | 0.3 | 9 % | 23.5 % | 11.5 % | +9.2 [+4.9; +13.9] | -2.9 [-3.7; -2.0] | **no** | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · 4 comidas | 20 | 72.4 % | 4.24 % | 0.31 % | 50 % [30; 70] | 7.0 % | 0.99 | 3.8 | 0.3 | 7 % | 23.4 % | 10.0 % | +11.0 [+6.6; +15.9] | -1.1 [-2.3; +0.1] | **no** | **no** | sí | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · dormir 23:30 | 20 | 72.6 % | 3.80 % | 0.44 % | 55 % [34; 74] | 0.8 % | 1.80 | 3.2 | 0.7 | 0 % | 23.6 % | 11.5 % | +11.2 [+6.8; +16.0] | -0.8 [-1.7; -0.1] | sí | **no** | sí | sí | sí |

## uva

### T1 (prioridad A)

3000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 100 | 72.0 % | 1.96 % | 0.27 % | 84 % [76; 90] | 3.5 % | 2.68 | 3.6 | 0.2 | 42 % | 26.0 % | 6.9 % | -4.0 [-5.9; -2.2] | -5.7 [-7.9; -3.7] | sí | **no** | sí | **no** | **no** |
| Reglas 500/1500 | 100 | 72.5 % | 2.03 % | 0.30 % | 81 % [72; 87] | 3.7 % | 2.76 | 3.6 | 0.2 | 42 % | 25.5 % | 6.9 % | -3.5 [-5.3; -1.8] | -5.3 [-7.2; -3.4] | sí | **no** | sí | **no** | **no** |
| Calculadora calibrada + stock | 100 | 75.4 % | 3.13 % | 0.49 % | 68 % [58; 76] | 6.6 % | 3.84 | 3.4 | 0.1 | 55 % | 21.4 % | 6.9 % | -0.6 [-2.6; +1.3] | -2.3 [-3.9; -1.0] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente | 100 | 67.5 % | 1.89 % | 0.29 % | 82 % [73; 88] | 2.3 % | 1.37 | 3.7 | 0.2 | 26 % | 30.6 % | 10.9 % | -8.5 [-11.2; -5.9] | -10.2 [-12.9; -7.7] | sí | **no** | sí | sí | **no** |
| Habitual (titulada) | 100 | 76.9 % | 1.58 % | 0.21 % | 93 % [86; 97] | 3.6 % | 2.41 | 3.5 | 0.2 | 44 % | 21.5 % | 6.4 % | +0.9 [+0.5; +1.3] | -0.9 [-1.8; +0.0] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada | 100 | 75.1 % | 1.74 % | 0.23 % | 89 % [81; 94] | 3.4 % | 1.41 | 3.6 | 0.2 | 33 % | 23.1 % | 6.9 % | -0.9 [-1.7; -0.0] | -2.6 [-3.7; -1.7] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 100 | 77.8 % | 2.53 % | 0.38 % | 77 % [68; 84] | 5.9 % | 1.92 | 3.4 | 0.3 | 41 % | 19.7 % | 5.8 % | +1.7 [+0.8; +2.6] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 100 | 76.0 % | 3.15 % | 0.61 % | 67 % [57; 75] | 15.3 % | 1.65 | 3.5 | 0.2 | 15 % | 20.8 % | 6.3 % | — | -1.7 [-2.6; -0.8] | sí | **no** | **no** | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 74.4 % | 2.70 % | 0.46 % | 73 % [64; 81] | 10.1 % | 0.97 | 3.6 | 0.2 | 10 % | 22.9 % | 6.8 % | -1.6 [-2.4; -0.8] | -3.3 [-4.4; -2.3] | sí | **no** | **no** | sí | **no** |
| Reglas 500/1800 · sin alarmas de noche | 100 | 70.8 % | 3.74 % | 0.73 % | 62 % [52; 71] | 16.1 % | 1.95 | 3.6 | 0.2 | 16 % | 25.4 % | 6.8 % | -5.2 [-6.9; -3.5] | -6.9 [-9.0; -5.0] | sí | **no** | **no** | sí | **no** |
| MPC final | 100 | 75.6 % | 1.23 % | 0.15 % | 96 % [90; 98] | 3.9 % | 1.19 | 4.5 | 1.8 | 46 % | 23.2 % | 6.9 % | -0.4 [-1.5; +0.5] | -2.2 [-3.3; -1.1] | sí | sí | sí | sí | **no** |

**MPC final** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 1.23 % y bajo 54 0.15 %; S2 96 % de las personas [90; 98]; S3 3.9 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 1.16 %, bajo 54 0.13 %, S2 96 %.
- Nivel 2 (carga): **no cumple** — 1.19 rescates, 4.5 bolos y 1.8 colaciones al día; 46 % de las noches con algún despertar.
- Nivel 3: no se juzga.

### T2 (prioridad A)

3000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 75.1 % | 1.74 % | 0.23 % | 89 % [81; 94] | 3.4 % | 1.41 | 3.6 | 0.2 | 33 % | 23.1 % | 6.9 % | -0.9 [-1.7; -0.0] | -2.6 [-3.7; -1.7] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 100 | 77.8 % | 2.53 % | 0.38 % | 77 % [68; 84] | 5.9 % | 1.92 | 3.4 | 0.3 | 41 % | 19.7 % | 5.8 % | +1.7 [+0.8; +2.6] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 100 | 76.0 % | 3.15 % | 0.61 % | 67 % [57; 75] | 15.3 % | 1.65 | 3.5 | 0.2 | 15 % | 20.8 % | 6.3 % | — | -1.7 [-2.6; -0.8] | sí | **no** | **no** | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 74.4 % | 2.70 % | 0.46 % | 73 % [64; 81] | 10.1 % | 0.97 | 3.6 | 0.2 | 10 % | 22.9 % | 6.8 % | -1.6 [-2.4; -0.8] | -3.3 [-4.4; -2.3] | sí | **no** | **no** | sí | **no** |
| Reglas 500/1800 · sin alarmas de noche | 100 | 70.8 % | 3.74 % | 0.73 % | 62 % [52; 71] | 16.1 % | 1.95 | 3.6 | 0.2 | 16 % | 25.4 % | 6.8 % | -5.2 [-6.9; -3.5] | -6.9 [-9.0; -5.0] | sí | **no** | **no** | sí | **no** |
| MPC final | 100 | 75.6 % | 1.23 % | 0.15 % | 96 % [90; 98] | 3.9 % | 1.19 | 4.5 | 1.8 | 46 % | 23.2 % | 6.9 % | -0.4 [-1.5; +0.5] | -2.2 [-3.3; -1.1] | sí | sí | sí | sí | **no** |
| MPC mejor | 100 | 74.9 % | 1.10 % | 0.13 % | 100 % [96; 100] | 3.3 % | 0.93 | 4.5 | 1.8 | 45 % | 24.0 % | 7.3 % | -1.1 [-2.2; -0.2] | -2.8 [-4.0; -1.8] | sí | sí | sí | sí | **no** |

### T3 (prioridad A)

3000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 75.1 % | 1.74 % | 0.23 % | 89 % [81; 94] | 3.4 % | 1.41 | 3.6 | 0.2 | 33 % | 23.1 % | 6.9 % | -0.9 [-1.7; -0.0] | -2.6 [-3.7; -1.7] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 100 | 77.8 % | 2.53 % | 0.38 % | 77 % [68; 84] | 5.9 % | 1.92 | 3.4 | 0.3 | 41 % | 19.7 % | 5.8 % | +1.7 [+0.8; +2.6] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 100 | 76.0 % | 3.15 % | 0.61 % | 67 % [57; 75] | 15.3 % | 1.65 | 3.5 | 0.2 | 15 % | 20.8 % | 6.3 % | — | -1.7 [-2.6; -0.8] | sí | **no** | **no** | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 74.4 % | 2.70 % | 0.46 % | 73 % [64; 81] | 10.1 % | 0.97 | 3.6 | 0.2 | 10 % | 22.9 % | 6.8 % | -1.6 [-2.4; -0.8] | -3.3 [-4.4; -2.3] | sí | **no** | **no** | sí | **no** |
| Reglas 500/1800 · sin alarmas de noche | 100 | 70.8 % | 3.74 % | 0.73 % | 62 % [52; 71] | 16.1 % | 1.95 | 3.6 | 0.2 | 16 % | 25.4 % | 6.8 % | -5.2 [-6.9; -3.5] | -6.9 [-9.0; -5.0] | sí | **no** | **no** | sí | **no** |
| MPC final | 100 | 75.6 % | 1.23 % | 0.15 % | 96 % [90; 98] | 3.9 % | 1.19 | 4.5 | 1.8 | 46 % | 23.2 % | 6.9 % | -0.4 [-1.5; +0.5] | -2.2 [-3.3; -1.1] | sí | sí | sí | sí | **no** |
| MPC final · ≤ 0,1 rescates nocturnos | 100 | 75.4 % | 1.17 % | 0.14 % | 98 % [93; 99] | 3.5 % | 1.14 | 4.5 | 1.8 | 43 % | 23.4 % | 7.1 % | -0.6 [-1.7; +0.3] | -2.4 [-3.5; -1.3] | sí | sí | sí | sí | **no** |

### T7 (prioridad B)

600 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 20 | 69.4 % | 1.39 % | 0.22 % | 90 % [70; 97] | 5.3 % | 1.21 | 3.8 | 0.1 | 30 % | 29.3 % | 8.6 % | -1.4 [-3.4; +0.7] | -4.7 [-8.4; -1.7] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 20 | 74.1 % | 2.21 % | 0.40 % | 75 % [53; 89] | 8.8 % | 1.74 | 3.6 | 0.2 | 41 % | 23.7 % | 6.8 % | +3.3 [+0.9; +5.9] | — | sí | **no** | **no** | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 20 | 70.8 % | 2.83 % | 0.65 % | 75 % [53; 89] | 17.3 % | 1.42 | 3.7 | 0.2 | 17 % | 26.4 % | 7.6 % | — | -3.3 [-5.9; -0.9] | sí | **no** | **no** | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 20 | 68.7 % | 2.22 % | 0.49 % | 80 % [58; 92] | 12.2 % | 0.81 | 3.8 | 0.1 | 12 % | 29.1 % | 8.6 % | -2.0 [-4.1; +0.2] | -5.4 [-9.1; -2.3] | sí | **no** | **no** | sí | **no** |
| Reglas 500/1800 · sin alarmas de noche | 20 | 64.3 % | 3.52 % | 0.67 % | 60 % [39; 78] | 16.8 % | 1.78 | 3.9 | 0.1 | 17 % | 32.2 % | 9.1 % | -6.4 [-10.0; -3.0] | -9.8 [-14.4; -5.7] | sí | **no** | **no** | sí | **no** |
| MPC final | 20 | 68.7 % | 1.03 % | 0.11 % | 95 % [76; 99] | 3.8 % | 1.04 | 4.8 | 1.7 | 43 % | 30.3 % | 9.0 % | -2.1 [-5.3; +0.7] | -5.4 [-8.5; -2.7] | sí | **no** | sí | sí | **no** |
| MPC final · TBR ≤ 6 % | 20 | 70.6 % | 1.17 % | 0.14 % | 95 % [76; 99] | 5.0 % | 1.10 | 4.8 | 1.6 | 46 % | 28.2 % | 8.0 % | -0.1 [-2.3; +1.8] | -3.5 [-5.8; -1.3] | sí | **no** | sí | sí | **no** |
| MPC final · TBR ≤ 8 % | 20 | 71.5 % | 1.23 % | 0.19 % | 95 % [76; 99] | 7.0 % | 1.15 | 4.8 | 1.5 | 48 % | 27.3 % | 7.5 % | +0.7 [-1.1; +2.4] | -2.6 [-4.6; -0.7] | sí | **no** | sí | sí | **no** |

### T8 (prioridad B)

3000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 75.1 % | 1.74 % | 0.23 % | 89 % [81; 94] | 3.4 % | 1.41 | 3.6 | 0.2 | 33 % | 23.1 % | 6.9 % | -0.9 [-1.7; -0.0] | -2.6 [-3.7; -1.7] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 100 | 77.8 % | 2.53 % | 0.38 % | 77 % [68; 84] | 5.9 % | 1.92 | 3.4 | 0.3 | 41 % | 19.7 % | 5.8 % | +1.7 [+0.8; +2.6] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 100 | 76.0 % | 3.15 % | 0.61 % | 67 % [57; 75] | 15.3 % | 1.65 | 3.5 | 0.2 | 15 % | 20.8 % | 6.3 % | — | -1.7 [-2.6; -0.8] | sí | **no** | **no** | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 74.4 % | 2.70 % | 0.46 % | 73 % [64; 81] | 10.1 % | 0.97 | 3.6 | 0.2 | 10 % | 22.9 % | 6.8 % | -1.6 [-2.4; -0.8] | -3.3 [-4.4; -2.3] | sí | **no** | **no** | sí | **no** |
| Reglas 500/1800 · sin alarmas de noche | 100 | 70.8 % | 3.74 % | 0.73 % | 62 % [52; 71] | 16.1 % | 1.95 | 3.6 | 0.2 | 16 % | 25.4 % | 6.8 % | -5.2 [-6.9; -3.5] | -6.9 [-9.0; -5.0] | sí | **no** | **no** | sí | **no** |
| MPC final | 100 | 75.6 % | 1.23 % | 0.15 % | 96 % [90; 98] | 3.9 % | 1.19 | 4.5 | 1.8 | 46 % | 23.2 % | 6.9 % | -0.4 [-1.5; +0.5] | -2.2 [-3.3; -1.1] | sí | sí | sí | sí | **no** |
| MPC final · comidas irregulares | 100 | 77.7 % | 1.24 % | 0.17 % | 95 % [89; 98] | 3.7 % | 1.19 | 4.3 | 1.8 | 42 % | 21.0 % | 6.3 % | +1.7 [+0.8; +2.5] | -0.0 [-1.1; +1.0] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · comidas irregulares | 100 | 76.7 % | 1.77 % | 0.23 % | 90 % [83; 94] | 3.5 % | 1.44 | 3.2 | 0.2 | 31 % | 21.5 % | 6.1 % | +0.7 [-0.0; +1.5] | -1.0 [-2.1; -0.0] | sí | **no** | sí | sí | **no** |

### T11 (prioridad A)

3000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 75.1 % | 1.74 % | 0.23 % | 89 % [81; 94] | 3.4 % | 1.41 | 3.6 | 0.2 | 33 % | 23.1 % | 6.9 % | -0.9 [-1.7; -0.0] | -2.6 [-3.7; -1.7] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 100 | 77.8 % | 2.53 % | 0.38 % | 77 % [68; 84] | 5.9 % | 1.92 | 3.4 | 0.3 | 41 % | 19.7 % | 5.8 % | +1.7 [+0.8; +2.6] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 100 | 76.0 % | 3.15 % | 0.61 % | 67 % [57; 75] | 15.3 % | 1.65 | 3.5 | 0.2 | 15 % | 20.8 % | 6.3 % | — | -1.7 [-2.6; -0.8] | sí | **no** | **no** | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 74.4 % | 2.70 % | 0.46 % | 73 % [64; 81] | 10.1 % | 0.97 | 3.6 | 0.2 | 10 % | 22.9 % | 6.8 % | -1.6 [-2.4; -0.8] | -3.3 [-4.4; -2.3] | sí | **no** | **no** | sí | **no** |
| Reglas 500/1800 · sin alarmas de noche | 100 | 70.8 % | 3.74 % | 0.73 % | 62 % [52; 71] | 16.1 % | 1.95 | 3.6 | 0.2 | 16 % | 25.4 % | 6.8 % | -5.2 [-6.9; -3.5] | -6.9 [-9.0; -5.0] | sí | **no** | **no** | sí | **no** |
| MPC final | 100 | 75.6 % | 1.23 % | 0.15 % | 96 % [90; 98] | 3.9 % | 1.19 | 4.5 | 1.8 | 46 % | 23.2 % | 6.9 % | -0.4 [-1.5; +0.5] | -2.2 [-3.3; -1.1] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 75 | 100 | 74.4 % | 0.74 % | 0.09 % | 100 % [96; 100] | 1.3 % | 0.77 | 4.5 | 2.3 | 24 % | 24.9 % | 7.7 % | -1.7 [-3.0; -0.5] | -3.4 [-4.8; -2.1] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 70 | 100 | 74.3 % | 0.82 % | 0.10 % | 100 % [96; 100] | 1.7 % | 0.73 | 4.5 | 2.3 | 21 % | 24.9 % | 7.7 % | -1.7 [-3.0; -0.6] | -3.5 [-4.9; -2.2] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 65 | 100 | 74.3 % | 0.83 % | 0.10 % | 100 % [96; 100] | 1.8 % | 0.73 | 4.5 | 2.3 | 21 % | 24.9 % | 7.7 % | -1.7 [-3.1; -0.6] | -3.5 [-4.9; -2.2] | sí | sí | sí | sí | **no** |
| MPC noche · 0,05 rescates · alarma 70 | 100 | 73.9 % | 0.78 % | 0.09 % | 100 % [96; 100] | 1.6 % | 0.70 | 4.5 | 2.4 | 19 % | 25.3 % | 7.8 % | -2.1 [-3.4; -0.9] | -3.8 [-5.3; -2.5] | sí | sí | sí | sí | **no** |

**MPC noche · 0,1 rescates · alarma 75** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.74 % y bajo 54 0.09 %; S2 100 % de las personas [96; 100]; S3 1.3 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.70 %, bajo 54 0.08 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 0.77 rescates, 4.5 bolos y 2.3 colaciones al día; 24 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**MPC noche · 0,1 rescates · alarma 70** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.82 % y bajo 54 0.10 %; S2 100 % de las personas [96; 100]; S3 1.7 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.78 %, bajo 54 0.09 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 0.73 rescates, 4.5 bolos y 2.3 colaciones al día; 21 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**MPC noche · 0,1 rescates · alarma 65** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.83 % y bajo 54 0.10 %; S2 100 % de las personas [96; 100]; S3 1.8 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.79 %, bajo 54 0.09 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 0.73 rescates, 4.5 bolos y 2.3 colaciones al día; 21 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**MPC noche · 0,05 rescates · alarma 70** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.78 % y bajo 54 0.09 %; S2 100 % de las personas [96; 100]; S3 1.6 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.74 %, bajo 54 0.08 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 0.70 rescates, 4.5 bolos y 2.4 colaciones al día; 19 % de las noches con algún despertar.
- Nivel 3: no se juzga.

### T12 (prioridad B)

600 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 20 | 69.4 % | 1.39 % | 0.22 % | 90 % [70; 97] | 5.3 % | 1.21 | 3.8 | 0.1 | 30 % | 29.3 % | 8.6 % | -1.4 [-3.4; +0.7] | -4.7 [-8.4; -1.7] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 20 | 74.1 % | 2.21 % | 0.40 % | 75 % [53; 89] | 8.8 % | 1.74 | 3.6 | 0.2 | 41 % | 23.7 % | 6.8 % | +3.3 [+0.9; +5.9] | — | sí | **no** | **no** | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 20 | 70.8 % | 2.83 % | 0.65 % | 75 % [53; 89] | 17.3 % | 1.42 | 3.7 | 0.2 | 17 % | 26.4 % | 7.6 % | — | -3.3 [-5.9; -0.9] | sí | **no** | **no** | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 20 | 68.7 % | 2.22 % | 0.49 % | 80 % [58; 92] | 12.2 % | 0.81 | 3.8 | 0.1 | 12 % | 29.1 % | 8.6 % | -2.0 [-4.1; +0.2] | -5.4 [-9.1; -2.3] | sí | **no** | **no** | sí | **no** |
| Reglas 500/1800 · sin alarmas de noche | 20 | 64.3 % | 3.52 % | 0.67 % | 60 % [39; 78] | 16.8 % | 1.78 | 3.9 | 0.1 | 17 % | 32.2 % | 9.1 % | -6.4 [-10.0; -3.0] | -9.8 [-14.4; -5.7] | sí | **no** | **no** | sí | **no** |
| MPC final | 20 | 68.7 % | 1.03 % | 0.11 % | 95 % [76; 99] | 3.8 % | 1.04 | 4.8 | 1.7 | 43 % | 30.3 % | 9.0 % | -2.1 [-5.3; +0.7] | -5.4 [-8.5; -2.7] | sí | **no** | sí | sí | **no** |
| MPC noche · ≤ 1 rescate | 20 | 66.2 % | 0.52 % | 0.07 % | 100 % [84; 100] | 1.5 % | 0.54 | 4.9 | 2.3 | 15 % | 33.3 % | 10.6 % | -4.6 [-8.8; -0.9] | -7.9 [-12.3; -4.2] | sí | **no** | sí | sí | **no** |
| MPC noche · ≤ 2 rescates | 20 | 66.2 % | 0.52 % | 0.07 % | 100 % [84; 100] | 1.5 % | 0.55 | 4.9 | 2.3 | 16 % | 33.2 % | 10.6 % | -4.5 [-8.7; -0.8] | -7.9 [-12.2; -4.2] | sí | **no** | sí | sí | **no** |
| MPC noche · 1 colación | 20 | 66.0 % | 0.53 % | 0.06 % | 100 % [84; 100] | 0.5 % | 0.54 | 4.8 | 1.6 | 11 % | 33.5 % | 10.7 % | -4.8 [-9.1; -0.9] | -8.1 [-12.6; -4.3] | sí | **no** | sí | sí | **no** |
| MPC noche · 3 colaciones | 20 | 65.3 % | 0.58 % | 0.08 % | 100 % [84; 100] | 2.5 % | 0.57 | 4.9 | 2.8 | 20 % | 34.2 % | 11.3 % | -5.5 [-10.2; -1.4] | -8.8 [-13.8; -4.7] | sí | **no** | sí | sí | **no** |
| MPC noche · 4 comidas | 20 | 66.9 % | 0.34 % | 0.04 % | 100 % [84; 100] | 1.7 % | 0.34 | 5.4 | 2.2 | 16 % | 32.7 % | 9.8 % | -3.8 [-8.4; +0.0] | -7.2 [-11.9; -3.2] | sí | **no** | sí | sí | **no** |
| MPC noche · dormir 23:30 | 20 | 68.1 % | 0.67 % | 0.09 % | 95 % [76; 99] | 2.7 % | 0.63 | 4.9 | 2.3 | 16 % | 31.2 % | 9.1 % | -2.6 [-6.2; +0.4] | -6.0 [-9.8; -2.8] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 100 | 20 | 68.7 % | 2.22 % | 0.49 % | 80 % [58; 92] | 12.2 % | 0.81 | 3.8 | 0.1 | 12 % | 29.1 % | 8.6 % | -2.0 [-4.1; +0.2] | -5.4 [-9.1; -2.3] | sí | **no** | **no** | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 130 | 20 | 68.7 % | 2.22 % | 0.49 % | 80 % [58; 92] | 12.2 % | 0.81 | 3.8 | 0.1 | 12 % | 29.1 % | 8.6 % | -2.0 [-4.1; +0.2] | -5.4 [-9.1; -2.3] | sí | **no** | **no** | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · 4 comidas | 20 | 69.1 % | 2.07 % | 0.48 % | 80 % [58; 92] | 13.0 % | 0.65 | 4.4 | 0.1 | 13 % | 28.8 % | 7.5 % | -1.6 [-3.6; +0.7] | -5.0 [-8.2; -2.0] | sí | **no** | **no** | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · dormir 23:30 | 20 | 68.6 % | 2.68 % | 0.58 % | 65 % [43; 82] | 15.7 % | 0.91 | 3.9 | 0.2 | 15 % | 28.7 % | 8.3 % | -2.1 [-4.0; -0.1] | -5.5 [-8.8; -2.5] | sí | **no** | **no** | sí | **no** |

## mgipsim

### T1 (prioridad A)

3000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 100 | 82.7 % | 3.68 % | 1.17 % | 64 % [54; 73] | 5.3 % | 5.24 | 3.3 | 0.3 | 43 % | 13.6 % | 1.6 % | +3.3 [+1.3; +5.1] | -2.1 [-4.1; -0.1] | **no** | **no** | sí | **no** | **no** |
| Reglas 500/1500 | 100 | 83.4 % | 3.59 % | 1.14 % | 63 % [53; 72] | 5.3 % | 5.14 | 3.3 | 0.3 | 42 % | 13.1 % | 1.4 % | +3.9 [+2.1; +5.7] | -1.4 [-3.3; +0.4] | **no** | **no** | sí | **no** | **no** |
| Calculadora calibrada + stock | 100 | 66.8 % | 28.23 % | 19.81 % | 13 % [8; 21] | 41.9 % | 29.07 | 3.1 | 0.3 | 81 % | 5.0 % | 1.0 % | -12.6 [-17.3; -8.1] | -17.9 [-22.5; -13.6] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente | 100 | 72.9 % | 17.19 % | 10.32 % | 19 % [13; 28] | 23.5 % | 14.29 | 3.2 | 1.0 | 57 % | 9.9 % | 2.2 % | -6.5 [-10.4; -2.8] | -11.8 [-15.5; -8.4] | **no** | **no** | **no** | **no** | **no** |
| Habitual (titulada) | 100 | 81.8 % | 1.72 % | 0.44 % | 86 % [78; 91] | 2.6 % | 2.93 | 3.3 | 0.6 | 35 % | 16.5 % | 2.4 % | +2.4 [+1.9; +2.9] | -2.9 [-3.9; -2.0] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada | 100 | 83.9 % | 4.03 % | 1.18 % | 41 % [32; 51] | 6.1 % | 3.38 | 3.3 | 0.8 | 38 % | 12.1 % | 1.8 % | +4.4 [+3.5; +5.4] | -0.9 [-1.5; -0.3] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 100 | 84.7 % | 4.98 % | 1.56 % | 36 % [27; 46] | 7.7 % | 4.07 | 3.2 | 0.8 | 43 % | 10.3 % | 1.5 % | +5.3 [+4.4; +6.2] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 100 | 79.4 % | 4.23 % | 1.23 % | 49 % [39; 59] | 15.1 % | 2.46 | 3.3 | 0.6 | 15 % | 16.3 % | 2.4 % | — | -5.3 [-6.2; -4.4] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 80.8 % | 7.17 % | 2.30 % | 19 % [13; 28] | 20.6 % | 3.09 | 3.3 | 0.8 | 20 % | 12.1 % | 1.8 % | +1.4 [+0.4; +2.3] | -4.0 [-4.6; -3.3] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 100 | 78.7 % | 7.72 % | 2.86 % | 43 % [34; 53] | 23.2 % | 4.79 | 3.3 | 0.3 | 23 % | 13.5 % | 1.6 % | -0.7 [-2.3; +0.8] | -6.0 [-7.7; -4.4] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 100 | 74.8 % | 1.94 % | 0.56 % | 82 % [73; 88] | 3.7 % | 1.82 | 3.9 | 1.9 | 34 % | 23.3 % | 6.4 % | -4.6 [-5.4; -3.9] | -9.9 [-11.0; -8.9] | sí | **no** | sí | sí | **no** |

**MPC final** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 1.94 % y bajo 54 0.56 %; S2 82 % de las personas [73; 88]; S3 3.7 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

### T2 (prioridad A)

3000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 83.9 % | 4.03 % | 1.18 % | 41 % [32; 51] | 6.1 % | 3.38 | 3.3 | 0.8 | 38 % | 12.1 % | 1.8 % | +4.4 [+3.5; +5.4] | -0.9 [-1.5; -0.3] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 100 | 84.7 % | 4.98 % | 1.56 % | 36 % [27; 46] | 7.7 % | 4.07 | 3.2 | 0.8 | 43 % | 10.3 % | 1.5 % | +5.3 [+4.4; +6.2] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 100 | 79.4 % | 4.23 % | 1.23 % | 49 % [39; 59] | 15.1 % | 2.46 | 3.3 | 0.6 | 15 % | 16.3 % | 2.4 % | — | -5.3 [-6.2; -4.4] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 80.8 % | 7.17 % | 2.30 % | 19 % [13; 28] | 20.6 % | 3.09 | 3.3 | 0.8 | 20 % | 12.1 % | 1.8 % | +1.4 [+0.4; +2.3] | -4.0 [-4.6; -3.3] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 100 | 78.7 % | 7.72 % | 2.86 % | 43 % [34; 53] | 23.2 % | 4.79 | 3.3 | 0.3 | 23 % | 13.5 % | 1.6 % | -0.7 [-2.3; +0.8] | -6.0 [-7.7; -4.4] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 100 | 74.8 % | 1.94 % | 0.56 % | 82 % [73; 88] | 3.7 % | 1.82 | 3.9 | 1.9 | 34 % | 23.3 % | 6.4 % | -4.6 [-5.4; -3.9] | -9.9 [-11.0; -8.9] | sí | **no** | sí | sí | **no** |
| MPC mejor | 100 | 74.7 % | 1.43 % | 0.38 % | 85 % [77; 91] | 2.7 % | 1.31 | 3.9 | 1.9 | 33 % | 23.9 % | 6.6 % | -4.7 [-5.5; -3.9] | -10.0 [-11.1; -9.0] | sí | **no** | sí | sí | **no** |

### T3 (prioridad A)

3000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 83.9 % | 4.03 % | 1.18 % | 41 % [32; 51] | 6.1 % | 3.38 | 3.3 | 0.8 | 38 % | 12.1 % | 1.8 % | +4.4 [+3.5; +5.4] | -0.9 [-1.5; -0.3] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 100 | 84.7 % | 4.98 % | 1.56 % | 36 % [27; 46] | 7.7 % | 4.07 | 3.2 | 0.8 | 43 % | 10.3 % | 1.5 % | +5.3 [+4.4; +6.2] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 100 | 79.4 % | 4.23 % | 1.23 % | 49 % [39; 59] | 15.1 % | 2.46 | 3.3 | 0.6 | 15 % | 16.3 % | 2.4 % | — | -5.3 [-6.2; -4.4] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 80.8 % | 7.17 % | 2.30 % | 19 % [13; 28] | 20.6 % | 3.09 | 3.3 | 0.8 | 20 % | 12.1 % | 1.8 % | +1.4 [+0.4; +2.3] | -4.0 [-4.6; -3.3] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 100 | 78.7 % | 7.72 % | 2.86 % | 43 % [34; 53] | 23.2 % | 4.79 | 3.3 | 0.3 | 23 % | 13.5 % | 1.6 % | -0.7 [-2.3; +0.8] | -6.0 [-7.7; -4.4] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 100 | 74.8 % | 1.94 % | 0.56 % | 82 % [73; 88] | 3.7 % | 1.82 | 3.9 | 1.9 | 34 % | 23.3 % | 6.4 % | -4.6 [-5.4; -3.9] | -9.9 [-11.0; -8.9] | sí | **no** | sí | sí | **no** |
| MPC final · ≤ 0,1 rescates nocturnos | 100 | 74.6 % | 1.93 % | 0.56 % | 82 % [73; 88] | 3.7 % | 1.81 | 3.9 | 1.9 | 33 % | 23.5 % | 6.5 % | -4.9 [-5.6; -4.1] | -10.2 [-11.3; -9.1] | sí | **no** | sí | sí | **no** |

### T4 (prioridad A, días con ejercicio)

2400 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 83.1 % | 3.96 % | 1.15 % | 45 % [36; 55] | 6.0 % | 3.30 | 3.3 | 0.9 | 38 % | 12.9 % | 2.0 % | +4.5 [+3.5; +5.5] | -1.0 [-1.6; -0.4] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 100 | 84.1 % | 4.88 % | 1.52 % | 36 % [27; 46] | 7.8 % | 3.98 | 3.3 | 1.0 | 43 % | 11.0 % | 1.7 % | +5.5 [+4.5; +6.4] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 100 | 78.7 % | 4.18 % | 1.22 % | 48 % [38; 58] | 15.0 % | 2.42 | 3.4 | 0.7 | 15 % | 17.2 % | 2.7 % | — | -5.5 [-6.4; -4.5] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 80.0 % | 7.13 % | 2.26 % | 19 % [13; 28] | 20.8 % | 3.02 | 3.3 | 0.9 | 21 % | 12.9 % | 2.0 % | +1.4 [+0.4; +2.3] | -4.1 [-4.8; -3.4] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 100 | 78.9 % | 7.64 % | 2.81 % | 38 % [29; 48] | 23.0 % | 4.78 | 3.3 | 0.3 | 23 % | 13.5 % | 1.6 % | +0.2 [-1.4; +1.8] | -5.2 [-7.0; -3.6] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 100 | 72.5 % | 1.85 % | 0.51 % | 82 % [73; 88] | 3.7 % | 1.72 | 3.9 | 1.9 | 32 % | 25.6 % | 7.6 % | -6.1 [-7.0; -5.2] | -11.6 [-12.8; -10.4] | sí | **no** | sí | sí | **no** |
| MPC final · ejercicio 180 min antes | 100 | 73.5 % | 1.88 % | 0.52 % | 80 % [71; 87] | 3.6 % | 1.73 | 4.0 | 1.9 | 32 % | 24.6 % | 6.9 % | -5.1 [-6.1; -4.2] | -10.6 [-11.7; -9.4] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · ejercicio 180 min antes | 100 | 83.1 % | 3.96 % | 1.15 % | 45 % [36; 55] | 6.0 % | 3.30 | 3.3 | 0.9 | 38 % | 12.9 % | 2.0 % | +4.5 [+3.5; +5.5] | -1.0 [-1.6; -0.4] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio 90 min antes | 100 | 78.0 % | 2.09 % | 0.61 % | 78 % [69; 85] | 4.0 % | 1.93 | 3.9 | 1.9 | 35 % | 19.9 % | 4.0 % | -0.6 [-1.5; +0.2] | -6.1 [-7.1; -5.0] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · ejercicio 90 min antes | 100 | 84.4 % | 4.18 % | 1.21 % | 42 % [33; 52] | 6.5 % | 3.45 | 3.3 | 0.9 | 39 % | 11.4 % | 1.6 % | +5.7 [+4.7; +6.7] | +0.3 [-0.4; +0.8] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio 45 min antes | 100 | 81.2 % | 2.41 % | 0.73 % | 71 % [61; 79] | 4.5 % | 2.19 | 3.8 | 1.9 | 38 % | 16.4 % | 2.5 % | +2.5 [+1.7; +3.2] | -2.9 [-3.9; -2.0] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio 45 min antes | 100 | 85.9 % | 4.43 % | 1.30 % | 39 % [30; 49] | 6.5 % | 3.64 | 3.2 | 1.0 | 41 % | 9.7 % | 1.2 % | +7.2 [+6.2; +8.3] | +1.7 [+1.1; +2.3] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio sin anunciar | 100 | 82.3 % | 2.53 % | 0.78 % | 66 % [56; 75] | 4.7 % | 2.25 | 3.8 | 1.9 | 38 % | 15.2 % | 2.1 % | +3.6 [+2.9; +4.3] | -1.8 [-2.7; -1.0] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio sin anunciar | 100 | 86.0 % | 4.94 % | 1.55 % | 32 % [24; 42] | 7.6 % | 4.00 | 3.2 | 0.4 | 42 % | 9.1 % | 1.1 % | +7.3 [+6.2; +8.4] | +1.9 [+1.3; +2.5] | **no** | **no** | sí | **no** | **no** |

### T5 (prioridad B, días con ejercicio)

2400 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 83.1 % | 3.96 % | 1.15 % | 45 % [36; 55] | 6.0 % | 3.30 | 3.3 | 0.9 | 38 % | 12.9 % | 2.0 % | +4.5 [+3.5; +5.5] | -1.0 [-1.6; -0.4] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 100 | 84.1 % | 4.88 % | 1.52 % | 36 % [27; 46] | 7.8 % | 3.98 | 3.3 | 1.0 | 43 % | 11.0 % | 1.7 % | +5.5 [+4.5; +6.4] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 100 | 78.7 % | 4.18 % | 1.22 % | 48 % [38; 58] | 15.0 % | 2.42 | 3.4 | 0.7 | 15 % | 17.2 % | 2.7 % | — | -5.5 [-6.4; -4.5] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 80.0 % | 7.13 % | 2.26 % | 19 % [13; 28] | 20.8 % | 3.02 | 3.3 | 0.9 | 21 % | 12.9 % | 2.0 % | +1.4 [+0.4; +2.3] | -4.1 [-4.8; -3.4] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 100 | 78.9 % | 7.64 % | 2.81 % | 38 % [29; 48] | 23.0 % | 4.78 | 3.3 | 0.3 | 23 % | 13.5 % | 1.6 % | +0.2 [-1.4; +1.8] | -5.2 [-7.0; -3.6] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 100 | 72.5 % | 1.85 % | 0.51 % | 82 % [73; 88] | 3.7 % | 1.72 | 3.9 | 1.9 | 32 % | 25.6 % | 7.6 % | -6.1 [-7.0; -5.2] | -11.6 [-12.8; -10.4] | sí | **no** | sí | sí | **no** |
| MPC final · ejercicio solo hora y tipo | 100 | 72.2 % | 1.80 % | 0.50 % | 83 % [74; 89] | 3.6 % | 1.72 | 4.0 | 1.9 | 32 % | 26.0 % | 7.8 % | -6.5 [-7.5; -5.5] | -11.9 [-13.2; -10.7] | sí | **no** | sí | sí | **no** |

### T6 (prioridad B, días con ejercicio)

2400 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 83.1 % | 3.96 % | 1.15 % | 45 % [36; 55] | 6.0 % | 3.30 | 3.3 | 0.9 | 38 % | 12.9 % | 2.0 % | +4.5 [+3.5; +5.5] | -1.0 [-1.6; -0.4] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 100 | 84.1 % | 4.88 % | 1.52 % | 36 % [27; 46] | 7.8 % | 3.98 | 3.3 | 1.0 | 43 % | 11.0 % | 1.7 % | +5.5 [+4.5; +6.4] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 100 | 78.7 % | 4.18 % | 1.22 % | 48 % [38; 58] | 15.0 % | 2.42 | 3.4 | 0.7 | 15 % | 17.2 % | 2.7 % | — | -5.5 [-6.4; -4.5] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 80.0 % | 7.13 % | 2.26 % | 19 % [13; 28] | 20.8 % | 3.02 | 3.3 | 0.9 | 21 % | 12.9 % | 2.0 % | +1.4 [+0.4; +2.3] | -4.1 [-4.8; -3.4] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 100 | 78.9 % | 7.64 % | 2.81 % | 38 % [29; 48] | 23.0 % | 4.78 | 3.3 | 0.3 | 23 % | 13.5 % | 1.6 % | +0.2 [-1.4; +1.8] | -5.2 [-7.0; -3.6] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 100 | 72.5 % | 1.85 % | 0.51 % | 82 % [73; 88] | 3.7 % | 1.72 | 3.9 | 1.9 | 32 % | 25.6 % | 7.6 % | -6.1 [-7.0; -5.2] | -11.6 [-12.8; -10.4] | sí | **no** | sí | sí | **no** |
| MPC final · sesión no ocurre | 100 | 73.1 % | 1.78 % | 0.47 % | 85 % [77; 91] | 4.2 % | 1.69 | 4.0 | 1.9 | 33 % | 25.2 % | 6.8 % | -5.6 [-6.6; -4.6] | -11.1 [-12.4; -9.7] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · sesión no ocurre | 100 | 82.6 % | 3.55 % | 0.96 % | 58 % [48; 67] | 5.7 % | 3.01 | 3.3 | 0.9 | 37 % | 13.9 % | 2.2 % | +3.9 [+3.0; +4.8] | -1.5 [-2.3; -0.8] | sí | **no** | sí | **no** | **no** |
| MPC final · sesión se atrasa | 100 | 72.4 % | 1.86 % | 0.53 % | 79 % [70; 86] | 4.6 % | 1.71 | 4.0 | 1.9 | 32 % | 25.7 % | 7.1 % | -6.2 [-7.2; -5.2] | -11.7 [-12.9; -10.4] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · sesión se atrasa | 100 | 82.7 % | 4.08 % | 1.28 % | 41 % [32; 51] | 7.9 % | 3.39 | 3.3 | 0.9 | 39 % | 13.2 % | 2.2 % | +4.0 [+3.1; +5.0] | -1.4 [-2.1; -0.8] | **no** | **no** | sí | **no** | **no** |

### T7 (prioridad B)

600 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 20 | 84.1 % | 3.74 % | 1.21 % | 40 % [22; 61] | 4.5 % | 3.28 | 3.3 | 0.8 | 33 % | 12.2 % | 1.7 % | +3.4 [+1.1; +5.8] | -1.3 [-3.3; +0.2] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 20 | 85.4 % | 4.39 % | 1.54 % | 35 % [18; 57] | 6.3 % | 3.86 | 3.2 | 0.9 | 37 % | 10.2 % | 1.4 % | +4.8 [+2.7; +6.8] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 20 | 80.7 % | 3.37 % | 1.06 % | 60 % [39; 78] | 10.5 % | 2.29 | 3.3 | 0.6 | 10 % | 16.0 % | 2.2 % | — | -4.8 [-6.8; -2.7] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 20 | 81.8 % | 6.14 % | 2.14 % | 20 % [8; 42] | 14.2 % | 2.97 | 3.3 | 0.8 | 14 % | 12.0 % | 1.7 % | +1.2 [-1.2; +3.5] | -3.6 [-5.6; -1.9] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 20 | 78.8 % | 5.92 % | 2.25 % | 55 % [34; 74] | 15.7 % | 4.25 | 3.3 | 0.3 | 15 % | 15.3 % | 2.2 % | -1.9 [-6.6; +2.0] | -6.6 [-11.9; -2.5] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 20 | 76.2 % | 1.40 % | 0.37 % | 90 % [70; 97] | 2.3 % | 1.56 | 3.9 | 1.8 | 28 % | 22.4 % | 5.6 % | -4.5 [-6.2; -2.8] | -9.2 [-11.4; -7.3] | sí | **no** | sí | sí | **no** |
| MPC final · TBR ≤ 6 % | 20 | 78.2 % | 1.52 % | 0.45 % | 80 % [58; 92] | 2.5 % | 1.65 | 3.9 | 1.8 | 29 % | 20.2 % | 4.6 % | -2.4 [-3.5; -1.3] | -7.2 [-8.9; -5.6] | sí | **no** | sí | sí | **no** |
| MPC final · TBR ≤ 8 % | 20 | 79.0 % | 1.55 % | 0.47 % | 80 % [58; 92] | 2.3 % | 1.67 | 3.9 | 1.8 | 29 % | 19.5 % | 4.2 % | -1.7 [-2.6; -0.7] | -6.4 [-8.2; -4.8] | sí | **no** | sí | sí | **no** |

### T11 (prioridad A)

3000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 100 | 83.9 % | 4.03 % | 1.18 % | 41 % [32; 51] | 6.1 % | 3.38 | 3.3 | 0.8 | 38 % | 12.1 % | 1.8 % | +4.4 [+3.5; +5.4] | -0.9 [-1.5; -0.3] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 100 | 84.7 % | 4.98 % | 1.56 % | 36 % [27; 46] | 7.7 % | 4.07 | 3.2 | 0.8 | 43 % | 10.3 % | 1.5 % | +5.3 [+4.4; +6.2] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 100 | 79.4 % | 4.23 % | 1.23 % | 49 % [39; 59] | 15.1 % | 2.46 | 3.3 | 0.6 | 15 % | 16.3 % | 2.4 % | — | -5.3 [-6.2; -4.4] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 100 | 80.8 % | 7.17 % | 2.30 % | 19 % [13; 28] | 20.6 % | 3.09 | 3.3 | 0.8 | 20 % | 12.1 % | 1.8 % | +1.4 [+0.4; +2.3] | -4.0 [-4.6; -3.3] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 100 | 78.7 % | 7.72 % | 2.86 % | 43 % [34; 53] | 23.2 % | 4.79 | 3.3 | 0.3 | 23 % | 13.5 % | 1.6 % | -0.7 [-2.3; +0.8] | -6.0 [-7.7; -4.4] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 100 | 74.8 % | 1.94 % | 0.56 % | 82 % [73; 88] | 3.7 % | 1.82 | 3.9 | 1.9 | 34 % | 23.3 % | 6.4 % | -4.6 [-5.4; -3.9] | -9.9 [-11.0; -8.9] | sí | **no** | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 75 | 100 | 74.1 % | 1.76 % | 0.54 % | 83 % [74; 89] | 3.0 % | 1.61 | 3.9 | 2.4 | 27 % | 24.1 % | 6.7 % | -5.3 [-6.2; -4.4] | -10.6 [-11.8; -9.4] | sí | **no** | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 70 | 100 | 74.0 % | 1.87 % | 0.56 % | 83 % [74; 89] | 3.4 % | 1.57 | 3.9 | 2.4 | 25 % | 24.1 % | 6.7 % | -5.4 [-6.3; -4.5] | -10.7 [-11.9; -9.5] | sí | **no** | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 65 | 100 | 74.0 % | 1.90 % | 0.57 % | 83 % [74; 89] | 3.7 % | 1.56 | 3.9 | 2.4 | 24 % | 24.1 % | 6.7 % | -5.4 [-6.3; -4.6] | -10.7 [-11.9; -9.6] | sí | **no** | sí | sí | **no** |
| MPC noche · 0,05 rescates · alarma 70 | 100 | 73.6 % | 1.85 % | 0.56 % | 83 % [74; 89] | 3.3 % | 1.54 | 3.9 | 2.4 | 23 % | 24.6 % | 6.8 % | -5.8 [-6.7; -5.0] | -11.1 [-12.4; -9.9] | sí | **no** | sí | sí | **no** |

**MPC noche · 0,1 rescates · alarma 75** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 1.76 % y bajo 54 0.54 %; S2 83 % de las personas [74; 89]; S3 3.0 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

**MPC noche · 0,1 rescates · alarma 70** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 1.87 % y bajo 54 0.56 %; S2 83 % de las personas [74; 89]; S3 3.4 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

**MPC noche · 0,1 rescates · alarma 65** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 1.90 % y bajo 54 0.57 %; S2 83 % de las personas [74; 89]; S3 3.7 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

**MPC noche · 0,05 rescates · alarma 70** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 1.85 % y bajo 54 0.56 %; S2 83 % de las personas [74; 89]; S3 3.3 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

### T12 (prioridad B)

600 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 20 | 84.1 % | 3.74 % | 1.21 % | 40 % [22; 61] | 4.5 % | 3.28 | 3.3 | 0.8 | 33 % | 12.2 % | 1.7 % | +3.4 [+1.1; +5.8] | -1.3 [-3.3; +0.2] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 20 | 85.4 % | 4.39 % | 1.54 % | 35 % [18; 57] | 6.3 % | 3.86 | 3.2 | 0.9 | 37 % | 10.2 % | 1.4 % | +4.8 [+2.7; +6.8] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 20 | 80.7 % | 3.37 % | 1.06 % | 60 % [39; 78] | 10.5 % | 2.29 | 3.3 | 0.6 | 10 % | 16.0 % | 2.2 % | — | -4.8 [-6.8; -2.7] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche | 20 | 81.8 % | 6.14 % | 2.14 % | 20 % [8; 42] | 14.2 % | 2.97 | 3.3 | 0.8 | 14 % | 12.0 % | 1.7 % | +1.2 [-1.2; +3.5] | -3.6 [-5.6; -1.9] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 20 | 78.8 % | 5.92 % | 2.25 % | 55 % [34; 74] | 15.7 % | 4.25 | 3.3 | 0.3 | 15 % | 15.3 % | 2.2 % | -1.9 [-6.6; +2.0] | -6.6 [-11.9; -2.5] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 20 | 76.2 % | 1.40 % | 0.37 % | 90 % [70; 97] | 2.3 % | 1.56 | 3.9 | 1.8 | 28 % | 22.4 % | 5.6 % | -4.5 [-6.2; -2.8] | -9.2 [-11.4; -7.3] | sí | **no** | sí | sí | **no** |
| MPC noche · ≤ 1 rescate | 20 | 76.1 % | 1.34 % | 0.37 % | 90 % [70; 97] | 2.5 % | 1.36 | 3.9 | 2.3 | 22 % | 22.6 % | 5.6 % | -4.5 [-6.4; -2.8] | -9.3 [-11.8; -7.0] | sí | **no** | sí | sí | **no** |
| MPC noche · ≤ 2 rescates | 20 | 76.2 % | 1.38 % | 0.37 % | 90 % [70; 97] | 2.5 % | 1.38 | 3.9 | 2.3 | 22 % | 22.4 % | 5.5 % | -4.5 [-6.4; -2.8] | -9.2 [-11.7; -7.0] | sí | **no** | sí | sí | **no** |
| MPC noche · 1 colación | 20 | 77.7 % | 1.50 % | 0.43 % | 85 % [64; 95] | 1.2 % | 1.42 | 3.8 | 1.5 | 18 % | 20.8 % | 4.6 % | -2.9 [-4.9; -1.2] | -7.7 [-10.0; -5.5] | sí | **no** | sí | sí | **no** |
| MPC noche · 3 colaciones | 20 | 75.6 % | 1.37 % | 0.36 % | 90 % [70; 97] | 2.5 % | 1.29 | 4.0 | 2.8 | 22 % | 23.0 % | 5.7 % | -5.1 [-6.8; -3.4] | -9.8 [-12.2; -7.6] | sí | **no** | sí | sí | **no** |
| MPC noche · 4 comidas | 20 | 76.5 % | 0.88 % | 0.21 % | 95 % [76; 99] | 2.0 % | 0.96 | 4.3 | 2.2 | 18 % | 22.6 % | 5.2 % | -4.1 [-5.5; -2.8] | -8.9 [-11.0; -6.8] | sí | **no** | sí | sí | **no** |
| MPC noche · dormir 23:30 | 20 | 77.2 % | 1.41 % | 0.37 % | 90 % [70; 97] | 2.3 % | 1.41 | 4.0 | 2.2 | 21 % | 21.4 % | 4.9 % | -3.5 [-4.9; -2.1] | -8.3 [-10.4; -6.3] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 100 | 20 | 81.8 % | 6.14 % | 2.14 % | 20 % [8; 42] | 14.2 % | 2.97 | 3.3 | 0.8 | 14 % | 12.0 % | 1.7 % | +1.2 [-1.2; +3.5] | -3.6 [-5.6; -1.9] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 130 | 20 | 81.8 % | 6.14 % | 2.14 % | 20 % [8; 42] | 14.2 % | 2.97 | 3.3 | 0.8 | 14 % | 12.0 % | 1.7 % | +1.2 [-1.2; +3.5] | -3.6 [-5.6; -1.9] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · 4 comidas | 20 | 83.5 % | 4.41 % | 1.50 % | 45 % [26; 66] | 11.8 % | 2.05 | 3.8 | 0.8 | 12 % | 12.1 % | 1.6 % | +2.8 [+0.2; +5.3] | -1.9 [-4.2; +0.1] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · dormir 23:30 | 20 | 82.4 % | 5.67 % | 1.94 % | 30 % [15; 52] | 10.7 % | 2.98 | 3.3 | 0.9 | 11 % | 11.9 % | 1.7 % | +1.8 [-0.5; +4.1] | -3.0 [-4.8; -1.4] | **no** | **no** | **no** | **no** | **no** |
