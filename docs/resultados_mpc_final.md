# Resultados del MPC: resumen unificado

> Generado por `scripts/mpc_resumen_final.py` a partir de las simulaciones guardadas. No editar a mano.

Mismas estrategias (configuración en `mpc/presets.py`) y mismos criterios en los dos mundos. **Metas**: bajo 70 ≤ 4 % en promedio y en el peor paciente, y bajo 54 ≤ 1 %. **Carga realista**: ≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día, en promedio (literatura + 1). Δ TIR: diferencia pareada por día, con IC 95 % por bootstrap sobre pacientes.

## Estrategias

| Estrategia | Qué es |
|---|---|
| Reglas 500/1800 | ICR = 500/TDD, CF = 1800/TDD, sin titular ni reglas de ejercicio |
| Reglas 500/1500 | ICR = 500/TDD, CF = 1500/TDD |
| Calculadora calibrada + stock | ICR y CF calibrados en el gemelo (TBR ≤ 4 %), stock M29 y regla de los 15 que no repite si sube |
| Calculadora inteligente | Rescate con 3 lecturas bajo 70 (o una bajo 55) y sin tendencia de subida; calibrada con ≤ 2 rescates al día; topes realistas |
| Habitual (titulada) | La calculadora de la persona, titulada semana a semana (solo UVA/Padova) |
| MPC R1 (M30) | Presupuesto diario de TBR (3 %), alarma menos sensible, ≤ 3 rescates, stock M29 |
| MPC R1 realista | R1 con 3 lecturas, ≤ 2 rescates y topes realistas |
| MPC conservadora realista | TBR ≤ 4 % en cada decisión (sin presupuesto diario), 3 lecturas, ≤ 2 rescates y topes realistas |
| MPC realista · … | Grilla M33: presupuesto diario de TBR (ninguno, 2 % o 3 %) × rescates (≤ 1,5 o ≤ 2) × colaciones (≤ 2 o ≤ 3); 3 lecturas y topes realistas |

## Resultados

### Mundo de Deichmann

300 días (6 pacientes × 5 tipos de día × 10), los mismos para todas las estrategias.

| Estrategia | TIR | Bajo 70 (peor) | Bajo 54 | Sobre 180 | Rescates/día (p90) | Colaciones/día | Bolos/día (máx.) | Δ TIR vs reglas 500/1800 | Δ TIR vs calc. inteligente | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 66.4 % | 3.1 % (7.4) | 0.48 % | 30.6 % | 3.8 (9) | 0.3 | 3.8 (7) | — | -3.1 [-11.0; +2.6] | no | no |
| Reglas 500/1500 | 66.5 % | 3.2 % (7.4) | 0.50 % | 30.3 % | 3.8 (9) | 0.3 | 3.8 (7) | +0.2 [-0.0; +0.5] | -3.0 [-10.6; +2.6] | no | no |
| Calculadora calibrada + stock | 71.2 % | 4.6 % (7.6) | 0.58 % | 24.2 % | 5.0 (9) | 0.2 | 3.4 (6) | +4.8 [+0.1; +12.0] | +1.6 [-0.2; +3.4] | no | no |
| Calculadora inteligente | 69.5 % | 3.5 % (5.3) | 0.42 % | 27.0 % | 2.3 (5) | 0.3 | 3.3 (6) | +3.1 [-2.6; +11.0] | — | no | no |
| MPC R1 (M30) | 73.7 % | 2.7 % (3.5) | 0.18 % | 23.7 % | 3.6 (5) | 2.7 | 4.7 (8) | +7.3 [+1.4; +14.5] | +4.1 [+2.2; +6.1] | sí | no |
| MPC R1 realista | 68.7 % | 2.5 % (3.0) | 0.13 % | 28.8 % | 2.1 (3) | 3.0 | 4.6 (6) | +2.3 [-2.9; +8.8] | -0.8 [-3.2; +1.4] | sí | no |
| MPC conservadora realista | 66.3 % | 1.2 % (2.1) | 0.02 % | 32.5 % | 1.4 (3) | 3.0 | 4.5 (6) | -0.0 [-4.4; +5.3] | -3.2 [-6.6; +0.2] | sí | sí |

### UVA/Padova

150 días (15 personas × 10, sin ejercicio), los mismos para todas las estrategias.

| Estrategia | TIR | Bajo 70 (peor) | Bajo 54 | Sobre 180 | Rescates/día (p90) | Colaciones/día | Bolos/día (máx.) | Δ TIR vs reglas 500/1800 | Δ TIR vs calc. inteligente | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 79.6 % | 1.5 % (4.5) | 0.12 % | 18.9 % | 2.2 (6) | 0.3 | 3.8 (6) | — | +3.7 [-1.7; +9.2] | no | no |
| Reglas 500/1500 | 79.4 % | 1.7 % (4.3) | 0.20 % | 18.9 % | 2.5 (6) | 0.3 | 3.8 (7) | -0.2 [-0.8; +0.4] | +3.4 [-1.8; +8.9] | no | no |
| Calculadora calibrada + stock | 81.3 % | 4.5 % (10.1) | 0.86 % | 14.2 % | 5.1 (11) | 0.1 | 3.4 (6) | +1.7 [-2.8; +5.7] | +5.3 [+1.9; +8.8] | no | no |
| Calculadora inteligente | 75.9 % | 1.4 % (10.1) | 0.16 % | 22.7 % | 1.0 (3) | 0.2 | 3.6 (6) | -3.7 [-9.2; +1.7] | — | no | sí |
| Habitual (titulada) | 80.8 % | 1.9 % (5.9) | 0.30 % | 17.4 % | 2.6 (6) | 0.2 | 3.6 (7) | +1.2 [-1.1; +3.4] | +4.8 [-1.1; +11.7] | no | no |
| MPC R1 (M30) | 84.9 % | 3.9 % (6.7) | 0.61 % | 11.2 % | 4.1 (6) | 2.7 | 5.4 (8) | +5.3 [+2.1; +8.9] | +9.0 [+3.9; +14.8] | no | no |
| MPC R1 realista | 81.0 % | 3.7 % (7.1) | 0.63 % | 15.4 % | 2.2 (4) | 3.0 | 5.2 (6) | +1.4 [-1.8; +5.4] | +5.0 [-0.0; +10.4] | no | no |
| MPC conservadora realista | 84.1 % | 2.4 % (6.6) | 0.34 % | 13.5 % | 1.5 (3) | 3.0 | 5.1 (6) | +4.6 [+2.1; +7.8] | +8.2 [+3.9; +13.1] | no | sí |

![TIR contra rescates](figuras/mpc_final.png)

## La mejor estrategia del MPC hoy

Entre las que cumplen metas y carga realista, la de más TIR:

- Mundo de Deichmann: **MPC conservadora realista**.
- UVA/Padova: **ninguna**.

Cumplen metas y carga en **los dos mundos** (ordenadas por TIR promedio de ambos): ninguna.

