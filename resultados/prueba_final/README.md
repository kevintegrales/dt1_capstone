# Prueba final (sección 6.2 del informe)

**Qué se hizo.** Se comparó el MPC con las calculadoras de bolo en 900 personas simuladas: 300 en cada simulador
(cohorte de Deichmann, UVA/Padova y mGIPsim), 30 días por persona y los mismos días para todas las estrategias.

**Resultado del «MPC» del informe** (`MPC noche` en las tablas), según las [metas](../../pruebas_finales/METAS.md):

| Simulador | Seguridad | Carga para la persona | Eficacia |
|---|---|---|---|
| Cohorte (Deichmann) | cumple | no cumple: despierta en el 27 % de las noches (meta ≤ 20 %) | no se juzga |
| UVA/Padova | cumple | cumple (18 % de las noches) | no cumple: 1,8 puntos menos de TIR que la calculadora |
| mGIPsim | no cumple: 79 % de las personas dentro de los límites (meta ≥ 95 %) | no se juzga | no se juzga |

| Archivo | Contenido |
|---|---|
| [`resultados_pruebas_finales.md`](resultados_pruebas_finales.md) | **Leer primero**: resultados, análisis y limitaciones (Tabla 4) |
| `figuras/pruebas_finales_noches.png` | **Figura 5**: noches con despertar, por causa |
| `figuras/` (otras) | Seguridad, calidad del gemelo y subgrupos |
| [`todo/objetivo_especifico.md`](todo/objetivo_especifico.md) | Objetivo del proyecto, por persona (sección 6.5) |
| [`todo/por_ejercicio.md`](todo/por_ejercicio.md) | Resultados por perfil y tipo de ejercicio (sección 6.3) |
| [`todo/analisis.md`](todo/analisis.md) | Tablas completas de las pruebas T1 a T12 |
| `fase1/`, `fase2/` | Días simulados: 100 y 200 personas por simulador, con el análisis de cada fase |

En `fase1/` y `fase2/`, cada subcarpeta es un simulador y un rango de personas: `runs.csv` (días), `gemelo.csv` (calidad
del ajuste), `personas.csv` (tiempo de cómputo) y `meta.json` (versión del código).

Las tablas y figuras se rehacen con los programas de [`pruebas_finales/`](../../pruebas_finales/README.md).
