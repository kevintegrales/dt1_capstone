# `rl`: la alternativa con aprendizaje reforzado

Una política que aprende a corregir la calculadora de bolo practicando en el simulador, con las mismas reglas de
seguridad del MPC. Se hizo para comparar; la estrategia elegida es el MPC (secciones 5.3 y 6.4, y Anexo B del informe).

| Archivo | Qué hace |
|---|---|
| `env.py` | El entorno donde la política practica |
| `agent.py` | Qué ve la política, qué puede hacer y qué le permite el escudo |
| `population.py` | Personas simuladas para entrenar y probar |
| `presets.py` | Una política por tipo de paciente |

Modelos entrenados: [`modelos_rl/`](../modelos_rl/README.md). Programas: [`scripts/control_rl/`](../scripts/control_rl/README.md).
Resultados: [`resultados/rl/`](../resultados/rl/README.md). Requiere `pip install -e ".[rl]"`.
