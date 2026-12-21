# Experimento oráculo (sección 6.4 del informe)

**Qué se hizo.** Se le dio al MPC (la versión `MPC final`, el «MPC v3» del informe) información que en la vida real no tendría, como el estado exacto de la persona o lo
que va a pasar, para saber cuánto podría mejorar y qué lo limita.

| Archivo | Contenido |
|---|---|
| [`oraculo_resumen.pdf`](oraculo_resumen.pdf) | **Leer primero**: idea y resultados principales |
| [`resultados_oraculo_expansion.md`](resultados_oraculo_expansion.md) | Todas las tablas (**Tabla 5**) |
| `figuras/oraculo_fronteras.png` | **Figura 7**: equilibrio entre TIR e hipoglicemia |
| [`informe_oraculo_expansion.pdf`](informe_oraculo_expansion.pdf) | Informe detallado |
| `runs.csv`, `resumen.json`, `calibracion.json` | Días simulados y datos de las tablas |

Se genera con `scripts/control_mpc/oraculo_expansion.py` y `oraculo_expansion_reporte.py`.
