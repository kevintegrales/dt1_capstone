# Programas del aprendizaje reforzado

| Programa | Qué hace |
|---|---|
| `rl_train.py` | Entrena una política y la guarda en `modelos_rl/` |
| `rl_evaluate.py` | La prueba en los mismos días que el MPC |
| `rl_poblacion.py`, `rl_uva.py` | La prueban en más personas y en UVA/Padova |
| `rl_reporte.py`, `rl_poblacion_reporte.py` | Tablas y figuras |

Resultados: [`resultados/rl/`](../../resultados/rl/README.md). Entrenar requiere `pip install -e ".[rl]"`.

## Cómo se generaron las tablas guardadas

Los informes muestran solo las versiones que se les piden. Para rehacer lo que está en el repositorio:

```bash
python scripts/control_rl/rl_reporte.py --rl "RL v1;RL v2;RL v3;RL v4;RL presets;RL v1-K" --entrenamientos v1,v2,v3,v4
```

```bash
python scripts/control_rl/rl_poblacion_reporte.py --rl "RL v1-K"
```

Sin esos argumentos, cada programa usa una sola versión y las tablas pierden filas y columnas.

La tabla de UVA/Padova de `tablas.md` no tiene filas del RL: `rl_reporte.py` busca
`resultados/rl/uva_runs.csv`, que no está en el repositorio (la prueba en UVA/Padova alcanzó a 5 personas y quedó en
`uva30_runs.csv`, que usa `rl_poblacion_reporte.py`).
