# Programas del gemelo digital

| Programa | Pregunta | Resultado |
|---|---|---|
| `validation_report.py` | ¿El simulador reproduce el artículo original? | [`validacion_simulador/`](../../resultados/validacion_simulador/README.md) |
| `platform_validation.py` * | ¿Predice los días de una persona real? | [`gemelo_datos_reales/`](../../resultados/gemelo_datos_reales/README.md) |
| `hupa_pronostico.py` * | ¿Y en varias personas? | ídem |
| `replay_real.py` *, `replay_real_distribuciones.py` * | ¿Qué simulador se parece más a los datos reales? | ídem |
| `pronostico_ventanas.py` * | ¿Hasta cuántas horas sirve el pronóstico? | ídem |
| `imputacion_comidas.py` * | ¿Ayuda completar comidas no anotadas? | ídem |
| `sensibilidad_gemelo.py`, `sensibilidad_gemelo_reporte.py` | ¿Qué decisiones del ajuste importan más? | [`sensibilidad_gemelo/`](../../resultados/sensibilidad_gemelo/README.md) |
| `tune_estimator.py` * | Ajusta el filtro de Kalman a una persona | Reporte en el archivo que se indique |
| `make_figures.py` | Figuras de `docs/simulador_explicado.md` | `docs/figuras/` |
| `timing.py` | Mide la velocidad del simulador | Pantalla |

\* Necesita datos reales: acceso a la plataforma o el conjunto HUPA-UCM.
