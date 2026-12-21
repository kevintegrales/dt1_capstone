# Experimentos del MPC: oráculo, stock y variantes

> Generado por `scripts/control_mpc/mpc_experiments.py` (31 min en esta corrida, 4 procesos). Datos de cada simulación en `resultados/diseno_mpc/runs.csv`. No editar a mano.

Mundo de prueba y pacientes: los de `resultados/diseno_mpc/resultados_mpc.md` (5 niños y HUPA-0027; glucagón, sensibilidad intradiaria, absorción acelerada por el ejercicio, residuo anaeróbico y sensor más ruidoso). Cada día es el mismo para todas las estrategias, así que las diferencias se calculan **pareadas por día** (IC 95 % bootstrap). «Cumplen» = pacientes con el criterio del Informe 5.4 (TBR < 70 ≤ 4 %, < 54 ≤ 1 %, TAR ≤ 25 % y más TIR que la calculadora de referencia sin más TBR < 70). «Stock» = ≤ 8 bolos al día contando los de comida y ≤ 4 ingestas extra (una guardada para un rescate; los rescates nunca se bloquean): ≤ 7 ingestas con las 3 comidas.

## 1. Búsqueda (semillas de ajuste)

30 días distintos (semillas de ajuste, nunca usadas para evaluar). Todas las variantes del MPC parten de la restricción en TBR (≤ 4 % por horizonte, M26) con stock, y cambian una cosa; después se combinan las que mejoran el TIR sin pasar las metas de hipoglicemia (a lo más una por grupo). Las variantes «horizonte 60/…» acortan el horizonte entero: la restricción de hipoglicemia solo mira 1 h de día, así que una caída posterior no se ve (se incluyen porque las pidió el equipo; las «objetivo a …» miden el objetivo en la ventana corta y la seguridad en todo el horizonte).

### De a una

| Estrategia | Días | TIR [%] | TBR < 70 [%] (máx. paciente) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | ΔTIR vs calc + stock [IC 95 %] | Días que gana [%] | Insulina [U/día] | Carbs extra [g/día] | Inyecciones/día (máx.) | Ingestas extra/día (rescates) | Días > 4 rescates [%] | Cumplen (de 6) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| calc | 30 | 73.1 | 4.36 (5.3) | 0.60 | 22.5 | 10.9 | +0.5 [+0.1, +1.0] | 30.0 | 24.4 | 86 | 3.4 (5) | 5.7 (5.3) | 57 | 0 |
| calc + stock | 30 | 72.6 | 4.22 (6.1) | 0.57 | 23.2 | 11.3 | — | — | 22.9 | 77 | 3.4 (5) | 5.1 (5.0) | 53 | 0 |
| MPC ref + stock | 30 | 71.5 | 0.41 (1.4) | 0.00 | 28.1 | 16.1 | -1.1 [-3.0, +0.7] | 43.3 | 20.2 | 98 | 4.4 (7) | 5.9 (3.1) | 13 | 1 |
| horizonte 60/180 | 30 | 76.7 | 0.69 (1.7) | 0.12 | 22.6 | 6.8 | +4.1 [+3.1, +5.0] | 70.0 | 46.9 | 378 | 5.4 (8) | 11.9 (9.2) | 83 | 4 |
| horizonte 60/300 | 30 | 76.7 | 0.83 (2.5) | 0.12 | 22.5 | 6.8 | +4.1 [+2.9, +5.1] | 73.3 | 46.2 | 375 | 5.3 (8) | 11.8 (9.1) | 83 | 4 |
| objetivo a 60/180 min | 30 | 70.4 | 0.34 (1.2) | 0.00 | 29.3 | 16.2 | -2.2 [-5.0, +0.6] | 40.0 | 20.3 | 99 | 4.5 (8) | 5.9 (3.2) | 17 | 1 |
| objetivo a 120/300 min | 30 | 70.6 | 0.34 (1.2) | 0.00 | 29.0 | 16.2 | -2.0 [-4.8, +0.6] | 43.3 | 19.8 | 97 | 4.4 (8) | 5.9 (3.1) | 17 | 1 |
| cola proyectada 60 | 30 | 61.1 | 0.06 (0.4) | 0.00 | 38.8 | 23.0 | -11.5 [-15.3, -7.7] | 3.3 | 12.3 | 71 | 5.1 (8) | 4.4 (1.7) | 7 | 0 |
| hipo < 65 | 30 | 77.2 | 1.09 (2.3) | 0.01 | 21.7 | 10.2 | +4.6 [+3.6, +5.6] | 73.3 | 30.6 | 147 | 4.7 (7) | 8.4 (5.6) | 67 | 5 |
| TBR ≤ 8 % | 30 | 75.5 | 0.89 (2.3) | 0.00 | 23.7 | 11.5 | +2.9 [+1.8, +4.2] | 80.0 | 28.6 | 145 | 4.9 (7) | 7.6 (4.9) | 60 | 4 |
| TBR ≤ 12 % | 30 | 77.0 | 1.42 (3.0) | 0.00 | 21.5 | 9.3 | +4.4 [+3.1, +5.7] | 83.3 | 35.7 | 196 | 5.2 (7) | 9.1 (6.5) | 83 | 4 |
| presupuesto diario | 30 | 78.2 | 1.33 (2.2) | 0.00 | 20.4 | 10.3 | +5.6 [+4.0, +7.3] | 83.3 | 34.5 | 178 | 4.5 (8) | 9.2 (6.5) | 77 | 4 |
| confianza 80 % | 30 | 71.6 | 0.42 (1.0) | 0.00 | 27.9 | 15.9 | -1.0 [-2.6, +0.8] | 53.3 | 20.4 | 98 | 4.4 (7) | 6.0 (3.2) | 17 | 1 |
| objetivo exceso | 30 | 71.3 | 0.18 (0.4) | 0.00 | 28.5 | 16.1 | -1.3 [-3.3, +0.8] | 43.3 | 20.2 | 97 | 4.3 (7) | 5.8 (3.1) | 17 | 1 |
| escenarios × 0,6 | 30 | 71.7 | 0.36 (1.0) | 0.00 | 28.0 | 15.6 | -0.9 [-2.6, +0.7] | 46.7 | 20.4 | 97 | 4.4 (8) | 5.8 (3.0) | 7 | 1 |
| dosis de 0,5 U | 30 | 71.4 | 0.40 (1.3) | 0.00 | 28.2 | 15.5 | -1.2 [-3.0, +0.6] | 43.3 | 21.3 | 107 | 4.9 (8) | 6.2 (3.5) | 30 | 1 |
| política base corrige | 30 | 72.3 | 0.42 (0.9) | 0.00 | 27.2 | 15.4 | -0.3 [-1.8, +1.4] | 50.0 | 20.5 | 100 | 4.5 (7) | 6.0 (3.3) | 20 | 1 |
| gemelo con glucagón | 30 | 72.9 | 0.47 (1.5) | 0.00 | 26.6 | 14.4 | +0.3 [-1.5, +2.3] | 63.3 | 22.2 | 103 | 4.7 (7) | 6.1 (3.3) | 30 | 2 |
| precio sombra | 30 | 71.3 | 0.23 (0.5) | 0.00 | 28.5 | 16.0 | -1.3 [-3.5, +0.4] | 36.7 | 19.0 | 94 | 3.5 (5) | 5.4 (3.0) | 13 | 0 |
| precio sombra alto | 30 | 70.0 | 0.69 (1.9) | 0.00 | 29.3 | 16.5 | -2.6 [-5.4, -0.4] | 30.0 | 18.4 | 91 | 3.2 (5) | 5.3 (2.9) | 13 | 0 |
| 3 h entre bolos | 30 | 70.9 | 0.38 (1.4) | 0.00 | 28.7 | 16.0 | -1.7 [-3.9, -0.1] | 46.7 | 19.5 | 97 | 4.0 (6) | 5.7 (3.0) | 10 | 0 |

### Combinaciones

| Estrategia | Días | TIR [%] | TBR < 70 [%] (máx. paciente) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | ΔTIR vs calc + stock [IC 95 %] | Días que gana [%] | Insulina [U/día] | Carbs extra [g/día] | Inyecciones/día (máx.) | Ingestas extra/día (rescates) | Días > 4 rescates [%] | Cumplen (de 6) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MPC ref + stock | 30 | 71.5 | 0.41 (1.4) | 0.00 | 28.1 | 16.1 | -1.1 [-3.0, +0.7] | 43.3 | 20.2 | 98 | 4.4 (7) | 5.9 (3.1) | 13 | 1 |
| presupuesto diario + hipo < 65 | 30 | 81.9 | 0.84 (1.5) | 0.00 | 17.3 | 8.0 | +9.3 [+8.2, +10.3] | 96.7 | 36.7 | 175 | 4.5 (7) | 10.7 (8.0) | 83 | 5 |
| presupuesto diario + hipo < 65 + horizonte 60/180 | 30 | 84.3 | 0.66 (1.5) | 0.00 | 15.0 | 6.5 | +11.7 [+9.5, +13.9] | 100.0 | 43.4 | 265 | 4.7 (7) | 12.5 (9.9) | 93 | 6 |
| presupuesto diario + hipo < 65 + horizonte 60/180 + gemelo con glucagón | 30 | 84.2 | 1.21 (2.2) | 0.00 | 14.6 | 6.7 | +11.6 [+9.3, +14.0] | 100.0 | 42.5 | 228 | 4.5 (7) | 12.1 (9.6) | 90 | 6 |
| presupuesto diario + hipo < 65 + horizonte 60/180 + gemelo con glucagón + política base corrige | 30 | 83.8 | 1.21 (2.2) | 0.00 | 15.0 | 6.9 | +11.2 [+9.2, +13.5] | 100.0 | 42.7 | 228 | 4.5 (7) | 12.1 (9.6) | 90 | 5 |
| presupuesto diario + precio sombra | 30 | 76.3 | 1.83 (5.4) | 0.08 | 21.9 | 10.5 | +3.7 [+2.5, +5.0] | 76.7 | 29.6 | 140 | 3.6 (5) | 7.5 (5.8) | 70 | 4 |
| presupuesto diario + precio sombra alto | 30 | 76.6 | 1.73 (5.4) | 0.08 | 21.7 | 10.5 | +3.9 [+2.4, +5.4] | 80.0 | 29.0 | 136 | 3.3 (5) | 7.3 (5.7) | 70 | 4 |
| presupuesto diario + hipo < 65 + precio sombra | 30 | 79.2 | 2.88 (6.8) | 0.29 | 17.9 | 8.8 | +6.6 [+5.2, +8.2] | 90.0 | 31.9 | 138 | 3.5 (5) | 8.1 (6.9) | 77 | 3 |

Por paciente (TIR / TBR < 70, %):

| Estrategia | niño 1 | niño 2 | niño 3 | niño 4 | niño 5 | HUPA-0027 |
|---|---|---|---|---|---|---|
| calc | 61 / 3.2 | 81 / 4.7 | 74 / 4.3 | 70 / 5.3 | 71 / 3.8 | 81 / 4.9 |
| calc + stock | 61 / 3.2 | 79 / 6.1 | 73 / 1.1 | 70 / 6.0 | 71 / 4.1 | 81 / 4.9 |
| MPC ref + stock | 60 / 0.0 | 77 / 0.4 | 76 / 0.2 | 70 / 1.4 | 65 / 0.2 | 81 / 0.3 |
| horizonte 60/180 | 65 / 0.1 | 83 / 0.5 | 79 / 0.8 | 72 / 0.7 | 76 / 0.4 | 85 / 1.7 |
| horizonte 60/300 | 65 / 0.1 | 84 / 0.5 | 79 / 0.8 | 72 / 0.7 | 76 / 0.4 | 84 / 2.5 |
| objetivo a 60/180 min | 59 / 0.0 | 77 / 0.4 | 76 / 0.2 | 71 / 0.0 | 63 / 0.2 | 77 / 1.2 |
| objetivo a 120/300 min | 59 / 0.0 | 77 / 0.4 | 76 / 0.2 | 71 / 0.0 | 63 / 0.2 | 78 / 1.2 |
| cola proyectada 60 | 49 / 0.0 | 73 / 0.4 | 56 / 0.0 | 64 / 0.0 | 54 / 0.0 | 71 / 0.0 |
| hipo < 65 | 67 / 2.3 | 82 / 0.8 | 79 / 0.0 | 76 / 1.1 | 75 / 0.1 | 85 / 2.2 |
| TBR ≤ 8 % | 63 / 0.5 | 80 / 1.6 | 76 / 0.6 | 75 / 0.3 | 73 / 0.0 | 85 / 2.3 |
| TBR ≤ 12 % | 66 / 3.0 | 82 / 1.3 | 80 / 0.5 | 72 / 1.7 | 77 / 0.2 | 86 / 1.9 |
| presupuesto diario | 70 / 2.2 | 81 / 0.7 | 78 / 1.5 | 78 / 1.5 | 76 / 0.3 | 86 / 1.7 |
| confianza 80 % | 60 / 0.0 | 78 / 0.8 | 76 / 0.2 | 70 / 1.0 | 66 / 0.2 | 79 / 0.3 |
| objetivo exceso | 59 / 0.0 | 77 / 0.4 | 76 / 0.2 | 71 / 0.0 | 65 / 0.2 | 80 / 0.3 |
| escenarios × 0,6 | 61 / 0.0 | 78 / 0.4 | 76 / 0.2 | 70 / 1.0 | 66 / 0.2 | 79 / 0.4 |
| dosis de 0,5 U | 61 / 0.0 | 76 / 0.6 | 76 / 0.2 | 70 / 1.3 | 66 / 0.2 | 79 / 0.0 |
| política base corrige | 62 / 0.0 | 78 / 0.4 | 76 / 0.2 | 70 / 0.9 | 67 / 0.2 | 80 / 0.7 |
| gemelo con glucagón | 61 / 0.0 | 77 / 0.8 | 77 / 0.2 | 72 / 0.0 | 68 / 0.3 | 82 / 1.5 |
| precio sombra | 60 / 0.0 | 78 / 0.4 | 75 / 0.2 | 70 / 0.5 | 64 / 0.3 | 80 / 0.0 |
| precio sombra alto | 60 / 0.2 | 78 / 0.4 | 74 / 0.1 | 69 / 1.9 | 62 / 0.3 | 78 / 1.2 |
| 3 h entre bolos | 60 / 0.0 | 77 / 0.4 | 74 / 0.3 | 69 / 1.4 | 64 / 0.2 | 81 / 0.0 |
| presupuesto diario + hipo < 65 | 71 / 1.5 | 87 / 1.0 | 82 / 0.2 | 80 / 1.2 | 82 / 0.1 | 89 / 1.2 |
| presupuesto diario + hipo < 65 + horizonte 60/180 | 77 / 0.7 | 88 / 0.9 | 83 / 0.4 | 83 / 0.2 | 85 / 0.2 | 90 / 1.5 |
| presupuesto diario + hipo < 65 + horizonte 60/180 + gemelo con glucagón | 75 / 2.2 | 88 / 1.7 | 83 / 0.4 | 82 / 1.3 | 87 / 0.2 | 89 / 1.4 |
| presupuesto diario + hipo < 65 + horizonte 60/180 + gemelo con glucagón + política base corrige | 73 / 2.2 | 88 / 1.7 | 83 / 0.5 | 83 / 0.8 | 87 / 0.6 | 89 / 1.4 |
| presupuesto diario + precio sombra | 66 / 1.6 | 81 / 1.0 | 80 / 0.1 | 71 / 5.4 | 75 / 0.6 | 85 / 2.2 |
| presupuesto diario + precio sombra alto | 68 / 0.6 | 81 / 1.0 | 80 / 0.1 | 71 / 5.4 | 75 / 1.1 | 85 / 2.2 |
| presupuesto diario + hipo < 65 + precio sombra | 71 / 1.5 | 85 / 3.6 | 81 / 2.1 | 74 / 6.8 | 79 / 0.6 | 86 / 2.6 |

**Orden en la búsqueda** (primero las que cumplen TBR < 70 ≤ 4 % en promedio y en cada paciente, TBR < 54 ≤ 1 %, ≤ 4 ingestas extra al día en promedio y en al menos 3 de cada 4 días; luego por ΔTIR pareado contra la calculadora con stock): 1. presupuesto diario + hipo < 65 + horizonte 60/180 (84.3 % TIR, 0.66 % bajo 70, no cumple); 2. presupuesto diario + hipo < 65 + horizonte 60/180 + gemelo con glucagón (84.2 % TIR, 1.21 % bajo 70, no cumple); 3. presupuesto diario + hipo < 65 + horizonte 60/180 + gemelo con glucagón + política base corrige (83.8 % TIR, 1.21 % bajo 70, no cumple); 4. presupuesto diario + hipo < 65 (81.9 % TIR, 0.84 % bajo 70, no cumple); 5. presupuesto diario (78.2 % TIR, 1.33 % bajo 70, no cumple); 6. hipo < 65 (77.2 % TIR, 1.09 % bajo 70, no cumple); 7. TBR ≤ 12 % (77.0 % TIR, 1.42 % bajo 70, no cumple); 8. horizonte 60/180 (76.7 % TIR, 0.69 % bajo 70, no cumple).

## 2. Confirmación (semillas de evaluación)

60 días distintos. Las mejores variantes de la búsqueda contra la calculadora con stock; también la calculadora y el MPC de referencia sin stock.

| Estrategia | Días | TIR [%] | TBR < 70 [%] (máx. paciente) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | ΔTIR vs calc + stock [IC 95 %] | Días que gana [%] | Insulina [U/día] | Carbs extra [g/día] | Inyecciones/día (máx.) | Ingestas extra/día (rescates) | Días > 4 rescates [%] | Cumplen (de 6) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| calc + stock | 60 | 71.6 | 4.61 (7.2) | 0.75 | 23.8 | 11.1 | — | — | 22.7 | 76 | 3.4 (5) | 5.0 (4.9) | 42 | 0 |
| calc | 60 | 72.5 | 4.35 (7.9) | 0.80 | 23.2 | 10.9 | +0.8 [+0.2, +1.4] | 30.0 | 24.2 | 86 | 3.4 (5) | 5.7 (5.1) | 45 | 0 |
| MPC ref + stock | 60 | 71.9 | 0.59 (1.7) | 0.00 | 27.5 | 14.8 | +0.3 [-2.2, +2.7] | 55.0 | 20.1 | 91 | 4.5 (8) | 5.5 (2.7) | 13 | 1 |
| hipo < 65 | 60 | 77.3 | 1.75 (2.9) | 0.20 | 21.0 | 10.1 | +5.6 [+3.3, +7.6] | 80.0 | 29.3 | 130 | 4.7 (8) | 7.6 (4.9) | 53 | 4 |
| presupuesto diario | 60 | 78.5 | 1.76 (2.6) | 0.11 | 19.8 | 9.2 | +6.8 [+4.0, +9.1] | 85.0 | 33.6 | 165 | 4.8 (8) | 9.1 (6.4) | 73 | 5 |
| MPC ref | 60 | 71.2 | 0.69 (1.8) | 0.00 | 28.1 | 15.0 | -0.4 [-2.8, +1.6] | 50.0 | 22.5 | 122 | 5.0 (10) | 8.1 (1.9) | 2 | 1 |
| TBR ≤ 12 % | 60 | 77.9 | 1.40 (2.1) | 0.10 | 20.7 | 8.7 | +6.2 [+4.3, +8.2] | 81.7 | 33.5 | 176 | 5.0 (8) | 8.6 (5.8) | 73 | 4 |
| presupuesto diario + hipo < 65 + horizonte 60/180 + gemelo con glucagón | 60 | 84.0 | 1.58 (2.3) | 0.09 | 14.4 | 6.0 | +12.4 [+10.1, +14.6] | 98.3 | 44.0 | 253 | 4.5 (7) | 12.2 (9.8) | 82 | 5 |
| presupuesto diario + hipo < 65 + horizonte 60/180 | 60 | 83.6 | 1.36 (2.0) | 0.13 | 15.1 | 6.0 | +11.9 [+9.6, +14.2] | 95.0 | 43.7 | 268 | 4.6 (7) | 12.2 (9.8) | 82 | 5 |
| presupuesto diario + hipo < 65 + horizonte 60/180 + gemelo con glucagón + política base corrige | 60 | 84.2 | 1.53 (2.4) | 0.09 | 14.2 | 5.9 | +12.6 [+10.2, +14.8] | 98.3 | 44.3 | 249 | 4.5 (7) | 12.2 (9.8) | 82 | 5 |
| presupuesto diario + hipo < 65 | 60 | 81.3 | 1.62 (2.7) | 0.02 | 17.1 | 7.6 | +9.7 [+7.9, +11.4] | 96.7 | 35.7 | 165 | 4.7 (8) | 9.6 (6.8) | 73 | 5 |

Frente a la calculadora sin stock:

| Estrategia | Días | TIR [%] | TBR < 70 [%] (máx. paciente) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | ΔTIR vs calc [IC 95 %] | Días que gana [%] | Insulina [U/día] | Carbs extra [g/día] | Inyecciones/día (máx.) | Ingestas extra/día (rescates) | Días > 4 rescates [%] | Cumplen (de 6) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| calc + stock | 60 | 71.6 | 4.61 (7.2) | 0.75 | 23.8 | 11.1 | -0.8 [-1.4, -0.2] | 6.7 | 22.7 | 76 | 3.4 (5) | 5.0 (4.9) | 42 | 0 |
| calc | 60 | 72.5 | 4.35 (7.9) | 0.80 | 23.2 | 10.9 | — | — | 24.2 | 86 | 3.4 (5) | 5.7 (5.1) | 45 | 0 |
| MPC ref + stock | 60 | 71.9 | 0.59 (1.7) | 0.00 | 27.5 | 14.8 | -0.5 [-3.2, +2.3] | 46.7 | 20.1 | 91 | 4.5 (8) | 5.5 (2.7) | 13 | 0 |
| hipo < 65 | 60 | 77.3 | 1.75 (2.9) | 0.20 | 21.0 | 10.1 | +4.8 [+2.4, +7.2] | 75.0 | 29.3 | 130 | 4.7 (8) | 7.6 (4.9) | 53 | 3 |
| presupuesto diario | 60 | 78.5 | 1.76 (2.6) | 0.11 | 19.8 | 9.2 | +6.0 [+3.0, +8.7] | 80.0 | 33.6 | 165 | 4.8 (8) | 9.1 (6.4) | 73 | 4 |
| MPC ref | 60 | 71.2 | 0.69 (1.8) | 0.00 | 28.1 | 15.0 | -1.3 [-3.6, +0.9] | 43.3 | 22.5 | 122 | 5.0 (10) | 8.1 (1.9) | 2 | 1 |
| TBR ≤ 12 % | 60 | 77.9 | 1.40 (2.1) | 0.10 | 20.7 | 8.7 | +5.4 [+3.1, +7.8] | 75.0 | 33.5 | 176 | 5.0 (8) | 8.6 (5.8) | 73 | 4 |
| presupuesto diario + hipo < 65 + horizonte 60/180 + gemelo con glucagón | 60 | 84.0 | 1.58 (2.3) | 0.09 | 14.4 | 6.0 | +11.6 [+9.2, +13.8] | 98.3 | 44.0 | 253 | 4.5 (7) | 12.2 (9.8) | 82 | 5 |
| presupuesto diario + hipo < 65 + horizonte 60/180 | 60 | 83.6 | 1.36 (2.0) | 0.13 | 15.1 | 6.0 | +11.1 [+8.6, +13.4] | 95.0 | 43.7 | 268 | 4.6 (7) | 12.2 (9.8) | 82 | 5 |
| presupuesto diario + hipo < 65 + horizonte 60/180 + gemelo con glucagón + política base corrige | 60 | 84.2 | 1.53 (2.4) | 0.09 | 14.2 | 5.9 | +11.8 [+9.5, +14.0] | 98.3 | 44.3 | 249 | 4.5 (7) | 12.2 (9.8) | 82 | 5 |
| presupuesto diario + hipo < 65 | 60 | 81.3 | 1.62 (2.7) | 0.02 | 17.1 | 7.6 | +8.8 [+6.9, +10.7] | 96.7 | 35.7 | 165 | 4.7 (8) | 9.6 (6.8) | 73 | 5 |

Por paciente (TIR / TBR < 70, %):

| Estrategia | niño 1 | niño 2 | niño 3 | niño 4 | niño 5 | HUPA-0027 |
|---|---|---|---|---|---|---|
| calc + stock | 54 / 3.2 | 81 / 6.8 | 74 / 7.2 | 70 / 4.3 | 68 / 4.6 | 83 / 1.7 |
| calc | 54 / 3.2 | 82 / 6.0 | 76 / 7.9 | 70 / 3.8 | 69 / 3.5 | 83 / 1.7 |
| MPC ref + stock | 60 / 0.3 | 76 / 1.7 | 75 / 1.0 | 71 / 0.2 | 67 / 0.1 | 83 / 0.2 |
| hipo < 65 | 64 / 1.8 | 82 / 2.8 | 79 / 2.9 | 76 / 1.2 | 73 / 1.4 | 89 / 0.5 |
| presupuesto diario | 66 / 2.6 | 82 / 2.2 | 81 / 1.8 | 78 / 0.8 | 76 / 2.2 | 89 / 1.1 |
| MPC ref | 57 / 0.3 | 76 / 1.8 | 76 / 0.8 | 72 / 0.7 | 66 / 0.0 | 81 / 0.5 |
| TBR ≤ 12 % | 65 / 2.1 | 83 / 2.0 | 81 / 1.8 | 77 / 0.5 | 73 / 1.6 | 89 / 0.4 |
| presupuesto diario + hipo < 65 + horizonte 60/180 + gemelo con glucagón | 70 / 2.3 | 90 / 1.8 | 87 / 1.7 | 84 / 1.5 | 82 / 1.8 | 91 / 0.3 |
| presupuesto diario + hipo < 65 + horizonte 60/180 | 69 / 1.7 | 88 / 1.8 | 87 / 1.7 | 84 / 0.6 | 82 / 2.0 | 91 / 0.3 |
| presupuesto diario + hipo < 65 + horizonte 60/180 + gemelo con glucagón + política base corrige | 70 / 2.4 | 90 / 1.5 | 88 / 1.3 | 84 / 1.3 | 82 / 2.3 | 91 / 0.3 |
| presupuesto diario + hipo < 65 | 66 / 2.7 | 87 / 1.5 | 83 / 2.3 | 82 / 1.2 | 79 / 1.5 | 91 / 0.6 |

## 3. Rescates (decisión M30)

Búsqueda: 30 días (semillas de ajuste). «Regla» = regla de los 15 inteligente (no repetir el rescate mientras el CGM ya suba, dentro de 30 min); todas las variantes del MPC usan además la alarma predictiva menos sensible (CGM < 80 y bajando, 2 lecturas seguidas con pronóstico < 70) y el stock. R0 = MPC de referencia; R1 = presupuesto diario de TBR; R2 = R1 + umbral 65; R3 = R2 + horizonte 60/180 + gemelo con glucagón. «Rescates ≤ n» = presupuesto diario de rescates en la restricción.

| Estrategia | Días | TIR [%] | TBR < 70 [%] (máx. paciente) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | ΔTIR vs calc + stock + regla [IC 95 %] | Días que gana [%] | Insulina [U/día] | Carbs extra [g/día] | Inyecciones/día (máx.) | Ingestas extra/día (rescates) | Días > 4 rescates [%] | Cumplen (de 6) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| calc + stock + regla | 30 | 72.7 | 4.11 (6.0) | 0.58 | 23.2 | 11.4 | — | — | 22.9 | 77 | 3.4 (5) | 5.1 (5.0) | 53 | 0 |
| R0: MPC ref | 30 | 70.4 | 1.16 (2.0) | 0.05 | 28.4 | 16.2 | -2.3 [-3.9, -0.6] | 33.3 | 20.2 | 90 | 4.4 (8) | 5.4 (2.6) | 10 | 0 |
| R1: presupuesto | 30 | 74.9 | 3.16 (5.6) | 0.41 | 22.0 | 10.4 | +2.1 [-0.1, +3.9] | 63.3 | 31.3 | 145 | 4.6 (8) | 7.0 (4.2) | 43 | 1 |
| R2: presupuesto + hipo 65 | 30 | 77.1 | 4.04 (7.5) | 0.38 | 18.9 | 9.1 | +4.4 [+2.7, +6.2] | 80.0 | 35.1 | 150 | 4.8 (8) | 8.1 (5.3) | 60 | 1 |
| R3: R2 + horizonte 60/180 + glucagón | 30 | 77.3 | 6.03 (8.8) | 0.91 | 16.7 | 7.4 | +4.6 [+3.3, +6.0] | 80.0 | 42.3 | 204 | 4.5 (7) | 9.0 (6.3) | 67 | 1 |
| R0 + rescates ≤ 2 | 30 | 70.0 | 1.16 (2.0) | 0.05 | 28.8 | 16.6 | -2.7 [-4.5, -0.9] | 33.3 | 19.7 | 90 | 4.5 (8) | 5.3 (2.5) | 7 | 0 |
| R1 + rescates ≤ 3 | 30 | 74.0 | 2.23 (3.5) | 0.15 | 23.8 | 11.3 | +1.3 [-1.2, +3.3] | 53.3 | 27.8 | 125 | 4.4 (6) | 6.4 (3.5) | 23 | 2 |
| R2 + rescates ≤ 3 | 30 | 74.8 | 2.30 (4.8) | 0.39 | 22.9 | 11.4 | +2.1 [+0.4, +3.7] | 60.0 | 27.8 | 118 | 4.4 (7) | 6.5 (3.7) | 27 | 2 |
| R2 + rescates ≤ 2 | 30 | 73.1 | 1.51 (2.4) | 0.19 | 25.4 | 13.7 | +0.4 [-2.0, +2.7] | 60.0 | 23.9 | 98 | 4.6 (8) | 5.9 (3.0) | 13 | 3 |
| R3 + rescates ≤ 3 | 30 | 77.1 | 5.14 (7.4) | 0.68 | 17.8 | 6.9 | +4.4 [+3.4, +5.5] | 76.7 | 41.4 | 218 | 4.8 (7) | 8.5 (5.8) | 70 | 0 |
| R3 + rescates ≤ 2 | 30 | 75.8 | 5.48 (8.4) | 0.77 | 18.8 | 6.9 | +3.1 [+0.1, +5.7] | 70.0 | 41.8 | 226 | 4.9 (7) | 8.7 (6.0) | 73 | 0 |

Confirmación: 300 días (semillas de evaluación); pasan las que cumplen hipoglicemia y ≤ 4 rescates al día (en promedio y en 3 de cada 4 días), ordenadas por ΔTIR.

| Estrategia | Días | TIR [%] | TBR < 70 [%] (máx. paciente) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | ΔTIR vs calc + stock + regla [IC 95 %] | Días que gana [%] | Insulina [U/día] | Carbs extra [g/día] | Inyecciones/día (máx.) | Ingestas extra/día (rescates) | Días > 4 rescates [%] | Cumplen (de 6) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| calc + stock + regla | 300 | 71.2 | 4.61 (7.6) | 0.58 | 24.2 | 11.4 | — | — | 24.0 | 78 | 3.4 (6) | 5.2 (5.0) | 47 | 0 |
| calc + stock | 60 | 71.6 | 4.61 (7.2) | 0.75 | 23.8 | 11.1 | -0.1 [-0.4, +0.2] | 10.0 | 22.7 | 76 | 3.4 (5) | 5.0 (4.9) | 42 | 0 |
| R0: MPC ref | 300 | 70.7 | 1.12 (1.8) | 0.02 | 28.1 | 15.2 | -0.4 [-1.6, +0.9] | 45.7 | 20.4 | 86 | 4.7 (8) | 5.2 (2.4) | 6 | 1 |
| R2 + rescates ≤ 2 | 60 | 73.4 | 1.57 (1.9) | 0.19 | 25.1 | 12.5 | +1.6 [-1.4, +5.1] | 51.7 | 24.3 | 102 | 4.6 (8) | 5.8 (3.0) | 8 | 2 |
| R1 + rescates ≤ 3 | 300 | 73.7 | 2.66 (3.5) | 0.18 | 23.7 | 11.6 | +2.5 [+0.5, +4.7] | 64.0 | 27.9 | 117 | 4.7 (8) | 6.3 (3.6) | 18 | 3 |
| R0 + rescates ≤ 2 | 60 | 71.2 | 0.96 (1.9) | 0.02 | 27.9 | 15.0 | -0.6 [-2.9, +1.5] | 48.3 | 19.5 | 83 | 4.6 (8) | 5.0 (2.2) | 2 | 0 |
| reglas 500/1800 | 300 | 66.4 | 3.05 (7.4) | 0.48 | 30.6 | 14.9 | -4.8 [-12.5, -0.1] | 28.0 | 16.4 | 62 | 3.8 (7) | 4.1 (3.8) | 36 | 0 |
| reglas 500/1500 | 300 | 66.5 | 3.16 (7.4) | 0.50 | 30.3 | 14.8 | -4.6 [-12.0, -0.0] | 31.7 | 16.6 | 62 | 3.8 (7) | 4.1 (3.8) | 34 | 0 |

Por paciente (TIR / TBR < 70, %):

| Estrategia | niño 1 | niño 2 | niño 3 | niño 4 | niño 5 | HUPA-0027 |
|---|---|---|---|---|---|---|
| calc + stock + regla | 55 / 3.3 | 79 / 7.6 | 73 / 3.3 | 70 / 5.5 | 68 / 4.5 | 81 / 3.5 |
| calc + stock | 54 / 3.2 | 81 / 6.8 | 74 / 7.2 | 70 / 4.3 | 68 / 4.6 | 83 / 1.7 |
| R0: MPC ref | 57 / 1.5 | 77 / 1.8 | 74 / 1.2 | 70 / 0.6 | 67 / 0.9 | 80 / 0.8 |
| R2 + rescates ≤ 2 | 63 / 1.9 | 78 / 1.3 | 74 / 1.5 | 74 / 1.6 | 70 / 1.4 | 82 / 1.7 |
| R1 + rescates ≤ 3 | 62 / 3.1 | 78 / 3.5 | 76 / 2.6 | 73 / 2.5 | 71 / 2.3 | 83 / 2.0 |
| R0 + rescates ≤ 2 | 58 / 1.3 | 75 / 1.9 | 74 / 1.0 | 72 / 0.5 | 66 / 0.8 | 83 / 0.4 |
| reglas 500/1800 | 52 / 2.1 | 80 / 7.4 | 73 / 3.6 | 66 / 1.1 | 69 / 4.1 | 58 / 0.0 |
| reglas 500/1500 | 52 / 2.5 | 80 / 7.4 | 73 / 3.6 | 66 / 1.1 | 69 / 4.3 | 59 / 0.0 |

## 5. Topes realistas (decisión M32)

Búsqueda: 30 días (semillas de ajuste). Topes de la literatura + 1: ≤ 6 bolos, ≤ 3 colaciones (sin contar rescates) y ≤ 2 rescates al día. «Calc inteligente»: confirma el rescate con 2 lecturas bajo 70 (o una bajo 55), no lo repite si la glucosa ya sube y se calibra con ≤ 2 rescates al día.

| Estrategia | Días | TIR [%] | TBR < 70 [%] (máx. paciente) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | ΔTIR vs calc inteligente [IC 95 %] | Días que gana [%] | Insulina [U/día] | Carbs extra [g/día] | Inyecciones/día (máx.) | Ingestas extra/día (rescates) | Días > 4 rescates [%] | Cumplen (de 6) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| calc + stock + regla | 30 | 72.7 | 4.11 (6.0) | 0.58 | 23.2 | 11.4 | +6.1 [+3.6, +9.0] | 76.7 | 22.9 | 77 | 3.4 (5) | 5.1 (5.0) | 53 | 0 |
| calc inteligente | 30 | 66.6 | 2.21 (5.3) | 0.24 | 31.2 | 17.0 | — | — | 13.7 | 34 | 3.6 (6) | 2.2 (2.1) | 20 | 0 |
| R1 realista | 30 | 72.2 | 1.45 (2.4) | 0.07 | 26.4 | 14.7 | +5.6 [+1.3, +10.1] | 63.3 | 22.7 | 102 | 4.5 (6) | 5.7 (2.7) | 3 | 1 |
| R1 realista, rescates ≤ 1,5 | 30 | 71.6 | 1.39 (2.9) | 0.03 | 27.0 | 15.1 | +5.0 [+1.3, +9.3] | 66.7 | 21.4 | 97 | 4.4 (6) | 5.6 (2.6) | 3 | 1 |
| R1 realista, TBR diario 2 % | 30 | 69.7 | 1.33 (2.7) | 0.02 | 29.0 | 16.7 | +3.1 [-0.5, +7.8] | 60.0 | 21.0 | 99 | 4.2 (6) | 5.4 (2.4) | 0 | 0 |
| R1 realista sin alarma menos sensible | 30 | 73.6 | 0.34 (0.9) | 0.00 | 26.0 | 14.3 | +7.0 [+2.9, +11.5] | 73.3 | 21.6 | 106 | 4.4 (6) | 6.4 (3.4) | 13 | 2 |
| conservadora realista | 30 | 68.5 | 0.55 (1.1) | 0.00 | 31.0 | 17.9 | +1.9 [-1.4, +6.5] | 56.7 | 17.6 | 88 | 4.2 (6) | 5.4 (2.4) | 7 | 1 |
| calc inteligente, 3 lecturas | 30 | 70.5 | 3.58 (5.5) | 0.36 | 25.9 | 13.7 | +3.9 [+1.8, +6.6] | 66.7 | 16.2 | 38 | 3.3 (4) | 2.5 (2.3) | 13 | 0 |
| R1 realista, 3 lecturas | 30 | 69.3 | 2.02 (3.5) | 0.13 | 28.6 | 15.8 | +2.7 [-1.2, +7.5] | 56.7 | 23.4 | 110 | 4.6 (6) | 5.3 (2.3) | 0 | 0 |
| R1 realista sin alarma menos sensible, 3 lecturas | 30 | 73.7 | 0.34 (0.9) | 0.00 | 26.0 | 14.3 | +7.0 [+3.0, +11.5] | 73.3 | 21.6 | 105 | 4.4 (6) | 6.3 (3.3) | 10 | 2 |
| conservadora realista, 3 lecturas | 30 | 66.8 | 1.05 (1.5) | 0.05 | 32.2 | 18.3 | +0.2 [-3.5, +4.6] | 53.3 | 17.7 | 84 | 4.3 (6) | 4.5 (1.5) | 0 | 0 |

Confirmación: 300 días (semillas de evaluación).

| Estrategia | Días | TIR [%] | TBR < 70 [%] (máx. paciente) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | ΔTIR vs calc inteligente [IC 95 %] | Días que gana [%] | Insulina [U/día] | Carbs extra [g/día] | Inyecciones/día (máx.) | Ingestas extra/día (rescates) | Días > 4 rescates [%] | Cumplen (de 6) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| calc + stock + regla | 300 | 71.2 | 4.61 (7.6) | 0.58 | 24.2 | 11.4 | +4.8 [+2.9, +6.6] | 76.3 | 24.0 | 78 | 3.4 (6) | 5.2 (5.0) | 47 | 0 |
| calc inteligente, 3 lecturas | 300 | 69.5 | 3.48 (5.3) | 0.42 | 27.0 | 14.1 | +3.2 [+1.5, +5.0] | 67.7 | 17.0 | 39 | 3.3 (6) | 2.6 (2.3) | 13 | 0 |
| calc inteligente | 300 | 66.3 | 2.23 (4.3) | 0.25 | 31.4 | 17.6 | — | — | 15.2 | 40 | 3.6 (6) | 2.7 (2.4) | 13 | 0 |
| conservadora realista, 3 lecturas | 300 | 66.3 | 1.21 (2.1) | 0.02 | 32.5 | 18.0 | -0.0 [-4.3, +3.8] | 54.7 | 17.1 | 78 | 4.5 (6) | 4.4 (1.4) | 0 | 0 |
| R1 realista sin alarma menos sensible, 3 lecturas | 300 | 72.7 | 0.73 (1.5) | 0.03 | 26.6 | 14.0 | +6.4 [+3.7, +8.9] | 76.3 | 21.9 | 100 | 4.4 (6) | 6.2 (3.2) | 13 | 3 |
| R1 realista, 3 lecturas | 300 | 68.7 | 2.53 (3.0) | 0.13 | 28.8 | 14.9 | +2.4 [-1.0, +5.4] | 61.0 | 22.8 | 102 | 4.6 (6) | 5.1 (2.1) | 0 | 0 |

Por paciente (TIR / TBR < 70, %):

| Estrategia | niño 1 | niño 2 | niño 3 | niño 4 | niño 5 | HUPA-0027 |
|---|---|---|---|---|---|---|
| calc + stock + regla | 55 / 3.3 | 79 / 7.6 | 73 / 3.3 | 70 / 5.5 | 68 / 4.5 | 81 / 3.5 |
| calc inteligente, 3 lecturas | 57 / 4.2 | 77 / 5.3 | 69 / 3.0 | 65 / 1.8 | 68 / 3.9 | 81 / 2.8 |
| calc inteligente | 50 / 1.8 | 76 / 4.3 | 66 / 1.3 | 62 / 1.2 | 63 / 2.3 | 80 / 2.5 |
| conservadora realista, 3 lecturas | 51 / 1.3 | 74 / 2.1 | 71 / 1.3 | 68 / 0.4 | 63 / 1.0 | 71 / 1.0 |
| R1 realista sin alarma menos sensible, 3 lecturas | 60 / 0.7 | 79 / 1.5 | 75 / 0.7 | 71 / 0.7 | 69 / 0.5 | 82 / 0.3 |
| R1 realista, 3 lecturas | 57 / 2.8 | 75 / 3.0 | 72 / 2.3 | 68 / 2.3 | 65 / 2.8 | 76 / 2.0 |

## 4. Gemelo oráculo (semillas de evaluación, sin stock)

30 días distintos. MPC con la restricción en TBR (≤ 4 %). O1: el gemelo es el paciente real (sus p1, p3, Gb, glucagón, sensibilidad intradiaria y absorción con ejercicio; R del filtro igual al ruido del sensor) y usa la calculadora calibrada en ese paciente real (para el tope de dosis y la política base). O2: además conoce los gramos y la absorción reales de cada comida y la sesión real. O3: además, escenarios sin dispersión. calc-O1: calculadora calibrada en el paciente real de cada día (la misma que usa el MPC oráculo); calc-O2: la misma, con los gramos reales.

Frente a calc-O0:

| Estrategia | Días | TIR [%] | TBR < 70 [%] (máx. paciente) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | ΔTIR vs calc-O0 [IC 95 %] | Días que gana [%] | Insulina [U/día] | Carbs extra [g/día] | Inyecciones/día (máx.) | Ingestas extra/día (rescates) | Días > 4 rescates [%] | Cumplen (de 6) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| calc-O0 | 30 | 72.8 | 4.06 (6.2) | 0.74 | 23.1 | 10.8 | — | — | 23.4 | 87 | 3.4 (4) | 5.7 (5.1) | 47 | 0 |
| calc-O1 | 30 | 73.3 | 3.70 (4.8) | 0.87 | 23.0 | 11.1 | +0.5 [-1.5, +3.0] | 36.7 | 22.8 | 74 | 3.2 (4) | 4.8 (4.4) | 47 | 0 |
| calc-O2 | 30 | 72.7 | 3.66 (5.7) | 0.66 | 23.7 | 10.7 | -0.1 [-1.3, +1.3] | 50.0 | 22.0 | 69 | 3.4 (5) | 4.5 (4.1) | 37 | 0 |
| MPC-O0 | 30 | 72.1 | 0.66 (1.1) | 0.00 | 27.3 | 14.5 | -0.7 [-3.8, +2.4] | 50.0 | 21.8 | 123 | 5.0 (10) | 8.2 (2.0) | 3 | 1 |
| MPC-O1 | 30 | 71.9 | 0.36 (1.4) | 0.00 | 27.7 | 14.6 | -0.9 [-5.1, +3.4] | 46.7 | 22.7 | 119 | 4.9 (8) | 7.8 (1.8) | 3 | 1 |
| MPC-O2 | 30 | 73.5 | 0.80 (2.2) | 0.00 | 25.7 | 14.7 | +0.7 [-2.9, +4.7] | 56.7 | 23.6 | 110 | 4.8 (8) | 8.1 (1.7) | 7 | 1 |
| MPC-O3 | 30 | 73.7 | 0.46 (1.2) | 0.00 | 25.9 | 13.5 | +0.9 [-1.7, +3.7] | 60.0 | 22.8 | 115 | 4.5 (9) | 8.0 (1.8) | 7 | 1 |

Frente a calc-O1:

| Estrategia | Días | TIR [%] | TBR < 70 [%] (máx. paciente) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | ΔTIR vs calc-O1 [IC 95 %] | Días que gana [%] | Insulina [U/día] | Carbs extra [g/día] | Inyecciones/día (máx.) | Ingestas extra/día (rescates) | Días > 4 rescates [%] | Cumplen (de 6) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| calc-O0 | 30 | 72.8 | 4.06 (6.2) | 0.74 | 23.1 | 10.8 | -0.5 [-3.0, +1.5] | 43.3 | 23.4 | 87 | 3.4 (4) | 5.7 (5.1) | 47 | 1 |
| calc-O1 | 30 | 73.3 | 3.70 (4.8) | 0.87 | 23.0 | 11.1 | — | — | 22.8 | 74 | 3.2 (4) | 4.8 (4.4) | 47 | 0 |
| calc-O2 | 30 | 72.7 | 3.66 (5.7) | 0.66 | 23.7 | 10.7 | -0.6 [-3.0, +1.2] | 46.7 | 22.0 | 69 | 3.4 (5) | 4.5 (4.1) | 37 | 1 |
| MPC-O0 | 30 | 72.1 | 0.66 (1.1) | 0.00 | 27.3 | 14.5 | -1.2 [-3.8, +1.4] | 43.3 | 21.8 | 123 | 5.0 (10) | 8.2 (2.0) | 3 | 1 |
| MPC-O1 | 30 | 71.9 | 0.36 (1.4) | 0.00 | 27.7 | 14.6 | -1.4 [-4.7, +2.0] | 46.7 | 22.7 | 119 | 4.9 (8) | 7.8 (1.8) | 3 | 1 |
| MPC-O2 | 30 | 73.5 | 0.80 (2.2) | 0.00 | 25.7 | 14.7 | +0.3 [-2.5, +2.9] | 56.7 | 23.6 | 110 | 4.8 (8) | 8.1 (1.7) | 7 | 2 |
| MPC-O3 | 30 | 73.7 | 0.46 (1.2) | 0.00 | 25.9 | 13.5 | +0.4 [-1.6, +2.6] | 50.0 | 22.8 | 115 | 4.5 (9) | 8.0 (1.8) | 7 | 1 |

Frente a calc-O2:

| Estrategia | Días | TIR [%] | TBR < 70 [%] (máx. paciente) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | ΔTIR vs calc-O2 [IC 95 %] | Días que gana [%] | Insulina [U/día] | Carbs extra [g/día] | Inyecciones/día (máx.) | Ingestas extra/día (rescates) | Días > 4 rescates [%] | Cumplen (de 6) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| calc-O0 | 30 | 72.8 | 4.06 (6.2) | 0.74 | 23.1 | 10.8 | +0.1 [-1.3, +1.3] | 50.0 | 23.4 | 87 | 3.4 (4) | 5.7 (5.1) | 47 | 1 |
| calc-O1 | 30 | 73.3 | 3.70 (4.8) | 0.87 | 23.0 | 11.1 | +0.6 [-1.2, +3.0] | 53.3 | 22.8 | 74 | 3.2 (4) | 4.8 (4.4) | 47 | 1 |
| calc-O2 | 30 | 72.7 | 3.66 (5.7) | 0.66 | 23.7 | 10.7 | — | — | 22.0 | 69 | 3.4 (5) | 4.5 (4.1) | 37 | 0 |
| MPC-O0 | 30 | 72.1 | 0.66 (1.1) | 0.00 | 27.3 | 14.5 | -0.6 [-4.0, +2.5] | 43.3 | 21.8 | 123 | 5.0 (10) | 8.2 (2.0) | 3 | 1 |
| MPC-O1 | 30 | 71.9 | 0.36 (1.4) | 0.00 | 27.7 | 14.6 | -0.8 [-5.2, +3.5] | 53.3 | 22.7 | 119 | 4.9 (8) | 7.8 (1.8) | 3 | 1 |
| MPC-O2 | 30 | 73.5 | 0.80 (2.2) | 0.00 | 25.7 | 14.7 | +0.8 [-2.9, +4.6] | 56.7 | 23.6 | 110 | 4.8 (8) | 8.1 (1.7) | 7 | 1 |
| MPC-O3 | 30 | 73.7 | 0.46 (1.2) | 0.00 | 25.9 | 13.5 | +1.0 [-1.7, +3.6] | 56.7 | 22.8 | 115 | 4.5 (9) | 8.0 (1.8) | 7 | 1 |

Por paciente (TIR / TBR < 70, %):

| Estrategia | niño 1 | niño 2 | niño 3 | niño 4 | niño 5 | HUPA-0027 |
|---|---|---|---|---|---|---|
| calc-O0 | 52 / 3.3 | 80 / 6.2 | 78 / 4.7 | 68 / 4.1 | 74 / 4.1 | 85 / 2.0 |
| calc-O1 | 58 / 3.4 | 81 / 4.8 | 76 / 4.4 | 68 / 3.1 | 73 / 3.7 | 83 / 2.9 |
| calc-O2 | 52 / 4.3 | 83 / 5.7 | 77 / 2.3 | 69 / 2.0 | 71 / 3.9 | 84 / 3.8 |
| MPC-O0 | 57 / 0.1 | 76 / 1.1 | 78 / 0.5 | 71 / 1.1 | 68 / 0.0 | 82 / 1.1 |
| MPC-O1 | 60 / 0.0 | 74 / 1.4 | 78 / 0.6 | 71 / 0.2 | 65 / 0.0 | 83 / 0.0 |
| MPC-O2 | 61 / 2.2 | 77 / 0.8 | 79 / 0.2 | 72 / 0.0 | 68 / 0.2 | 83 / 1.3 |
| MPC-O3 | 59 / 0.4 | 79 / 0.5 | 80 / 0.0 | 71 / 0.0 | 70 / 0.6 | 83 / 1.2 |

## Calculadoras calibradas

ICR [g/U] / CF [mg/dL/U]. El MPC usa siempre la del gemelo sin stock (salvo en el oráculo); la calculadora con stock usa la calibrada con su stock. La calculadora oráculo se calibra en el paciente real de cada día (mediana de esos días abajo).

| Paciente | Gemelo | Gemelo con stock | Paciente real (oráculo, mediana) |
|---|---|---|---|
| niño 1 | 9.5 / 48.8 | 9.5 / 48.8 | 9.5 / 48.8 |
| niño 2 | 8.7 / 31.5 | 8.7 / 31.5 | 8.7 / 22 |
| niño 3 | 8.6 / 124.3 | 12.3 / 44.4 | 8.6 / 88.8 |
| niño 4 | 9.5 / 68.5 | 9.5 / 68.5 | 13.3 / 47.9 |
| niño 5 | 22.4 / 112.8 | 22.4 / 112.8 | 31.3 / 80.5 |
| HUPA-0027 | 2.6 / 23.7 | 2.6 / 23.7 | 2.6 / 66.3 |
