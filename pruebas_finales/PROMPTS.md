# Mensajes para abrir cada sesión

Cada sesión se abre en [claude.ai/code](https://claude.ai/code) con el repositorio `kevintegrales/dt1_capstone`, o
en un computador con Claude Code. Se pega el mensaje completo de su bloque. El plan está en `pruebas_finales/PLAN.md`.

## Orden

| # | Sesión | Quién | Estado o cuándo |
|---|---|---|---|
| 1 | REV · revisión independiente | Kevin | hecha (`pruebas_finales/REVISION.md`) |
| 2 | S0 · implementación | Kevin | hecha («S0 TERMINADA» en `BITACORA.md`) |
| 3 | SR · replay con datos reales | Kevin | cuando las credenciales de la plataforma estén en el ambiente; en paralelo con lo demás |
| 4 | Fases 0 a 5 · simulaciones | **Vicente** | desde ya; guía completa en `pruebas_finales/INSTRUCCIONES.md` |
| 5 | SF · unir y analizar | Kevin | al terminar la fase 2 (y las opcionales que alcancen) o a las 48 h |

Las antiguas sesiones S1 a S6 (tramos de 4 núcleos en la nube) se reemplazaron por las **fases** en Modal. Si Modal
falla, `INSTRUCCIONES.md`, sección 9, explica cómo correr las mismas fases en sesiones de la nube, una por mundo.

---

## SR · replay con datos reales (Kevin)

Antes de abrirla, agrega las credenciales de la plataforma como variables de entorno del ambiente en la nube (menú
del ambiente en la barra de la sesión → Editar): `DM1LAB_MCP_TOKEN`, `DM1LAB_CF_ID` y `DM1LAB_CF_SECRET`. No las pegues
en el chat.

```text
Eres SR, la sesión de replay con datos reales de las pruebas finales del capstone. Trabaja en una rama nueva
pruebas-finales/replay-real creada desde origin/pruebas-finales. Sigue pruebas_finales/PLAN.md, sección R1, y las
reglas de la sección 0.

1. Primero la frecuencia cardíaca de HUPA-UCM (R1, «Primer paso»): revisa si está en la plataforma; si no, descarga
   el conjunto público HUPA-UCM a datos_locales/, únela por hora con los días de la plataforma (verificando con
   HUPA-0027) y detecta las sesiones de ejercicio.
2. Replay y pronóstico de las 10 personas de HUPA-UCM de docs/experimentos/hupa_ucm/ y de P001 con los tres modelos:
   Deichmann (ya existe: scripts/hupa_pronostico.py y scripts/platform_validation.py), UVA/Padova y mGIPsim
   (ajustando pocos parámetros desde la persona virtual más parecida). Métricas: replay del día, pronóstico a 30, 60,
   120 y 240 min contra persistencia, y aparte las 4 h después de cada sesión de ejercicio. Si el ajuste de
   UVA/Padova o mGIPsim no converge, usa la alternativa de comparar distribuciones (R1).
3. Entregable: docs/resultados_replay_real.md, con una tabla por modelo y persona y una conclusión de qué modelo se
   parece más a los datos reales y en qué (comidas, insulina, ejercicio, noche).
4. Solo resultados agregados a git: nunca series de P001 ni de nadie. Commit y push de tu rama.
   Termina con un resumen de ≤ 15 líneas.
Las credenciales están en variables de entorno (DM1LAB_MCP_TOKEN, DM1LAB_CF_ID, DM1LAB_CF_SECRET); si faltan,
detente y avísame.
```

---

## Fases · simulaciones (Vicente)

Antes, leer `pruebas_finales/INSTRUCCIONES.md` completo. Este es el mensaje para la IA que acompaña (su sección 12):

```text
Eres mi asistente para correr las pruebas finales de un capstone (asistente de insulina con MPC, todo simulado).
Lee primero pruebas_finales/INSTRUCCIONES.md completo, y después METAS.md, POBLACION.md y la sección 4 de PLAN.md.
Tu trabajo es ejecutar las fases EXACTAMENTE como dicen las instrucciones, en orden, y explicarme en una o dos frases
qué hace cada comando antes de correrlo.
Reglas:
1. No cambies código, estrategias ni configuraciones. Si algo falla, detente, muéstrame el error, anótalo en
   pruebas_finales/BITACORA.md (fecha, hora, comando, error) y espera mis instrucciones.
2. Nunca uses --forzar. Nunca subas datos_locales/, .env, secrets/ ni el token de Modal.
3. Después de cada fase: corre fases.py --listar y unir.py --carpeta final/fase<N>, escribe una entrada en la
   bitácora (personas, días, errores, horas y costo estimado) y haz commit y push solo de docs/experimentos/final*,
   y la bitácora, en la rama pruebas-finales/resultados.
4. Antes de la fase 1, confirma conmigo que Kevin escribió «S0 TERMINADA» en la bitácora de origin/pruebas-finales.
5. Antes de cada fase opcional, pregúntame si seguimos: dime cuántas horas quedan del presupuesto de 48 h y cuánto
   crédito de Modal estimas que queda.
6. Si una fase se corta, relanza el mismo comando. No borres resultados a mano.
Al final de cada fase, dame un resumen de 5 líneas: qué corrió, cuántas personas y días, errores, tiempo y costo.
```

---

## SF · unir y analizar (Kevin)

```text
Eres SF, la sesión de análisis de las pruebas finales del capstone. Sigue pruebas_finales/PLAN.md (Metodología y
sección 6) y pruebas_finales/METAS.md (las metas, su orden y qué se concluye en cada caso).
1. Crea la rama pruebas-finales/analisis desde origin/pruebas-finales y fusiona pruebas-finales/resultados (las fases)
   y pruebas-finales/replay-real si existe.
2. python pruebas_finales/unir.py y python pruebas_finales/analizar.py --carpeta final/todo. No uses el reporte global
   de scripts/bench.py: junta todas las estrategias.
3. Escribe docs/resultados_pruebas_finales.md: primero el veredicto de METAS.md por mundo (nivel 1 → 2 → 3) para
   MPC final y MPC noche, con el resultado reponderado a Chile; después una sección por prueba (T1 a T12) con qué se
   preguntaba, la tabla de analisis.md, la respuesta en una frase y si confirma lo visto con pocos pacientes. Separa
   por grupo de edad, perfil de ejercicio y tipo de sesión. Cruza la calidad del gemelo (gemelo.csv, R2) con la
   ganancia del MPC, e integra el replay con datos reales (R1) para decir cuánto pesa cada mundo.
4. Distingue las diferencias estadísticamente claras de las clínicamente relevantes. Declara las salvedades de la
   Metodología, de POBLACION.md (lo que la población no cubre) y que las personas simuladas están mejor controladas
   que la realidad chilena. Haz figuras como las de scripts/informe_final_figuras.py.
5. Actualiza docs/tareas_pendientes.md y docs/experimentos_y_objetivos.md, haz push y abre un PR a main.
   Termina con un resumen de ≤ 20 líneas.
```
