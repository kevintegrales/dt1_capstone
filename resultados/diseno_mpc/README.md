# Diseño del MPC (sección 5.3 del informe)

**Qué se hizo.** Se probaron distintas versiones del MPC en pocas personas simuladas para elegir su configuración. Son
resultados **de diseño**: la evaluación que respalda las conclusiones está en [`prueba_final/`](../prueba_final/README.md).

| Archivo | Contenido |
|---|---|
| [`resultados_mpc.md`](resultados_mpc.md) | Primera comparación del MPC con la calculadora |
| [`resultados_experimentos_mpc.md`](resultados_experimentos_mpc.md) | Variantes: topes de inyecciones, ingestas y rescates |
| [`resultados_uva_gemelo.md`](resultados_uva_gemelo.md) | El gemelo y el MPC con personas de UVA/Padova |
| [`resultados_mpc_final.md`](resultados_mpc_final.md) | Resumen de las versiones en los dos simuladores |
| `runs.csv`, `uva_gemelo/runs.csv`, `calibracion.json` | Días simulados y calculadoras ajustadas |

Se genera con los programas de [`scripts/control_mpc/`](../../scripts/control_mpc/README.md).
