# Replays y pronóstico del gemelo de Deichmann en pacientes sorteados por perfil de ejercicio

Generado por `archivo/scripts/replay_perfiles.py` (7.3 min de cómputo). 18 personas, 28 días de historial cada una; días de prueba: del 15 al 28 (gemelo ajustado con los 14 días previos). RMSD en mg/dL.

- **Persistencia**: la glucosa a t + h es la lectura de t.
- **Oráculo**: el gemelo conoce las comidas y bolos registrados después del origen (no realizable).
- **Sin futuro**: después del origen no hay comidas ni bolos (lo que ve el MPC).
- **Replay**: el gemelo en lazo abierto todo el día de prueba, con lo registrado.

## Por mundo

| Grupo | Ajuste (mediana) | Replay (mediana) | h | Persistencia | Oráculo | Sin futuro |
|---|---:|---:|---:|---:|---:|---:|
| mgipsim | 34,2 | 33,5 | 30 | 20,0 | 20,6 | 20,6 |
| | | | 60 | 28,2 | 26,8 | 26,9 |
| | | | 120 | 38,4 | 33,6 | 34,5 |
| | | | 240 | 46,9 | 38,5 | 40,2 |
| deichmann | 38,0 | 37,8 | 30 | 46,8 | 32,6 | 33,9 |
| | | | 60 | 77,8 | 43,8 | 54,0 |
| | | | 120 | 104,9 | 48,0 | 75,5 |
| | | | 240 | 98,9 | 44,7 | 73,1 |

## Por mundo y perfil

| Grupo | Ajuste (mediana) | Replay (mediana) | h | Persistencia | Oráculo | Sin futuro |
|---|---:|---:|---:|---:|---:|---:|
| mgipsim · sedentario | 29,2 | 32,9 | 30 | 20,2 | 20,3 | 20,3 |
| | | | 60 | 28,8 | 26,5 | 26,6 |
| | | | 120 | 40,1 | 33,4 | 34,6 |
| | | | 240 | 48,3 | 37,6 | 39,6 |
| mgipsim · moderado | 33,6 | 32,0 | 30 | 19,2 | 19,4 | 19,4 |
| | | | 60 | 26,6 | 24,7 | 24,6 |
| | | | 120 | 36,3 | 30,4 | 31,2 |
| | | | 240 | 44,7 | 34,9 | 36,6 |
| mgipsim · activo | 39,7 | 35,9 | 30 | 20,5 | 22,0 | 22,0 |
| | | | 60 | 29,1 | 29,1 | 29,2 |
| | | | 120 | 38,6 | 36,7 | 37,4 |
| | | | 240 | 47,7 | 42,5 | 44,1 |
| deichmann · sedentario | 42,3 | 40,2 | 30 | 51,0 | 36,7 | 38,1 |
| | | | 60 | 84,1 | 50,3 | 61,4 |
| | | | 120 | 108,0 | 54,5 | 81,5 |
| | | | 240 | 96,5 | 51,4 | 78,6 |
| deichmann · moderado | 30,1 | 34,2 | 30 | 48,5 | 33,4 | 34,7 |
| | | | 60 | 80,3 | 43,7 | 54,9 |
| | | | 120 | 109,6 | 47,6 | 76,5 |
| | | | 240 | 102,1 | 42,5 | 72,1 |
| deichmann · activo | 33,2 | 33,0 | 30 | 40,3 | 27,2 | 28,0 |
| | | | 60 | 68,1 | 36,3 | 44,4 |
| | | | 120 | 96,7 | 41,0 | 68,0 |
| | | | 240 | 98,0 | 39,4 | 68,2 |

## Por persona (60 y 120 min)

| Persona | Mundo | Perfil | Basal [U/d] | TIR historial | Replay | 60: pers. / sin fut. | 120: pers. / sin fut. |
|---|---|---|---:|---:|---:|---:|---:|
| mgipsim v0020 (de Patient_1) | mgipsim | sedentario | 19,3 | 91,7 % | 28,1 | 24,8 / 26,9 | 34,2 / 32,5 |
| mgipsim v0021 (de Patient_2) | mgipsim | moderado | 34,1 | 91,2 % | 30,0 | 25,0 / 24,3 | 33,7 / 31,0 |
| mgipsim v0022 (de Patient_3) | mgipsim | activo | 35,4 | 80,8 % | 38,9 | 28,1 / 31,6 | 36,0 / 41,3 |
| mgipsim v0023 (de Patient_4) | mgipsim | sedentario | 15,5 | 78,8 % | 44,7 | 33,6 / 28,8 | 49,7 / 41,5 |
| mgipsim v0024 (de Patient_5) | mgipsim | moderado | 21,0 | 89,4 % | 33,5 | 29,1 / 25,8 | 40,3 / 32,4 |
| mgipsim v0025 (de Patient_6) | mgipsim | activo | 9,2 | 83,1 % | 38,9 | 33,1 / 31,2 | 45,5 / 40,8 |
| mgipsim v0026 (de Patient_7) | mgipsim | sedentario | 50,1 | 94,9 % | 29,8 | 27,4 / 23,9 | 34,4 / 28,6 |
| mgipsim v0027 (de Patient_8) | mgipsim | moderado | 21,7 | 83,8 % | 31,4 | 25,5 / 23,7 | 34,6 / 30,1 |
| mgipsim v0028 (de Patient_9) | mgipsim | activo | 22,7 | 90,4 % | 28,8 | 25,6 / 24,1 | 33,2 / 29,0 |
| deichmann v0000 (de niño 1) | deichmann | sedentario | 13,1 | 67,1 % | 43,1 | 87,8 / 64,4 | 111,6 / 85,0 |
| deichmann v0001 (de niño 2) | deichmann | moderado | 39,2 | 80,2 % | 28,5 | 56,5 / 39,0 | 76,1 / 51,3 |
| deichmann v0002 (de niño 3) | deichmann | activo | 25,8 | 78,1 % | 28,0 | 58,9 / 39,8 | 79,3 / 55,3 |
| deichmann v0003 (de niño 4) | deichmann | sedentario | 12,2 | 72,1 % | 38,2 | 76,7 / 58,1 | 98,5 / 70,2 |
| deichmann v0004 (de niño 5) | deichmann | moderado | 10,6 | 64,1 % | 46,2 | 111,7 / 77,6 | 154,2 / 108,9 |
| deichmann v0005 (de HUPA-0027) | deichmann | activo | 29,0 | 79,9 % | 30,6 | 55,2 / 37,6 | 81,7 / 57,2 |
| deichmann v0006 (de niño 1) | deichmann | sedentario | 15,7 | 66,3 % | 42,1 | 87,4 / 61,4 | 113,1 / 88,2 |
| deichmann v0007 (de niño 2) | deichmann | moderado | 29,3 | 80,4 % | 29,8 | 60,7 / 38,8 | 80,7 / 55,6 |
| deichmann v0008 (de niño 3) | deichmann | activo | 21,8 | 68,2 % | 38,5 | 85,9 / 54,0 | 122,8 / 86,7 |

![Ajuste](figuras/replay_perfiles_ajuste.png)

![Prueba](figuras/replay_perfiles_prueba.png)

![Horizontes](figuras/replay_perfiles_horizontes.png)

![Personas](figuras/replay_perfiles_personas.png)
