# Mensajes para abrir cada sesión

Cada sesión se abre en [claude.ai/code](https://claude.ai/code) con el repositorio `kevintegrales/dt1_capstone`. Se
pega el mensaje completo de su bloque. El plan completo está en `pruebas_finales/PLAN.md`.

## Orden

| # | Sesión | Quién | Cuándo |
|---|---|---|---|
| 1 | REV · revisión independiente | Kevin | primero, en paralelo con S0 |
| 2 | S0 · implementación | Kevin | primero |
| 3 | SR · replay con datos reales | Kevin | cuando las credenciales de la plataforma estén en el ambiente; en paralelo con lo demás |
| 4 | S1, S2, S3 · tramo 1 de cada mundo | Kevin | cuando S0 escriba «S0 TERMINADA» en la bitácora |
| 5 | S4, S5, S6 · tramo 2 de cada mundo | **Vicente** | ídem |
| 6 | SF · unir y analizar | Kevin | cuando las 6 sesiones terminen o pasen 48 h |

Si S0 cambia los tramos, la tabla de la sección 5 de `PLAN.md` manda sobre los números de abajo.

---

## REV · revisión independiente (Kevin)

Pegar el bloque de `pruebas_finales/PROMPT_REVISION.md`.

---

## S0 · implementación (Kevin)

```text
Eres S0, la sesión de implementación de las pruebas finales del capstone (asistente de dosificación de insulina en
DT1: gemelo de Deichmann + MPC, evaluado en simulación). Trabaja en la rama pruebas-finales y sigue
pruebas_finales/PLAN.md: lee completas la Metodología y las secciones 0, 1, 2, R2 y 3, y ejecuta los recuadros
«Para la IA (S0)».

En resumen:
1. Implementa la noche (2.1 calculadoras realistas sin alarmas y «calculadora + colación al dormir»; 2.2 MPC que
   minimiza despertares esperados, ventana hasta la hora de despertar, colación reservada, umbral nocturno 75/70/65) y
   la personalización (2.3), sin cambiar el comportamiento por defecto. Usa los valores de 2.3b
   (docs/rangos_parametros.md). Agrega pruebas.
2. Implementa R2: guarda por persona de prueba la calidad del gemelo (RMSD del ajuste, pronóstico a 2 h contra
   persistencia en 3 días del historial no usados, respuesta a 1 U).
3. Valida SOLO en Deichmann con días de ajuste y congela el preset «MPC noche». Verifica el anclaje en mGIPsim
   (personas 0, 2, 6 y 11, días de ajuste) y que la cohorte de UVA/Padova sea plausible.
4. Agrega T11 y T12 a battery() en pruebas_finales/correr.py y deja las calculadoras sin alarmas de noche como
   comparador principal en T1.
5. Corre el piloto (4 personas por mundo, días de ajuste), fija N y actualiza los tramos de la sección 5 del plan.
6. pytest en verde, commit y push a pruebas-finales. Escribe «S0 TERMINADA: N = …» en pruebas_finales/BITACORA.md y
   dime un resumen de ≤ 15 líneas: qué elegiste para MPC noche y por qué, el resultado del anclaje, N y los tramos.
Si algo no se cumple (por ejemplo, el anclaje no deja bajo 70 ≤ 4 % en mGIPsim), detente y pregúntame.
No subas datos_locales/, secrets/, .env ni datos de participantes.
```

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

## S1 a S6 · sesiones trabajadoras

El mismo mensaje para las seis; solo cambian el mundo y el tramo.

| Sesión | Quién | `<mundo>` | `<desde>` | `<hasta>` |
|---|---|---|---|---|
| S1 | Kevin | cohorte | 100 | 200 |
| S2 | Kevin | uva | 30 | 130 |
| S3 | Kevin | mgipsim | 20 | 120 |
| S4 | **Vicente** | cohorte | 200 | 300 |
| S5 | **Vicente** | uva | 130 | 230 |
| S6 | **Vicente** | mgipsim | 120 | 220 |

```text
Eres la sesión trabajadora de las pruebas finales del capstone. Lee pruebas_finales/PLAN.md (secciones 0 y 5) en
la rama pruebas-finales. Comprueba en pruebas_finales/BITACORA.md que diga «S0 TERMINADA»; si no, detente y avísame.
Tu tramo: mundo <mundo>, pacientes <desde> a <hasta> (si la sección 5 del plan dice otros números para tu sesión,
usa los del plan).
1. Crea la rama pruebas-finales/<mundo>-<desde>-<hasta> desde origin/pruebas-finales e instala con
   pip install -e ".[dev]". Corre pytest -q: debe pasar.
2. Lanza: setsid nohup bash pruebas_finales/correr_tramo.sh <mundo> <desde> <hasta> 4 > pruebas_finales/logs/<mundo>_<desde>-<hasta>.log 2>&1 &
3. Vigila la corrida con una espera en segundo plano de a lo más 2 horas, y repítela hasta que el log diga
   FIN TRAMO. Cada vez que despiertes: revisa el log, haz commit y push solo de
   docs/experimentos/final/<mundo>_<desde>-<hasta>/ (y del archivo de calibración de tu tramo, si existe) y anota el
   avance en pruebas_finales/BITACORA.md. Si el proceso murió o el contenedor se reinició, relánzalo con el mismo
   comando: reanuda donde quedó.
4. No cambies código ni estrategias. Si aparece un error que no se resuelve relanzando, anótalo en la bitácora, haz
   push y detente.
5. Si la hora estimada de término pasa de 44 h desde que empezaste, deja terminar la prioridad en curso y no
   empieces la siguiente.
6. Al terminar, haz push y responde con una línea: tramo, días simulados, horas y errores.
```

---

## SF · unir y analizar (Kevin)

```text
Eres SF, la sesión de análisis de las pruebas finales del capstone. Sigue pruebas_finales/PLAN.md, sección 6, y la
Metodología (validación en Deichmann; prueba en UVA/Padova y mGIPsim con personas nuevas).
1. Crea la rama pruebas-finales/analisis desde origin/pruebas-finales y fusiona todas las ramas
   pruebas-finales/<mundo>-<desde>-<hasta>, y también pruebas-finales/replay-real si existe.
2. python pruebas_finales/unir.py y python scripts/bench.py --experimento final/todo --reporte.
3. Escribe docs/resultados_pruebas_finales.md: una sección por prueba (T1 a T12) con qué se preguntaba, la tabla
   (TIR; bajo 70 promedio y del peor 10 %; bajo 54; sobre 180 y sobre 250; rescates, colaciones y bolos; noches con
   algún despertar; Δ TIR con intervalo de 95 %), la respuesta en una frase y si confirma lo visto con pocos
   pacientes. Separa por subgrupo. Cruza la calidad del gemelo (R2) con la ganancia del MPC, e integra el replay con
   datos reales (R1) para decir cuánto pesa cada mundo.
4. Distingue las diferencias estadísticamente claras de las clínicamente relevantes. Declara las salvedades de la
   Metodología. Haz figuras como las de scripts/informe_final_figuras.py.
5. Actualiza docs/tareas_pendientes.md y docs/experimentos_y_objetivos.md, haz push y abre un PR a main.
   Termina con un resumen de ≤ 20 líneas.
```
