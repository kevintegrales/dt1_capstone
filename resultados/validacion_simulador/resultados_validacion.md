# Resultados de validación del simulador

> Generado por `scripts/gemelo/validation_report.py` el 2026-10-24. No editar a mano: volver a correr el script.

## 1. Equivalencia con el código original (Fases 1 y 2)

Diferencia máxima de glucosa contra las salidas del código original (`reference/outputs/`) y las trayectorias guardadas por los autores. Meta del plan: < 0.5 mg/dL para RK4.

| Conjunto | odeint (mismo esquema que el original) [mg/dL] | RK4 de paso fijo [mg/dL] |
|---|---|---|
| 13 estudios de validación (parámetros ajustados) | 3.2e-06 | 0.091 |
| 13 × 261 trayectorias de los autores (BGpred; odeint en 5 por estudio) | 4.8e-06 | 0.091 |
| Fig. 4: 15 días completos con calculadora de bolo (odeint en 1) | 2.8e-06 | 0.056 |
| Replay de 5 niños × 2 días | 1.6e-05 | 0.041 |

## 2. Tiempos de cómputo (Fase 2, prueba R6)

Medidos en el contenedor de desarrollo (4 núcleos), mejor de 3 repeticiones, tras compilar.

| Carga | Tiempo [s] |
|---|---|
| 1 paciente × 1 día (una evaluación de la personalización) | 0.002 |
| MPC: 198 acciones × 20 escenarios × 6 h | 0.464 |
| MPC: certificar 5 acciones × 200 escenarios × 6 h | 0.131 |
| MPC hora de dormir: 66 acciones × 20 escenarios × 10 h | 0.192 |
| RL: 1000 pacientes × 1 día | 0.214 |

## 3. Niños del artículo (Fase 6)

RMSD [mg/dL] sobre todas las lecturas de CGM de 24 h. «Tabla 1» = valor del artículo para las 24 h completas (entre paréntesis en el artículo cuando excluye excursiones).

| Niño | Tabla 1 día 1 | Replay día 1 | Nuestro ajuste día 1 (como el artículo) | Ajuste día 1 con sensor | Tabla 1 día 2 | Replay día 2 | Día 2 modo artículo | Día 2 modo predicción |
|---|---|---|---|---|---|---|---|---|
| #1 | 11.4 | 11.4 | 11.4 | 12.2 | 84.6 | 84.6 | 28.0 | 96.9 |
| #2 | 34.2 | 34.2 | 6.0 | 6.8 | 36.6 | 36.6 | 25.9 | 50.3 |
| #3 | 9.3 | 9.3 | 8.9 | 7.2 | 15.8 | 15.8 | 12.0 | 36.1 |
| #4 | 11.0 | 11.0 | 9.4 | 11.5 | 16.8 | 16.8 | 18.0 | 92.4 |
| #5 | 12.8 | 12.8 | 13.1 | 14.2 | 43.1 | 42.0 | 27.0 | 59.6 |
| **media** | 15.7 | 15.8 | 9.8 | 10.4 | 39.4 | 39.2 | 22.2 | 67.1 |

Parámetros del ajuste del día 1 (como el artículo) frente a los publicados:

| Niño | p1 nuestro | p3 nuestro | p3 artículo | Gb nuestro [mg/dL] |
|---|---|---|---|---|
| #1 | 2.83e-12 | 6.22e-06 | 6.20e-06 | 168 |
| #2 | 6.59e-03 | 7.61e-06 | 1.48e-05 | 59 |
| #3 | 2.37e-04 | 1.70e-05 | 1.65e-05 | 150 |
| #4 | 1.82e-04 | 8.41e-06 | 1.49e-05 | 161 |
| #5 | 1.84e-19 | 1.96e-05 | 2.45e-05 | 94 |

### Por tipo de sesión (modo predicción, día 2)

| Estrato | Sesiones | Lecturas | RMSD [mg/dL] | MARD [%] | ¿Regla de respaldo? |
|---|---|---|---|---|---|
| sin ejercicio | 0 | 0 | — | — | — |
| aeróbico < 80 % VO2máx | 5 | 381 | 58.0 | 38.7 | sí |
| aeróbico ≥ 80 % VO2máx | 0 | 0 | — | — | — |
| intervalos | 0 | 0 | — | — | — |
| fuerza | 0 | 0 | — | — | — |

### Pronóstico desde la lectura actual (día 2, media de 5 niños)

| Horizonte [min] | Gemelo personalizado RMSD [mg/dL] | Persistencia RMSD [mg/dL] |
|---|---|---|
| 30 | 31.8 | 30.7 |
| 60 | 48.1 | 49.9 |
| 120 | 60.6 | 68.3 |
| 240 | 66.3 | 70.9 |

## 4. Identificabilidad de p3 con datos sintéticos (Fase 6)

Días sintéticos con p3 conocido, ruido de sensor de Breton-Kovatchev y lecturas cada 5 min; 8 repeticiones por configuración.

| Configuración | Error de p3: mediana [%] | media [%] | máximo [%] |
|---|---|---|---|
| 1 día, comidas libres | 30 | 31 | 57 |
| 1 día, con resorte | 20 | 18 | 24 |
| 3 días, con resorte | 10 | 10 | 16 |
