# El gemelo con datos reales (sección 6.1 del informe)

**Qué se hizo.** El gemelo se ajustó con días pasados de personas reales y se midió cuánto se equivoca al predecir días
que no había visto. Se usaron P001, una persona de la plataforma, y personas del conjunto público HUPA-UCM.

| Archivo | Pregunta |
|---|---|
| [`resultados_plataforma.md`](resultados_plataforma.md), [`resultados_plataforma_ventana2.md`](resultados_plataforma_ventana2.md) | ¿Predice los días de HUPA-0027, en dos períodos distintos? |
| [`hupa_ucm/pronostico.md`](hupa_ucm/pronostico.md) | ¿Predice a varias personas de HUPA-UCM? |
| [`resultados_replay_real.md`](resultados_replay_real.md) | ¿Qué simulador se parece más a los datos reales? |
| [`replay_real/distribuciones.md`](replay_real/distribuciones.md) | ¿Las personas simuladas tienen un control diario parecido al real? |
| [`resultados_ventanas.md`](resultados_ventanas.md) | ¿Hasta cuántas horas sirve el pronóstico? |
| [`resultados_imputacion.md`](resultados_imputacion.md) | ¿Ayuda completar las comidas no anotadas? (No) |

Se genera con [`scripts/gemelo/`](../../scripts/gemelo/README.md), con acceso a los datos. Aquí hay solo resultados
agregados.
