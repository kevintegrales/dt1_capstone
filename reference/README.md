# Referencia: código, datos y salidas de Deichmann et al. (2023)

Esta carpeta guarda la «respuesta correcta» contra la que se compara nuestra reimplementación del simulador (pruebas V2–V4 del [plan](../archivo/planes_y_bitacoras/plan_implementacion_simulador.md)). Corresponde a las decisiones **D1** (ejecutar el código original) y **D2** (incluir sus datos públicos).

## Qué hay

| Carpeta | Contenido | Origen y licencia |
|---|---|---|
| `deichmann2023/functions/` | Código del modelo, **sin modificar**: `PAmodel.py`, `compute_Ra.py`, `compute_ub.py` y `bolus_calc.py` | Repositorio oficial <https://gitlab.com/csb.ethz/t1d-exercise-model>, commit `6bc0a4f` (8 mar 2023). Licencia BSD-3-Clause (`deichmann2023/LICENSE`) |
| `deichmann2023/parameters/` | Todos los conjuntos de parámetros: paciente estándar, T1D V1–V3, sanos, insulina, validación, 261 conjuntos para intervalos de predicción, 5 niños y sus comidas | Mismo repositorio, BSD-3-Clause |
| `deichmann2023/data/` | Estudios de calibración y validación: entradas (`input_*`), mediciones (`data_*`) e información (`info_*`) | Mismo repositorio. Datos digitalizados por los autores desde estudios publicados (referencias en `README_original.md`) |
| `deichmann2023/data_patients/` | Datos de 5 niños con DT1, 2 días cada uno: CGM, insulina, comidas y acelerómetro | Mismo repositorio. Licencia **CC BY-NC 4.0**: uso no comercial con atribución a Bachmann et al. (2016) y Deichmann et al. (2023) |
| `deichmann2023/results_validation/` | `BGpred_*.csv`: 261 trayectorias de glucosa por estudio de validación (intervalos de predicción), calculadas por los autores | Mismo repositorio, carpeta `suppl/results_validation` |
| `outputs/` | Salidas del código original generadas por `make_reference.py` | Generadas por nosotros (ver abajo) |
| `mgipsim/verificar_port.py` | Compara la copia del Hovorka extendido de py-mgipsim (`mpc/mgipsim.py`) con el código original (se clona aparte; ver [`docs/simuladores_externos.md`](../docs/simuladores_externos.md)) | <https://github.com/illinoistech-itm/py-mgipsim>, commit `b985f8c`. Licencia GPL-3.0 (`mpc/data/mgipsim/LICENSE`) |

Estos datos son públicos y no son de participantes de nuestra plataforma. Los datos de participantes **nunca** se guardan en el repositorio (Informe de Avance, secc. 3.4).

## Las salidas (`outputs/`)

Cada CSV tiene una fila por minuto. Columnas:

- `t`: minuto.
- Entradas que usó el código: `u` y `ub` en μU/min; `AC` en counts/min; `meal` en mg (en el minuto en que se come); `Ins` en μU/mL solo en Maran e Iscoe.
- Los 14 estados del modelo, en el orden del código original: `x1, x2, I, X, Q1, Q2, Y, Z, rGU, rGP, tPA, PAint, rdepl, th`.
- `G`: glucosa en mg/dL.

| Carpeta | Qué es | Para qué prueba |
|---|---|---|
| `fig4/` | Las 15 simulaciones de día completo de la Fig. 4. El día parte a las 6:00 ($t=0$) con comidas a las 7:00, 13:00 y 19:00. Hay reposo y ejercicio a las 10:00 o 16:00, al 30, 60 o 90 % VO₂máx, durante 30, 60 o 180 min. La columna `u` incluye los bolos que calculó la calculadora de bolo del código original | V3 |
| `patients/` | Replay de 24 h de cada niño con sus parámetros personalizados (Fig. 5 y Tabla 1) | V4 |
| `validation/` | Trayectoria ajustada de cada uno de los 13 estudios de validación (líneas continuas de la Fig. 3 y de la Fig. F del material suplementario) | V2, junto con `BGpred_*.csv` |
| `metadata.json` | Escenarios, bolos calculados, versiones de Python y librerías, y los resultados de los controles de abajo | — |

## Controles que se hicieron al generarlas

1. **El código original sigue dando lo mismo con las librerías de hoy.** Se recalcularon los primeros 10 conjuntos de parámetros de cada estudio de validación (Python 3.13, numpy 2.5, scipy 1.18 y pandas 3.1) y se compararon con los `BGpred_*.csv` que guardaron los autores (su repositorio declara Python 3.7 y scipy 1.5). La mayor diferencia fue de $1.4\cdot10^{-6}$ mg/dL. El entorno no introduce diferencias.
2. **El replay reproduce la Tabla 1 del artículo** (RMSD y MARD sobre las 24 h completas):
   - 9 de los 10 días coinciden con la tabla, con diferencias de 0.2 puntos de MARD o menos.
   - En el niño #5, día 2, el replay da RMSD 42.0 mg/dL y MARD 15.7 %; la tabla dice 43.1 y 15.9.
   - Probamos usar la intensidad constante del script de la Fig. 6 y la glucosa inicial del archivo `info`. Ninguna de las dos explica la diferencia, que es pequeña (~2.5 %).
   - Nuestras pruebas comparan contra la salida del código, no contra la tabla.

## Cómo regenerar

Se necesitan numpy, scipy y pandas. Desde la raíz del repositorio:

```bash
python reference/make_reference.py
```

Tarda unos 15 segundos. Sobrescribe `outputs/` (solo cambia la fecha en `metadata.json`).
