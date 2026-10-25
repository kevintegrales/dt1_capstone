# Resultados del MPC en lazo cerrado

> Generado por `scripts/mpc_evaluation.py` (10 min). No editar a mano.

Mundo de prueba: parámetros del paciente muestreados alrededor del gemelo, glucagón, sensibilidad intradiaria, absorción de insulina acelerada por el ejercicio, residuo anaeróbico en intervalos y fuerza, y un sensor más ruidoso que el del planificador. Cada día es idéntico para todas las estrategias. 2 día(s) por paciente y tipo de sesión; 6 pacientes; días de 6:00 a 6:00.

Estrategias: la calculadora calibrada (línea base); el MPC con ε = 5 %, el valor de la Propuesta; el MPC con ε = 20 %, ε = 40 % y, como ablación, el MPC con ε = 20 % sin filtro de Kalman (solo reconstrucción con el nivel ajustado a cada lectura). Los días evaluados usan semillas distintas de las usadas para elegir ε y para calibrar la calculadora.

## 1. Calculadora calibrada (línea base)

ICR y CF elegidos en el gemelo nominal (días de calibración distintos de los de evaluación): máximo TIR con TBR < 70 ≤ 4 %.

| Paciente | Peso [kg] | Basal [U/día] | ICR [g/U] | CF [mg/dL/U] | TIR en calibración [%] | TBR < 70 en calibración [%] |
|---|---|---|---|---|---|---|
| niño 1 | 34.7 | 18.4 | 9.5 | 48.8 | 61.3 | 2.1 |
| niño 2 | 58.8 | 28.6 | 8.7 | 31.5 | 83.6 | 3.3 |
| niño 3 | 56.3 | 20.3 | 8.6 | 124.3 | 79.6 | 3.9 |
| niño 4 | 31.6 | 13.1 | 9.5 | 68.5 | 74.8 | 2.5 |
| niño 5 | 38.8 | 11.2 | 22.4 | 112.8 | 75.5 | 1.5 |
| HUPA-0027 | 70.0 | 19.0 | 2.6 | 23.7 | 80.9 | 2.3 |

## 2. Resultado por paciente (todos los días juntos)

| Paciente | Estrategia | TIR 70–180 [%] | TBR < 70 [%] | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | LBGI | HBGI | CV [%] |
|---|---|---|---|---|---|---|---|---|---|
| niño 1 | calculadora | 54.1 | 3.2 | 0.2 | 42.6 | 28.2 | 0.89 | 17.31 | 62.9 |
| niño 1 | MPC (ε = 5 %) | 30.9 | 0.0 | 0.0 | 69.1 | 49.1 | 0.05 | 36.67 | 58.6 |
| niño 1 | MPC (ε = 20 %) | 45.1 | 0.1 | 0.0 | 54.8 | 38.6 | 0.14 | 28.26 | 65.5 |
| niño 1 | MPC (ε = 40 %) | 53.3 | 0.2 | 0.0 | 46.5 | 32.8 | 0.21 | 22.86 | 64.8 |
| niño 1 | MPC (ε = 20 %) sin UKF | 50.0 | 0.5 | 0.0 | 49.5 | 37.0 | 0.38 | 26.92 | 71.3 |
| niño 2 | calculadora | 82.2 | 6.0 | 1.2 | 11.8 | 2.2 | 1.88 | 2.62 | 39.4 |
| niño 2 | MPC (ε = 5 %) | 62.6 | 0.9 | 0.0 | 36.5 | 16.7 | 0.25 | 9.99 | 43.0 |
| niño 2 | MPC (ε = 20 %) | 72.7 | 1.0 | 0.0 | 26.3 | 10.2 | 0.35 | 7.24 | 41.7 |
| niño 2 | MPC (ε = 40 %) | 76.5 | 1.6 | 0.0 | 21.9 | 8.0 | 0.46 | 5.91 | 40.6 |
| niño 2 | MPC (ε = 20 %) sin UKF | 73.7 | 2.5 | 0.0 | 23.8 | 9.9 | 0.57 | 6.89 | 46.8 |
| niño 3 | calculadora | 75.6 | 7.9 | 2.0 | 16.5 | 7.6 | 2.20 | 4.57 | 51.3 |
| niño 3 | MPC (ε = 5 %) | 66.4 | 0.0 | 0.0 | 33.6 | 18.6 | 0.17 | 11.43 | 52.6 |
| niño 3 | MPC (ε = 20 %) | 72.6 | 0.5 | 0.0 | 26.9 | 14.6 | 0.27 | 8.42 | 47.6 |
| niño 3 | MPC (ε = 40 %) | 74.5 | 1.0 | 0.0 | 24.5 | 12.3 | 0.36 | 7.76 | 48.6 |
| niño 3 | MPC (ε = 20 %) sin UKF | 72.9 | 1.2 | 0.0 | 25.9 | 14.7 | 0.50 | 8.83 | 56.7 |
| niño 4 | calculadora | 70.3 | 3.8 | 0.7 | 25.9 | 11.5 | 1.13 | 7.34 | 49.5 |
| niño 4 | MPC (ε = 5 %) | 59.3 | 0.0 | 0.0 | 40.7 | 24.7 | 0.13 | 15.54 | 56.4 |
| niño 4 | MPC (ε = 20 %) | 67.4 | 0.0 | 0.0 | 32.6 | 19.0 | 0.20 | 12.69 | 56.2 |
| niño 4 | MPC (ε = 40 %) | 69.0 | 0.4 | 0.0 | 30.6 | 18.1 | 0.30 | 10.79 | 49.4 |
| niño 4 | MPC (ε = 20 %) sin UKF | 67.7 | 0.1 | 0.0 | 32.2 | 19.7 | 0.29 | 11.52 | 54.1 |
| niño 5 | calculadora | 69.2 | 3.5 | 0.7 | 27.3 | 14.4 | 1.32 | 8.31 | 56.8 |
| niño 5 | MPC (ε = 5 %) | 49.5 | 0.1 | 0.0 | 50.4 | 32.5 | 0.13 | 21.37 | 59.2 |
| niño 5 | MPC (ε = 20 %) | 61.2 | 0.2 | 0.0 | 38.6 | 24.9 | 0.32 | 16.63 | 64.9 |
| niño 5 | MPC (ε = 40 %) | 63.8 | 0.0 | 0.0 | 36.1 | 21.4 | 0.21 | 13.93 | 59.4 |
| niño 5 | MPC (ε = 20 %) sin UKF | 60.4 | 0.2 | 0.0 | 39.4 | 24.2 | 0.26 | 16.65 | 65.4 |
| HUPA-0027 | calculadora | 83.3 | 1.7 | 0.0 | 15.0 | 1.6 | 0.73 | 2.98 | 32.2 |
| HUPA-0027 | MPC (ε = 5 %) | 62.6 | 0.0 | 0.0 | 37.4 | 13.4 | 0.09 | 10.20 | 42.6 |
| HUPA-0027 | MPC (ε = 20 %) | 71.3 | 0.0 | 0.0 | 28.7 | 7.3 | 0.16 | 6.79 | 35.4 |
| HUPA-0027 | MPC (ε = 40 %) | 79.1 | 0.5 | 0.0 | 20.4 | 5.1 | 0.22 | 5.48 | 35.0 |
| HUPA-0027 | MPC (ε = 20 %) sin UKF | 74.2 | 0.3 | 0.0 | 25.5 | 5.1 | 0.11 | 5.86 | 33.8 |

## 3. Criterio de éxito del proyecto (Informe 5.4)

Por paciente: TBR < 70 ≤ 4 %, TBR < 54 ≤ 1 %, TAR > 180 ≤ 25 %, y frente a la calculadora más TIR sin más TBR < 70.

| Paciente | Estrategia | Metas clínicas | Más TIR que la calculadora | Sin más hipoglicemia | Cumple |
|---|---|---|---|---|---|
| niño 1 | calculadora | no | — | — | no |
| niño 1 | MPC (ε = 5 %) | no | no | sí | no |
| niño 1 | MPC (ε = 20 %) | no | no | sí | no |
| niño 1 | MPC (ε = 40 %) | no | no | sí | no |
| niño 1 | MPC (ε = 20 %) sin UKF | no | no | sí | no |
| niño 2 | calculadora | no | — | — | no |
| niño 2 | MPC (ε = 5 %) | no | no | sí | no |
| niño 2 | MPC (ε = 20 %) | no | no | sí | no |
| niño 2 | MPC (ε = 40 %) | sí | no | sí | no |
| niño 2 | MPC (ε = 20 %) sin UKF | sí | no | sí | no |
| niño 3 | calculadora | no | — | — | no |
| niño 3 | MPC (ε = 5 %) | no | no | sí | no |
| niño 3 | MPC (ε = 20 %) | no | no | sí | no |
| niño 3 | MPC (ε = 40 %) | sí | no | sí | no |
| niño 3 | MPC (ε = 20 %) sin UKF | no | no | sí | no |
| niño 4 | calculadora | no | — | — | no |
| niño 4 | MPC (ε = 5 %) | no | no | sí | no |
| niño 4 | MPC (ε = 20 %) | no | no | sí | no |
| niño 4 | MPC (ε = 40 %) | no | no | sí | no |
| niño 4 | MPC (ε = 20 %) sin UKF | no | no | sí | no |
| niño 5 | calculadora | no | — | — | no |
| niño 5 | MPC (ε = 5 %) | no | no | sí | no |
| niño 5 | MPC (ε = 20 %) | no | no | sí | no |
| niño 5 | MPC (ε = 40 %) | no | no | sí | no |
| niño 5 | MPC (ε = 20 %) sin UKF | no | no | sí | no |
| HUPA-0027 | calculadora | sí | — | — | sí |
| HUPA-0027 | MPC (ε = 5 %) | no | no | sí | no |
| HUPA-0027 | MPC (ε = 20 %) | no | no | sí | no |
| HUPA-0027 | MPC (ε = 40 %) | sí | no | sí | no |
| HUPA-0027 | MPC (ε = 20 %) sin UKF | no | no | sí | no |

Pacientes que cumplen: calculadora: 1 de 6; MPC (ε = 5 %): 0 de 6; MPC (ε = 20 %): 0 de 6; MPC (ε = 40 %): 0 de 6; MPC (ε = 20 %) sin UKF: 0 de 6.

## 4. Por tipo de sesión (todos los pacientes juntos)

| Tipo de sesión | Estrategia | TIR [%] | TBR < 70 [%] | TBR < 54 [%] | TAR > 180 [%] | LBGI | HBGI |
|---|---|---|---|---|---|---|---|
| sin ejercicio | calculadora | 76.2 | 2.5 | 0.2 | 21.3 | 1.12 | 5.97 |
| sin ejercicio | MPC (ε = 5 %) | 60.9 | 0.0 | 0.0 | 39.1 | 0.09 | 14.22 |
| sin ejercicio | MPC (ε = 20 %) | 69.2 | 0.3 | 0.0 | 30.5 | 0.24 | 10.83 |
| sin ejercicio | MPC (ε = 40 %) | 71.8 | 0.3 | 0.0 | 27.9 | 0.29 | 9.24 |
| sin ejercicio | MPC (ε = 20 %) sin UKF | 70.3 | 0.3 | 0.0 | 29.3 | 0.38 | 9.45 |
| aeróbico < 80 % | calculadora | 71.7 | 3.5 | 0.4 | 24.8 | 1.19 | 8.01 |
| aeróbico < 80 % | MPC (ε = 5 %) | 51.3 | 0.8 | 0.0 | 48.0 | 0.24 | 18.69 |
| aeróbico < 80 % | MPC (ε = 20 %) | 61.2 | 0.8 | 0.0 | 38.0 | 0.33 | 14.15 |
| aeróbico < 80 % | MPC (ε = 40 %) | 65.1 | 1.7 | 0.0 | 33.3 | 0.40 | 11.58 |
| aeróbico < 80 % | MPC (ε = 20 %) sin UKF | 63.7 | 2.0 | 0.0 | 34.3 | 0.48 | 13.22 |
| aeróbico ≥ 80 % | calculadora | 70.2 | 7.1 | 2.1 | 22.6 | 1.92 | 6.97 |
| aeróbico ≥ 80 % | MPC (ε = 5 %) | 52.5 | 0.0 | 0.0 | 47.5 | 0.17 | 18.94 |
| aeróbico ≥ 80 % | MPC (ε = 20 %) | 61.7 | 0.3 | 0.0 | 38.1 | 0.24 | 14.74 |
| aeróbico ≥ 80 % | MPC (ε = 40 %) | 66.5 | 0.8 | 0.0 | 32.7 | 0.35 | 12.25 |
| aeróbico ≥ 80 % | MPC (ε = 20 %) sin UKF | 65.6 | 1.4 | 0.0 | 33.0 | 0.47 | 13.58 |
| intervalos | calculadora | 71.2 | 3.3 | 0.3 | 25.5 | 1.03 | 8.73 |
| intervalos | MPC (ε = 5 %) | 55.3 | 0.1 | 0.0 | 44.6 | 0.13 | 19.13 |
| intervalos | MPC (ε = 20 %) | 66.2 | 0.2 | 0.0 | 33.6 | 0.25 | 14.14 |
| intervalos | MPC (ε = 40 %) | 72.9 | 0.0 | 0.0 | 27.0 | 0.18 | 11.16 |
| intervalos | MPC (ε = 20 %) sin UKF | 66.5 | 0.3 | 0.0 | 33.3 | 0.28 | 14.78 |
| fuerza | calculadora | 72.9 | 5.3 | 0.9 | 21.7 | 1.54 | 6.26 |
| fuerza | MPC (ε = 5 %) | 56.0 | 0.0 | 0.0 | 44.0 | 0.06 | 16.69 |
| fuerza | MPC (ε = 20 %) | 66.9 | 0.0 | 0.0 | 33.1 | 0.14 | 12.83 |
| fuerza | MPC (ε = 40 %) | 70.6 | 0.3 | 0.0 | 29.1 | 0.25 | 11.38 |
| fuerza | MPC (ε = 20 %) sin UKF | 66.3 | 0.0 | 0.0 | 33.7 | 0.16 | 12.86 |

## 5. Cómo decide

| Estrategia | Insulina rápida [U/día] | Inyecciones/día | Carbohidratos extra [g/día] | Decisiones/día | Certificadas [%] | Tiempo por decisión: mediana / p95 / máx [s] |
|---|---|---|---|---|---|---|
| calculadora | 24.2 | 3.4 | 86 | 55 | — | 0.00 / 0.00 / 0.00 |
| MPC (ε = 5 %) | 12.9 | 5.1 | 96 | 51 | 71 | 0.11 / 0.52 / 4.07 |
| MPC (ε = 20 %) | 17.4 | 5.1 | 103 | 51 | 78 | 0.11 / 0.45 / 5.02 |
| MPC (ε = 40 %) | 21.0 | 5.0 | 117 | 52 | 80 | 0.10 / 0.41 / 4.52 |
| MPC (ε = 20 %) sin UKF | 15.3 | 3.9 | 79 | 52 | 87 | 0.13 / 0.51 / 6.34 |

Decisiones del MPC (ε = 20 %) por evento:

| Evento | Número | Certificadas [%] | Con insulina [%] | Con carbohidratos [%] | Dosis media si inyecta [U] |
|---|---|---|---|---|---|
| review | 2710 | 77 | 5 | 13 | 2.1 |
| meal | 180 | 96 | 90 | 7 | 4.6 |
| alarm | 81 | 96 | 0 | 85 | — |
| bedtime | 58 | 47 | 5 | 0 | 1.0 |
| pre_exercise | 48 | 75 | 0 | 12 | — |

![Ejemplo](figuras/mpc_ejemplo.png)

![Por paciente](figuras/mpc_pacientes.png)
