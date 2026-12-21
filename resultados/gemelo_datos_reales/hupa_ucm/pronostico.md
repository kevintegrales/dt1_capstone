# Pronóstico del gemelo en varias personas de HUPA-UCM

Generado por `scripts/gemelo/hupa_pronostico.py` con el conjunto público HUPA-UCM (Hidalgo et al., 2024; CC BY 4.0). Error típico (RMSD, mg/dL) del pronóstico desde la lectura actual: gemelo ajustado con hasta 14 días previos + filtro de Kalman del MPC, contra la persistencia en los mismos puntos. El día de prueba no entra en su ajuste. El filtro se eligió con HUPA-0027 y no se reajustó.

| Persona | Insulina | Días de prueba | 30 min: gemelo / persist. | 60 min: gemelo / persist. | 120 min: gemelo / persist. | 240 min: gemelo / persist. | Gana a 4 h | p3 (×10⁻⁶) | Gb | f |
|---|---|---|---|---|---|---|---|---|---|---|
| HUPA-0001 | bomba | 5 | 31.9 / 35.1 | 49.2 / 55.7 | 63.2 / 78.4 | 73.1 / 97.7 | sí | 2.70 | 155 | 0.77 |
| HUPA-0003 | bomba | 6 | 19.1 / 21.9 | 32.8 / 37.2 | 48.9 / 57.7 | 55.4 / 77.7 | sí | 1.47 | 162 | 0.00 |
| HUPA-0005 | bomba | 6 | 19.9 / 19.4 | 28.2 / 31.2 | 40.1 / 47.4 | 48.7 / 61.2 | sí | 2.56 | 152 | 0.30 |
| HUPA-0007 | bomba | 6 | 29.5 / 31.2 | 47.0 / 54.8 | 64.7 / 86.7 | 72.4 / 111.1 | sí | 1.72 | 168 | 0.32 |
| HUPA-0017 | lápiz | 2 | 23.2 / 27.6 | 40.6 / 44.4 | 61.0 / 67.4 | 75.7 / 93.0 | sí | 4.51 | 210 | 0.08 |
| HUPA-0022 | bomba | 5 | 21.7 / 18.0 | 24.3 / 23.0 | 30.4 / 34.0 | 36.1 / 46.5 | sí | 1.00 | 87 | 0.20 |
| HUPA-0023 | lápiz | 6 | 15.3 / 16.0 | 25.7 / 24.6 | 35.3 / 34.3 | 39.9 / 46.4 | sí | 8.44 | 130 | 0.38 |
| HUPA-0026 | lápiz | 3 | 28.9 / 25.0 | 38.6 / 40.7 | 53.0 / 57.9 | 64.6 / 69.0 | sí | 1.00 | 104 | 0.17 |
| HUPA-0027 | lápiz | 20 | 17.9 / 19.7 | 29.1 / 32.0 | 40.4 / 46.7 | 47.4 / 59.1 | sí | 1.00 | 130 | 0.11 |
| HUPA-0028 | lápiz | 20 | 16.8 / 19.0 | 27.9 / 30.7 | 33.4 / 39.7 | 34.6 / 46.0 | sí | 1.07 | 114 | 0.45 |

Personas en que el gemelo le gana a la persistencia: 7 de 10 a 30 min, 8 de 10 a 60 min, 9 de 10 a 120 min, 10 de 10 a 240 min.

Sin días suficientes: HUPA-0002 (1 válidos de 12, gramos); HUPA-0004 (3 válidos de 12, gramos); HUPA-0006 (7 válidos de 9, raciones de 10 g); HUPA-0009 (0 válidos de 14, raciones de 10 g); HUPA-0010 (0 válidos de 11, raciones de 10 g); HUPA-0011 (0 válidos de 14, gramos); HUPA-0014 (0 válidos de 14, raciones de 10 g); HUPA-0015 (0 válidos de 14, sin comidas); HUPA-0016 (8 válidos de 14, raciones de 10 g); HUPA-0018 (0 válidos de 14, sin comidas); HUPA-0019 (0 válidos de 14, solo marcas (sin cantidades)); HUPA-0020 (0 válidos de 11, sin comidas); HUPA-0021 (0 válidos de 9, solo marcas (sin cantidades)); HUPA-0024 (3 válidos de 11, raciones de 10 g); HUPA-0025 (5 válidos de 15, raciones de 10 g).
