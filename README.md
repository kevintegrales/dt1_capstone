# dt1_capstone

Asistente digital para la dosificación de insulina en personas con diabetes tipo 1 (IMT2116, PUC, 2° semestre 2026).

> **¿Recién llegas?** Empieza por la [guía de lectura](archivo/documentos_previos/guia_de_lectura.md): qué leer, en qué orden y qué correr.

Este repositorio contiene:

- el **simulador glucosa-insulina con ejercicio** (`t1dsim`), basado en el modelo de Deichmann et al. (2023) con las modificaciones elegidas en el Informe de Avance. Es el gemelo digital del proyecto;
- el **MPC** (`mpc`), la estrategia principal del Informe: en cada evento estima el estado del paciente con un filtro de Kalman, simula las acciones seguras en escenarios inciertos y recomienda la que deja menos tiempo sobre 180 mg/dL con la hipoglicemia acotada.

## Empezar

```bash
pip install -e ".[dev]"   # Python ≥ 3.11: numpy, scipy, pandas, numba (+ pytest, matplotlib)
pytest                    # 201 pruebas, ~1 min
```

## Datos de la plataforma (servidor MCP)

El adaptador `t1dsim/data/platform.py` lee los pacientes autorizados para IA desde el servidor MCP del equipo. Las credenciales **nunca** se guardan en el repositorio: se pasan por el entorno.

```bash
export DM1LAB_MCP_CONFIG=/ruta/al/archivo_del_equipo.txt   # el archivo con el comando «claude mcp add …»
# o bien: DM1LAB_MCP_TOKEN, DM1LAB_CF_ID y DM1LAB_CF_SECRET
python scripts/gemelo/platform_validation.py --codigo HUPA-0027   # escribe resultados/gemelo_datos_reales/resultados_plataforma.md
python scripts/gemelo/tune_estimator.py --codigo P001 --desde 2026-07-01 --hasta 2026-10-10 --out reporte.md
                                                           # ajusta el filtro de Kalman del MPC al paciente
```

Hoy hay dos pacientes autorizados: HUPA-0027 (conjunto público HUPA-UCM) y P001 (paciente real de la plataforma). El intervalo del sensor se infiere día por día (5 o 15 min). Los datos descargados quedan en `datos_locales/`, una caché local que git ignora.

## El MPC

```python
from mpc import MPCConfig, MPCStrategy, Event
from mpc.virtual_patients import hupa_0027
from mpc.calibration import calibrate_calculator

p = hupa_0027()
p = p.with_calc(calibrate_calculator(p)[0])   # calculadora calibrada (línea base y política base)
mpc = MPCStrategy(p)
mpc.start(tod0=720.0, G0=140.0)               # 12:00
mpc.observe(0, 140.0)                         # cada lectura de CGM
mpc.announce_meal(0, 45.0)
decision = mpc.decide(Event("meal", 0, meal_grams=45.0))
print(decision.text)                          # recomendación, trayectoria prevista y riesgo

# variante que restringe el tiempo esperado bajo 70 (≤ 4 %) en vez de la probabilidad de un evento
mpc_tbr = MPCStrategy(p, cfg=MPCConfig(constraint="tbr"))

# ajuste actual (M29–M30): presupuesto diario de TBR y de rescates, alarma menos sensible y stock
from dataclasses import replace
from mpc import CURRENT_CALC, CURRENT_MPC, CURRENT_SAFETY
pa = p.with_calc(replace(p.calc, **CURRENT_CALC))   # regla de los 15 inteligente
mpc_actual = MPCStrategy(pa, cfg=CURRENT_MPC, safety=CURRENT_SAFETY)
```

```bash
python scripts/control_mpc/mpc_evaluation.py          # MPC contra la calculadora en lazo cerrado → resultados/diseno_mpc/resultados_mpc.md
python scripts/gemelo/tune_estimator.py --codigo … --desde … --hasta …   # filtro de Kalman ajustado a un paciente (M34)
python archivo/scripts/mpc_validacion_practica.py # «como en la práctica»: gemelo ajustado con un historial → archivo/experimentos_intermedios/resultados_mpc_practica.md
python archivo/scripts/mpc_validacion_practica.py --uva   # lo mismo con personas del modelo UVA/Padova
python scripts/control_mpc/uva_gemelo.py --personas 5   # gemelo y MPC frente a personas UVA/Padova → resultados/diseno_mpc/resultados_uva_gemelo.md
python scripts/control_mpc/bench.py --experimento mgipsim --mundo mgipsim   # gemelo y MPC frente a personas de py-mgipsim (con ejercicio)
python scripts/control_mpc/mpc_experiments.py         # oráculo, stock, rescates y búsqueda de variantes → resultados/diseno_mpc/resultados_experimentos_mpc.md
python scripts/control_mpc/mpc_decision_figure.py     # figura de una decisión
```

## Documentación

| Documento | Para qué |
|---|---|
| [`archivo/documentos_previos/guia_de_lectura.md`](archivo/documentos_previos/guia_de_lectura.md) | **Por dónde empezar**: orden de lectura, código y pruebas |
| [`docs/simulador_explicado.md`](docs/simulador_explicado.md) | **Qué se hizo y cómo funciona**, fase por fase, con figuras |
| [`docs/mpc_explicado.md`](docs/mpc_explicado.md) | **El MPC**: cómo decide, cómo se validó y qué resultó |
| [`resultados/diseno_mpc/resultados_mpc.md`](resultados/diseno_mpc/resultados_mpc.md) | MPC contra la calculadora en lazo cerrado (generado por `scripts/control_mpc/mpc_evaluation.py`) |
| [`archivo/experimentos_intermedios/resultados_mpc_practica.md`](archivo/experimentos_intermedios/resultados_mpc_practica.md) | MPC «como en la práctica»: gemelo ajustado con un historial, contra calculadoras de uso común (generado por `archivo/scripts/mpc_validacion_practica.py`; con `--uva`, [`..._uva.md`](archivo/experimentos_intermedios/resultados_mpc_practica_uva.md)) |
| [`archivo/planes_y_bitacoras/plan_mpc.md`](archivo/planes_y_bitacoras/plan_mpc.md) | Plan del MPC y sus decisiones (M1–M31 y M34) |
| [`archivo/documentos_previos/informe_experimentos_mpc.pdf`](archivo/documentos_previos/informe_experimentos_mpc.pdf) | **Ajuste actual del MPC** (experimentos M29–M30): oráculo, stock, rescates, la configuración elegida y cómo anda frente a la calculadora |
| [`archivo/documentos_previos/informe_mpc_final.pdf`](archivo/documentos_previos/informe_mpc_final.pdf) | **El MPC hoy** (M33): resultados unificados en los dos mundos, qué mira y qué tolera cada versión, y la mejor para la P3 |
| [`archivo/documentos_previos/informe_uva_gemelo.pdf`](archivo/documentos_previos/informe_uva_gemelo.pdf) | **El gemelo y el MPC frente a personas UVA/Padova** (M31): qué tan bien imita el gemelo a otro modelo y cómo le va al ajuste actual contra las reglas 500/1800 y 500/1500 |
| [`resultados/diseno_mpc/resultados_experimentos_mpc.md`](resultados/diseno_mpc/resultados_experimentos_mpc.md) | Gemelo oráculo, stock de inyecciones e ingestas, y búsqueda de variantes del MPC (generado por `scripts/control_mpc/mpc_experiments.py`) |
| [`resultados/validacion_simulador/resultados_validacion.md`](resultados/validacion_simulador/resultados_validacion.md) | Todos los números de validación (generado por `scripts/gemelo/validation_report.py`) |
| [`resultados/gemelo_datos_reales/resultados_plataforma.md`](resultados/gemelo_datos_reales/resultados_plataforma.md) | Validación con datos reales de la plataforma (HUPA-0027; generado por `scripts/gemelo/platform_validation.py`) |
| [`docs/pronostico_P001_octubre2026.md`](docs/pronostico_P001_octubre2026.md) | Pronóstico a 30–240 min de P001 (8 al 10 de octubre de 2026) con el filtro de Kalman ajustado al paciente |
| [`archivo/planes_y_bitacoras/plan_implementacion_simulador.md`](archivo/planes_y_bitacoras/plan_implementacion_simulador.md) | Plan, correcciones a la guía hecha con IA y decisiones |
| [`docs/README.md`](docs/README.md) | Índice de los documentos del proyecto (artículo, propuesta, informe) |
| [`docs/simuladores_externos.md`](docs/simuladores_externos.md) | **Otros simuladores** como persona «real»: UVA/Padova y mGIPsim (py-mgipsim, con ejercicio), cómo se verificaron, sus supuestos y cómo agregar otro |
| [`docs/compatibilidad_mpc_mgipsim.pdf`](docs/compatibilidad_mpc_mgipsim.pdf) | **Por qué el MPC falla con personas de py-mgipsim** (2 páginas): el gemelo no logra imitarlas, por qué y qué se puede hacer |
| [`reference/README.md`](reference/README.md) | Código y datos públicos del artículo, y sus salidas de referencia |

## Estructura

```
t1dsim/       paquete del simulador (ecuaciones, integradores, Simulator, sensor, FC, personalización...)
mpc/          el MPC (eventos, escudo, calculadora, UKF, escenarios, rollout, controlador, lazo cerrado,
              validación «como en la práctica» y personas de otros modelos: UVA/Padova y mGIPsim)
tests/        pruebas automáticas por fase
scripts/      figuras, reporte de validación y tiempos
reference/    código original de Deichmann et al., sus datos públicos y salidas de referencia
docs/         documentación y figuras
```

Ningún dato de participantes se guarda en este repositorio (Informe de Avance, secc. 3.4), con una excepción decidida por el equipo: las figuras de `docs/pronostico_P001_octubre2026.md` muestran el CGM, las comidas y los bolos de P001 del 8 al 10 de octubre de 2026. El resto son resultados agregados.

## Experimentos de lazo cerrado (corredor común)

`scripts/control_mpc/bench.py` simula cualquier estrategia de `mpc/presets.py` en cualquier mundo (`deichmann`, `cohorte`, `uva` o `mgipsim`; ver [`docs/simuladores_externos.md`](docs/simuladores_externos.md)) con las mismas reglas: mismos días para todas, días de ajuste y de evaluación separados, y cada estrategia comparada contra la **mejor calculadora** de ese mundo.

```bash
python scripts/control_mpc/bench.py --experimento base --mundo deichmann --estrategias "calculadoras;MPC mejor" --dias 2
python scripts/control_mpc/bench.py --experimento base --reporte
```

Cada día simulado es una fila de `resultados/<experimento>/runs.csv`. Si una corrida se corta, el mismo comando sigue donde quedó; por eso una corrida se puede partir entre la nube y un computador local (basta subir el CSV). `archivo/experimentos_intermedios/base/` tiene las 300 + 150 jornadas de evaluación ya simuladas por los scripts anteriores, que el corredor reproduce día por día (`tests/test_bench.py`).
