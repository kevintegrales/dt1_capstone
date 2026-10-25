# Resultados del MPC en lazo cerrado

> Generado por `scripts/mpc_evaluation.py` (1 min). No editar a mano.

Mundo de prueba: parámetros del paciente muestreados alrededor del gemelo, glucagón, sensibilidad intradiaria, absorción de insulina acelerada por el ejercicio, residuo anaeróbico en intervalos y fuerza, y un sensor más ruidoso que el del planificador. Cada día es idéntico para todas las estrategias. 1 día(s) por paciente y tipo de sesión; 1 pacientes; días de 6:00 a 6:00.

Estrategias: la calculadora calibrada (línea base); el MPC con ε = 5 %, el valor de la Propuesta; el MPC con ε = 20 %, ε = 40 % y, como ablación, el MPC con ε = 20 % sin filtro de Kalman (solo reconstrucción con el nivel ajustado a cada lectura). Los días evaluados usan semillas distintas de las usadas para elegir ε y para calibrar la calculadora.

## 1. Calculadora calibrada (línea base)

ICR y CF elegidos en el gemelo nominal (días de calibración distintos de los de evaluación): máximo TIR con TBR < 70 ≤ 4 %.

| Paciente | Peso [kg] | Basal [U/día] | ICR [g/U] | CF [mg/dL/U] | TIR en calibración [%] | TBR < 70 en calibración [%] |
|---|---|---|---|---|---|---|
| niño 1 | 34.7 | 18.4 | 9.5 | 48.8 | 61.3 | 2.1 |

## 2. Resultado por paciente (todos los días juntos)

| Paciente | Estrategia | TIR 70–180 [%] | TBR < 70 [%] | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | LBGI | HBGI | CV [%] |
|---|---|---|---|---|---|---|---|---|---|
| niño 1 | calculadora | 51.8 | 3.3 | 0.4 | 44.9 | 30.9 | 0.87 | 19.52 | 63.7 |
| niño 1 | MPC (ε = 5 %) | 30.3 | 0.0 | 0.0 | 69.7 | 47.8 | 0.05 | 35.55 | 57.9 |
| niño 1 | MPC (ε = 20 %) | 41.9 | 0.0 | 0.0 | 58.1 | 38.4 | 0.07 | 28.88 | 65.5 |
| niño 1 | MPC (ε = 40 %) | 54.9 | 0.3 | 0.0 | 44.8 | 30.8 | 0.22 | 21.83 | 65.4 |
| niño 1 | MPC (ε = 20 %) sin UKF | 52.8 | 0.5 | 0.0 | 46.6 | 36.6 | 0.26 | 26.94 | 73.7 |

## 3. Criterio de éxito del proyecto (Informe 5.4)

Por paciente: TBR < 70 ≤ 4 %, TBR < 54 ≤ 1 %, TAR > 180 ≤ 25 %, y frente a la calculadora más TIR sin más TBR < 70.

| Paciente | Estrategia | Metas clínicas | Más TIR que la calculadora | Sin más hipoglicemia | Cumple |
|---|---|---|---|---|---|
| niño 1 | calculadora | no | — | — | no |
| niño 1 | MPC (ε = 5 %) | no | no | sí | no |
| niño 1 | MPC (ε = 20 %) | no | no | sí | no |
| niño 1 | MPC (ε = 40 %) | no | sí | sí | no |
| niño 1 | MPC (ε = 20 %) sin UKF | no | sí | sí | no |

Pacientes que cumplen: calculadora: 0 de 1; MPC (ε = 5 %): 0 de 1; MPC (ε = 20 %): 0 de 1; MPC (ε = 40 %): 0 de 1; MPC (ε = 20 %) sin UKF: 0 de 1.

## 4. Por tipo de sesión (todos los pacientes juntos)

| Tipo de sesión | Estrategia | TIR [%] | TBR < 70 [%] | TBR < 54 [%] | TAR > 180 [%] | LBGI | HBGI |
|---|---|---|---|---|---|---|---|
| sin ejercicio | calculadora | 62.4 | 0.0 | 0.0 | 37.6 | 0.57 | 13.08 |
| sin ejercicio | MPC (ε = 5 %) | 50.2 | 0.0 | 0.0 | 49.8 | 0.00 | 28.28 |
| sin ejercicio | MPC (ε = 20 %) | 59.0 | 0.0 | 0.0 | 41.0 | 0.14 | 21.92 |
| sin ejercicio | MPC (ε = 40 %) | 63.5 | 0.0 | 0.0 | 36.5 | 0.34 | 18.16 |
| sin ejercicio | MPC (ε = 20 %) sin UKF | 61.5 | 0.0 | 0.0 | 38.5 | 0.36 | 18.45 |
| aeróbico < 80 % | calculadora | 57.2 | 0.0 | 0.0 | 42.8 | 0.10 | 22.26 |
| aeróbico < 80 % | MPC (ε = 5 %) | 28.6 | 0.0 | 0.0 | 71.4 | 0.00 | 30.26 |
| aeróbico < 80 % | MPC (ε = 20 %) | 33.2 | 0.0 | 0.0 | 66.8 | 0.02 | 25.76 |
| aeróbico < 80 % | MPC (ε = 40 %) | 47.5 | 0.0 | 0.0 | 52.5 | 0.22 | 20.99 |
| aeróbico < 80 % | MPC (ε = 20 %) sin UKF | 57.6 | 0.0 | 0.0 | 42.4 | 0.01 | 23.87 |
| aeróbico ≥ 80 % | calculadora | 39.4 | 7.8 | 1.8 | 52.8 | 1.66 | 21.50 |
| aeróbico ≥ 80 % | MPC (ε = 5 %) | 26.4 | 0.0 | 0.0 | 73.6 | 0.14 | 37.83 |
| aeróbico ≥ 80 % | MPC (ε = 20 %) | 52.7 | 0.0 | 0.0 | 47.3 | 0.05 | 28.70 |
| aeróbico ≥ 80 % | MPC (ε = 40 %) | 61.5 | 1.6 | 0.0 | 36.9 | 0.39 | 21.05 |
| aeróbico ≥ 80 % | MPC (ε = 20 %) sin UKF | 56.6 | 2.7 | 0.0 | 40.7 | 0.71 | 24.99 |
| intervalos | calculadora | 43.3 | 0.0 | 0.0 | 56.7 | 0.09 | 28.51 |
| intervalos | MPC (ε = 5 %) | 10.8 | 0.0 | 0.0 | 89.2 | 0.03 | 51.57 |
| intervalos | MPC (ε = 20 %) | 16.7 | 0.0 | 0.0 | 83.3 | 0.03 | 42.80 |
| intervalos | MPC (ε = 40 %) | 41.5 | 0.0 | 0.0 | 58.5 | 0.05 | 28.76 |
| intervalos | MPC (ε = 20 %) sin UKF | 27.6 | 0.0 | 0.0 | 72.4 | 0.08 | 46.41 |
| fuerza | calculadora | 56.6 | 8.6 | 0.0 | 34.8 | 1.91 | 12.24 |
| fuerza | MPC (ε = 5 %) | 35.6 | 0.0 | 0.0 | 64.4 | 0.06 | 29.82 |
| fuerza | MPC (ε = 20 %) | 47.8 | 0.0 | 0.0 | 52.2 | 0.12 | 25.21 |
| fuerza | MPC (ε = 40 %) | 60.3 | 0.0 | 0.0 | 39.7 | 0.12 | 20.20 |
| fuerza | MPC (ε = 20 %) sin UKF | 60.8 | 0.0 | 0.0 | 39.2 | 0.15 | 20.99 |

## 5. Cómo decide

| Estrategia | Insulina rápida [U/día] | Inyecciones/día | Carbohidratos extra [g/día] | Decisiones/día | Certificadas [%] | Tiempo por decisión: mediana / p95 / máx [s] |
|---|---|---|---|---|---|---|
| calculadora | 24.2 | 3.8 | 39 | 52 | — | 0.00 / 0.00 / 0.00 |
| MPC (ε = 5 %) | 16.6 | 6.4 | 83 | 50 | 67 | 0.14 / 0.60 / 3.88 |
| MPC (ε = 20 %) | 21.8 | 6.6 | 93 | 51 | 73 | 0.11 / 0.57 / 2.05 |
| MPC (ε = 40 %) | 27.2 | 6.2 | 93 | 51 | 75 | 0.10 / 0.46 / 1.14 |
| MPC (ε = 20 %) sin UKF | 19.6 | 4.4 | 73 | 51 | 80 | 0.13 / 0.43 / 2.56 |

Decisiones del MPC (ε = 20 %) por evento:

| Evento | Número | Certificadas [%] | Con insulina [%] | Con carbohidratos [%] | Dosis media si inyecta [U] |
|---|---|---|---|---|---|
| review | 226 | 71 | 8 | 12 | 1.7 |
| meal | 15 | 100 | 100 | 0 | 5.3 |
| alarm | 6 | 100 | 0 | 100 | — |
| bedtime | 5 | 40 | 0 | 0 | — |
| pre_exercise | 4 | 75 | 0 | 25 | — |

![Ejemplo](figuras/mpc_ejemplo.png)

![Por paciente](figuras/mpc_pacientes.png)
