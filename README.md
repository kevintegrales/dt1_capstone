# dt1_capstone

Asistente digital para la dosificación de insulina en personas con diabetes tipo 1 (IMT2116, PUC, 2° semestre 2026).

Este repositorio contiene el **simulador glucosa-insulina con ejercicio** (`t1dsim`), basado en el modelo de Deichmann et al. (2023) con las modificaciones elegidas en el Informe de Avance. Es el gemelo digital sobre el que se construirán el MPC y el RL.

## Empezar

```bash
pip install -e ".[dev]"   # Python ≥ 3.11: numpy, scipy, pandas, numba (+ pytest, matplotlib)
pytest                    # 136 pruebas, ~30 s
```

## Datos de la plataforma (servidor MCP)

El adaptador `t1dsim/data/platform.py` lee los pacientes autorizados para IA desde el servidor MCP del equipo. Las credenciales **nunca** se guardan en el repositorio: se pasan por el entorno.

```bash
export DM1LAB_MCP_CONFIG=/ruta/al/archivo_del_equipo.txt   # el archivo con el comando «claude mcp add …»
# o bien: DM1LAB_MCP_TOKEN, DM1LAB_CF_ID y DM1LAB_CF_SECRET
python scripts/platform_validation.py --codigo HUPA-0027   # escribe docs/resultados_plataforma.md
```

Los datos descargados quedan en `datos_locales/`, una caché local que git ignora.

## Documentación

| Documento | Para qué |
|---|---|
| [`docs/simulador_explicado.md`](docs/simulador_explicado.md) | **Qué se hizo y cómo funciona**, fase por fase, con figuras |
| [`docs/resultados_validacion.md`](docs/resultados_validacion.md) | Todos los números de validación (generado por `scripts/validation_report.py`) |
| [`docs/resultados_plataforma.md`](docs/resultados_plataforma.md) | Validación con datos reales de la plataforma (HUPA-0027; generado por `scripts/platform_validation.py`) |
| [`docs/plan_implementacion_simulador.md`](docs/plan_implementacion_simulador.md) | Plan, correcciones a la guía hecha con IA y decisiones |
| [`docs/README.md`](docs/README.md) | Índice de los documentos del proyecto (artículo, propuesta, informe) |
| [`reference/README.md`](reference/README.md) | Código y datos públicos del artículo, y sus salidas de referencia |

## Estructura

```
t1dsim/       paquete del simulador (ecuaciones, integradores, Simulator, sensor, FC, personalización...)
tests/        pruebas automáticas por fase
scripts/      figuras, reporte de validación y tiempos
reference/    código original de Deichmann et al., sus datos públicos y salidas de referencia
docs/         documentación y figuras
```

Ningún dato de participantes se guarda en este repositorio (Informe de Avance, secc. 3.4).
