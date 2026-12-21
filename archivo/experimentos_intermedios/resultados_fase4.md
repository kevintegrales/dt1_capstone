# Fase 4: alarma de registro faltante

Generado por `archivo/scripts/fase4_alarma.py`. Resultados **simulados** (mundo de Deichmann, 6 pacientes, «MPC mejor»). El aviso se dispara cuando la perturbación d del filtro de Kalman se mantiene alta sin una comida registrada cerca; la persona confirma (y registra la comida y su bolo) o descarta.

## Detector (días de ajuste, sin alarma)

180 días simulados (60 por caso). Regla de elección, fijada antes de mirar: a lo más 0,3 falsas alarmas al día en días normales; entre los que cumplen, la mayor detección.

**Elegido**: d ≥ 4,00 mg/kg/min durante 3 lecturas seguidas, sin comida registrada a menos de 120 min y con CGM ≥ 180 mg/dL.

| Umbral d | Lecturas | Min. tras comida | CGM mín. | Falsas/día (día normal) | Detección sin bolo | Retardo (min) | Detección con bolo | Retardo (min) |
|---|---|---|---|---|---|---|---|---|
| 4,00 | 6 | 120 | 180 | 0,13 | 35 % | 75 | 32 % | 65 |
| 4,00 | 4 | 120 | 180 | 0,18 | 42 % | 65 | 35 % | 55 |
| 4,00 ★ | 3 | 120 | 180 | 0,28 | 45 % | 60 | 38 % | 50 |
| 3,00 | 6 | 120 | 180 | 0,33 | 53 % | 72 | 43 % | 60 |
| 4,00 | 2 | 120 | 180 | 0,35 | 58 % | 45 | 52 % | 45 |
| 3,00 | 3 | 120 | 180 | 0,57 | 68 % | 60 | 53 % | 45 |
| 3,00 | 2 | 120 | 180 | 0,68 | 85 % | 45 | 70 % | 40 |
| 3,00 | 2 | 120 | 140 | 1,02 | 88 % | 40 | 77 % | 40 |
| 2,00 | 3 | 120 | 180 | 1,15 | 83 % | 45 | 83 % | 45 |
| 2,00 | 2 | 120 | 180 | 1,25 | 93 % | 35 | 90 % | 40 |
| 1,50 | 3 | 120 | 180 | 1,52 | 93 % | 40 | 93 % | 40 |
| 1,50 | 2 | 120 | 180 | 1,63 | 97 % | 35 | 93 % | 35 |
| 2,00 | 2 | 120 | 140 | 1,88 | 97 % | 35 | 95 % | 35 |
| 1,00 | 2 | 120 | 180 | 1,95 | 98 % | 30 | 95 % | 30 |
| 1,50 | 3 | 120 | 140 | 2,27 | 97 % | 35 | 97 % | 35 |
| 0,50 | 3 | 120 | 180 | 2,33 | 98 % | 35 | 98 % | 35 |
| 1,50 | 2 | 120 | 140 | 2,40 | 100 % | 30 | 97 % | 30 |
| 1,00 | 3 | 120 | 140 | 2,82 | 100 % | 32 | 100 % | 32 |

La tabla muestra, para cada nivel de falsas alarmas, el detector con más detección (frontera).

## Lazo cerrado con el detector elegido (días de evaluación)

| Caso | Alarma | Días | TIR | Bajo 70 | Bajo 54 | Sobre 180 | Sobre 250 | Rescates/día | Avisos/día | Falsos/día | Días con aviso confirmado | Retardo (min) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| día normal | no | 60 | 68,0 % | 1,4 % | 0,02 % | 30,6 % | 16,6 % | 1,4 | 0,00 | 0,00 | 0 % | — |
| día normal | sí | 60 | 68,0 % | 1,4 % | 0,02 % | 30,6 % | 16,6 % | 1,4 | 0,30 | 0,30 | 0 % | — |
| comida sin registrar y sin bolo | no | 60 | 65,0 % | 1,8 % | 0,08 % | 33,2 % | 19,3 % | 1,4 | 0,00 | 0,00 | 0 % | — |
| comida sin registrar y sin bolo | sí | 60 | 65,2 % | 1,5 % | 0,08 % | 33,3 % | 19,6 % | 1,5 | 0,75 | 0,30 | 45 % | 70 |
| comida y su bolo sin registrar | no | 60 | 67,4 % | 2,7 % | 0,43 % | 29,9 % | 15,9 % | 2,1 | 0,00 | 0,00 | 0 % | — |
| comida y su bolo sin registrar | sí | 60 | 66,9 % | 2,7 % | 0,43 % | 30,4 % | 16,3 % | 2,0 | 0,58 | 0,32 | 27 % | 58 |

Diferencia pareada con alarma − sin alarma (mismos días; IC 95 % remuestreando pacientes):

- **día normal**: TIR +0.0 [+0.0; +0.0]; bajo 70 +0.0 [+0.0; +0.0]; sobre 180 +0.0 [+0.0; +0.0] puntos porcentuales.
- **comida sin registrar y sin bolo**: TIR +0.2 [-0.2; +0.7]; bajo 70 -0.3 [-0.5; -0.1]; sobre 180 +0.1 [-0.4; +0.6] puntos porcentuales.
- **comida y su bolo sin registrar**: TIR -0.5 [-0.9; -0.1]; bajo 70 +0.0 [-0.3; +0.4]; sobre 180 +0.5 [+0.0; +1.0] puntos porcentuales.
