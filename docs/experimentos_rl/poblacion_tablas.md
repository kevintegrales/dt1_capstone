### Deichmann modificado (mundo de prueba)

300 días de 60 pacientes, los mismos para todas las estrategias.

| Estrategia | TIR | Bajo 70 (peor) | Pacientes con bajo 70 ≤ 4 % | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor MPC [IC 95 %] | Pacientes donde gana al mejor MPC |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 79.7 % | 2.5 % (9.1) | 80 % | 0.42 % | 17.8 % | 4.0 | 0.4 | 3.3 | -1.4 [-2.5; -0.3] | 33 % |
| Calculadora inteligente | 80.3 % | 1.9 % (5.4) | 93 % | 0.24 % | 17.8 % | 3.4 | 0.5 | 3.2 | -0.7 [-1.6; +0.2] | 42 % |
| Base del RL | 82.3 % | 6.3 % (13.6) | 20 % | 1.16 % | 11.4 % | 4.3 | 0.8 | 3.1 | +1.3 [-0.1; +2.7] | 50 % |
| MPC R1 (M30) | 84.4 % | 2.1 % (5.8) | 93 % | 0.19 % | 13.5 % | 3.7 | 2.8 | 4.1 | +3.4 [+2.5; +4.3] | 82 % |
| Mejor MPC (realista) | 81.0 % | 1.6 % (5.1) | 98 % | 0.11 % | 17.4 % | 1.9 | 2.0 | 4.0 | — | — |
| **RL v3** | 78.4 % | 3.0 % (10.2) | 73 % | 0.57 % | 18.6 % | 1.3 | 1.5 | 3.0 | -2.7 [-4.1; -1.2] | 25 % |
| **RL v4** | 79.7 % | 2.9 % (9.9) | 72 % | 0.42 % | 17.4 % | 1.6 | 1.8 | 3.0 | -1.3 [-2.6; -0.2] | 32 % |
| **RL v1** | 82.9 % | 3.8 % (12.1) | 60 % | 0.65 % | 13.2 % | 1.6 | 1.9 | 3.0 | +1.9 [+0.5; +3.3] | 50 % |
| **RL v2** | 77.9 % | 2.9 % (10.1) | 72 % | 0.43 % | 19.2 % | 1.7 | 1.8 | 4.4 | -3.1 [-4.3; -2.0] | 25 % |

TIR / bajo 70 [%] por origen del paciente:

| Grupo | Pacientes | Mejor MPC (realista) | MPC R1 (M30) | Calculadora inteligente | RL v1 |
|---|---|---|---|---|---|
| adulto | 38 | 89.2 / 1.7 | 90.3 / 1.8 | 87.3 / 1.9 | 88.6 / 4.3 |
| niño | 22 | 67.0 / 1.5 | 74.2 / 2.5 | 68.2 / 1.8 | 73.2 / 3.0 |

Qué explica la ventaja de RL v1 sobre el mejor MPC (60 pacientes):

| Atributo | Rango | ρ con Δ TIR (RL − MPC) | ρ con Δ bajo 70 (RL − MPC) | ρ con bajo 70 del RL |
|---|---|---|---|---|
| Peso [kg] | 25.8–98.2 | -0.35* | +0.19 | +0.21 |
| Sensibilidad a la insulina p3 | 1.64e-06–4.42e-05 | +0.08 | -0.30* | -0.25 |
| Efectividad de la glucosa p1 | 4.36e-11–0.0313 | -0.43* | +0.25 | +0.24 |
| Glucosa basal Gb [mg/dL] | 101–140 | -0.32* | +0.14 | +0.14 |
| Basal [U/kg/día] | 0.204–0.495 | +0.23 | +0.04 | +0.04 |
| Carbohidratos [g/día] | 125–250 | -0.22 | +0.33* | +0.32* |
| Respuesta al ejercicio b | 1.8e-06–3.18e-05 | -0.30* | +0.31* | +0.34* |

\* p < 0,05 (Spearman, por paciente).

### Deichmann original

300 días de 60 pacientes, los mismos para todas las estrategias.

| Estrategia | TIR | Bajo 70 (peor) | Pacientes con bajo 70 ≤ 4 % | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor MPC [IC 95 %] | Pacientes donde gana al mejor MPC |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 80.9 % | 2.0 % (8.2) | 90 % | 0.20 % | 17.0 % | 2.7 | 0.4 | 3.2 | -2.1 [-3.3; -0.9] | 38 % |
| Calculadora inteligente | 81.5 % | 1.5 % (4.8) | 95 % | 0.10 % | 17.0 % | 2.2 | 0.4 | 3.1 | -1.5 [-2.2; -0.8] | 30 % |
| Base del RL | 83.2 % | 5.9 % (11.9) | 25 % | 0.76 % | 10.9 % | 3.3 | 0.7 | 3.0 | +0.2 [-1.0; +1.4] | 38 % |
| MPC R1 (M30) | 86.5 % | 1.7 % (3.8) | 100 % | 0.05 % | 11.8 % | 3.1 | 2.8 | 3.6 | +3.5 [+2.6; +4.5] | 83 % |
| Mejor MPC (realista) | 83.0 % | 0.9 % (3.9) | 100 % | 0.02 % | 16.2 % | 1.4 | 2.0 | 3.5 | — | — |
| **RL v3** | 78.9 % | 2.8 % (10.6) | 80 % | 0.34 % | 18.3 % | 1.0 | 1.4 | 2.9 | -4.1 [-5.2; -3.0] | 13 % |
| **RL v4** | 81.0 % | 2.3 % (10.1) | 78 % | 0.32 % | 16.7 % | 1.2 | 1.7 | 3.0 | -2.0 [-3.2; -0.9] | 28 % |
| **RL v1** | 84.0 % | 3.0 % (9.0) | 73 % | 0.39 % | 13.0 % | 1.2 | 1.8 | 2.9 | +1.0 [-0.1; +2.2] | 52 % |
| **RL v2** | 78.3 % | 2.5 % (10.7) | 82 % | 0.29 % | 19.2 % | 1.2 | 1.7 | 3.9 | -4.7 [-5.7; -3.7] | 8 % |

TIR / bajo 70 [%] por origen del paciente:

| Grupo | Pacientes | Mejor MPC (realista) | MPC R1 (M30) | Calculadora inteligente | RL v1 |
|---|---|---|---|---|---|
| adulto | 38 | 90.6 / 1.0 | 91.9 / 1.5 | 88.6 / 1.3 | 89.5 / 3.6 |
| niño | 22 | 69.8 / 0.6 | 77.1 / 2.1 | 69.3 / 1.9 | 74.4 / 2.0 |

Qué explica la ventaja de RL v1 sobre el mejor MPC (60 pacientes):

| Atributo | Rango | ρ con Δ TIR (RL − MPC) | ρ con Δ bajo 70 (RL − MPC) | ρ con bajo 70 del RL |
|---|---|---|---|---|
| Peso [kg] | 25.8–98.2 | -0.40* | +0.21 | +0.21 |
| Sensibilidad a la insulina p3 | 1.64e-06–4.42e-05 | +0.26* | -0.53* | -0.55* |
| Efectividad de la glucosa p1 | 4.36e-11–0.0313 | -0.57* | +0.46* | +0.49* |
| Glucosa basal Gb [mg/dL] | 101–140 | -0.25 | +0.07 | +0.09 |
| Basal [U/kg/día] | 0.204–0.495 | +0.32* | +0.02 | +0.06 |
| Carbohidratos [g/día] | 125–250 | -0.23 | +0.42* | +0.38* |
| Respuesta al ejercicio b | 1.8e-06–3.18e-05 | -0.43* | +0.53* | +0.57* |

\* p < 0,05 (Spearman, por paciente).

### UVA/Padova (5 personas preparadas de 30)

50 días de 5 pacientes, los mismos para todas las estrategias.

| Estrategia | TIR | Bajo 70 (peor) | Pacientes con bajo 70 ≤ 4 % | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor MPC [IC 95 %] | Pacientes donde gana al mejor MPC |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 75.6 % | 1.2 % (4.5) | 80 % | 0.07 % | 23.2 % | 2.1 | 0.4 | 3.9 | -9.9 [-16.9; -2.2] | 20 % |
| Habitual (titulada) | 83.2 % | 2.2 % (5.9) | 80 % | 0.24 % | 14.6 % | 2.8 | 0.4 | 3.7 | -2.4 [-7.0; +1.5] | 20 % |
| Calculadora inteligente | 77.5 % | 2.5 % (10.1) | 80 % | 0.46 % | 20.0 % | 1.5 | 0.3 | 3.7 | -8.0 [-20.3; +1.6] | 60 % |
| Base del RL | 82.9 % | 6.5 % (12.2) | 60 % | 1.17 % | 10.5 % | 3.6 | 0.5 | 3.5 | -2.6 [-3.4; -1.6] | 0 % |
| MPC R1 (M30) | 85.4 % | 4.1 % (6.7) | 60 % | 1.13 % | 10.5 % | 3.8 | 2.8 | 5.3 | -0.2 [-2.9; +2.5] | 40 % |
| Mejor MPC (realista) | 85.5 % | 2.5 % (5.8) | 80 % | 0.50 % | 11.9 % | 1.6 | 2.0 | 5.1 | — | — |
| **RL v3** | 72.6 % | 1.9 % (4.3) | 80 % | 0.09 % | 25.5 % | 0.4 | 1.0 | 3.8 | -13.0 [-18.8; -7.1] | 0 % |
| **RL v4** | 78.5 % | 2.3 % (4.6) | 80 % | 0.31 % | 19.2 % | 0.8 | 1.4 | 3.6 | -7.0 [-10.9; -3.3] | 0 % |
| **RL v1** | 83.9 % | 2.5 % (5.1) | 60 % | 0.21 % | 13.6 % | 0.7 | 1.6 | 3.5 | -1.6 [-5.9; +2.5] | 40 % |
| **RL v2** | 70.6 % | 2.7 % (5.2) | 80 % | 0.51 % | 26.7 % | 0.7 | 1.4 | 5.3 | -14.9 [-24.0; -5.9] | 0 % |

TIR / bajo 70 [%] por grupo:

| Grupo | Pacientes | Mejor MPC (realista) | MPC R1 (M30) | Calculadora inteligente | RL v1 |
|---|---|---|---|---|---|
| adult | 3 | 89.6 / 1.3 | 91.4 / 2.5 | 75.1 / 0.0 | 84.7 / 1.0 |
| child | 2 | 79.3 / 4.4 | 76.3 / 6.5 | 81.1 / 6.3 | 82.6 / 4.7 |

Qué explica la ventaja de RL v1 sobre el mejor MPC (5 personas):

| Atributo | Rango | ρ con Δ TIR (RL − MPC) | ρ con Δ bajo 70 (RL − MPC) | ρ con bajo 70 del RL |
|---|---|---|---|---|
| Edad [años] | 9–68 | -0.95* | -0.16 | -0.79 |
| Peso [kg] | 28.5–103 | -0.70 | -0.10 | -0.90* |
| Insulina diaria total [U] | 17.5–67.2 | -0.90* | +0.00 | -0.80 |
| CR [g/U] | 5–25 | +0.87 | -0.05 | +0.72 |
| CF [mg/dL/U] | 7.64–42.7 | +0.90* | +0.00 | +0.80 |
| Basal [U/día] | 9.47–27.4 | -0.60 | +0.30 | -0.80 |

\* p < 0,05 (Spearman, por paciente).

