# Guía de lectura del repositorio

Para quien llega al repositorio y quiere entender **qué hay, cómo funciona y cómo se comprobó**.
Está pensada para leerla en pareja: un recorrido en siete etapas, de lo general a lo particular. Cada etapa dice qué
leer, qué código abrir y qué correr para verlo funcionar. Los tiempos son aproximados.

> **Regla de oro.** Los documentos `resultados_*.md` y las figuras de `docs/figuras/` se **generan con scripts**: no se
> editan a mano. Si cambia el código, se vuelven a generar. Los `*_explicado.md` y los `plan_*.md` sí se escriben a mano.

---

## 0. El proyecto en cinco minutos

El proyecto (IMT2116, PUC) es un **asesor de dosificación de insulina** para personas con diabetes tipo 1 que se
inyectan con lápiz. En cada momento importante del día (una comida, antes de hacer ejercicio, al dormir) recomienda
cuánta insulina inyectar o cuántos carbohidratos comer.

El repositorio tiene tres piezas:

```
                 datos de la plataforma (CGM, comidas, bolos, ejercicio)
                                  │  t1dsim/data/ (credenciales solo por entorno)
                                  ▼
 ┌─────────────────────────────────────────────┐
 │ t1dsim: el simulador (gemelo digital)       │  Deichmann et al. (2023) +
 │  ecuaciones · integrador · sensor · FC      │  modificaciones del Informe
 │  personalización (fit) · mundo de prueba    │
 └─────────────────────────────────────────────┘
                                  │  el MPC lo usa para simular «qué pasaría si…»
                                  ▼
 ┌─────────────────────────────────────────────┐
 │ mpc: el controlador predictivo              │  eventos · escudo · calculadora ·
 │  (la estrategia principal del Informe)      │  Kalman · escenarios · selección
 └─────────────────────────────────────────────┘
                                  │  se evalúa contra calculadoras de bolo
                                  ▼
                  docs/resultados_mpc*.md  (generados por scripts/)
```

El aprendizaje reforzado (RL), la otra estrategia de la Propuesta, tiene una primera versión en `rl/` (ver [`resumen_rl.md`](../../resultados/rl/resumen_rl.md) y [`resultados_rl.md`](../../resultados/rl/resultados_rl.md)).

---

## 1. Preparar el entorno (15 min)

```bash
pip install -e ".[dev]"     # Python ≥ 3.11: numpy, scipy, pandas, numba (+ pytest, matplotlib)
pytest                      # todas las pruebas, ~1 min (la primera vez numba compila: algo más)
```

Si todas las pruebas pasan, el entorno está listo. El [README](../../README.md) tiene ejemplos cortos de uso del
simulador y del MPC.

---

## 2. Contexto: qué pidió el proyecto (45 min)

Antes del código, hay que saber qué problema se resuelve y con qué criterio se juzga.

| Leer | Qué buscar |
|---|---|
| [`proyecto/Informe_Avance_Oficial.pdf`](../../docs/proyecto/Informe_Avance_Oficial.pdf) | Secc. 5.2 y Anexo A: las modificaciones elegidas para el simulador. Secc. 5.3: el MPC. **Secc. 5.4: el criterio de éxito** (metas de TIR, TBR y TAR, y ganarle a la calculadora). |
| [`proyecto/Propuesta_modelamiento_RL_MPC.pdf`](../../docs/proyecto/Propuesta_modelamiento_RL_MPC.pdf) | Secc. 4 (eventos y acciones) y secc. 7 (MPC por escenarios). |
| Opcional: [`referencias/Deichmann2023_anotado.pdf`](../../docs/referencias/Deichmann2023_anotado.pdf) | El modelo base, con notas del equipo. Basta con la figura 1 y las ecuaciones de glucosa e insulina. |

Siglas que aparecen en todo el repositorio: **CGM** (monitor continuo de glucosa), **TIR** (tiempo en rango
70–180 mg/dL), **TBR** (tiempo bajo 70 o bajo 54), **TAR** (tiempo sobre 180), **ICR** (gramos de carbohidratos que
cubre 1 U), **CF** (mg/dL que baja 1 U), **IOB** (insulina aún activa).

---

## 3. El simulador `t1dsim` (2–3 h)

**Documento principal:** [`simulador_explicado.md`](../../docs/simulador_explicado.md) ([PDF](../../docs/simulador_explicado.pdf)).

| Orden | Sección | Para entender | Código para abrir | Pruebas |
|---|---|---|---|---|
| 1 | 0. En una página; 1. El modelo en cinco bloques | Qué estados y ecuaciones tiene el modelo | `t1dsim/model.py`, `t1dsim/params.py`, `t1dsim/layout.py` | — |
| 2 | 2. Cómo se programó | Por qué las simulaciones van «por lotes» | `t1dsim/integrate.py` | — |
| 3 | 3. Fases 0 y 1 | Cómo sabemos que reproduce el código original | `reference/` | `test_phase1_vanilla.py` |
| 4 | 4. Fase 2 (RK4) | El integrador rápido | `t1dsim/integrate.py`, `t1dsim/_numba.py` | `test_phase2_rk4.py` |
| 5 | 5–7. Fases 3–5 | Lápiz y basal, sensor CGM, ejercicio desde la frecuencia cardíaca | `t1dsim/inputs.py`, `insulin_carbs.py`, `sensor.py`, `exercise_hr.py` | `test_phase3_mdi.py`, `test_phase4_sensor.py`, `test_phase5_hr.py` |
| 6 | 9–11. Fases 7–9 | Residuo anaeróbico, la interfaz `Simulator` y el **mundo de prueba** | `t1dsim/anaerobic.py`, `simulator.py`, `test_world.py` | `test_phase7_9.py` |
| 7 | 12. Cómo usarlo | Ejemplos de uso | — | — |

Para verlo funcionar: `python scripts/gemelo/make_figures.py` regenera las figuras del documento, y
`python scripts/gemelo/timing.py` mide los tiempos.

El **mundo de prueba** (secc. 11) es clave para todo lo que viene: es una versión del simulador con efectos que
el MPC no conoce (glucagón, sensibilidad que cambia en el día, otro sensor). Se usa solo para evaluar.

Para profundizar, el plan con las decisiones de diseño es [`plan_implementacion_simulador.md`](../planes_y_bitacoras/plan_implementacion_simulador.md)
(secc. 0, 3 y 7). Se puede dejar para después.

---

## 4. Personalización y datos reales (1–1,5 h)

Cómo se ajusta el modelo a una persona y qué tan bien predice con datos reales.

| Orden | Leer | Para entender | Código |
|---|---|---|---|
| 1 | `simulador_explicado.md`, secc. 8 (Fase 6), Hallazgos 1 a 3 | Ajustar $p_1$, $p_3$ y $G_b$ con días de CGM; por qué 3 días juntos | `t1dsim/fit.py`, `t1dsim/validation.py` |
| 2 | `simulador_explicado.md`, **Hallazgo 4 (D11)** | Por qué la predicción del día siguiente fallaba y cómo se corrigió | `t1dsim/fit.py` (`fit_days`), `t1dsim/baselines.py` |
| 3 | [`resultados_plataforma.md`](../../resultados/gemelo_datos_reales/resultados_plataforma.md) y [`..._ventana2.md`](../../resultados/gemelo_datos_reales/resultados_plataforma_ventana2.md) | Los números con HUPA-0027 (generados) | `scripts/gemelo/platform_validation.py` |
| 4 | `simulador_explicado.md`, **Hallazgo 5 (P001)** | Un segundo paciente real: por qué un día no alcanza y por qué conviene una $p_3$ de 7 días para dosificar | `t1dsim/fit.py` (`fit_days`) |
| 5 | — | Cómo llegan los datos de la plataforma (días locales, intervalo del sensor por día, día válido) | `t1dsim/data/schema.py` (`DayData`), `t1dsim/data/platform.py` |

Pruebas: `test_phase6_fit.py`, `test_baselines.py`, `test_platform_adapter.py` (con un servidor falso).

> **Datos y credenciales.** `scripts/gemelo/platform_validation.py` necesita credenciales que se pasan **solo por variables
> de entorno** (README). Los datos descargados quedan en `datos_locales/`, que git ignora. En el repositorio hay solo
> resultados agregados, salvo las figuras de [`pronostico_P001_octubre2026.md`](pronostico_P001_octubre2026.md), que el
> equipo decidió incluir.

---

## 5. El MPC `mpc` (2–3 h)

**Documento principal:** [`mpc_explicado.md`](../../docs/mpc_explicado.md) ([PDF](../../docs/mpc_explicado.pdf)), secciones 0 a 8. El
[`plan_mpc.md`](../planes_y_bitacoras/plan_mpc.md) es la referencia técnica: cada pieza en detalle y la tabla de decisiones (M1, M2…).

Conviene leer el código en el mismo orden en que el MPC toma una decisión:

| Orden | Archivo | Qué hace | Sección de `mpc_explicado.md` |
|---|---|---|---|
| 1 | `mpc/config.py` | Todos los números con nombre (escudo, escenarios, filtro, restricción) | — |
| 2 | `mpc/events.py`, `mpc/actions.py` | Cuándo decide y qué puede recomendar | 2 |
| 3 | `mpc/record.py` | Lo que el asesor sabe de la persona (IOB, comidas, CGM) | 2 |
| 4 | `mpc/shield.py` | Reglas duras que descartan acciones | 3 |
| 5 | `mpc/calculator.py`, `mpc/calibration.py` | La calculadora de bolo (línea base y política base) | 4 |
| 6 | `mpc/estimation.py`, `mpc/forecast.py`, `mpc/tuning.py` | El filtro de Kalman (UKF) y su ajuste a cada paciente | 5 |
| 7 | `mpc/scenarios.py` | Qué puede salir distinto (escenarios) | 6 |
| 8 | `mpc/rollout.py` | Simular cada acción en cada escenario | 7 |
| 9 | `mpc/controller.py` | Elegir y certificar (Clopper–Pearson o tiempo bajo 70) y explicar | 8 |
| 10 | `mpc/strategies.py` | MPC y calculadora con la misma interfaz | 9 |

Para ver una decisión: `python scripts/control_mpc/mpc_decision_figure.py` (genera `figuras/mpc_decision.png`).

Pruebas: `test_mpc_core.py` (acciones, calculadora, escudo, rollout), `test_mpc_estimation.py` (UKF), `test_mpc_tuning.py` (ajuste del UKF),
`test_mpc_controller.py` (decisiones y un día completo).

---

## 6. Cómo se evaluó el MPC y qué resultó (1–1,5 h)

Hay dos evaluaciones. Conviene leerlas en este orden: la segunda corrige lo optimista de la primera.

| Orden | Leer | Qué es | Código |
|---|---|---|---|
| 1 | `mpc_explicado.md`, secc. 9 | **Lazo cerrado en el mundo de prueba.** El paciente «real» se genera alrededor del gemelo; la calculadora está calibrada en el gemelo. Compara variantes del MPC (ε, pre-bolo, restricción en TBR). | `mpc/closed_loop.py`, `mpc/virtual_patients.py`, `scripts/control_mpc/mpc_evaluation.py` |
| 2 | [`resultados_mpc.md`](../../resultados/diseno_mpc/resultados_mpc.md) | Los números de esa evaluación (generado) | — |
| 3 | `mpc_explicado.md`, secc. 10 | **Validación «como en la práctica».** Personas fijas con historial; el gemelo se ajusta solo con ese historial; calculadoras de uso común (reglas del 500/1800) y titulada; frontera TIR–TBR. | `mpc/practice.py`, `archivo/scripts/mpc_validacion_practica.py` |
| 4 | [`resultados_mpc_practica.md`](../experimentos_intermedios/resultados_mpc_practica.md) | Sus números (generado) | — |
| 5 | [`resultados_mpc_practica_uva.md`](../experimentos_intermedios/resultados_mpc_practica_uva.md) | Lo mismo con personas de **otro modelo** (UVA/Padova): el MPC planifica con un modelo distinto del que lo evalúa | `mpc/uva_padova.py` |
| 5b | [`simuladores_externos.md`](../../docs/simuladores_externos.md) | Un tercer modelo, **con ejercicio**: el Hovorka extendido de py-mgipsim, en el corredor común (`--mundo mgipsim`) | `mpc/mgipsim.py`, `mpc/bench.py` |
| 6 | `mpc_explicado.md`, secc. 11 y 12 | Decisiones y limitaciones | — |
| 7 | [`plan_mejoras_mpc.md`](../planes_y_bitacoras/plan_mejoras_mpc.md) | Qué falta para ganarle a las calculadoras con una carga parecida, y cómo probarlo | — |

Pruebas: `test_mpc_practice.py` (personas fijas, registro, calculadora de reglas, ajuste del gemelo, modelo
UVA/Padova contra simglucose).

---

## 7. Las pruebas y los scripts, de un vistazo

**Pruebas** (`tests/`; `pytest` corre todas, `pytest tests/test_mpc_core.py -q` una sola):

| Archivo | Verifica |
|---|---|
| `test_phase1_vanilla.py` | El modelo reproduce al código original de los autores |
| `test_phase2_rk4.py` | El integrador rápido, el avance por tramos y la clonación |
| `test_phase3_mdi.py` | Bolos con lápiz, basal, IOB y COB |
| `test_phase4_sensor.py` | Sensor CGM: retardo, ruido y muestreo |
| `test_phase5_hr.py` | Ejercicio desde la frecuencia cardíaca |
| `test_phase6_fit.py` | Personalización y validación por tipo de sesión |
| `test_phase7_9.py` | Residuo anaeróbico, interfaz `Simulator` y mundo de prueba |
| `test_baselines.py` | Predictores de referencia sin modelo |
| `test_platform_adapter.py` | Adaptador de la plataforma (servidor falso, sin datos reales) |
| `test_mpc_core.py` | Acciones, calculadora, escudo, Clopper–Pearson, rollout |
| `test_mpc_estimation.py` | Reconstrucción y filtro de Kalman |
| `test_mpc_controller.py` | Decisiones del MPC, pre-bolo, restricción en TBR, un día completo |
| `test_mpc_practice.py` | Validación «como en la práctica» y persona UVA/Padova |
| `test_mgipsim.py` | Persona de py-mgipsim (copia verificada contra el original) y su mundo en el corredor |

**Scripts** (`scripts/`):

| Script | Escribe | Tiempo aprox. | Requiere |
|---|---|---|---|
| `make_figures.py` | figuras de `simulador_explicado.md` | minutos | — |
| `validation_report.py` | `resultados_validacion.md` | minutos | — |
| `timing.py` | tiempos en pantalla | segundos | — |
| `platform_validation.py` | `resultados_plataforma*.md` | ~25 min | credenciales y red |
| `mpc_decision_figure.py` | `figuras/mpc_decision.png` | segundos | — |
| `mpc_evaluation.py` | `resultados_mpc.md` | ~1 h (4 núcleos) | — |
| `mpc_validacion_practica.py` | `resultados_mpc_practica.md`; con `--uva`, `..._uva.md` | ~1 h cada una (4 núcleos) | — |
| `build_pdf.sh` | los PDF de los documentos explicativos | segundos | pandoc y Chromium |

Los scripts largos tienen modos rápidos (`--pacientes 1 --dias 1`, `--rapido`) para probar antes de la corrida completa.

---

## 8. Mapa del código

```
t1dsim/
  params.py, layout.py      parámetros y orden de estados/entradas
  model.py                  ecuaciones (vanilla + modificaciones)
  integrate.py, _numba.py   integradores (RK4 por lotes, referencia)
  inputs.py                 comidas, bolos, basal, ejercicio → entradas por minuto
  insulin_carbs.py          IOB y COB con la cinética del modelo
  sensor.py                 CGM (retardo, ruido, muestreo)
  exercise_hr.py            frecuencia cardíaca → intensidad
  anaerobic.py              residuo anaeróbico (intervalos y fuerza)
  simulator.py              Simulator: la interfaz que usan el MPC y el RL
  test_world.py             mundo de prueba (solo para evaluar)
  fit.py, validation.py     personalización y validación
  baselines.py              predictores sin modelo
  data/                     formato común (DayData) y adaptador de la plataforma
mpc/
  config.py                 números con nombre
  events.py, actions.py     eventos y acciones
  record.py, shield.py      registro del paciente y escudo de seguridad
  calculator.py, calibration.py   calculadora de bolo
  estimation.py, forecast.py      filtro de Kalman
  scenarios.py, rollout.py, controller.py   escenarios, simulación y selección
  strategies.py             MPC y calculadora intercambiables
  closed_loop.py            un día en lazo cerrado
  virtual_patients.py       cohorte de evaluación
  practice.py               validación «como en la práctica»
  uva_padova.py, data/      persona del modelo UVA/Padova (simglucose, MIT)
  mgipsim.py, data/         persona del Hovorka extendido de py-mgipsim (GPL-3.0), con ejercicio por FC
  bench.py                  corredor común: cualquier estrategia en cualquier mundo
scripts/                    reportes, figuras y PDF
tests/                      pruebas automáticas
reference/                  código y datos públicos del artículo
docs/                       documentación (esta guía, explicativos, planes, resultados)
```

---

## 9. Reglas del repositorio

- **Credenciales:** nunca en el repositorio; solo por variables de entorno.
- **Datos de participantes:** nunca en el repositorio. Solo resultados agregados de pacientes autorizados (hoy, HUPA-0027 de HUPA-UCM, CC BY 4.0).
- **Generados:** `resultados_*.md` y `figuras/` se regeneran con su script; los PDF con `bash scripts/pdf/build_pdf.sh`.
- **Decisiones:** cada decisión de diseño tiene un identificador (D1… en el simulador, M1… en el MPC) y su motivo en el plan correspondiente. Si algo parece arbitrario, búscalo ahí.
