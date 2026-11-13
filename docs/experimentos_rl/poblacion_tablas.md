### Deichmann modificado (mundo de prueba)

352 días de 60 pacientes, los mismos para todas las estrategias.

| Estrategia | TIR | Bajo 70 (peor) | Pacientes con bajo 70 ≤ 4 % | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor MPC [IC 95 %] | Pacientes donde gana al mejor MPC |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 80.3 % | 2.5 % (9.1) | 78 % | 0.44 % | 17.2 % | 4.0 | 0.4 | 3.3 | -1.5 [-2.6; -0.3] | 32 % |
| Calculadora inteligente | 81.0 % | 2.0 % (5.4) | 92 % | 0.32 % | 17.0 % | 3.4 | 0.5 | 3.2 | -0.8 [-1.6; +0.2] | 43 % |
| Base del RL | 82.6 % | 6.5 % (13.6) | 20 % | 1.34 % | 10.9 % | 4.5 | 0.8 | 3.1 | +0.8 [-0.6; +2.4] | 47 % |
| MPC R1 (M30) | 85.0 % | 2.1 % (5.8) | 93 % | 0.20 % | 12.9 % | 3.6 | 2.8 | 4.1 | +3.3 [+2.3; +4.3] | 83 % |
| Mejor MPC (realista) | 81.8 % | 1.6 % (5.1) | 98 % | 0.12 % | 16.6 % | 1.9 | 2.0 | 4.0 | — | — |
| **RL v1** | 83.2 % | 4.2 % (12.1) | 58 % | 0.83 % | 12.6 % | 1.7 | 1.9 | 3.0 | +1.4 [+0.1; +2.8] | 47 % |
| **RL v2** | 78.3 % | 3.1 % (10.1) | 72 % | 0.52 % | 18.5 % | 1.8 | 1.8 | 4.4 | -3.4 [-4.6; -2.2] | 23 % |

TIR / bajo 70 [%] por origen del paciente:

| Grupo | Pacientes | Mejor MPC (realista) | MPC R1 (M30) | Calculadora inteligente | RL v1 |
|---|---|---|---|---|---|
| adulto | 38 | 89.2 / 1.6 | 90.4 / 1.8 | 87.3 / 2.1 | 88.3 / 4.7 |
| niño | 22 | 67.5 / 1.5 | 74.6 / 2.6 | 68.8 / 1.9 | 73.2 / 3.2 |

Qué explica la ventaja de RL v1 sobre el mejor MPC (60 pacientes):

| Atributo | Rango | ρ con Δ TIR (RL − MPC) | ρ con Δ bajo 70 (RL − MPC) | ρ con bajo 70 del RL |
|---|---|---|---|---|
| Peso [kg] | 25.8–98.2 | -0.38* | +0.23 | +0.24 |
| Sensibilidad a la insulina p3 | 1.64e-06–4.42e-05 | +0.13 | -0.34* | -0.26* |
| Efectividad de la glucosa p1 | 4.36e-11–0.0313 | -0.45* | +0.28* | +0.28* |
| Glucosa basal Gb [mg/dL] | 101–140 | -0.31* | +0.16 | +0.17 |
| Basal [U/kg/día] | 0.204–0.495 | +0.24 | +0.04 | +0.05 |
| Carbohidratos [g/día] | 125–250 | -0.21 | +0.32* | +0.32* |
| Respuesta al ejercicio b | 1.8e-06–3.18e-05 | -0.35* | +0.36* | +0.36* |

\* p < 0,05 (Spearman, por paciente).

### Deichmann original

351 días de 60 pacientes, los mismos para todas las estrategias.

| Estrategia | TIR | Bajo 70 (peor) | Pacientes con bajo 70 ≤ 4 % | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor MPC [IC 95 %] | Pacientes donde gana al mejor MPC |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 81.5 % | 2.0 % (8.2) | 87 % | 0.23 % | 16.5 % | 2.7 | 0.4 | 3.2 | -2.1 [-3.4; -0.9] | 38 % |
| Calculadora inteligente | 82.2 % | 1.6 % (4.8) | 95 % | 0.14 % | 16.2 % | 2.3 | 0.4 | 3.1 | -1.4 [-2.2; -0.8] | 32 % |
| Base del RL | 83.4 % | 6.2 % (11.9) | 23 % | 0.88 % | 10.4 % | 3.5 | 0.7 | 3.0 | -0.1 [-1.3; +1.2] | 37 % |
| MPC R1 (M30) | 87.0 % | 1.7 % (3.8) | 100 % | 0.05 % | 11.3 % | 3.0 | 2.8 | 3.6 | +3.4 [+2.5; +4.5] | 83 % |
| Mejor MPC (realista) | 83.6 % | 0.9 % (3.9) | 100 % | 0.01 % | 15.5 % | 1.3 | 2.0 | 3.5 | — | — |
| **RL v1** | 84.4 % | 3.2 % (9.1) | 72 % | 0.50 % | 12.5 % | 1.3 | 1.8 | 2.9 | +0.8 [-0.3; +1.9] | 53 % |
| **RL v2** | 78.8 % | 2.7 % (10.7) | 82 % | 0.36 % | 18.5 % | 1.3 | 1.7 | 3.9 | -4.8 [-5.8; -3.7] | 8 % |

TIR / bajo 70 [%] por origen del paciente:

| Grupo | Pacientes | Mejor MPC (realista) | MPC R1 (M30) | Calculadora inteligente | RL v1 |
|---|---|---|---|---|---|
| adulto | 38 | 90.5 / 1.0 | 91.9 / 1.5 | 88.6 / 1.4 | 89.4 / 3.7 |
| niño | 22 | 70.4 / 0.7 | 77.6 / 2.1 | 69.9 / 2.0 | 74.6 / 2.1 |

Qué explica la ventaja de RL v1 sobre el mejor MPC (60 pacientes):

| Atributo | Rango | ρ con Δ TIR (RL − MPC) | ρ con Δ bajo 70 (RL − MPC) | ρ con bajo 70 del RL |
|---|---|---|---|---|
| Peso [kg] | 25.8–98.2 | -0.41* | +0.19 | +0.20 |
| Sensibilidad a la insulina p3 | 1.64e-06–4.42e-05 | +0.33* | -0.52* | -0.54* |
| Efectividad de la glucosa p1 | 4.36e-11–0.0313 | -0.59* | +0.46* | +0.48* |
| Glucosa basal Gb [mg/dL] | 101–140 | -0.25 | +0.13 | +0.13 |
| Basal [U/kg/día] | 0.204–0.495 | +0.34* | +0.04 | +0.09 |
| Carbohidratos [g/día] | 125–250 | -0.22 | +0.40* | +0.38* |
| Respuesta al ejercicio b | 1.8e-06–3.18e-05 | -0.49* | +0.54* | +0.56* |

\* p < 0,05 (Spearman, por paciente).

