# ¿Sirve anunciar el ejercicio antes de la sesión?

Generado por `scripts/ejercicio_anuncio.py`. Resultados **simulados** en el mundo de Deichmann (6 pacientes, efectos ocultos del mundo de prueba), días de **evaluacion**, solo días con ejercicio: 120 días por estrategia (30 de aeróbico ≥ 80 %, 30 de aeróbico < 80 %, 30 de intervalos, 30 de fuerza). Todas las variantes viven los mismos días (mismas comidas, misma sesión real, mismo ruido).

Cuándo se entera la estrategia de la sesión: **al inicio del día** (lo de todos los experimentos anteriores; la sesión empieza 60 a 120 min después de una comida, así que el bolo de esa comida ya la considera), **45 min antes** (después del bolo de la comida, a tiempo para el evento «antes del ejercicio») y **sin anunciar** (solo la actividad que mide el reloj mientras ocurre).

**Ventana del ejercicio**: desde que empieza la sesión real hasta 4 h después de que termina. Las diferencias son pareadas contra la misma estrategia con la sesión anunciada al inicio del día; el intervalo de 95 % remuestrea pacientes completos.

## Resumen

| Estrategia | TIR día | Bajo 70 día | Bajo 54 día | Rescates/día | Bolos (U/día) | TIR ventana | Bajo 70 ventana | Bajo 54 ventana | Glucosa mínima ventana | Rescates en la ventana | Días con rescate en la ventana |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MPC final · al inicio del día | 69.0 % | 1.5 % | 0.02 % | 1.64 | 15.4 | 72.2 % | 2.4 % | 0.12 % | 86 | 0.52 | 45 % |
| MPC final · 45 min antes | 69.7 % | 3.4 % | 0.62 % | 2.54 | 19.4 | 70.5 % | 12.1 % | 3.03 % | 66 | 1.33 | 85 % |
| MPC final · sin anunciar | 69.9 % | 3.3 % | 0.60 % | 2.45 | 19.3 | 72.4 % | 11.3 % | 2.96 % | 68 | 1.24 | 78 % |
| Calculadora inteligente · al inicio del día | 69.8 % | 4.1 % | 0.66 % | 2.42 | 16.5 | 71.3 % | 10.3 % | 2.46 % | 71 | 1.04 | 68 % |
| Calculadora inteligente · 45 min antes | 70.1 % | 4.5 % | 0.74 % | 2.58 | 17.3 | 71.5 % | 12.4 % | 2.80 % | 67 | 1.20 | 74 % |
| Calculadora inteligente · sin anunciar | 70.1 % | 4.5 % | 0.75 % | 2.62 | 17.4 | 71.7 % | 12.6 % | 2.87 % | 67 | 1.23 | 77 % |

## Diferencias contra anunciarla al inicio del día

| Estrategia | Δ TIR día | Δ bajo 70 día | Δ bajo 70 ventana | Δ rescates en la ventana | Δ TIR ventana |
|---|---|---|---|---|---|
| MPC final · 45 min antes | +0.7 [-0.1; +1.5] | +1.9 [+1.4; +2.6] | +9.7 [+6.5; +13.1] | +0.8 [+0.7; +1.0] | -1.7 [-6.9; +3.4] |
| MPC final · sin anunciar | +0.9 [+0.4; +1.4] | +1.9 [+1.3; +2.5] | +8.9 [+6.0; +12.1] | +0.7 [+0.6; +0.8] | +0.2 [-3.7; +3.9] |
| Calculadora inteligente · 45 min antes | +0.2 [+0.0; +0.4] | +0.4 [+0.2; +0.6] | +2.1 [+1.1; +3.0] | +0.2 [+0.1; +0.2] | +0.2 [-0.7; +1.1] |
| Calculadora inteligente · sin anunciar | +0.2 [-0.1; +0.5] | +0.5 [+0.1; +0.8] | +2.3 [+0.8; +3.5] | +0.2 [+0.2; +0.2] | +0.4 [-0.8; +1.5] |

## Por tipo de sesión: bajo 70 en la ventana del ejercicio (rescates en la ventana)

| Estrategia | aeróbico < 80 % | aeróbico ≥ 80 % | intervalos | fuerza |
|---|---|---|---|---|
| MPC final · al inicio del día | 2.8 % (0.67) | 2.9 % (0.67) | 2.2 % (0.43) | 1.7 % (0.30) |
| MPC final · 45 min antes | 15.5 % (1.67) | 20.8 % (1.87) | 6.0 % (0.97) | 6.1 % (0.83) |
| MPC final · sin anunciar | 14.7 % (1.53) | 18.7 % (1.80) | 6.5 % (0.93) | 5.3 % (0.70) |
| Calculadora inteligente · al inicio del día | 6.7 % (0.73) | 19.3 % (1.73) | 4.4 % (0.83) | 10.6 % (0.87) |
| Calculadora inteligente · 45 min antes | 15.3 % (1.37) | 19.3 % (1.73) | 4.4 % (0.83) | 10.6 % (0.87) |
| Calculadora inteligente · sin anunciar | 14.4 % (1.40) | 19.5 % (1.73) | 4.8 % (0.90) | 11.6 % (0.90) |
