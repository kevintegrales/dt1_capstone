# Resultados del MPC: resumen unificado

> Generado por `scripts/mpc_resumen_final.py` a partir de las simulaciones guardadas. No editar a mano.

> **Lo que importa para la P3.** La mejor versión del MPC hoy es **MPC conservadora realista**: cumple la carga realista y las metas en promedio en los dos mundos (en UVA/Padova, la peor persona pasa el 4 % bajo 70).
> - **Mundo de Deichmann:** TIR 67.0 %, bajo 70 1.3 %, 1.3 rescates, 3.0 colaciones y 4.4 bolos al día. Frente a las reglas 500/1800: -0.3 [-5.6; +6.3] puntos de TIR; frente a la calculadora inteligente: -3.1 [-5.7; -0.2].
> - **UVA/Padova:** TIR 84.1 %, bajo 70 2.4 %, 1.5 rescates, 3.0 colaciones y 5.1 bolos al día. Frente a las reglas 500/1800: +4.6 [+2.0; +7.8] puntos de TIR; frente a la calculadora inteligente: +8.2 [+3.8; +13.2].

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

59 días (6 pacientes × 5 tipos de día × 10), los mismos para todas las estrategias.

| Estrategia | TIR | Bajo 70 (peor) | Bajo 54 | Sobre 180 | Rescates/día (p90) | Colaciones/día | Bolos/día (máx.) | Δ TIR vs reglas 500/1800 | Δ TIR vs calc. inteligente | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 67.3 % | 3.3 % (7.3) | 0.72 % | 29.4 % | 3.9 (9) | 0.3 | 3.7 (6) | — | -2.8 [-10.7; +2.8] | no | no |
| Reglas 500/1500 | 67.3 % | 3.3 % (7.4) | 0.72 % | 29.4 % | 3.9 (9) | 0.3 | 3.8 (6) | -0.0 [-0.4; +0.4] | -2.8 [-10.5; +2.8] | no | no |
| Calculadora calibrada + stock | 71.5 % | 4.6 % (7.0) | 0.75 % | 23.8 % | 4.8 (9) | 0.1 | 3.4 (6) | +4.2 [-0.6; +12.2] | +1.5 [-0.5; +3.3] | no | no |
| Calculadora inteligente | 70.1 % | 3.4 % (5.5) | 0.70 % | 26.5 % | 2.1 (4) | 0.3 | 3.2 (6) | +2.8 [-2.8; +10.7] | — | no | no |
| MPC R1 (M30) | 74.7 % | 2.3 % (3.5) | 0.27 % | 23.0 % | 3.5 (5) | 2.8 | 4.8 (8) | +7.4 [+0.3; +16.6] | +4.7 [+2.0; +7.4] | sí | no |
| MPC R1 realista | 70.2 % | 2.6 % (3.4) | 0.11 % | 27.1 % | 1.9 (3) | 3.0 | 4.5 (6) | +2.9 [-3.4; +11.5] | +0.1 [-1.5; +1.3] | sí | sí |
| MPC conservadora realista | 67.0 % | 1.3 % (3.2) | 0.05 % | 31.7 % | 1.3 (3) | 3.0 | 4.4 (6) | -0.3 [-5.6; +6.3] | -3.1 [-5.7; -0.2] | sí | sí |
| MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 2 | 68.0 % | 1.4 % (3.6) | 0.02 % | 30.6 % | 1.4 (3) | 2.0 | 4.3 (6) | +0.7 [-5.1; +8.2] | -2.1 [-4.3; +0.6] | sí | sí |
| MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 3 | 67.0 % | 1.3 % (3.2) | 0.05 % | 31.7 % | 1.3 (3) | 3.0 | 4.4 (6) | -0.3 [-5.6; +6.3] | -3.1 [-5.7; -0.2] | sí | sí |
| MPC realista · sin presupuesto TBR · rescates ≤ 2 · colaciones ≤ 3 | 67.0 % | 1.3 % (3.2) | 0.05 % | 31.7 % | 1.3 (3) | 3.0 | 4.4 (6) | -0.3 [-5.6; +6.3] | -3.1 [-5.7; -0.2] | sí | sí |

### UVA/Padova

150 días (15 personas × 10, sin ejercicio), los mismos para todas las estrategias.

| Estrategia | TIR | Bajo 70 (peor) | Bajo 54 | Sobre 180 | Rescates/día (p90) | Colaciones/día | Bolos/día (máx.) | Δ TIR vs reglas 500/1800 | Δ TIR vs calc. inteligente | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 79.6 % | 1.5 % (4.5) | 0.12 % | 18.9 % | 2.2 (6) | 0.3 | 3.8 (6) | — | +3.7 [-1.8; +9.3] | no | no |
| Reglas 500/1500 | 79.4 % | 1.7 % (4.3) | 0.20 % | 18.9 % | 2.5 (6) | 0.3 | 3.8 (7) | -0.2 [-0.8; +0.4] | +3.4 [-1.8; +8.9] | no | no |
| Calculadora calibrada + stock | 81.3 % | 4.5 % (10.1) | 0.86 % | 14.2 % | 5.1 (11) | 0.1 | 3.4 (6) | +1.7 [-2.5; +5.7] | +5.3 [+1.8; +8.8] | no | no |
| Calculadora inteligente | 75.9 % | 1.4 % (10.1) | 0.16 % | 22.7 % | 1.0 (3) | 0.2 | 3.6 (6) | -3.7 [-9.3; +1.8] | — | no | sí |
| Habitual (titulada) | 80.8 % | 1.9 % (5.9) | 0.30 % | 17.4 % | 2.6 (6) | 0.2 | 3.6 (7) | +1.2 [-1.1; +3.4] | +4.8 [-1.0; +11.5] | no | no |
| MPC R1 (M30) | 84.9 % | 3.9 % (6.7) | 0.61 % | 11.2 % | 4.1 (6) | 2.7 | 5.4 (8) | +5.3 [+2.0; +9.0] | +9.0 [+3.8; +15.0] | no | no |
| MPC R1 realista | 81.0 % | 3.7 % (7.1) | 0.63 % | 15.4 % | 2.2 (4) | 3.0 | 5.2 (6) | +1.4 [-1.9; +5.5] | +5.0 [-0.2; +10.5] | no | no |
| MPC conservadora realista | 84.1 % | 2.4 % (6.6) | 0.34 % | 13.5 % | 1.5 (3) | 3.0 | 5.1 (6) | +4.6 [+2.0; +7.8] | +8.2 [+3.8; +13.2] | no | sí |

![TIR contra rescates](figuras/mpc_final.png)

## Qué mira y qué tolera cada MPC

**Común a todos los MPC.** Mira **5 h** hacia adelante en cada comida y en cada revisión (cada 30 min); a la hora de dormir (22:30), **hasta las 7:00 (~8,5 h)**; en una alarma, 3 h; antes del ejercicio, hasta el fin de la sesión + 4 h (máximo 11 h). **Tolera por decisión**: tiempo esperado bajo 70 ≤ 4 % del horizonte y bajo 54 ≤ 1 %, con cota al 95 % sobre 200 escenarios, y el escenario nominal nunca bajo 54 mg/dL. Elige dosis de 0 a 10 U en pasos de 1 U (en comidas, hasta la calculadora + 3 U), carbohidratos extra de 0 a 45 g y, en comidas, inyectar ahora o en 15 o 30 min. Objetivo: menos tiempo sobre 180.

**Lo que cambia entre ellos:**

| MPC | Presupuesto diario bajo 70 | Rescates al día | Alarma predictiva (pronóstico < 70 en 30 min) | Regla de rescate (15 g) | Topes al día |
|---|---|---|---|---|---|
| MPC R1 (M30) | 3 % del día (relaja el 4 % si el día va bien) | ≤ 3 | si CGM < 80, bajando, 2 lecturas seguidas | 1 lectura bajo 70, no repite si sube | ≤ 8 bolos, ≤ 4 ingestas extra |
| MPC R1 realista | 3 % del día (relaja el 4 % si el día va bien) | ≤ 2 | si CGM < 75, bajando, 3 lecturas seguidas | 3 lecturas bajo 70 (o 1 bajo 55), no si sube | ≤ 6 bolos, ≤ 3 colaciones |
| MPC conservadora realista | no (siempre ≤ 4 %) | ≤ 2 | si CGM < 75, bajando, 3 lecturas seguidas | 3 lecturas bajo 70 (o 1 bajo 55), no si sube | ≤ 6 bolos, ≤ 3 colaciones |
| MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 2 | no (siempre ≤ 4 %) | ≤ 1,5 | si CGM < 75, bajando, 3 lecturas seguidas | 3 lecturas bajo 70 (o 1 bajo 55), no si sube | ≤ 6 bolos, ≤ 2 colaciones |
| MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 3 | no (siempre ≤ 4 %) | ≤ 1,5 | si CGM < 75, bajando, 3 lecturas seguidas | 3 lecturas bajo 70 (o 1 bajo 55), no si sube | ≤ 6 bolos, ≤ 3 colaciones |
| MPC realista · sin presupuesto TBR · rescates ≤ 2 · colaciones ≤ 3 | no (siempre ≤ 4 %) | ≤ 2 | si CGM < 75, bajando, 3 lecturas seguidas | 3 lecturas bajo 70 (o 1 bajo 55), no si sube | ≤ 6 bolos, ≤ 3 colaciones |

## La mejor estrategia del MPC hoy

Entre las que cumplen metas y carga realista, la de más TIR:

- Mundo de Deichmann: **MPC R1 realista**.
- UVA/Padova: **ninguna**.

Cumplen metas y carga en **los dos mundos** (ordenadas por TIR promedio de ambos): ninguna.

