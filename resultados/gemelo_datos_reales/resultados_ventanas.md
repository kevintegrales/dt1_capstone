# Ventanas de futuro del pronóstico

Generado por `scripts/gemelo/pronostico_ventanas.py`. RMSD en mg/dL; orígenes cada 30 min; gemelo D11 (14 días).

- **Oráculo**: conoce las comidas y bolos registrados después del origen (no realizable).
- **Sin futuro**: después del origen no hay comidas ni bolos (lo que supone el MPC hoy).
- **Habitual**: sin futuro + comidas habituales de la persona aún no registradas, con su bolo.
- «Con comida» = hubo una comida registrada (≥ 10 g) entre el origen y el horizonte.

## HUPA-0027 · ventana 1 (2020-03-07 a 2020-06-04, 74 días de prueba)

**Todos los pares**

| Horizonte | Pares | Persistencia | Oráculo | Sin futuro | Habitual |
|---|---:|---:|---:|---:|---:|
| 30 min | 3293 | 16,3 | 14,3 | 14,3 | 14,3 |
| 60 min | 3134 | 26,8 | 24,4 | 24,4 | 24,4 |
| 90 min | 3010 | 34,0 | 30,1 | 30,2 | 30,2 |
| 2 h | 2895 | 39,3 | 33,7 | 33,8 | 33,8 |
| 3 h | 2665 | 45,2 | 36,4 | 36,6 | 36,7 |
| 4 h | 2438 | 47,8 | 37,3 | 37,6 | 37,5 |
| 6 h | 2004 | 52,2 | 38,5 | 39,6 | 39,3 |

**Sin comida intermedia**

| Horizonte | Pares | Persistencia | Oráculo | Sin futuro | Habitual |
|---|---:|---:|---:|---:|---:|
| 30 min | 3056 | 15,9 | 13,9 | 13,9 | 13,9 |
| 60 min | 2674 | 25,9 | 23,5 | 23,5 | 23,5 |
| 90 min | 2351 | 33,0 | 29,2 | 29,2 | 29,2 |
| 2 h | 2065 | 38,4 | 32,6 | 32,7 | 32,7 |
| 3 h | 1547 | 42,5 | 34,5 | 34,6 | 34,6 |
| 4 h | 1136 | 42,4 | 34,9 | 35,1 | 35,0 |
| 6 h | 588 | 44,6 | 37,5 | 37,6 | 37,5 |

**Con comida intermedia**

| Horizonte | Pares | Persistencia | Oráculo | Sin futuro | Habitual |
|---|---:|---:|---:|---:|---:|
| 30 min | 237 | 20,1 | 18,6 | 18,7 | 18,7 |
| 60 min | 460 | 31,7 | 29,0 | 29,3 | 29,2 |
| 90 min | 659 | 37,3 | 33,2 | 33,6 | 33,5 |
| 2 h | 830 | 41,5 | 36,1 | 36,4 | 36,4 |
| 3 h | 1118 | 48,7 | 38,9 | 39,3 | 39,4 |
| 4 h | 1302 | 52,1 | 39,2 | 39,6 | 39,6 |
| 6 h | 1416 | 55,0 | 38,9 | 40,4 | 40,0 |

## P001 · ventana 1 (2025-12-15 a 2026-03-14, 65 días de prueba)

**Todos los pares**

| Horizonte | Pares | Persistencia | Oráculo | Sin futuro | Habitual |
|---|---:|---:|---:|---:|---:|
| 30 min | 2745 | 19,4 | 17,4 | 17,5 | 17,5 |
| 60 min | 2551 | 29,3 | 25,1 | 26,1 | 25,8 |
| 90 min | 2392 | 34,4 | 28,1 | 29,6 | 29,3 |
| 2 h | 2232 | 37,1 | 29,1 | 30,8 | 30,1 |
| 3 h | 1943 | 40,6 | 29,7 | 32,1 | 30,8 |
| 4 h | 1666 | 41,3 | 29,9 | 32,9 | 31,2 |
| 6 h | 1278 | 41,3 | 30,8 | 34,1 | 32,0 |

**Sin comida intermedia**

| Horizonte | Pares | Persistencia | Oráculo | Sin futuro | Habitual |
|---|---:|---:|---:|---:|---:|
| 30 min | 2484 | 18,6 | 16,9 | 16,9 | 16,9 |
| 60 min | 2076 | 26,6 | 23,9 | 23,9 | 24,1 |
| 90 min | 1732 | 29,6 | 25,9 | 25,8 | 26,2 |
| 2 h | 1429 | 31,3 | 26,3 | 26,1 | 26,5 |
| 3 h | 969 | 34,0 | 26,0 | 25,8 | 26,1 |
| 4 h | 650 | 33,9 | 23,9 | 23,5 | 23,7 |
| 6 h | 284 | 31,8 | 22,8 | 21,9 | 22,4 |

**Con comida intermedia**

| Horizonte | Pares | Persistencia | Oráculo | Sin futuro | Habitual |
|---|---:|---:|---:|---:|---:|
| 30 min | 261 | 25,9 | 21,6 | 23,0 | 22,4 |
| 60 min | 475 | 38,8 | 29,9 | 34,0 | 32,5 |
| 90 min | 660 | 44,5 | 33,0 | 37,8 | 36,1 |
| 2 h | 803 | 45,6 | 33,5 | 37,8 | 35,6 |
| 3 h | 974 | 46,2 | 33,0 | 37,3 | 34,9 |
| 4 h | 1016 | 45,4 | 33,1 | 37,7 | 35,2 |
| 6 h | 994 | 43,6 | 32,7 | 36,8 | 34,3 |
