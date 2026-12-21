# Asistente digital para la dosificación de insulina en diabetes tipo 1

Repositorio del capstone IMT2116 (PUC, segundo semestre de 2026). Acompaña al **Informe Final**: aquí están el código,
los resultados y las figuras que el informe cita.

El asistente combina dos piezas:

- un **gemelo digital** de la persona, que simula cómo cambia su glucosa con la insulina, la comida y el ejercicio;
- un **controlador predictivo (MPC)**, que en cada comida, alarma, sesión de ejercicio u hora de dormir prueba en el
  gemelo muchas opciones y recomienda la dosis o la colación más conveniente dentro de las seguras.

> **No es un producto médico.** El asistente se evaluó en personas **simuladas**. Los datos reales se usaron solo para
> comprobar qué tan bien predice el gemelo. Ninguna persona recibió una dosis recomendada por este código.

## Mapa de carpetas

Cada carpeta tiene su propio `README.md` con qué se hizo y para qué sirve.

| Carpeta | Qué hay | ¿Para quién? |
|---|---|---|
| [`resultados/`](resultados/README.md) | Tablas y figuras de cada experimento citado en el informe | **Empezar aquí** para revisar el informe |
| [`informe/`](informe/README.md) | Diagramas y formulación matemática del informe | Lectura |
| [`docs/`](docs/README.md) | Explicaciones paso a paso, artículo base y documentos del proyecto | Lectura |
| [`pruebas_finales/`](pruebas_finales/README.md) | Metas, población y código de la prueba principal (900 personas simuladas) | Lectura y código |
| [`t1dsim/`](t1dsim/README.md) | Gemelo digital y lectura de datos reales | Código |
| [`mpc/`](mpc/README.md) | Controlador predictivo y simuladores externos | Código |
| [`rl/`](rl/README.md) y [`modelos_rl/`](modelos_rl/README.md) | Alternativa con aprendizaje reforzado y sus modelos entrenados | Código |
| [`scripts/`](scripts/README.md) | Programas que generan cada resultado y figura | Código |
| [`tests/`](tests/README.md) | Pruebas automáticas | Código |
| [`reference/`](reference/README.md) | Código y datos públicos del artículo base, para comparar | Código |
| [`plataforma/`](plataforma/README.md) | Espacio reservado para la plataforma de captura de datos, que aún vive en otro repositorio | Integración |
| [`archivo/`](archivo/README.md) | Material de trabajo: planes, pilotos, borradores y presentaciones. **No es parte del resultado final** | Consulta |

## Del informe al repositorio

| Sección del informe | Dónde está | Con qué se genera |
|---|---|---|
| 3.2 Plataforma de captura (Fig. 1, Tabla 1) | No está aquí; ver [`plataforma/`](plataforma/README.md). La lectura de sus datos está en [`t1dsim/data/`](t1dsim/data/README.md) | — |
| 4. Exploración de los datos (Figs. 2 y 3) | [`resultados/exploracion_datos/`](resultados/exploracion_datos/README.md) | `scripts/datos/eda_supuestos.py` |
| 5.1 Estrategia de solución (Fig. 4) | [`informe/figuras/`](informe/README.md) | — |
| 5.2 Gemelo digital y personalización | [`t1dsim/`](t1dsim/README.md), [`resultados/validacion_simulador/`](resultados/validacion_simulador/README.md), [`resultados/sensibilidad_gemelo/`](resultados/sensibilidad_gemelo/README.md) | `scripts/gemelo/` |
| 5.3 MPC y alternativa con aprendizaje | [`mpc/`](mpc/README.md), [`rl/`](rl/README.md), [`resultados/diseno_mpc/`](resultados/diseno_mpc/README.md) | `scripts/control_mpc/`, `scripts/control_rl/` |
| 5.4 Validación y evaluación | [`pruebas_finales/METAS.md`](pruebas_finales/METAS.md), [`pruebas_finales/POBLACION.md`](pruebas_finales/POBLACION.md) | — |
| 6.1 Gemelo con datos reales | [`resultados/gemelo_datos_reales/`](resultados/gemelo_datos_reales/README.md) | `scripts/gemelo/` |
| 6.2 Evaluación principal (Tabla 4, Fig. 5) | [`resultados/prueba_final/`](resultados/prueba_final/README.md) | `pruebas_finales/resultados_pruebas_finales.py` |
| 6.3 Ejercicio (Fig. 6) | [`resultados/ejercicio/`](resultados/ejercicio/README.md) | `scripts/control_mpc/ejercicio_resumen_figuras.py` |
| 6.4 Oráculo (Tabla 5, Fig. 7) | [`resultados/oraculo/`](resultados/oraculo/README.md) | `scripts/control_mpc/oraculo_expansion_reporte.py` |
| 6.4 Aprendizaje reforzado | [`resultados/rl/`](resultados/rl/README.md) | `scripts/control_rl/rl_reporte.py` |
| 6.5 Objetivos | [`objetivo_especifico.md`](resultados/prueba_final/todo/objetivo_especifico.md) | `pruebas_finales/objetivo_especifico.py` |
| 7. Presentaciones intermedias | [`archivo/presentaciones/`](archivo/presentaciones/README.md) | — |
| Anexo A (Fig. A.1) | [`informe/`](informe/README.md) | — |
| Anexo B | [`docs/rl_explicado.md`](docs/rl_explicado.md) | — |

**Nombres que cambian.** Lo que el informe llama **«MPC»** en el código y las tablas es `MPC noche`; lo que llama
**«MPC v3»** es `MPC final`. La «★ realista» es la calculadora de bolo contra la que se compara.

## Instalar y probar

Requiere Python 3.11 o más nuevo.

```bash
pip install -e ".[dev]"
```

```bash
pytest
```

Las pruebas toman cerca de un minuto. Las del aprendizaje reforzado necesitan, además, `pip install -e ".[rl]"`.

Así se le pide una recomendación a la versión entregada, para una comida de una persona **simulada**:

```python
from dataclasses import replace
from mpc import MPCConfig, MPCStrategy, Event
from mpc.calibration import calibrate_calculator
from mpc.presets import get_preset
from mpc.virtual_patients import hupa_0027

p = hupa_0027()                               # persona simulada
p = p.with_calc(calibrate_calculator(p)[0])   # su calculadora de bolo
v = get_preset("MPC noche")                   # el «MPC» del informe
cfg = MPCConfig(**{**v.cfg, "rescue_limit_night": 0.05})   # el valor elegido en la prueba final
p = p.with_calc(replace(p.calc, **v.calc_over))

mpc = MPCStrategy(p, cfg=cfg, safety=v.safety)
mpc.start(tod0=720.0, G0=140.0)               # 12:00, glucosa de 140 mg/dL
mpc.observe(0, 140.0)                         # lectura del sensor
mpc.announce_meal(0, 45.0)                    # comida de 45 g
print(mpc.decide(Event("meal", 0, meal_grams=45.0)).text)
```

Imprime la recomendación, la glucosa que prevé y el riesgo de hipoglicemia que calcula. Sin `cfg` ni `safety`, la
estrategia usa la configuración de la Propuesta, que es más prudente y no es la que se evaluó.

## Datos y privacidad

- Aquí hay solo datos simulados, datos públicos y **resultados agregados** de personas reales. Los registros de
  personas se descargan a `datos_locales/`, una carpeta que git ignora.
- Las credenciales de la plataforma se pasan por variables de entorno y nunca se guardan en el repositorio.
- Algunos componentes de terceros tienen licencia propia: el modelo de Deichmann (BSD-3; los datos de los niños,
  CC BY-NC 4.0), simglucose (MIT), py-mgipsim (GPL-3.0) y los datos HUPA-UCM (CC BY 4.0). Detalle en
  [`reference/README.md`](reference/README.md) y [`docs/simuladores_externos.md`](docs/simuladores_externos.md).
