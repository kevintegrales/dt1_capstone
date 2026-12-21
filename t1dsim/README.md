# `t1dsim`: el gemelo digital

Simula la glucosa de una persona minuto a minuto según su insulina, sus comidas y su ejercicio. Usa el modelo de
Deichmann et al. (2023) y le agrega lo que faltaba para el proyecto: lápices de insulina, sensor de glucosa, ejercicio
desde la frecuencia cardíaca y ajuste a cada persona. Corresponde a la sección 5.2 del informe.

| Archivos | Qué hacen |
|---|---|
| `model.py`, `params.py`, `layout.py`, `config.py` | Ecuaciones, parámetros y opciones del modelo |
| `_numba.py` | Usa numba si está disponible; si no, Python puro (más lento) |
| `integrate.py`, `steady_state.py`, `simulator.py` | Avanzan la simulación. `Simulator` es la interfaz principal |
| `inputs.py`, `insulin_carbs.py`, `bolus_calculator.py` | Convierten bolos y comidas en entradas; insulina y carbohidratos activos |
| `sensor.py` | Sensor de glucosa con retardo y ruido |
| `exercise_hr.py`, `anaerobic.py` | Ejercicio desde la frecuencia cardíaca, y efecto de intervalos y fuerza |
| `fit.py`, `imputation.py` | Ajustan el gemelo a los datos de una persona; comidas no anotadas |
| `validation.py`, `metrics.py`, `baselines.py` | Miden el error y lo comparan con predictores simples |
| `test_world.py`, `synthetic.py`, `datasets.py` | Personas simuladas y casos de prueba |
| [`data/`](data/README.md) | Lectura de datos reales |

Explicación completa: [`docs/simulador_explicado.md`](../docs/simulador_explicado.md). Resultados:
[`validacion_simulador/`](../resultados/validacion_simulador/README.md) y
[`gemelo_datos_reales/`](../resultados/gemelo_datos_reales/README.md).
