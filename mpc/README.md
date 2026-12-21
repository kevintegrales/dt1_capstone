# `mpc`: el controlador predictivo

En cada evento del día, el MPC estima el estado de la persona, propone dosis y colaciones seguras, simula cada una en
muchos futuros posibles con el gemelo y recomienda la mejor. Es la estrategia principal del proyecto (sección 5.3 del
informe).

| Paso | Archivos |
|---|---|
| Qué se sabe de la persona | `record.py`, `estimation.py` (filtro de Kalman), `tuning.py`, `meal_pattern.py` |
| Cuándo decidir y qué opciones hay | `events.py`, `actions.py` |
| Descartar lo inseguro | `shield.py` |
| Simular futuros y elegir | `scenarios.py`, `rollout.py`, `controller.py` |
| Configuraciones con nombre | `config.py`, `presets.py` |
| Calculadora de bolo de comparación | `calculator.py`, `calibration.py`, `strategies.py` |
| Simular días completos y resumir | `closed_loop.py`, `bench.py`, `practice.py` |
| Personas simuladas | `virtual_patients.py`, `poblacion.py`, `uva_padova.py`, `mgipsim.py` |
| Comparar con datos reales | `forecast.py`, `replay_real.py` |

`data/` guarda los pacientes virtuales publicados de UVA/Padova y mGIPsim, con sus licencias.

**Versiones.** En `presets.py`, `MPC noche` es el «MPC» del informe y `MPC final` es el «MPC v3».

Explicación completa: [`docs/mpc_explicado.md`](../docs/mpc_explicado.md). Resultados:
[`prueba_final/`](../resultados/prueba_final/README.md).
