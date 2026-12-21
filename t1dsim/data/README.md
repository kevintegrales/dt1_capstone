# Lectura de datos reales

Lleva los registros de glucosa, insulina, comidas y ejercicio a un formato único por día, que el gemelo puede usar. Es
la parte del procesamiento de datos que vive en este repositorio (secciones 3 y 7 del informe).

| Archivo | Qué hace |
|---|---|
| `schema.py` | Define `DayData`, el formato común de un día |
| `platform.py` | Traduce los datos de la plataforma del equipo a `DayData` y revisa qué días son utilizables |
| `mcp_client.py` | Se conecta a la plataforma, solo para leer |
| `hupa.py` | Lee el conjunto público HUPA-UCM |
| `original/` | Parámetros publicados por Deichmann et al. (no son datos de personas) |

La captura (sensor, registro del paciente, base de datos) está en la plataforma; ver
[`plataforma/`](../../plataforma/README.md).

Las credenciales se leen de variables de entorno (`DM1LAB_MCP_CONFIG`, o `DM1LAB_MCP_TOKEN`, `DM1LAB_CF_ID` y
`DM1LAB_CF_SECRET`). Lo descargado queda en `datos_locales/`, que git ignora. `tests/test_platform_adapter.py` prueba
la traducción con un servidor falso, sin datos reales.
