# Análisis por prueba · prueba_final/fase2

Generado por `pruebas_finales/analizar.py` con las metas de `pruebas_finales/METAS.md`. Resultados **simulados**. Cada prueba se compara en los días que tienen todas sus estrategias.

## cohorte

### T1 (prioridad A)

6000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 200 | 68.6 % | 2.84 % | 0.39 % | 73 % [66; 79] | 1.5 % | 3.94 | 3.5 | 0.4 | 48 % | 28.6 % | 14.8 % | +1.0 [+0.7; +1.3] | -8.5 [-10.4; -6.6] | sí | **no** | sí | **no** | **no** |
| Reglas 500/1500 | 200 | 68.9 % | 2.81 % | 0.39 % | 73 % [66; 79] | 1.5 % | 3.91 | 3.5 | 0.4 | 47 % | 28.3 % | 14.5 % | +1.3 [+1.1; +1.6] | -8.2 [-10.0; -6.3] | sí | **no** | sí | **no** | **no** |
| Calculadora calibrada + stock | 200 | 77.3 % | 3.61 % | 0.40 % | 62 % [55; 68] | 2.9 % | 4.71 | 3.1 | 0.2 | 72 % | 19.1 % | 8.0 % | +9.8 [+8.0; +11.5] | +0.3 [-0.2; +0.7] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente | 200 | 74.7 % | 2.29 % | 0.25 % | 85 % [79; 89] | 1.2 % | 1.90 | 3.1 | 0.3 | 42 % | 23.0 % | 10.5 % | +7.2 [+5.5; +8.8] | -2.3 [-2.8; -1.8] | sí | **no** | sí | sí | **no** |
| Habitual (titulada) | 200 | 76.6 % | 2.79 % | 0.34 % | 74 % [68; 80] | 1.8 % | 3.80 | 3.1 | 0.4 | 60 % | 20.6 % | 8.0 % | +9.1 [+7.3; +10.9] | -0.4 [-0.7; -0.2] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada | 200 | 76.0 % | 3.01 % | 0.36 % | 75 % [69; 80] | 1.8 % | 2.26 | 3.1 | 0.4 | 48 % | 21.0 % | 8.8 % | +8.5 [+6.7; +10.2] | -1.0 [-1.3; -0.8] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 200 | 77.0 % | 4.06 % | 0.52 % | 55 % [48; 62] | 2.5 % | 2.82 | 3.1 | 0.4 | 56 % | 18.9 % | 7.7 % | +9.5 [+7.6; +11.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 200 | 75.5 % | 5.05 % | 0.45 % | 52 % [46; 59] | 8.1 % | 2.76 | 3.1 | 0.4 | 8 % | 19.4 % | 7.9 % | +8.0 [+6.3; +9.8] | -1.5 [-1.8; -1.2] | **no** | **no** | sí | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 75.1 % | 4.51 % | 0.42 % | 55 % [48; 62] | 5.2 % | 1.61 | 3.1 | 0.4 | 5 % | 20.3 % | 8.7 % | +7.6 [+5.9; +9.3] | -1.9 [-2.2; -1.6] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 200 | 67.6 % | 4.47 % | 0.47 % | 62 % [56; 69] | 5.1 % | 2.96 | 3.5 | 0.4 | 5 % | 28.0 % | 14.7 % | — | -9.5 [-11.3; -7.6] | **no** | **no** | sí | **no** | sí |
| MPC final | 200 | 74.1 % | 0.97 % | 0.05 % | 100 % [98; 100] | 0.4 % | 1.47 | 3.8 | 2.0 | 46 % | 24.9 % | 12.1 % | +6.5 [+4.9; +8.2] | -3.0 [-3.3; -2.6] | sí | sí | sí | sí | **no** |

**MPC final** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.97 % y bajo 54 0.05 %; S2 100 % de las personas [98; 100]; S3 0.4 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.91 %, bajo 54 0.04 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.47 rescates, 3.8 bolos y 2.0 colaciones al día; 46 % de las noches con algún despertar.
- Nivel 3: no se juzga.

### T2 (prioridad A)

6000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 76.0 % | 3.01 % | 0.36 % | 75 % [69; 80] | 1.8 % | 2.26 | 3.1 | 0.4 | 48 % | 21.0 % | 8.8 % | +8.5 [+6.7; +10.2] | -1.0 [-1.3; -0.8] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 200 | 77.0 % | 4.06 % | 0.52 % | 55 % [48; 62] | 2.5 % | 2.82 | 3.1 | 0.4 | 56 % | 18.9 % | 7.7 % | +9.5 [+7.6; +11.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 200 | 75.5 % | 5.05 % | 0.45 % | 52 % [46; 59] | 8.1 % | 2.76 | 3.1 | 0.4 | 8 % | 19.4 % | 7.9 % | +8.0 [+6.3; +9.8] | -1.5 [-1.8; -1.2] | **no** | **no** | sí | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 75.1 % | 4.51 % | 0.42 % | 55 % [48; 62] | 5.2 % | 1.61 | 3.1 | 0.4 | 5 % | 20.3 % | 8.7 % | +7.6 [+5.9; +9.3] | -1.9 [-2.2; -1.6] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 200 | 67.6 % | 4.47 % | 0.47 % | 62 % [56; 69] | 5.1 % | 2.96 | 3.5 | 0.4 | 5 % | 28.0 % | 14.7 % | — | -9.5 [-11.3; -7.6] | **no** | **no** | sí | **no** | sí |
| MPC final | 200 | 74.1 % | 0.97 % | 0.05 % | 100 % [98; 100] | 0.4 % | 1.47 | 3.8 | 2.0 | 46 % | 24.9 % | 12.1 % | +6.5 [+4.9; +8.2] | -3.0 [-3.3; -2.6] | sí | sí | sí | sí | **no** |
| MPC mejor | 200 | 72.4 % | 0.89 % | 0.03 % | 100 % [98; 100] | 0.3 % | 1.29 | 3.8 | 2.0 | 47 % | 26.7 % | 12.8 % | +4.9 [+3.4; +6.4] | -4.6 [-5.2; -4.1] | sí | sí | sí | sí | **no** |

### T3 (prioridad A)

6000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 76.0 % | 3.01 % | 0.36 % | 75 % [69; 80] | 1.8 % | 2.26 | 3.1 | 0.4 | 48 % | 21.0 % | 8.8 % | +8.5 [+6.7; +10.2] | -1.0 [-1.3; -0.8] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 200 | 77.0 % | 4.06 % | 0.52 % | 55 % [48; 62] | 2.5 % | 2.82 | 3.1 | 0.4 | 56 % | 18.9 % | 7.7 % | +9.5 [+7.6; +11.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 200 | 75.5 % | 5.05 % | 0.45 % | 52 % [46; 59] | 8.1 % | 2.76 | 3.1 | 0.4 | 8 % | 19.4 % | 7.9 % | +8.0 [+6.3; +9.8] | -1.5 [-1.8; -1.2] | **no** | **no** | sí | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 75.1 % | 4.51 % | 0.42 % | 55 % [48; 62] | 5.2 % | 1.61 | 3.1 | 0.4 | 5 % | 20.3 % | 8.7 % | +7.6 [+5.9; +9.3] | -1.9 [-2.2; -1.6] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 200 | 67.6 % | 4.47 % | 0.47 % | 62 % [56; 69] | 5.1 % | 2.96 | 3.5 | 0.4 | 5 % | 28.0 % | 14.7 % | — | -9.5 [-11.3; -7.6] | **no** | **no** | sí | **no** | sí |
| MPC final | 200 | 74.1 % | 0.97 % | 0.05 % | 100 % [98; 100] | 0.4 % | 1.47 | 3.8 | 2.0 | 46 % | 24.9 % | 12.1 % | +6.5 [+4.9; +8.2] | -3.0 [-3.3; -2.6] | sí | sí | sí | sí | **no** |
| MPC final · ≤ 0,1 rescates nocturnos | 200 | 74.1 % | 0.96 % | 0.05 % | 100 % [98; 100] | 0.4 % | 1.46 | 3.7 | 2.0 | 45 % | 24.9 % | 12.1 % | +6.5 [+4.9; +8.2] | -3.0 [-3.3; -2.6] | sí | sí | sí | sí | **no** |

### T4 (prioridad A, días con ejercicio)

2656 días comunes. ★ realista: **Calculadora inteligente anclada · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 134 | 76.6 % | 4.37 % | 0.64 % | 48 % [39; 56] | 2.6 % | 3.06 | 3.1 | 0.5 | 60 % | 19.1 % | 8.2 % | +1.5 [+1.2; +1.8] | -0.5 [-0.7; -0.3] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 134 | 77.1 % | 5.59 % | 0.88 % | 29 % [22; 37] | 3.6 % | 3.68 | 3.0 | 0.6 | 66 % | 17.3 % | 7.2 % | +2.0 [+1.6; +2.4] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 134 | 75.5 % | 6.71 % | 0.69 % | 37 % [29; 45] | 10.6 % | 3.59 | 3.1 | 0.5 | 11 % | 17.8 % | 7.5 % | +0.3 [+0.1; +0.6] | -1.7 [-2.0; -1.3] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche ★ | 134 | 75.1 % | 6.38 % | 0.72 % | 32 % [25; 40] | 7.7 % | 2.20 | 3.1 | 0.5 | 7 % | 18.5 % | 8.1 % | — | -2.0 [-2.4; -1.6] | **no** | **no** | sí | **no** | sí |
| Reglas 500/1800 · sin alarmas de noche | 134 | 69.4 % | 7.00 % | 0.91 % | 38 % [30; 47] | 9.7 % | 4.06 | 3.3 | 0.4 | 9 % | 23.6 % | 12.1 % | -5.5 [-7.1; -3.9] | -7.5 [-9.3; -5.8] | **no** | **no** | **no** | **no** | sí |
| MPC final | 134 | 74.3 % | 1.29 % | 0.08 % | 100 % [97; 100] | 0.8 % | 1.84 | 3.5 | 2.0 | 54 % | 24.4 % | 12.6 % | -0.8 [-1.2; -0.3] | -2.8 [-3.3; -2.2] | sí | sí | sí | sí | **no** |
| MPC final · ejercicio 180 min antes | 134 | 74.5 % | 1.28 % | 0.08 % | 100 % [97; 100] | 0.9 % | 1.85 | 3.5 | 2.0 | 53 % | 24.3 % | 12.4 % | -0.6 [-1.1; -0.2] | -2.6 [-3.1; -2.1] | sí | sí | sí | sí | **no** |
| Calculadora inteligente anclada · ejercicio 180 min antes | 134 | 76.6 % | 4.37 % | 0.64 % | 48 % [39; 56] | 2.6 % | 3.06 | 3.1 | 0.5 | 60 % | 19.1 % | 8.2 % | +1.5 [+1.2; +1.8] | -0.5 [-0.7; -0.3] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio 90 min antes | 134 | 75.0 % | 2.05 % | 0.33 % | 96 % [92; 98] | 3.2 % | 2.26 | 3.6 | 2.0 | 57 % | 23.0 % | 11.4 % | -0.1 [-0.5; +0.3] | -2.1 [-2.5; -1.7] | sí | sí | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio 90 min antes | 134 | 76.5 % | 4.81 % | 0.77 % | 40 % [32; 49] | 3.6 % | 3.25 | 3.1 | 0.5 | 61 % | 18.7 % | 7.9 % | +1.5 [+1.2; +1.8] | -0.5 [-0.8; -0.3] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio 45 min antes | 134 | 74.8 % | 3.00 % | 0.54 % | 80 % [72; 86] | 5.2 % | 2.76 | 3.6 | 2.0 | 61 % | 22.2 % | 10.9 % | -0.3 [-0.7; +0.1] | -2.3 [-2.6; -1.9] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio 45 min antes | 134 | 76.4 % | 5.30 % | 0.93 % | 33 % [25; 41] | 4.2 % | 3.50 | 3.1 | 0.5 | 62 % | 18.3 % | 7.6 % | +1.4 [+1.1; +1.7] | -0.6 [-0.8; -0.4] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio sin anunciar | 134 | 75.4 % | 2.84 % | 0.51 % | 82 % [75; 88] | 5.1 % | 2.64 | 3.7 | 2.0 | 61 % | 21.8 % | 10.3 % | +0.4 [-0.0; +0.7] | -1.6 [-2.1; -1.2] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio sin anunciar | 134 | 76.4 % | 5.39 % | 0.95 % | 34 % [27; 43] | 5.0 % | 3.55 | 3.1 | 0.5 | 64 % | 18.2 % | 7.6 % | +1.4 [+1.0; +1.7] | -0.6 [-0.9; -0.4] | **no** | **no** | sí | **no** | **no** |

### T5 (prioridad B, días con ejercicio)

2656 días comunes. ★ realista: **Calculadora inteligente anclada · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 134 | 76.6 % | 4.37 % | 0.64 % | 48 % [39; 56] | 2.6 % | 3.06 | 3.1 | 0.5 | 60 % | 19.1 % | 8.2 % | +1.5 [+1.2; +1.8] | -0.5 [-0.7; -0.3] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 134 | 77.1 % | 5.59 % | 0.88 % | 29 % [22; 37] | 3.6 % | 3.68 | 3.0 | 0.6 | 66 % | 17.3 % | 7.2 % | +2.0 [+1.6; +2.4] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 134 | 75.5 % | 6.71 % | 0.69 % | 37 % [29; 45] | 10.6 % | 3.59 | 3.1 | 0.5 | 11 % | 17.8 % | 7.5 % | +0.3 [+0.1; +0.6] | -1.7 [-2.0; -1.3] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche ★ | 134 | 75.1 % | 6.38 % | 0.72 % | 32 % [25; 40] | 7.7 % | 2.20 | 3.1 | 0.5 | 7 % | 18.5 % | 8.1 % | — | -2.0 [-2.4; -1.6] | **no** | **no** | sí | **no** | sí |
| Reglas 500/1800 · sin alarmas de noche | 134 | 69.4 % | 7.00 % | 0.91 % | 38 % [30; 47] | 9.7 % | 4.06 | 3.3 | 0.4 | 9 % | 23.6 % | 12.1 % | -5.5 [-7.1; -3.9] | -7.5 [-9.3; -5.8] | **no** | **no** | **no** | **no** | sí |
| MPC final | 134 | 74.3 % | 1.29 % | 0.08 % | 100 % [97; 100] | 0.8 % | 1.84 | 3.5 | 2.0 | 54 % | 24.4 % | 12.6 % | -0.8 [-1.2; -0.3] | -2.8 [-3.3; -2.2] | sí | sí | sí | sí | **no** |
| MPC final · ejercicio solo hora y tipo | 134 | 74.3 % | 1.27 % | 0.09 % | 100 % [97; 100] | 0.8 % | 1.83 | 3.5 | 2.0 | 53 % | 24.4 % | 12.6 % | -0.8 [-1.3; -0.4] | -2.8 [-3.3; -2.3] | sí | sí | sí | sí | **no** |

### T6 (prioridad B, días con ejercicio)

2656 días comunes. ★ realista: **Calculadora inteligente anclada · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 134 | 76.6 % | 4.37 % | 0.64 % | 48 % [39; 56] | 2.6 % | 3.06 | 3.1 | 0.5 | 60 % | 19.1 % | 8.2 % | +1.5 [+1.2; +1.8] | -0.5 [-0.7; -0.3] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 134 | 77.1 % | 5.59 % | 0.88 % | 29 % [22; 37] | 3.6 % | 3.68 | 3.0 | 0.6 | 66 % | 17.3 % | 7.2 % | +2.0 [+1.6; +2.4] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 134 | 75.5 % | 6.71 % | 0.69 % | 37 % [29; 45] | 10.6 % | 3.59 | 3.1 | 0.5 | 11 % | 17.8 % | 7.5 % | +0.3 [+0.1; +0.6] | -1.7 [-2.0; -1.3] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche ★ | 134 | 75.1 % | 6.38 % | 0.72 % | 32 % [25; 40] | 7.7 % | 2.20 | 3.1 | 0.5 | 7 % | 18.5 % | 8.1 % | — | -2.0 [-2.4; -1.6] | **no** | **no** | sí | **no** | sí |
| Reglas 500/1800 · sin alarmas de noche | 134 | 69.4 % | 7.00 % | 0.91 % | 38 % [30; 47] | 9.7 % | 4.06 | 3.3 | 0.4 | 9 % | 23.6 % | 12.1 % | -5.5 [-7.1; -3.9] | -7.5 [-9.3; -5.8] | **no** | **no** | **no** | **no** | sí |
| MPC final | 134 | 74.3 % | 1.29 % | 0.08 % | 100 % [97; 100] | 0.8 % | 1.84 | 3.5 | 2.0 | 54 % | 24.4 % | 12.6 % | -0.8 [-1.2; -0.3] | -2.8 [-3.3; -2.2] | sí | sí | sí | sí | **no** |
| MPC final · sesión no ocurre | 134 | 70.2 % | 0.52 % | 0.01 % | 100 % [97; 100] | 0.0 % | 1.00 | 4.0 | 2.0 | 34 % | 29.3 % | 15.6 % | -4.8 [-5.6; -4.0] | -6.8 [-7.7; -5.9] | sí | sí | sí | sí | **no** |
| Calculadora inteligente anclada · sesión no ocurre | 134 | 74.9 % | 1.64 % | 0.12 % | 90 % [83; 94] | 0.6 % | 1.49 | 3.2 | 0.3 | 36 % | 23.5 % | 10.3 % | -0.0 [-0.6; +0.5] | -2.0 [-2.7; -1.4] | sí | **no** | sí | sí | **no** |
| MPC final · sesión se atrasa | 134 | 71.0 % | 2.08 % | 0.39 % | 95 % [90; 97] | 4.6 % | 2.12 | 3.8 | 2.0 | 57 % | 26.9 % | 14.5 % | -4.1 [-4.7; -3.5] | -6.1 [-6.8; -5.4] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · sesión se atrasa | 134 | 74.7 % | 4.53 % | 0.78 % | 46 % [38; 55] | 7.2 % | 3.12 | 3.1 | 0.4 | 63 % | 20.7 % | 9.0 % | -0.3 [-0.6; +0.1] | -2.3 [-2.7; -1.9] | **no** | **no** | sí | **no** | **no** |

### T7 (prioridad B)

1200 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 40 | 72.8 % | 2.78 % | 0.31 % | 80 % [65; 90] | 1.9 % | 2.06 | 3.2 | 0.3 | 49 % | 24.4 % | 10.9 % | +10.9 [+6.7; +15.7] | -1.2 [-1.9; -0.6] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 40 | 74.0 % | 4.11 % | 0.54 % | 48 % [33; 63] | 2.9 % | 2.64 | 3.2 | 0.4 | 57 % | 21.9 % | 9.3 % | +12.1 [+7.6; +17.0] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 40 | 72.7 % | 4.77 % | 0.41 % | 50 % [35; 65] | 8.2 % | 2.43 | 3.3 | 0.3 | 8 % | 22.6 % | 9.8 % | +10.8 [+6.6; +15.5] | -1.3 [-2.0; -0.7] | **no** | **no** | sí | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 40 | 72.1 % | 4.32 % | 0.38 % | 50 % [35; 65] | 5.8 % | 1.45 | 3.2 | 0.3 | 6 % | 23.6 % | 10.8 % | +10.2 [+6.1; +14.8] | -1.9 [-2.6; -1.3] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 40 | 61.9 % | 3.66 % | 0.35 % | 65 % [50; 78] | 3.8 % | 2.29 | 3.7 | 0.3 | 4 % | 34.5 % | 19.2 % | — | -12.1 [-17.0; -7.6] | sí | **no** | sí | **no** | sí |
| MPC final | 40 | 70.5 % | 1.04 % | 0.04 % | 100 % [91; 100] | 0.2 % | 1.42 | 4.1 | 2.0 | 48 % | 28.5 % | 14.3 % | +8.6 [+4.5; +13.1] | -3.5 [-4.4; -2.6] | sí | sí | sí | sí | **no** |
| MPC final · TBR ≤ 6 % | 40 | 71.3 % | 1.28 % | 0.06 % | 100 % [91; 100] | 0.3 % | 1.54 | 4.1 | 2.0 | 52 % | 27.4 % | 13.5 % | +9.4 [+5.4; +13.9] | -2.7 [-3.5; -1.9] | sí | sí | sí | sí | **no** |
| MPC final · TBR ≤ 8 % | 40 | 71.6 % | 1.49 % | 0.09 % | 100 % [91; 100] | 0.7 % | 1.65 | 4.1 | 2.0 | 54 % | 26.9 % | 13.0 % | +9.7 [+5.7; +14.3] | -2.4 [-3.2; -1.6] | sí | sí | sí | sí | **no** |

### T8 (prioridad B)

6000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 76.0 % | 3.01 % | 0.36 % | 75 % [69; 80] | 1.8 % | 2.26 | 3.1 | 0.4 | 48 % | 21.0 % | 8.8 % | +8.5 [+6.7; +10.2] | -1.0 [-1.3; -0.8] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 200 | 77.0 % | 4.06 % | 0.52 % | 55 % [48; 62] | 2.5 % | 2.82 | 3.1 | 0.4 | 56 % | 18.9 % | 7.7 % | +9.5 [+7.6; +11.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 200 | 75.5 % | 5.05 % | 0.45 % | 52 % [46; 59] | 8.1 % | 2.76 | 3.1 | 0.4 | 8 % | 19.4 % | 7.9 % | +8.0 [+6.3; +9.8] | -1.5 [-1.8; -1.2] | **no** | **no** | sí | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 75.1 % | 4.51 % | 0.42 % | 55 % [48; 62] | 5.2 % | 1.61 | 3.1 | 0.4 | 5 % | 20.3 % | 8.7 % | +7.6 [+5.9; +9.3] | -1.9 [-2.2; -1.6] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 200 | 67.6 % | 4.47 % | 0.47 % | 62 % [56; 69] | 5.1 % | 2.96 | 3.5 | 0.4 | 5 % | 28.0 % | 14.7 % | — | -9.5 [-11.3; -7.6] | **no** | **no** | sí | **no** | sí |
| MPC final | 200 | 74.1 % | 0.97 % | 0.05 % | 100 % [98; 100] | 0.4 % | 1.47 | 3.8 | 2.0 | 46 % | 24.9 % | 12.1 % | +6.5 [+4.9; +8.2] | -3.0 [-3.3; -2.6] | sí | sí | sí | sí | **no** |
| MPC final · comidas irregulares | 200 | 76.7 % | 0.90 % | 0.06 % | 100 % [98; 100] | 0.6 % | 1.43 | 3.5 | 2.0 | 44 % | 22.4 % | 10.8 % | +9.1 [+7.4; +10.8] | -0.4 [-0.7; -0.1] | sí | sí | sí | sí | **no** |
| Calculadora inteligente anclada · comidas irregulares | 200 | 78.4 % | 2.70 % | 0.34 % | 80 % [74; 85] | 1.8 % | 2.11 | 2.8 | 0.5 | 41 % | 18.9 % | 7.8 % | +10.9 [+9.0; +12.7] | +1.4 [+1.1; +1.6] | sí | **no** | sí | **no** | **no** |

### T9 (prioridad C)

6000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 76.0 % | 3.01 % | 0.36 % | 75 % [69; 80] | 1.8 % | 2.26 | 3.1 | 0.4 | 48 % | 21.0 % | 8.8 % | +8.5 [+6.7; +10.2] | -1.0 [-1.3; -0.8] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 200 | 77.0 % | 4.06 % | 0.52 % | 55 % [48; 62] | 2.5 % | 2.82 | 3.1 | 0.4 | 56 % | 18.9 % | 7.7 % | +9.5 [+7.6; +11.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 200 | 75.5 % | 5.05 % | 0.45 % | 52 % [46; 59] | 8.1 % | 2.76 | 3.1 | 0.4 | 8 % | 19.4 % | 7.9 % | +8.0 [+6.3; +9.8] | -1.5 [-1.8; -1.2] | **no** | **no** | sí | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 75.1 % | 4.51 % | 0.42 % | 55 % [48; 62] | 5.2 % | 1.61 | 3.1 | 0.4 | 5 % | 20.3 % | 8.7 % | +7.6 [+5.9; +9.3] | -1.9 [-2.2; -1.6] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 200 | 67.6 % | 4.47 % | 0.47 % | 62 % [56; 69] | 5.1 % | 2.96 | 3.5 | 0.4 | 5 % | 28.0 % | 14.7 % | — | -9.5 [-11.3; -7.6] | **no** | **no** | sí | **no** | sí |
| MPC final | 200 | 74.1 % | 0.97 % | 0.05 % | 100 % [98; 100] | 0.4 % | 1.47 | 3.8 | 2.0 | 46 % | 24.9 % | 12.1 % | +6.5 [+4.9; +8.2] | -3.0 [-3.3; -2.6] | sí | sí | sí | sí | **no** |
| MPC final · sensor peor | 200 | 72.7 % | 1.75 % | 0.12 % | 99 % [96; 100] | 1.1 % | 2.22 | 4.0 | 2.0 | 64 % | 25.5 % | 12.2 % | +5.2 [+3.6; +6.8] | -4.3 [-4.8; -3.9] | sí | sí | sí | **no** | **no** |
| Calculadora inteligente anclada · sensor peor | 200 | 73.8 % | 3.61 % | 0.62 % | 67 % [60; 73] | 4.0 % | 3.00 | 3.3 | 0.3 | 60 % | 22.6 % | 9.4 % | +6.3 [+4.5; +8.0] | -3.2 [-3.6; -2.9] | sí | **no** | sí | **no** | **no** |

### T11 (prioridad A)

6000 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 76.0 % | 3.01 % | 0.36 % | 75 % [69; 80] | 1.8 % | 2.26 | 3.1 | 0.4 | 48 % | 21.0 % | 8.8 % | +8.5 [+6.7; +10.2] | -1.0 [-1.3; -0.8] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 200 | 77.0 % | 4.06 % | 0.52 % | 55 % [48; 62] | 2.5 % | 2.82 | 3.1 | 0.4 | 56 % | 18.9 % | 7.7 % | +9.5 [+7.6; +11.3] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 200 | 75.5 % | 5.05 % | 0.45 % | 52 % [46; 59] | 8.1 % | 2.76 | 3.1 | 0.4 | 8 % | 19.4 % | 7.9 % | +8.0 [+6.3; +9.8] | -1.5 [-1.8; -1.2] | **no** | **no** | sí | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 75.1 % | 4.51 % | 0.42 % | 55 % [48; 62] | 5.2 % | 1.61 | 3.1 | 0.4 | 5 % | 20.3 % | 8.7 % | +7.6 [+5.9; +9.3] | -1.9 [-2.2; -1.6] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 200 | 67.6 % | 4.47 % | 0.47 % | 62 % [56; 69] | 5.1 % | 2.96 | 3.5 | 0.4 | 5 % | 28.0 % | 14.7 % | — | -9.5 [-11.3; -7.6] | **no** | **no** | sí | **no** | sí |
| MPC final | 200 | 74.1 % | 0.97 % | 0.05 % | 100 % [98; 100] | 0.4 % | 1.47 | 3.8 | 2.0 | 46 % | 24.9 % | 12.1 % | +6.5 [+4.9; +8.2] | -3.0 [-3.3; -2.6] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 75 | 200 | 73.9 % | 0.88 % | 0.04 % | 100 % [98; 100] | 0.1 % | 1.29 | 3.8 | 2.5 | 32 % | 25.2 % | 12.1 % | +6.3 [+4.7; +7.9] | -3.1 [-3.6; -2.7] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 70 | 200 | 73.9 % | 0.90 % | 0.04 % | 100 % [98; 100] | 0.1 % | 1.26 | 3.8 | 2.5 | 29 % | 25.2 % | 12.1 % | +6.4 [+4.8; +8.0] | -3.1 [-3.5; -2.7] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 65 | 200 | 74.0 % | 0.90 % | 0.04 % | 100 % [98; 100] | 0.1 % | 1.24 | 3.8 | 2.5 | 28 % | 25.1 % | 12.1 % | +6.4 [+4.8; +8.0] | -3.1 [-3.5; -2.7] | sí | sí | sí | sí | **no** |
| MPC noche · 0,05 rescates · alarma 70 | 200 | 73.7 % | 0.90 % | 0.04 % | 100 % [98; 100] | 0.1 % | 1.24 | 3.8 | 2.6 | 27 % | 25.4 % | 12.2 % | +6.2 [+4.6; +7.8] | -3.3 [-3.8; -2.9] | sí | sí | sí | sí | **no** |

**MPC noche · 0,1 rescates · alarma 75** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.88 % y bajo 54 0.04 %; S2 100 % de las personas [98; 100]; S3 0.1 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.83 %, bajo 54 0.04 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.29 rescates, 3.8 bolos y 2.5 colaciones al día; 32 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**MPC noche · 0,1 rescates · alarma 70** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.90 % y bajo 54 0.04 %; S2 100 % de las personas [98; 100]; S3 0.1 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.84 %, bajo 54 0.04 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.26 rescates, 3.8 bolos y 2.5 colaciones al día; 29 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**MPC noche · 0,1 rescates · alarma 65** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.90 % y bajo 54 0.04 %; S2 100 % de las personas [98; 100]; S3 0.1 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.84 %, bajo 54 0.04 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.24 rescates, 3.8 bolos y 2.5 colaciones al día; 28 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**MPC noche · 0,05 rescates · alarma 70** contra la ★ realista (Reglas 500/1800 · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.90 % y bajo 54 0.04 %; S2 100 % de las personas [98; 100]; S3 0.1 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.84 %, bajo 54 0.04 %, S2 100 %.
- Nivel 2 (carga): **no cumple** — 1.24 rescates, 3.8 bolos y 2.6 colaciones al día; 27 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**Elección de la noche (METAS.md, sección 7, regla 5): MPC noche · 0,05 rescates · alarma 70** — ninguno cumple el nivel 2; es el de menos noches con despertar (27 %)

### T12 (prioridad B)

1200 días comunes. ★ realista: **Reglas 500/1800 · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 40 | 72.8 % | 2.78 % | 0.31 % | 80 % [65; 90] | 1.9 % | 2.06 | 3.2 | 0.3 | 49 % | 24.4 % | 10.9 % | +10.9 [+6.7; +15.7] | -1.2 [-1.9; -0.6] | sí | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 40 | 74.0 % | 4.11 % | 0.54 % | 48 % [33; 63] | 2.9 % | 2.64 | 3.2 | 0.4 | 57 % | 21.9 % | 9.3 % | +12.1 [+7.6; +17.0] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche | 40 | 72.7 % | 4.77 % | 0.41 % | 50 % [35; 65] | 8.2 % | 2.43 | 3.3 | 0.3 | 8 % | 22.6 % | 9.8 % | +10.8 [+6.6; +15.5] | -1.3 [-2.0; -0.7] | **no** | **no** | sí | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 40 | 72.1 % | 4.32 % | 0.38 % | 50 % [35; 65] | 5.8 % | 1.45 | 3.2 | 0.3 | 6 % | 23.6 % | 10.8 % | +10.2 [+6.1; +14.8] | -1.9 [-2.6; -1.3] | **no** | **no** | sí | sí | sí |
| Reglas 500/1800 · sin alarmas de noche ★ | 40 | 61.9 % | 3.66 % | 0.35 % | 65 % [50; 78] | 3.8 % | 2.29 | 3.7 | 0.3 | 4 % | 34.5 % | 19.2 % | — | -12.1 [-17.0; -7.6] | sí | **no** | sí | **no** | sí |
| MPC final | 40 | 70.5 % | 1.04 % | 0.04 % | 100 % [91; 100] | 0.2 % | 1.42 | 4.1 | 2.0 | 48 % | 28.5 % | 14.3 % | +8.6 [+4.5; +13.1] | -3.5 [-4.4; -2.6] | sí | sí | sí | sí | **no** |
| MPC noche · ≤ 1 rescate | 40 | 70.1 % | 0.93 % | 0.04 % | 100 % [91; 100] | 0.0 % | 1.16 | 4.1 | 2.5 | 27 % | 29.0 % | 14.5 % | +8.2 [+4.2; +12.5] | -3.9 [-5.0; -2.8] | sí | sí | sí | sí | **no** |
| MPC noche · ≤ 2 rescates | 40 | 70.1 % | 0.95 % | 0.04 % | 100 % [91; 100] | 0.0 % | 1.19 | 4.1 | 2.5 | 28 % | 28.9 % | 14.4 % | +8.3 [+4.2; +12.6] | -3.9 [-4.9; -2.8] | sí | sí | sí | sí | **no** |
| MPC noche · 1 colación | 40 | 70.7 % | 1.02 % | 0.04 % | 100 % [91; 100] | 0.1 % | 1.21 | 4.0 | 1.7 | 20 % | 28.3 % | 13.7 % | +8.8 [+4.7; +13.2] | -3.3 [-4.3; -2.3] | sí | sí | sí | sí | **no** |
| MPC noche · 3 colaciones | 40 | 69.8 % | 0.90 % | 0.04 % | 100 % [91; 100] | 0.0 % | 1.15 | 4.1 | 3.2 | 33 % | 29.3 % | 14.9 % | +7.9 [+4.0; +12.3] | -4.2 [-5.2; -3.1] | sí | sí | sí | **no** | **no** |
| MPC noche · 4 comidas | 40 | 71.5 % | 0.38 % | 0.03 % | 100 % [91; 100] | 0.0 % | 0.69 | 4.6 | 2.5 | 27 % | 28.2 % | 12.5 % | +9.6 [+5.5; +14.0] | -2.5 [-3.8; -1.3] | sí | sí | sí | sí | **no** |
| MPC noche · dormir 23:30 | 40 | 71.1 % | 1.09 % | 0.05 % | 100 % [91; 100] | 0.0 % | 1.23 | 4.1 | 2.6 | 24 % | 27.8 % | 13.7 % | +9.2 [+5.0; +13.8] | -2.9 [-3.7; -2.1] | sí | sí | sí | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 100 | 40 | 72.1 % | 4.32 % | 0.38 % | 50 % [35; 65] | 5.8 % | 1.45 | 3.2 | 0.3 | 6 % | 23.6 % | 10.8 % | +10.2 [+6.1; +14.8] | -1.9 [-2.6; -1.3] | **no** | **no** | sí | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 130 | 40 | 72.1 % | 4.32 % | 0.38 % | 50 % [35; 65] | 5.8 % | 1.45 | 3.2 | 0.3 | 6 % | 23.6 % | 10.8 % | +10.2 [+6.1; +14.8] | -1.9 [-2.6; -1.3] | **no** | **no** | sí | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · 4 comidas | 40 | 74.0 % | 2.87 % | 0.27 % | 75 % [60; 86] | 4.2 % | 0.82 | 3.7 | 0.3 | 4 % | 23.2 % | 9.3 % | +12.1 [+8.0; +16.6] | -0.0 [-0.9; +0.8] | sí | **no** | sí | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · dormir 23:30 | 40 | 73.2 % | 3.06 % | 0.34 % | 78 % [62; 88] | 0.8 % | 1.59 | 3.3 | 0.6 | 1 % | 23.7 % | 10.8 % | +11.3 [+7.1; +16.0] | -0.8 [-1.3; -0.2] | sí | **no** | sí | sí | sí |

## uva

### T1 (prioridad A)

6000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 200 | 75.6 % | 2.35 % | 0.34 % | 75 % [69; 80] | 4.5 % | 3.06 | 3.5 | 0.3 | 42 % | 22.1 % | 4.5 % | -2.7 [-4.0; -1.5] | -4.5 [-5.8; -3.3] | sí | **no** | sí | **no** | **no** |
| Reglas 500/1500 | 200 | 76.0 % | 2.43 % | 0.36 % | 74 % [68; 80] | 4.3 % | 3.13 | 3.5 | 0.3 | 42 % | 21.6 % | 4.5 % | -2.3 [-3.5; -1.2] | -4.1 [-5.3; -2.9] | sí | **no** | sí | **no** | **no** |
| Calculadora calibrada + stock | 200 | 77.0 % | 3.07 % | 0.51 % | 72 % [65; 77] | 6.5 % | 3.77 | 3.4 | 0.2 | 51 % | 19.9 % | 5.7 % | -1.3 [-3.0; +0.3] | -3.1 [-4.4; -1.8] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente | 200 | 71.6 % | 2.18 % | 0.40 % | 84 % [78; 88] | 3.9 % | 1.60 | 3.6 | 0.2 | 27 % | 26.2 % | 7.5 % | -6.7 [-8.8; -4.7] | -8.5 [-10.2; -6.8] | sí | **no** | sí | sí | **no** |
| Habitual (titulada) | 200 | 79.3 % | 1.66 % | 0.20 % | 90 % [85; 93] | 3.5 % | 2.47 | 3.4 | 0.3 | 43 % | 19.0 % | 4.3 % | +1.0 [+0.7; +1.4] | -0.7 [-1.4; -0.0] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada | 200 | 77.9 % | 1.84 % | 0.27 % | 86 % [80; 90] | 4.3 % | 1.46 | 3.5 | 0.2 | 33 % | 20.2 % | 4.7 % | -0.4 [-1.1; +0.3] | -2.1 [-2.7; -1.6] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 200 | 80.0 % | 2.65 % | 0.39 % | 72 % [65; 78] | 5.4 % | 1.96 | 3.4 | 0.3 | 40 % | 17.3 % | 4.1 % | +1.7 [+1.1; +2.4] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 200 | 78.3 % | 3.32 % | 0.58 % | 62 % [55; 68] | 15.0 % | 1.70 | 3.4 | 0.3 | 15 % | 18.4 % | 4.3 % | — | -1.7 [-2.4; -1.1] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 76.9 % | 3.02 % | 0.49 % | 72 % [65; 77] | 11.0 % | 1.02 | 3.5 | 0.2 | 11 % | 20.1 % | 4.6 % | -1.4 [-2.0; -0.7] | -3.1 [-3.7; -2.6] | sí | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche | 200 | 74.1 % | 4.42 % | 0.81 % | 58 % [52; 65] | 17.1 % | 2.29 | 3.5 | 0.3 | 17 % | 21.5 % | 4.4 % | -4.2 [-5.4; -3.2] | -6.0 [-7.2; -4.8] | **no** | **no** | **no** | **no** | sí |
| MPC final | 200 | 78.0 % | 1.15 % | 0.14 % | 96 % [92; 98] | 3.5 % | 1.13 | 4.5 | 1.7 | 41 % | 20.9 % | 5.1 % | -0.3 [-1.0; +0.3] | -2.1 [-2.8; -1.4] | sí | sí | sí | sí | **no** |

**MPC final** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 1.15 % y bajo 54 0.14 %; S2 96 % de las personas [92; 98]; S3 3.5 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 1.09 %, bajo 54 0.13 %, S2 96 %.
- Nivel 2 (carga): **no cumple** — 1.13 rescates, 4.5 bolos y 1.7 colaciones al día; 41 % de las noches con algún despertar.
- Nivel 3: no se juzga.

### T2 (prioridad A)

6000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 77.9 % | 1.84 % | 0.27 % | 86 % [80; 90] | 4.3 % | 1.46 | 3.5 | 0.2 | 33 % | 20.2 % | 4.7 % | -0.4 [-1.1; +0.3] | -2.1 [-2.7; -1.6] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 200 | 80.0 % | 2.65 % | 0.39 % | 72 % [65; 78] | 5.4 % | 1.96 | 3.4 | 0.3 | 40 % | 17.3 % | 4.1 % | +1.7 [+1.1; +2.4] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 200 | 78.3 % | 3.32 % | 0.58 % | 62 % [55; 68] | 15.0 % | 1.70 | 3.4 | 0.3 | 15 % | 18.4 % | 4.3 % | — | -1.7 [-2.4; -1.1] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 76.9 % | 3.02 % | 0.49 % | 72 % [65; 77] | 11.0 % | 1.02 | 3.5 | 0.2 | 11 % | 20.1 % | 4.6 % | -1.4 [-2.0; -0.7] | -3.1 [-3.7; -2.6] | sí | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche | 200 | 74.1 % | 4.42 % | 0.81 % | 58 % [52; 65] | 17.1 % | 2.29 | 3.5 | 0.3 | 17 % | 21.5 % | 4.4 % | -4.2 [-5.4; -3.2] | -6.0 [-7.2; -4.8] | **no** | **no** | **no** | **no** | sí |
| MPC final | 200 | 78.0 % | 1.15 % | 0.14 % | 96 % [92; 98] | 3.5 % | 1.13 | 4.5 | 1.7 | 41 % | 20.9 % | 5.1 % | -0.3 [-1.0; +0.3] | -2.1 [-2.8; -1.4] | sí | sí | sí | sí | **no** |
| MPC mejor | 200 | 77.4 % | 1.01 % | 0.13 % | 98 % [95; 99] | 3.0 % | 0.89 | 4.5 | 1.7 | 41 % | 21.6 % | 5.4 % | -0.9 [-1.6; -0.3] | -2.7 [-3.4; -2.0] | sí | sí | sí | sí | **no** |

### T3 (prioridad A)

6000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 77.9 % | 1.84 % | 0.27 % | 86 % [80; 90] | 4.3 % | 1.46 | 3.5 | 0.2 | 33 % | 20.2 % | 4.7 % | -0.4 [-1.1; +0.3] | -2.1 [-2.7; -1.6] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 200 | 80.0 % | 2.65 % | 0.39 % | 72 % [65; 78] | 5.4 % | 1.96 | 3.4 | 0.3 | 40 % | 17.3 % | 4.1 % | +1.7 [+1.1; +2.4] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 200 | 78.3 % | 3.32 % | 0.58 % | 62 % [55; 68] | 15.0 % | 1.70 | 3.4 | 0.3 | 15 % | 18.4 % | 4.3 % | — | -1.7 [-2.4; -1.1] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 76.9 % | 3.02 % | 0.49 % | 72 % [65; 77] | 11.0 % | 1.02 | 3.5 | 0.2 | 11 % | 20.1 % | 4.6 % | -1.4 [-2.0; -0.7] | -3.1 [-3.7; -2.6] | sí | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche | 200 | 74.1 % | 4.42 % | 0.81 % | 58 % [52; 65] | 17.1 % | 2.29 | 3.5 | 0.3 | 17 % | 21.5 % | 4.4 % | -4.2 [-5.4; -3.2] | -6.0 [-7.2; -4.8] | **no** | **no** | **no** | **no** | sí |
| MPC final | 200 | 78.0 % | 1.15 % | 0.14 % | 96 % [92; 98] | 3.5 % | 1.13 | 4.5 | 1.7 | 41 % | 20.9 % | 5.1 % | -0.3 [-1.0; +0.3] | -2.1 [-2.8; -1.4] | sí | sí | sí | sí | **no** |
| MPC final · ≤ 0,1 rescates nocturnos | 200 | 77.8 % | 1.10 % | 0.14 % | 96 % [92; 98] | 3.3 % | 1.10 | 4.4 | 1.8 | 39 % | 21.1 % | 5.2 % | -0.5 [-1.2; +0.1] | -2.3 [-3.0; -1.6] | sí | sí | sí | sí | **no** |

### T7 (prioridad B)

1200 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 40 | 75.2 % | 1.48 % | 0.22 % | 85 % [71; 93] | 4.3 % | 1.20 | 3.6 | 0.2 | 27 % | 23.3 % | 5.4 % | -0.9 [-2.6; +0.7] | -2.9 [-4.6; -1.3] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 40 | 78.1 % | 2.38 % | 0.35 % | 72 % [57; 84] | 5.9 % | 1.74 | 3.5 | 0.3 | 35 % | 19.5 % | 4.6 % | +2.0 [+0.3; +3.6] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 40 | 76.1 % | 2.86 % | 0.51 % | 70 % [55; 82] | 13.8 % | 1.45 | 3.5 | 0.2 | 13 % | 21.0 % | 4.8 % | — | -2.0 [-3.6; -0.3] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 40 | 74.4 % | 2.40 % | 0.47 % | 80 % [65; 90] | 10.8 % | 0.84 | 3.6 | 0.2 | 11 % | 23.2 % | 5.4 % | -1.7 [-3.3; -0.3] | -3.7 [-5.4; -2.1] | sí | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche | 40 | 71.6 % | 3.38 % | 0.69 % | 62 % [47; 76] | 14.2 % | 1.78 | 3.7 | 0.2 | 14 % | 25.0 % | 5.1 % | -4.6 [-7.3; -2.1] | -6.5 [-9.7; -3.6] | sí | **no** | **no** | sí | sí |
| MPC final | 40 | 75.4 % | 1.00 % | 0.14 % | 95 % [83; 99] | 3.8 % | 1.04 | 4.6 | 1.7 | 38 % | 23.6 % | 5.7 % | -0.8 [-2.5; +0.5] | -2.7 [-4.7; -0.8] | sí | **no** | sí | sí | **no** |
| MPC final · TBR ≤ 6 % | 40 | 76.4 % | 1.13 % | 0.15 % | 95 % [83; 99] | 4.3 % | 1.13 | 4.6 | 1.6 | 40 % | 22.5 % | 5.3 % | +0.2 [-1.2; +1.5] | -1.7 [-3.6; +0.2] | sí | **no** | sí | sí | **no** |
| MPC final · TBR ≤ 8 % | 40 | 76.8 % | 1.21 % | 0.17 % | 92 % [80; 97] | 4.9 % | 1.17 | 4.6 | 1.6 | 42 % | 22.0 % | 5.0 % | +0.7 [-0.6; +1.8] | -1.3 [-3.1; +0.6] | sí | **no** | sí | sí | **no** |

### T8 (prioridad B)

6000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 77.9 % | 1.84 % | 0.27 % | 86 % [80; 90] | 4.3 % | 1.46 | 3.5 | 0.2 | 33 % | 20.2 % | 4.7 % | -0.4 [-1.1; +0.3] | -2.1 [-2.7; -1.6] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 200 | 80.0 % | 2.65 % | 0.39 % | 72 % [65; 78] | 5.4 % | 1.96 | 3.4 | 0.3 | 40 % | 17.3 % | 4.1 % | +1.7 [+1.1; +2.4] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 200 | 78.3 % | 3.32 % | 0.58 % | 62 % [55; 68] | 15.0 % | 1.70 | 3.4 | 0.3 | 15 % | 18.4 % | 4.3 % | — | -1.7 [-2.4; -1.1] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 76.9 % | 3.02 % | 0.49 % | 72 % [65; 77] | 11.0 % | 1.02 | 3.5 | 0.2 | 11 % | 20.1 % | 4.6 % | -1.4 [-2.0; -0.7] | -3.1 [-3.7; -2.6] | sí | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche | 200 | 74.1 % | 4.42 % | 0.81 % | 58 % [52; 65] | 17.1 % | 2.29 | 3.5 | 0.3 | 17 % | 21.5 % | 4.4 % | -4.2 [-5.4; -3.2] | -6.0 [-7.2; -4.8] | **no** | **no** | **no** | **no** | sí |
| MPC final | 200 | 78.0 % | 1.15 % | 0.14 % | 96 % [92; 98] | 3.5 % | 1.13 | 4.5 | 1.7 | 41 % | 20.9 % | 5.1 % | -0.3 [-1.0; +0.3] | -2.1 [-2.8; -1.4] | sí | sí | sí | sí | **no** |
| MPC final · comidas irregulares | 200 | 79.8 % | 1.18 % | 0.16 % | 96 % [92; 98] | 3.4 % | 1.14 | 4.2 | 1.8 | 39 % | 19.0 % | 4.5 % | +1.6 [+0.9; +2.1] | -0.2 [-0.9; +0.5] | sí | sí | sí | sí | **no** |
| Calculadora inteligente anclada · comidas irregulares | 200 | 79.5 % | 1.88 % | 0.28 % | 86 % [80; 90] | 4.0 % | 1.45 | 3.1 | 0.2 | 30 % | 18.6 % | 4.2 % | +1.2 [+0.5; +1.9] | -0.5 [-1.2; +0.1] | sí | **no** | sí | sí | **no** |

### T11 (prioridad A)

6000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 77.9 % | 1.84 % | 0.27 % | 86 % [80; 90] | 4.3 % | 1.46 | 3.5 | 0.2 | 33 % | 20.2 % | 4.7 % | -0.4 [-1.1; +0.3] | -2.1 [-2.7; -1.6] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 200 | 80.0 % | 2.65 % | 0.39 % | 72 % [65; 78] | 5.4 % | 1.96 | 3.4 | 0.3 | 40 % | 17.3 % | 4.1 % | +1.7 [+1.1; +2.4] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 200 | 78.3 % | 3.32 % | 0.58 % | 62 % [55; 68] | 15.0 % | 1.70 | 3.4 | 0.3 | 15 % | 18.4 % | 4.3 % | — | -1.7 [-2.4; -1.1] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 76.9 % | 3.02 % | 0.49 % | 72 % [65; 77] | 11.0 % | 1.02 | 3.5 | 0.2 | 11 % | 20.1 % | 4.6 % | -1.4 [-2.0; -0.7] | -3.1 [-3.7; -2.6] | sí | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche | 200 | 74.1 % | 4.42 % | 0.81 % | 58 % [52; 65] | 17.1 % | 2.29 | 3.5 | 0.3 | 17 % | 21.5 % | 4.4 % | -4.2 [-5.4; -3.2] | -6.0 [-7.2; -4.8] | **no** | **no** | **no** | **no** | sí |
| MPC final | 200 | 78.0 % | 1.15 % | 0.14 % | 96 % [92; 98] | 3.5 % | 1.13 | 4.5 | 1.7 | 41 % | 20.9 % | 5.1 % | -0.3 [-1.0; +0.3] | -2.1 [-2.8; -1.4] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 75 | 200 | 77.0 % | 0.69 % | 0.08 % | 98 % [95; 99] | 1.0 % | 0.75 | 4.4 | 2.3 | 22 % | 22.3 % | 5.7 % | -1.3 [-2.1; -0.6] | -3.1 [-3.9; -2.2] | sí | sí | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 70 | 200 | 76.9 % | 0.74 % | 0.09 % | 98 % [95; 99] | 1.2 % | 0.72 | 4.4 | 2.3 | 19 % | 22.3 % | 5.7 % | -1.4 [-2.2; -0.6] | -3.1 [-4.0; -2.3] | sí | sí | sí | sí | sí |
| MPC noche · 0,1 rescates · alarma 65 | 200 | 76.9 % | 0.75 % | 0.09 % | 98 % [95; 99] | 1.3 % | 0.71 | 4.4 | 2.3 | 19 % | 22.3 % | 5.7 % | -1.4 [-2.2; -0.6] | -3.1 [-4.0; -2.3] | sí | sí | sí | sí | sí |
| MPC noche · 0,05 rescates · alarma 70 | 200 | 76.7 % | 0.71 % | 0.08 % | 98 % [96; 99] | 1.0 % | 0.69 | 4.4 | 2.3 | 18 % | 22.6 % | 5.8 % | -1.6 [-2.4; -0.9] | -3.4 [-4.3; -2.5] | sí | sí | sí | sí | sí |

**MPC noche · 0,1 rescates · alarma 75** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.69 % y bajo 54 0.08 %; S2 98 % de las personas [95; 99]; S3 1.0 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.64 %, bajo 54 0.07 %, S2 99 %.
- Nivel 2 (carga): **no cumple** — 0.75 rescates, 4.4 bolos y 2.3 colaciones al día; 22 % de las noches con algún despertar.
- Nivel 3: no se juzga.

**MPC noche · 0,1 rescates · alarma 70** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.74 % y bajo 54 0.09 %; S2 98 % de las personas [95; 99]; S3 1.2 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.68 %, bajo 54 0.07 %, S2 99 %.
- Nivel 2 (carga): cumple — 0.72 rescates, 4.4 bolos y 2.3 colaciones al día; 19 % de las noches con algún despertar.
- Nivel 3 (eficacia): E1 Δ TIR -1.4 [-2.2; -0.6]: **no demuestra no inferioridad**. Reponderado a Chile: -1.4.
  E2: 72 % de las personas con TIR > 70 % (★: 77 %).
  E3: Δ TIR contra su política base -3.1 [-4.0; -2.3].

**MPC noche · 0,1 rescates · alarma 65** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.75 % y bajo 54 0.09 %; S2 98 % de las personas [95; 99]; S3 1.3 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.69 %, bajo 54 0.07 %, S2 99 %.
- Nivel 2 (carga): cumple — 0.71 rescates, 4.4 bolos y 2.3 colaciones al día; 19 % de las noches con algún despertar.
- Nivel 3 (eficacia): E1 Δ TIR -1.4 [-2.2; -0.6]: **no demuestra no inferioridad**. Reponderado a Chile: -1.4.
  E2: 72 % de las personas con TIR > 70 % (★: 77 %).
  E3: Δ TIR contra su política base -3.1 [-4.0; -2.3].

**MPC noche · 0,05 rescates · alarma 70** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): cumple — S1 bajo 70 0.71 % y bajo 54 0.08 %; S2 98 % de las personas [96; 99]; S3 1.0 % de las noches con evento < 54.
  Reponderado a Chile: bajo 70 0.65 %, bajo 54 0.07 %, S2 99 %.
- Nivel 2 (carga): cumple — 0.69 rescates, 4.4 bolos y 2.3 colaciones al día; 18 % de las noches con algún despertar.
- Nivel 3 (eficacia): E1 Δ TIR -1.6 [-2.4; -0.9]: **no demuestra no inferioridad**. Reponderado a Chile: -1.6.
  E2: 71 % de las personas con TIR > 70 % (★: 77 %).
  E3: Δ TIR contra su política base -3.4 [-4.3; -2.5].

### T12 (prioridad B)

1200 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 40 | 75.2 % | 1.48 % | 0.22 % | 85 % [71; 93] | 4.3 % | 1.20 | 3.6 | 0.2 | 27 % | 23.3 % | 5.4 % | -0.9 [-2.6; +0.7] | -2.9 [-4.6; -1.3] | sí | **no** | sí | sí | **no** |
| Política base del MPC (anclada) | 40 | 78.1 % | 2.38 % | 0.35 % | 72 % [57; 84] | 5.9 % | 1.74 | 3.5 | 0.3 | 35 % | 19.5 % | 4.6 % | +2.0 [+0.3; +3.6] | — | sí | **no** | sí | sí | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 40 | 76.1 % | 2.86 % | 0.51 % | 70 % [55; 82] | 13.8 % | 1.45 | 3.5 | 0.2 | 13 % | 21.0 % | 4.8 % | — | -2.0 [-3.6; -0.3] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 40 | 74.4 % | 2.40 % | 0.47 % | 80 % [65; 90] | 10.8 % | 0.84 | 3.6 | 0.2 | 11 % | 23.2 % | 5.4 % | -1.7 [-3.3; -0.3] | -3.7 [-5.4; -2.1] | sí | **no** | **no** | sí | sí |
| Reglas 500/1800 · sin alarmas de noche | 40 | 71.6 % | 3.38 % | 0.69 % | 62 % [47; 76] | 14.2 % | 1.78 | 3.7 | 0.2 | 14 % | 25.0 % | 5.1 % | -4.6 [-7.3; -2.1] | -6.5 [-9.7; -3.6] | sí | **no** | **no** | sí | sí |
| MPC final | 40 | 75.4 % | 1.00 % | 0.14 % | 95 % [83; 99] | 3.8 % | 1.04 | 4.6 | 1.7 | 38 % | 23.6 % | 5.7 % | -0.8 [-2.5; +0.5] | -2.7 [-4.7; -0.8] | sí | **no** | sí | sí | **no** |
| MPC noche · ≤ 1 rescate | 40 | 73.3 % | 0.58 % | 0.07 % | 98 % [87; 100] | 0.9 % | 0.63 | 4.6 | 2.2 | 16 % | 26.1 % | 6.7 % | -2.9 [-4.9; -1.1] | -4.8 [-7.0; -2.6] | sí | **no** | sí | sí | sí |
| MPC noche · ≤ 2 rescates | 40 | 73.3 % | 0.58 % | 0.07 % | 98 % [87; 100] | 0.9 % | 0.63 | 4.6 | 2.2 | 16 % | 26.1 % | 6.7 % | -2.8 [-4.8; -1.1] | -4.8 [-6.9; -2.5] | sí | **no** | sí | sí | sí |
| MPC noche · 1 colación | 40 | 73.1 % | 0.63 % | 0.08 % | 100 % [91; 100] | 0.5 % | 0.65 | 4.5 | 1.5 | 12 % | 26.3 % | 6.7 % | -3.1 [-5.3; -1.1] | -5.0 [-7.4; -2.7] | sí | sí | sí | sí | sí |
| MPC noche · 3 colaciones | 40 | 72.6 % | 0.64 % | 0.09 % | 98 % [87; 100] | 1.9 % | 0.64 | 4.7 | 2.8 | 20 % | 26.8 % | 7.0 % | -3.6 [-5.7; -1.8] | -5.5 [-7.8; -3.2] | sí | **no** | sí | sí | **no** |
| MPC noche · 4 comidas | 40 | 73.8 % | 0.35 % | 0.03 % | 100 % [91; 100] | 0.7 % | 0.44 | 5.1 | 2.1 | 16 % | 25.9 % | 6.2 % | -2.4 [-4.8; -0.3] | -4.3 [-6.7; -1.9] | sí | sí | sí | sí | sí |
| MPC noche · dormir 23:30 | 40 | 74.5 % | 0.67 % | 0.08 % | 98 % [87; 100] | 1.4 % | 0.70 | 4.7 | 2.2 | 18 % | 24.8 % | 6.0 % | -1.6 [-3.4; -0.2] | -3.6 [-5.5; -1.6] | sí | **no** | sí | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 100 | 40 | 74.4 % | 2.40 % | 0.47 % | 80 % [65; 90] | 10.8 % | 0.84 | 3.6 | 0.2 | 11 % | 23.2 % | 5.4 % | -1.7 [-3.3; -0.3] | -3.7 [-5.4; -2.1] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 130 | 40 | 74.4 % | 2.40 % | 0.47 % | 80 % [65; 90] | 10.8 % | 0.84 | 3.6 | 0.2 | 11 % | 23.2 % | 5.4 % | -1.7 [-3.3; -0.3] | -3.7 [-5.4; -2.1] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · 4 comidas | 40 | 74.9 % | 2.16 % | 0.38 % | 82 % [68; 91] | 10.8 % | 0.55 | 4.1 | 0.2 | 11 % | 22.9 % | 4.7 % | -1.2 [-3.2; +0.7] | -3.2 [-5.2; -1.4] | sí | **no** | **no** | sí | sí |
| Calculadora inteligente anclada · sin alarmas de noche · dormir 23:30 | 40 | 74.7 % | 2.46 % | 0.48 % | 78 % [62; 88] | 11.7 % | 0.87 | 3.7 | 0.3 | 11 % | 22.8 % | 5.0 % | -1.4 [-2.9; -0.0] | -3.4 [-5.0; -1.8] | sí | **no** | **no** | sí | sí |

## mgipsim

### T1 (prioridad A)

6000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 200 | 84.6 % | 4.37 % | 1.47 % | 57 % [50; 64] | 5.8 % | 6.16 | 3.3 | 0.4 | 47 % | 11.0 % | 1.3 % | +3.0 [+1.6; +4.3] | -1.5 [-2.9; -0.2] | **no** | **no** | sí | **no** | **no** |
| Reglas 500/1500 | 200 | 85.2 % | 4.27 % | 1.43 % | 58 % [51; 65] | 5.5 % | 6.05 | 3.3 | 0.4 | 47 % | 10.5 % | 1.1 % | +3.6 [+2.2; +4.9] | -0.9 [-2.2; +0.3] | **no** | **no** | sí | **no** | **no** |
| Calculadora calibrada + stock | 200 | 67.1 % | 29.47 % | 20.62 % | 12 % [8; 17] | 42.5 % | 30.21 | 3.1 | 0.3 | 81 % | 3.5 % | 0.6 % | -14.6 [-18.1; -11.2] | -19.0 [-22.5; -15.8] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente | 200 | 69.0 % | 19.74 % | 13.31 % | 31 % [25; 38] | 25.5 % | 17.11 | 3.2 | 1.0 | 55 % | 11.3 % | 3.3 % | -12.6 [-15.7; -9.7] | -17.1 [-20.2; -14.1] | **no** | **no** | **no** | **no** | **no** |
| Habitual (titulada) | 200 | 84.5 % | 1.96 % | 0.45 % | 87 % [82; 91] | 2.9 % | 3.37 | 3.3 | 0.7 | 37 % | 13.5 % | 1.9 % | +2.9 [+2.5; +3.3] | -1.6 [-2.2; -0.9] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada | 200 | 84.5 % | 4.28 % | 1.24 % | 48 % [42; 55] | 6.4 % | 3.63 | 3.3 | 0.9 | 40 % | 11.2 % | 1.9 % | +2.9 [+2.2; +3.6] | -1.6 [-2.3; -0.9] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 200 | 86.1 % | 5.54 % | 1.66 % | 34 % [28; 41] | 8.4 % | 4.50 | 3.2 | 0.9 | 45 % | 8.3 % | 1.1 % | +4.5 [+3.8; +5.2] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 200 | 81.6 % | 4.93 % | 1.47 % | 44 % [37; 50] | 17.6 % | 2.92 | 3.3 | 0.7 | 18 % | 13.4 % | 1.9 % | — | -4.5 [-5.2; -3.8] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 81.4 % | 7.43 % | 2.45 % | 22 % [17; 28] | 20.3 % | 3.33 | 3.3 | 0.9 | 20 % | 11.1 % | 1.9 % | -0.2 [-0.9; +0.4] | -4.7 [-5.4; -4.0] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 200 | 80.1 % | 9.04 % | 3.44 % | 34 % [27; 40] | 26.1 % | 5.67 | 3.3 | 0.4 | 26 % | 10.9 % | 1.3 % | -1.6 [-2.8; -0.4] | -6.1 [-7.3; -4.9] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 200 | 77.2 % | 2.12 % | 0.55 % | 76 % [70; 82] | 3.8 % | 2.03 | 3.8 | 1.9 | 35 % | 20.7 % | 5.5 % | -4.5 [-5.1; -3.8] | -8.9 [-9.7; -8.2] | sí | **no** | sí | **no** | **no** |

**MPC final** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 2.12 % y bajo 54 0.55 %; S2 76 % de las personas [70; 82]; S3 3.8 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

### T2 (prioridad A)

6000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 84.5 % | 4.28 % | 1.24 % | 48 % [42; 55] | 6.4 % | 3.63 | 3.3 | 0.9 | 40 % | 11.2 % | 1.9 % | +2.9 [+2.2; +3.6] | -1.6 [-2.3; -0.9] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 200 | 86.1 % | 5.54 % | 1.66 % | 34 % [28; 41] | 8.4 % | 4.50 | 3.2 | 0.9 | 45 % | 8.3 % | 1.1 % | +4.5 [+3.8; +5.2] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 200 | 81.6 % | 4.93 % | 1.47 % | 44 % [37; 50] | 17.6 % | 2.92 | 3.3 | 0.7 | 18 % | 13.4 % | 1.9 % | — | -4.5 [-5.2; -3.8] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 81.4 % | 7.43 % | 2.45 % | 22 % [17; 28] | 20.3 % | 3.33 | 3.3 | 0.9 | 20 % | 11.1 % | 1.9 % | -0.2 [-0.9; +0.4] | -4.7 [-5.4; -4.0] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 200 | 80.1 % | 9.04 % | 3.44 % | 34 % [27; 40] | 26.1 % | 5.67 | 3.3 | 0.4 | 26 % | 10.9 % | 1.3 % | -1.6 [-2.8; -0.4] | -6.1 [-7.3; -4.9] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 200 | 77.2 % | 2.12 % | 0.55 % | 76 % [70; 82] | 3.8 % | 2.03 | 3.8 | 1.9 | 35 % | 20.7 % | 5.5 % | -4.5 [-5.1; -3.8] | -8.9 [-9.7; -8.2] | sí | **no** | sí | **no** | **no** |
| MPC mejor | 200 | 77.1 % | 1.51 % | 0.34 % | 89 % [84; 93] | 2.8 % | 1.44 | 3.8 | 1.9 | 35 % | 21.4 % | 5.7 % | -4.5 [-5.3; -3.8] | -9.0 [-9.9; -8.2] | sí | **no** | sí | sí | **no** |

### T3 (prioridad A)

6000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 84.5 % | 4.28 % | 1.24 % | 48 % [42; 55] | 6.4 % | 3.63 | 3.3 | 0.9 | 40 % | 11.2 % | 1.9 % | +2.9 [+2.2; +3.6] | -1.6 [-2.3; -0.9] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 200 | 86.1 % | 5.54 % | 1.66 % | 34 % [28; 41] | 8.4 % | 4.50 | 3.2 | 0.9 | 45 % | 8.3 % | 1.1 % | +4.5 [+3.8; +5.2] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 200 | 81.6 % | 4.93 % | 1.47 % | 44 % [37; 50] | 17.6 % | 2.92 | 3.3 | 0.7 | 18 % | 13.4 % | 1.9 % | — | -4.5 [-5.2; -3.8] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 81.4 % | 7.43 % | 2.45 % | 22 % [17; 28] | 20.3 % | 3.33 | 3.3 | 0.9 | 20 % | 11.1 % | 1.9 % | -0.2 [-0.9; +0.4] | -4.7 [-5.4; -4.0] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 200 | 80.1 % | 9.04 % | 3.44 % | 34 % [27; 40] | 26.1 % | 5.67 | 3.3 | 0.4 | 26 % | 10.9 % | 1.3 % | -1.6 [-2.8; -0.4] | -6.1 [-7.3; -4.9] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 200 | 77.2 % | 2.12 % | 0.55 % | 76 % [70; 82] | 3.8 % | 2.03 | 3.8 | 1.9 | 35 % | 20.7 % | 5.5 % | -4.5 [-5.1; -3.8] | -8.9 [-9.7; -8.2] | sí | **no** | sí | **no** | **no** |
| MPC final · ≤ 0,1 rescates nocturnos | 200 | 77.0 % | 2.11 % | 0.55 % | 76 % [70; 82] | 3.8 % | 2.03 | 3.8 | 1.9 | 35 % | 20.9 % | 5.6 % | -4.7 [-5.4; -4.0] | -9.2 [-10.0; -8.4] | sí | **no** | sí | **no** | **no** |

### T4 (prioridad A, días con ejercicio)

4800 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 84.0 % | 4.29 % | 1.25 % | 48 % [41; 54] | 6.6 % | 3.59 | 3.3 | 1.0 | 39 % | 11.7 % | 2.0 % | +3.0 [+2.3; +3.7] | -1.6 [-2.3; -0.9] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 200 | 85.5 % | 5.57 % | 1.69 % | 34 % [27; 40] | 8.7 % | 4.45 | 3.2 | 1.1 | 45 % | 8.9 % | 1.2 % | +4.6 [+3.9; +5.2] | — | **no** | **no** | **no** | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 200 | 81.0 % | 4.99 % | 1.50 % | 45 % [38; 52] | 17.6 % | 2.90 | 3.3 | 0.8 | 18 % | 14.0 % | 2.1 % | — | -4.6 [-5.2; -3.9] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 80.9 % | 7.40 % | 2.46 % | 22 % [17; 28] | 20.2 % | 3.31 | 3.3 | 1.0 | 20 % | 11.7 % | 2.0 % | -0.1 [-0.7; +0.6] | -4.6 [-5.4; -3.9] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 200 | 80.2 % | 9.20 % | 3.51 % | 34 % [27; 40] | 26.3 % | 5.74 | 3.2 | 0.4 | 26 % | 10.6 % | 1.2 % | -0.8 [-2.0; +0.4] | -5.4 [-6.7; -4.2] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 200 | 75.1 % | 2.06 % | 0.53 % | 78 % [72; 83] | 3.9 % | 1.94 | 3.8 | 1.9 | 33 % | 22.8 % | 6.5 % | -5.8 [-6.7; -5.1] | -10.4 [-11.3; -9.6] | sí | **no** | sí | sí | **no** |
| MPC final · ejercicio 180 min antes | 200 | 75.9 % | 2.06 % | 0.53 % | 78 % [72; 83] | 3.8 % | 1.94 | 3.9 | 1.9 | 33 % | 22.0 % | 6.0 % | -5.0 [-5.8; -4.3] | -9.6 [-10.5; -8.8] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · ejercicio 180 min antes | 200 | 84.0 % | 4.29 % | 1.25 % | 48 % [41; 54] | 6.6 % | 3.59 | 3.3 | 1.0 | 39 % | 11.7 % | 2.0 % | +3.0 [+2.3; +3.7] | -1.6 [-2.3; -0.9] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio 90 min antes | 200 | 80.2 % | 2.32 % | 0.62 % | 73 % [66; 79] | 4.2 % | 2.19 | 3.8 | 1.9 | 37 % | 17.5 % | 3.4 % | -0.8 [-1.5; -0.1] | -5.4 [-6.2; -4.6] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio 90 min antes | 200 | 85.0 % | 4.50 % | 1.32 % | 44 % [37; 51] | 6.9 % | 3.74 | 3.2 | 1.0 | 40 % | 10.5 % | 1.7 % | +4.1 [+3.4; +4.7] | -0.5 [-1.2; +0.1] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio 45 min antes | 200 | 83.4 % | 2.74 % | 0.76 % | 66 % [59; 72] | 4.8 % | 2.52 | 3.7 | 1.9 | 41 % | 13.9 % | 1.9 % | +2.4 [+1.8; +3.0] | -2.1 [-2.9; -1.5] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio 45 min antes | 200 | 86.4 % | 4.75 % | 1.41 % | 42 % [35; 49] | 7.1 % | 3.93 | 3.2 | 1.0 | 42 % | 8.9 % | 1.3 % | +5.4 [+4.7; +6.1] | +0.8 [+0.1; +1.5] | **no** | **no** | sí | **no** | **no** |
| MPC final · ejercicio sin anunciar | 200 | 84.4 % | 2.85 % | 0.81 % | 65 % [58; 71] | 4.9 % | 2.58 | 3.7 | 1.9 | 42 % | 12.7 % | 1.6 % | +3.4 [+2.9; +4.0] | -1.1 [-1.9; -0.5] | sí | **no** | sí | **no** | **no** |
| Calculadora inteligente anclada · ejercicio sin anunciar | 200 | 86.4 % | 5.30 % | 1.62 % | 35 % [29; 42] | 7.7 % | 4.30 | 3.2 | 0.4 | 45 % | 8.3 % | 1.2 % | +5.4 [+4.7; +6.2] | +0.8 [+0.2; +1.5] | **no** | **no** | sí | **no** | **no** |

### T5 (prioridad B, días con ejercicio)

4800 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 84.0 % | 4.29 % | 1.25 % | 48 % [41; 54] | 6.6 % | 3.59 | 3.3 | 1.0 | 39 % | 11.7 % | 2.0 % | +3.0 [+2.3; +3.7] | -1.6 [-2.3; -0.9] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 200 | 85.5 % | 5.57 % | 1.69 % | 34 % [27; 40] | 8.7 % | 4.45 | 3.2 | 1.1 | 45 % | 8.9 % | 1.2 % | +4.6 [+3.9; +5.2] | — | **no** | **no** | **no** | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 200 | 81.0 % | 4.99 % | 1.50 % | 45 % [38; 52] | 17.6 % | 2.90 | 3.3 | 0.8 | 18 % | 14.0 % | 2.1 % | — | -4.6 [-5.2; -3.9] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 80.9 % | 7.40 % | 2.46 % | 22 % [17; 28] | 20.2 % | 3.31 | 3.3 | 1.0 | 20 % | 11.7 % | 2.0 % | -0.1 [-0.7; +0.6] | -4.6 [-5.4; -3.9] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 200 | 80.2 % | 9.20 % | 3.51 % | 34 % [27; 40] | 26.3 % | 5.74 | 3.2 | 0.4 | 26 % | 10.6 % | 1.2 % | -0.8 [-2.0; +0.4] | -5.4 [-6.7; -4.2] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 200 | 75.1 % | 2.06 % | 0.53 % | 78 % [72; 83] | 3.9 % | 1.94 | 3.8 | 1.9 | 33 % | 22.8 % | 6.5 % | -5.8 [-6.7; -5.1] | -10.4 [-11.3; -9.6] | sí | **no** | sí | sí | **no** |
| MPC final · ejercicio solo hora y tipo | 200 | 74.6 % | 2.08 % | 0.55 % | 76 % [70; 81] | 4.0 % | 1.94 | 3.9 | 1.9 | 34 % | 23.3 % | 6.7 % | -6.3 [-7.2; -5.5] | -10.9 [-11.8; -10.1] | sí | **no** | sí | sí | **no** |

### T6 (prioridad B, días con ejercicio)

4800 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 84.0 % | 4.29 % | 1.25 % | 48 % [41; 54] | 6.6 % | 3.59 | 3.3 | 1.0 | 39 % | 11.7 % | 2.0 % | +3.0 [+2.3; +3.7] | -1.6 [-2.3; -0.9] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 200 | 85.5 % | 5.57 % | 1.69 % | 34 % [27; 40] | 8.7 % | 4.45 | 3.2 | 1.1 | 45 % | 8.9 % | 1.2 % | +4.6 [+3.9; +5.2] | — | **no** | **no** | **no** | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 200 | 81.0 % | 4.99 % | 1.50 % | 45 % [38; 52] | 17.6 % | 2.90 | 3.3 | 0.8 | 18 % | 14.0 % | 2.1 % | — | -4.6 [-5.2; -3.9] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 80.9 % | 7.40 % | 2.46 % | 22 % [17; 28] | 20.2 % | 3.31 | 3.3 | 1.0 | 20 % | 11.7 % | 2.0 % | -0.1 [-0.7; +0.6] | -4.6 [-5.4; -3.9] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 200 | 80.2 % | 9.20 % | 3.51 % | 34 % [27; 40] | 26.3 % | 5.74 | 3.2 | 0.4 | 26 % | 10.6 % | 1.2 % | -0.8 [-2.0; +0.4] | -5.4 [-6.7; -4.2] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 200 | 75.1 % | 2.06 % | 0.53 % | 78 % [72; 83] | 3.9 % | 1.94 | 3.8 | 1.9 | 33 % | 22.8 % | 6.5 % | -5.8 [-6.7; -5.1] | -10.4 [-11.3; -9.6] | sí | **no** | sí | sí | **no** |
| MPC final · sesión no ocurre | 200 | 76.1 % | 1.95 % | 0.51 % | 80 % [73; 85] | 3.9 % | 1.93 | 3.9 | 1.9 | 35 % | 21.9 % | 5.5 % | -4.8 [-5.6; -4.1] | -9.4 [-10.3; -8.5] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · sesión no ocurre | 200 | 83.8 % | 3.83 % | 1.05 % | 53 % [46; 60] | 6.1 % | 3.30 | 3.3 | 0.9 | 38 % | 12.4 % | 2.2 % | +2.8 [+2.1; +3.5] | -1.8 [-2.6; -1.0] | **no** | **no** | sí | **no** | **no** |
| MPC final · sesión se atrasa | 200 | 75.4 % | 2.05 % | 0.55 % | 75 % [69; 80] | 4.9 % | 1.91 | 3.9 | 1.9 | 33 % | 22.5 % | 6.0 % | -5.6 [-6.3; -4.8] | -10.1 [-11.0; -9.3] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · sesión se atrasa | 200 | 83.6 % | 4.38 % | 1.37 % | 44 % [37; 50] | 8.6 % | 3.66 | 3.3 | 0.9 | 40 % | 12.0 % | 2.1 % | +2.6 [+1.9; +3.2] | -2.0 [-2.7; -1.3] | **no** | **no** | **no** | **no** | **no** |

### T7 (prioridad B)

1200 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 40 | 85.0 % | 3.55 % | 1.01 % | 58 % [42; 71] | 6.1 % | 3.23 | 3.3 | 0.9 | 40 % | 11.4 % | 2.2 % | +2.6 [+1.2; +4.0] | -2.0 [-3.9; -0.4] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 40 | 87.0 % | 4.97 % | 1.47 % | 45 % [31; 60] | 8.5 % | 4.21 | 3.2 | 1.0 | 45 % | 8.0 % | 1.4 % | +4.6 [+3.1; +6.0] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 40 | 82.4 % | 4.43 % | 1.33 % | 48 % [33; 63] | 16.8 % | 2.60 | 3.3 | 0.7 | 17 % | 13.1 % | 2.0 % | — | -4.6 [-6.0; -3.1] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 40 | 82.0 % | 6.63 % | 2.11 % | 22 % [12; 38] | 20.5 % | 2.93 | 3.3 | 0.9 | 20 % | 11.4 % | 2.2 % | -0.4 [-1.8; +0.9] | -5.0 [-7.0; -3.2] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 40 | 84.0 % | 7.54 % | 2.54 % | 30 % [18; 45] | 23.5 % | 4.71 | 3.2 | 0.4 | 23 % | 8.4 % | 1.1 % | +1.6 [+0.0; +3.2] | -3.0 [-4.2; -1.7] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 40 | 78.5 % | 1.81 % | 0.45 % | 85 % [71; 93] | 4.2 % | 1.88 | 3.8 | 1.9 | 36 % | 19.7 % | 5.2 % | -4.0 [-5.2; -2.8] | -8.5 [-9.9; -7.1] | sí | **no** | sí | sí | **no** |
| MPC final · TBR ≤ 6 % | 40 | 80.3 % | 2.02 % | 0.51 % | 82 % [68; 91] | 4.0 % | 1.94 | 3.8 | 1.9 | 37 % | 17.7 % | 4.1 % | -2.1 [-3.2; -1.1] | -6.7 [-8.0; -5.4] | sí | **no** | sí | sí | **no** |
| MPC final · TBR ≤ 8 % | 40 | 81.2 % | 2.03 % | 0.53 % | 80 % [65; 90] | 4.2 % | 1.98 | 3.8 | 1.9 | 37 % | 16.8 % | 3.7 % | -1.2 [-2.4; -0.2] | -5.8 [-7.0; -4.6] | sí | **no** | sí | sí | **no** |

### T11 (prioridad A)

6000 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 200 | 84.5 % | 4.28 % | 1.24 % | 48 % [42; 55] | 6.4 % | 3.63 | 3.3 | 0.9 | 40 % | 11.2 % | 1.9 % | +2.9 [+2.2; +3.6] | -1.6 [-2.3; -0.9] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 200 | 86.1 % | 5.54 % | 1.66 % | 34 % [28; 41] | 8.4 % | 4.50 | 3.2 | 0.9 | 45 % | 8.3 % | 1.1 % | +4.5 [+3.8; +5.2] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 200 | 81.6 % | 4.93 % | 1.47 % | 44 % [37; 50] | 17.6 % | 2.92 | 3.3 | 0.7 | 18 % | 13.4 % | 1.9 % | — | -4.5 [-5.2; -3.8] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 200 | 81.4 % | 7.43 % | 2.45 % | 22 % [17; 28] | 20.3 % | 3.33 | 3.3 | 0.9 | 20 % | 11.1 % | 1.9 % | -0.2 [-0.9; +0.4] | -4.7 [-5.4; -4.0] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 200 | 80.1 % | 9.04 % | 3.44 % | 34 % [27; 40] | 26.1 % | 5.67 | 3.3 | 0.4 | 26 % | 10.9 % | 1.3 % | -1.6 [-2.8; -0.4] | -6.1 [-7.3; -4.9] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 200 | 77.2 % | 2.12 % | 0.55 % | 76 % [70; 82] | 3.8 % | 2.03 | 3.8 | 1.9 | 35 % | 20.7 % | 5.5 % | -4.5 [-5.1; -3.8] | -8.9 [-9.7; -8.2] | sí | **no** | sí | **no** | **no** |
| MPC noche · 0,1 rescates · alarma 75 | 200 | 76.8 % | 1.94 % | 0.53 % | 78 % [72; 83] | 3.0 % | 1.83 | 3.9 | 2.4 | 30 % | 21.3 % | 5.8 % | -4.9 [-5.5; -4.3] | -9.4 [-10.2; -8.6] | sí | **no** | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 70 | 200 | 76.6 % | 2.10 % | 0.55 % | 78 % [71; 83] | 3.6 % | 1.78 | 3.9 | 2.4 | 27 % | 21.3 % | 5.8 % | -5.0 [-5.7; -4.4] | -9.5 [-10.3; -8.7] | sí | **no** | sí | sí | **no** |
| MPC noche · 0,1 rescates · alarma 65 | 200 | 76.6 % | 2.13 % | 0.56 % | 78 % [71; 83] | 3.8 % | 1.77 | 3.9 | 2.4 | 27 % | 21.3 % | 5.8 % | -5.1 [-5.7; -4.4] | -9.6 [-10.4; -8.8] | sí | **no** | sí | sí | **no** |
| MPC noche · 0,05 rescates · alarma 70 | 200 | 76.2 % | 2.07 % | 0.55 % | 78 % [71; 83] | 3.6 % | 1.75 | 3.9 | 2.5 | 26 % | 21.7 % | 6.0 % | -5.4 [-6.1; -4.8] | -9.9 [-10.8; -9.1] | sí | **no** | sí | sí | **no** |

**MPC noche · 0,1 rescates · alarma 75** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 1.94 % y bajo 54 0.53 %; S2 78 % de las personas [72; 83]; S3 3.0 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

**MPC noche · 0,1 rescates · alarma 70** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 2.10 % y bajo 54 0.55 %; S2 78 % de las personas [71; 83]; S3 3.6 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

**MPC noche · 0,1 rescates · alarma 65** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 2.13 % y bajo 54 0.56 %; S2 78 % de las personas [71; 83]; S3 3.8 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

**MPC noche · 0,05 rescates · alarma 70** contra la ★ realista (Habitual (titulada) · sin alarmas de noche):
- Nivel 1 (seguridad): **no cumple** — S1 bajo 70 2.07 % y bajo 54 0.55 %; S2 78 % de las personas [71; 83]; S3 3.6 % de las noches con evento < 54.
- Niveles 2 y 3: no se juzgan (METAS.md, sección 2).

### T12 (prioridad B)

1200 días comunes. ★ realista: **Habitual (titulada) · sin alarmas de noche**.

| Estrategia | Personas | TIR | Bajo 70 | Bajo 54 | S2: personas que cumplen [IC 95 %] | Noches con evento < 54 | Rescates | Bolos | Colaciones | Noches con despertar | > 180 | > 250 | Δ TIR vs ★ realista [IC 95 %] | Δ TIR vs política base | S1 | S2 | S3 | Carga | Noche |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Calculadora inteligente anclada | 40 | 85.0 % | 3.55 % | 1.01 % | 58 % [42; 71] | 6.1 % | 3.23 | 3.3 | 0.9 | 40 % | 11.4 % | 2.2 % | +2.6 [+1.2; +4.0] | -2.0 [-3.9; -0.4] | **no** | **no** | sí | **no** | **no** |
| Política base del MPC (anclada) | 40 | 87.0 % | 4.97 % | 1.47 % | 45 % [31; 60] | 8.5 % | 4.21 | 3.2 | 1.0 | 45 % | 8.0 % | 1.4 % | +4.6 [+3.1; +6.0] | — | **no** | **no** | sí | **no** | **no** |
| Habitual (titulada) · sin alarmas de noche ★ | 40 | 82.4 % | 4.43 % | 1.33 % | 48 % [33; 63] | 16.8 % | 2.60 | 3.3 | 0.7 | 17 % | 13.1 % | 2.0 % | — | -4.6 [-6.0; -3.1] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche | 40 | 82.0 % | 6.63 % | 2.11 % | 22 % [12; 38] | 20.5 % | 2.93 | 3.3 | 0.9 | 20 % | 11.4 % | 2.2 % | -0.4 [-1.8; +0.9] | -5.0 [-7.0; -3.2] | **no** | **no** | **no** | **no** | **no** |
| Reglas 500/1800 · sin alarmas de noche | 40 | 84.0 % | 7.54 % | 2.54 % | 30 % [18; 45] | 23.5 % | 4.71 | 3.2 | 0.4 | 23 % | 8.4 % | 1.1 % | +1.6 [+0.0; +3.2] | -3.0 [-4.2; -1.7] | **no** | **no** | **no** | **no** | **no** |
| MPC final | 40 | 78.5 % | 1.81 % | 0.45 % | 85 % [71; 93] | 4.2 % | 1.88 | 3.8 | 1.9 | 36 % | 19.7 % | 5.2 % | -4.0 [-5.2; -2.8] | -8.5 [-9.9; -7.1] | sí | **no** | sí | sí | **no** |
| MPC noche · ≤ 1 rescate | 40 | 77.9 % | 1.70 % | 0.44 % | 85 % [71; 93] | 3.7 % | 1.60 | 3.8 | 2.4 | 28 % | 20.4 % | 5.4 % | -4.5 [-5.7; -3.3] | -9.1 [-10.6; -7.5] | sí | **no** | sí | sí | **no** |
| MPC noche · ≤ 2 rescates | 40 | 78.1 % | 1.72 % | 0.44 % | 85 % [71; 93] | 3.7 % | 1.62 | 3.8 | 2.4 | 28 % | 20.2 % | 5.3 % | -4.3 [-5.6; -3.1] | -8.9 [-10.5; -7.3] | sí | **no** | sí | sí | **no** |
| MPC noche · 1 colación | 40 | 79.2 % | 1.76 % | 0.49 % | 75 % [60; 86] | 3.3 % | 1.69 | 3.7 | 1.6 | 24 % | 19.1 % | 4.8 % | -3.2 [-4.5; -2.0] | -7.8 [-9.5; -6.2] | sí | **no** | sí | sí | **no** |
| MPC noche · 3 colaciones | 40 | 77.4 % | 1.66 % | 0.43 % | 82 % [68; 91] | 4.6 % | 1.51 | 3.9 | 3.0 | 29 % | 20.9 % | 5.6 % | -5.0 [-6.3; -3.7] | -9.6 [-11.2; -7.9] | sí | **no** | sí | **no** | **no** |
| MPC noche · 4 comidas | 40 | 78.4 % | 1.28 % | 0.33 % | 90 % [77; 96] | 3.8 % | 1.23 | 4.3 | 2.4 | 27 % | 20.4 % | 5.3 % | -4.1 [-5.3; -2.9] | -8.7 [-10.4; -7.0] | sí | **no** | sí | sí | **no** |
| MPC noche · dormir 23:30 | 40 | 79.2 % | 1.76 % | 0.47 % | 82 % [68; 91] | 3.6 % | 1.65 | 3.9 | 2.4 | 27 % | 19.1 % | 4.8 % | -3.2 [-4.3; -2.2] | -7.8 [-9.3; -6.3] | sí | **no** | sí | sí | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 100 | 40 | 82.0 % | 6.63 % | 2.11 % | 22 % [12; 38] | 20.5 % | 2.93 | 3.3 | 0.9 | 20 % | 11.4 % | 2.2 % | -0.4 [-1.8; +0.9] | -5.0 [-7.0; -3.2] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · colación al dormir bajo 130 | 40 | 82.0 % | 6.63 % | 2.11 % | 22 % [12; 38] | 20.5 % | 2.93 | 3.3 | 0.9 | 20 % | 11.4 % | 2.2 % | -0.4 [-1.8; +0.9] | -5.0 [-7.0; -3.2] | **no** | **no** | **no** | **no** | **no** |
| Calculadora inteligente anclada · sin alarmas de noche · 4 comidas | 40 | 83.8 % | 4.97 % | 1.54 % | 40 % [26; 55] | 17.9 % | 2.09 | 3.8 | 0.8 | 18 % | 11.2 % | 2.2 % | +1.4 [-0.0; +2.7] | -3.2 [-5.3; -1.3] | **no** | **no** | **no** | **no** | sí |
| Calculadora inteligente anclada · sin alarmas de noche · dormir 23:30 | 40 | 82.9 % | 5.95 % | 1.92 % | 28 % [16; 43] | 17.1 % | 2.90 | 3.3 | 0.9 | 17 % | 11.1 % | 2.0 % | +0.5 [-0.9; +1.9] | -4.1 [-6.2; -2.3] | **no** | **no** | **no** | **no** | sí |
