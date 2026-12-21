# Pruebas finales del MPC: plan paso a paso

Rama de trabajo: **`pruebas-finales`**. Plazo: **48 horas de reloj**. Las simulaciones corren en **Modal**
(una persona por contenedor, hasta 100 a la vez), o en sesiones de 4 núcleos si Modal falla. Están organizadas en
**fases**: bloques de personas nuevas de la **población amplia** (`pruebas_finales/POBLACION.md`).

| Etapa | Quién | Qué hace | Cuándo |
|---|---|---|---|
| **S0 · implementación** | Kevin (con IA) | Pasos 2 y 3: noche, personalización, arreglo de B1, anclaje en todos los mundos, T11 y T12; elegir `MPC noche` con días de ajuste | primero; las fases 1 en adelante esperan «S0 TERMINADA» en la bitácora |
| **Fase 0 · piloto** | Vicente | 3 personas por mundo, días de ajuste: revisa la tubería y mide el costo real | puede ir antes o durante S0 |
| **Fase 1 · exploración** | Vicente | 100 personas por mundo, todas las pruebas: primer resultado | después de S0 |
| **Fase 2 · pulido** | Vicente | 200 más por mundo (300 en total): resultado principal | después de revisar la fase 1 |
| **Fases 3 a 5 · opcionales** | Vicente | 200 más por mundo cada una, mientras alcancen el tiempo y el crédito | si sobra |
| **SR · replay con datos reales** | Kevin | Sección R1: los tres modelos contra datos de la plataforma dm1lab.cl | en paralelo; necesita las credenciales en el ambiente |

**Vicente: tu guía es `pruebas_finales/INSTRUCCIONES.md`**: el panorama, los comandos, qué revisar y un mensaje para
tu IA. Las metas y las reglas para los resultados preliminares están en `pruebas_finales/METAS.md`.

Todo lo que se mide aquí es **simulado**. Ningún resultado de este plan es una prueba clínica.

---

## Metodología: validación en Deichmann, prueba en UVA/Padova y mGIPsim

El **MPC siempre planifica con el mismo gemelo**: el modelo de Deichmann ajustado al historial de cada persona. Lo
que cambia es la **persona simulada**, la que «tiene» el sensor y vive el día:

| Etapa | Persona simulada | Semillas y personas | Para qué |
|---|---|---|---|
| **Validación** | Deichmann con efectos ocultos (glucagón, sensibilidad que cambia en el día, absorción con ejercicio) | días de **ajuste** | elegir o afinar cualquier cosa: parámetros de la noche, umbrales, topes |
| **Prueba** | **mGIPsim** (con ejercicio) y **UVA/Padova** (solo días sin ejercicio) | días de **evaluación** y **personas nunca usadas antes** | medir el resultado final; aquí no se elige nada |
| Prueba dentro del mismo modelo | Deichmann con efectos ocultos | días de evaluación, pacientes nuevos de la cohorte | se reporta, pero es optimista: es la misma familia de modelos que el gemelo |

Dos salvedades a declarar en los resultados:
- **UVA/Padova ya influyó en una decisión**: en la Fase 5 se descartó el límite de 6 % por lo que pasó con las 15
  personas originales. Por eso la prueba usa **personas sorteadas nuevas** (k ≥ 30) y las originales solo se reportan
  aparte.
- **mGIPsim influyó en el anclaje y en el tope de dosis**: el anclaje se diseñó mirando 4 personas originales (0, 2, 6
  y 11), y el tope de dosis contra la receta (B1) se eligió con las personas 0–11 de la población amplia, en días de
  ajuste (BITACORA, S0). La noche (`MPC noche`) se eligió con los pacientes 0–29 de la cohorte amplia, en días de
  ajuste. Por eso **las fases de prueba empiezan en la persona 30**: ninguna persona usada para elegir aparece en la
  prueba.

---

## 0. Qué queremos responder y reglas para todas las sesiones

Repetimos con **muchos más pacientes** las pruebas que hicimos con 6 a 96 pacientes, en tres simuladores:

| Mundo | Modelo de la persona | Ejercicio | Para qué sirve |
|---|---|---|---|
| `cohorte` | Deichmann con efectos ocultos (glucagón, sensibilidad que varía en el día, absorción con ejercicio), sorteada alrededor de los 6 pacientes del mundo de prueba, en 3 perfiles de ejercicio | sí | mismo modelo que el gemelo, con efectos que el gemelo no conoce |
| `uva` | UVA/Padova 2008 (simglucose): 30 personas originales y una cohorte sorteada alrededor de ellas | **no** | otra fisiología, sin ejercicio |
| `mgipsim` | Hovorka extendido de py-mgipsim: 20 personas originales y una cohorte sorteada | **sí, por frecuencia cardíaca** | otra fisiología, con ejercicio |

Las metas, cómo se miden y qué se concluye en cada caso están en **`pruebas_finales/METAS.md`**, fijadas antes de
lanzar. En resumen, por mundo y en este orden:
1. **Seguridad**: bajo 70 ≤ 4 % y bajo 54 ≤ 1 % en promedio; **≥ 95 % de las personas** las cumplen (cota inferior
   ≥ 90 %); noches con un evento bajo 54 ≤ 8,5 %.
2. **Carga realista**: ≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día; ≤ 10 % de las noches con algún despertar.
3. **Eficacia**: Δ TIR contra la mejor calculadora realista, no inferior (cota inferior > −2 puntos); además, el valor
   agregado sobre su propia política base anclada.

Cada persona se evalúa en **30 días** (el consenso pide al menos 14).

> **Para la IA (reglas que valen en todas las sesiones)**
> - Antes de empezar, lee este archivo completo, `archivo/experimentos_intermedios/experimentos_y_objetivos.md`, `archivo/planes_y_bitacoras/tareas_pendientes.md`,
>   `docs/simuladores_externos.md` y `resultados/ejercicio/ejercicio_resumen.md`.
> - **Nunca** subas a git `datos_locales/`, `secrets/`, `.env` ni datos de participantes. Solo resultados agregados
>   (`resultados/**/runs.csv`, documentos y figuras).
> - Las pruebas finales usan semillas de **evaluación**. Las de **ajuste** (`--semillas ajuste`) son solo para elegir
>   o arreglar algo antes, en S0, y así queda escrito.
> - No cambies una estrategia después de ver sus resultados de evaluación. Si algo está roto, detente, anótalo en
>   `archivo/planes_y_bitacoras/pruebas_finales/BITACORA.md` y pregunta.
> - Anota en la bitácora cada decisión, error y relanzamiento, con fecha y hora.
> - Commit y push al menos cada 2 horas. Las corridas se reanudan donde quedaron.

---

## 1. Lo que ya está hecho en la rama `pruebas-finales`

- [x] Fusionadas `main`, la rama de mGIPsim (`claude/trusting-mccarthy-gm0fa7`) y la de ejercicio
      (`claude/fervent-turing-idadsj`), sin conflictos. `pytest` pasa.
- [x] **Anclaje** (`mpc/bench.py: anchored`), opción de mundo `anchor=(0.8, 1.25)`. En los mundos de otros modelos
      recorta el ICR y el CF de la política base del MPC y de las calculadoras calibradas en el gemelo a ×[0,8; 1,25]
      de la terapia titulada. Corrige el gemelo mal especificado de mGIPsim (`docs/compatibilidad_mpc_mgipsim.md`).
- [x] **Cohorte de UVA/Padova** (`mpc/practice.py: uva_person`): personas 0 a 29 originales; desde la 30, sorteadas
      alrededor de la `k % 30`. Se varía `Vmx` (sd 0,3), `kp3` (0,15), `kabs` y `kmax` (0,15) y el peso (0,1).
      `get_world("uva", n=N)`.
- [x] Los mundos de otros modelos aceptan las opciones de ejercicio (`session_lead`, `session_info`, `deviation`).
- [x] **Calculadora que no despierta de noche**: `run_day(night_alarms=False)`, opción de mundo `night_alarms`.
- [x] **Corredor de la batería**: `pruebas_finales/correr.py`. `--listar` muestra la batería de cada mundo;
      `--desde/--hasta` define el tramo. Cada tramo guarda en `resultados/prueba_final/<mundo>_<desde>-<hasta>/`, y
      la calibración de la cohorte va a un archivo por tramo, para que las ramas no choquen.
- [x] `pruebas_finales/correr_tramo.sh` (prioridades A, B y C en orden) y `pruebas_finales/unir.py` (junta los
      tramos y revisa que no haya días repetidos).
- [x] Pruebas en `tests/test_pruebas_finales.py`.
- [x] Fusionada también `claude/peaceful-meitner-7eyf7a`: revisión de mGIPsim, cohorte sorteada con basal plausible
      (8–60 U/día) y replays del gemelo por perfil (`archivo/experimentos_intermedios/replay_perfiles_mgipsim.md`). El gemelo le gana a la
      persistencia en mGIPsim solo por poco: 5–15 %.
- [x] `docs/rangos_parametros.md`: rangos de la literatura (26 fuentes) para los parámetros personalizables, y una
      prueba rápida en 9 personas de mGIPsim de un resorte sobre p3 (`FitSettings.p3_prior_sd`, apagado por defecto).
      **Veredicto: no ayuda.** Con ~4.000 lecturas los datos dominan cualquier prior razonable, y con la cinética fija
      de Deichmann el ajuste sigue eligiendo insulina débil y comidas chicas. Lo que sí funciona es el anclaje, y la
      literatura respalda su ancho: × [0,8; 1,25] equivale a 1–2 pasos clínicos de titulación.
- [x] **S0** (2026-11-22, `BITACORA.md`): población amplia (`mpc/poblacion.py`); anclaje a la receta titulada en
      los tres mundos (la cohorte ahora se titula); **tope de dosis**: el MPC nunca pone más insulina que la receta
      titulada (B1); despertar espontáneo con 20 min bajo 54 mg/dL para todas las estrategias; métricas nocturnas
      (bajo 54, eventos de nivel 2); calculadoras realistas sin alarmas en T1; política base del MPC (E3); `MPC noche`
      (T11) y personalización (T12); calidad del gemelo por persona (R2, `gemelo.csv`); fases en Modal y análisis por
      prueba (`pruebas_finales/analizar.py`).

---

## 2. S0 · Implementar lo que falta: la noche y la personalización

Hoy, en el mundo de prueba, la persona despierta en la **mitad de las noches**, tanto con el MPC como con la
calculadora inteligente (`archivo/experimentos_intermedios/resultados_fase3_evaluacion.md`). Además, las calculadoras de reglas que usa la gente
**no despiertan a nadie**: si no hay alarma, la persona duerme, aunque eso cueste tiempo en rango. La comparación
justa de noche es contra eso.

### 2.1 Calculadoras realistas de noche

- Las calculadoras de **reglas** y la **habitual** corren **sin alarmas de noche** (`night_alarms=False`) como
  comparador principal. La versión con alarma queda solo como referencia.
- Agregar una regla clínica simple a la hora de dormir: «si la glucosa al dormir es menor que 120 mg/dL, comer 15 g»,
  como variante «calculadora + colación al dormir».

### 2.2 El MPC minimiza los despertares esperados

Ideas que ya se discutieron (`archivo/planes_y_bitacoras/tareas_pendientes.md`, sección 1):

1. **Despertares esperados en la decisión.** Hoy existe `rescue_limit_night` (rescates esperados después de la hora
   de dormir). Hay que generalizarlo a **alarmas esperadas**: también despierta la alarma que termina en «esperar».
   Hay dos formas:
   - una **restricción** `wake_limit_night` (por ejemplo ≤ 0,1 despertares esperados por noche) en la decisión de la
     hora de dormir y en las revisiones de la tarde;
   - un **costo** `wake_weight` en el objetivo (minutos de TAR equivalentes a un despertar).
   La alarma simulada en los escenarios debe usar la **misma regla** que la real: CGM < 75 en 3 lecturas.
2. **Ventana de predicción antes de dormir**: que llegue hasta la hora de despertar más un margen (por ejemplo
   +60 min), configurable, en vez de un fijo a las 7:00.
3. **Colación reservada para la hora de dormir**: una colación diaria aparte del tope de colaciones, que solo se puede
   usar en la decisión de la hora de dormir. El MPC decide si se come (0, 10, 15 o 20 g) o no.
4. **Más varianza de noche** en los escenarios (sensibilidad nocturna). Primero hay que medir la calibración: la
   probabilidad de alarma que predice el gemelo a las 22:30 contra lo que pasa. Con el tope de 0,1 rescates
   esperados ocurren ~0,6.
5. **Umbral de la alarma nocturna más bajo**: **el equipo aprobó** bajarlo un poco de noche para priorizar el sueño.
   Candidatos: CGM < 70 y < 65 mg/dL, con 3 lecturas, solo después de la hora de dormir; durante el día sigue < 75.
   Antes de elegirlo hay que mirar el bajo 54 nocturno: no puede subir sobre 1 %. Los umbrales defendibles salen de
   `docs/rangos_parametros.md`.

### 2.3 Personalización

Parámetros que la persona puede fijar. Cada uno con valor por defecto (el actual), rango permitido y riesgos
documentados en `archivo/planes_y_bitacoras/tareas_pendientes.md`, sección 5:

| Parámetro | Por defecto | Variantes a probar |
|---|---|---|
| Rescates esperados al día (`rescue_budget`) | 1,5 | 1,0 y 2,0 |
| Colaciones al día (`max_snacks_per_day`) | 2 (+ la reservada de la noche) | 1 y 3 |
| Comidas al día | 3 | 4 (con colación de media tarde registrada como comida) |
| Hora de dormir y de despertar | 22:30 y 7:00 | 23:30 y 7:30 |

Necesario en el código: que `make_day_plan` acepte el número de comidas y la hora de dormir y despertar, y que
`quiet_night`, el horizonte de la noche y las métricas nocturnas usen la hora de la persona, no constantes.

> **Para la IA (S0)**
> 1. Implementa 2.1, 2.2 y 2.3 sin cambiar el comportamiento por defecto: todas las pruebas existentes deben seguir
>    pasando y `MPC final` debe dar exactamente los mismos resultados que antes. Agrega pruebas nuevas.
> 2. **Elige los parámetros de la noche con días de AJUSTE**: 30 pacientes de la cohorte (población amplia, 0–29), 10 días cada uno, con
>    variantes de `wake_limit_night` (0,05, 0,1 y 0,2), `wake_weight`, colación reservada sí o no y umbral nocturno
>    75, 70 y 65.
>    Criterio: las metas de `pruebas_finales/METAS.md` (sección 4, validación), en orden: seguridad, carga
>    (incluidas las noches con algún despertar ≤ 10 %) y TIR. **Solo en Deichmann**: es la validación. No mires mGIPsim ni UVA/Padova para elegir.
>    Escribe la elección y la tabla en la bitácora y congélala como preset **`MPC noche`**.
> 3. Verifica el anclaje en mGIPsim con días de ajuste: personas 0, 2, 6 y 11 (las del diagnóstico de
>    `docs/compatibilidad_mpc_mgipsim.md`), T1 y T2. Criterio: con `MPC final anclado`, bajo 70 promedio ≤ 4 %. Si no
>    se cumple, detente y pregunta. Revisa también que las personas sorteadas de UVA/Padova tengan glucosa basal entre
>    80 y 180 mg/dL y que su terapia titulada no deje más de 10 % bajo 70 en su historial. Reemplaza las que no
>    cumplan y anota cuántas fueron.
> 4. Agrega a `battery()` en `pruebas_finales/correr.py`:
>    - en T1, las calculadoras de reglas y la habitual **sin alarmas de noche** como comparador principal;
>    - **T11** (prioridad A): `MPC noche` y «calculadora + colación al dormir»;
>    - **T12** (prioridad B): sensibilidad de los parámetros elegidos. Las variantes de 2.3, de a una, sobre
>      `MPC noche` y sobre la calculadora inteligente, **solo en el 20 % de las personas** (`k % 5 == 0`). Ya está
>      el mecanismo: las pruebas en `SMALL_TESTS` de `correr.py` corren solo donde `is_small(k)`.
> 5. Corre el **piloto** (fase 0, paso 3) y revisa el costo.
> 6. `pytest`, commit y push a `pruebas-finales`. Escribe en la bitácora «S0 TERMINADA» y avisa a Kevin para
>    que se lancen las fases (`INSTRUCCIONES.md`).

### 2.3b Qué usar de la literatura (`docs/rangos_parametros.md`)

| Parámetro | Valor elegido | Variantes de sensibilidad (T12) |
|---|---|---|
| Umbral de la alarma nocturna | candidatos 75, 70 y 65 mg/dL; 70 es el de fábrica de los sensores y 65 el mínimo con respaldo | — (se elige en la validación) |
| Colación al dormir (regla de la calculadora) | si la glucosa al dormir es < 120 mg/dL, 15 g | 100 y 130 mg/dL |
| Rescate | 15 g en adultos; 0,3 g/kg en niños | 20 g |
| Tope de rescates al día | 1,5 esperados (2 en la práctica, 3 como máximo tolerable) | 1,0 y 2,0 |
| Colaciones al día | 2, más la reservada para dormir | 1 y 3 |
| Comidas al día | 3 | 4 |
| Anclaje | × [0,8; 1,25] | × [0,7; 1,4] |

Nota: el paso de titulación de la terapia habitual del proyecto (× 1,3 por visita) es más grande que el clínico, que
cambia el ICR o el CF un 10–20 % por ajuste. No se cambia ahora, porque movería todas las calculadoras «habituales»,
pero hay que declararlo como limitación.

### 2.4 Decisiones ya tomadas por el equipo

- **Meta de noche**: a lo más 10 % de las noches con algún despertar.
- **Umbral nocturno**: se puede bajar un poco (2.2.5).
- **Reducir el bolo antes del aeróbico intenso**: no se agrega como regla. El MPC lo debe deducir de sus
  predicciones, porque el anuncio trae el tipo de sesión. Las calculadoras mantienen su regla actual (Riddell).
- **Rangos de los parámetros personalizables**: de la literatura (`docs/rangos_parametros.md`).
- **Mejor calculadora (★)**: se reportan **dos referencias**. La mejor calculadora con alarmas nocturnas, como hasta
  ahora, y la **mejor calculadora realista**: sin alarmas de noche, que es lo que hace la gente. La pregunta
  principal de la noche es contra la realista.
- **Cuál MPC es el final**: si `MPC noche` cumple la meta de hipoglucemia y la de ≤ 10 % de noches con despertar en
  los tres mundos, pasa a ser la versión final. Si no, se reportan los dos y se explica el costo en TIR de dormir.

### 2.5 Qué tareas pendientes cubren estas pruebas

Relación con `archivo/planes_y_bitacoras/tareas_pendientes.md`. Al terminar, márcalas allí con el documento de resultados.

| Tarea pendiente | Dónde se cubre |
|---|---|
| Noches con algún despertar bajo 10 % · meta de despertares esperados · colación especial al dormir · más varianza de noche | 2.2 y T11 |
| Comparar contra calculadoras que no despiertan · «noches con algún despertar» como meta | 2.1, T1, T10 y T11 |
| Umbral de la alarma nocturna (consultar con el doctor) | 2.2.5: solo como variante de sensibilidad |
| Anuncio planificado del ejercicio · ejercicio sin anunciar o que no ocurre | ya probado con 6 pacientes (`resultados/ejercicio/ejercicio_resumen.md`); aquí T4 a T6 con cientos de pacientes y en mGIPsim |
| py-mgipsim como tercer mundo · cohorte más grande · replay con muchos pacientes de UVA/Padova | mundos `mgipsim`, `cohorte` y `uva` con N pacientes |
| Parámetros de entrada por persona y sus riesgos | 2.3 y T12 |
| Ajustar la insulina basal con un lazo lento | **opcional**: solo si S0 termina con tiempo; variante T13 de prioridad C |
| Validar la conversión FC → ejercicio · otras bases de datos · P001 · identificabilidad | **no** son simulaciones: quedan fuera de estas 48 h |

---

## R. Fases de replay: ¿qué tan parecido a la realidad es cada mundo?

Las pruebas comparan estrategias **dentro** de cada mundo simulado. Falta medir cuánto se parece cada mundo a
personas reales, para saber cuánto pesa cada resultado. Son dos fases, con preguntas distintas.

### R1 · Replay con datos reales de la plataforma dm1lab.cl (validez externa de los tres modelos)

**Pregunta**: ¿cuál de los tres modelos (Deichmann, UVA/Padova, mGIPsim) reproduce mejor la glucosa de personas
reales con lo que ellas registraron (comidas, insulina, ejercicio)?

**Por qué sirve**: si, por ejemplo, mGIPsim se parece más a las personas reales que UVA/Padova, sus resultados de
prueba pesan más en las conclusiones. Y si ninguno se parece en algo (la respuesta al ejercicio, por ejemplo), es
una limitación que hay que declarar.

**Cómo**:
- Personas de la plataforma con suficientes días válidos: las 10 de HUPA-UCM de `resultados/gemelo_datos_reales/hupa_ucm/` y P001,
  que trae ejercicio con frecuencia cardíaca.
- **Primer paso: la frecuencia cardíaca de HUPA-UCM.** La plataforma no tiene la FC del Fitbit de estas personas, y
  sin ella no hay ejercicio en el replay de HUPA (mGIPsim recibe el ejercicio como FC):
  1. Revisa con las herramientas de la plataforma si ya está importada.
  2. Si no, descarga el conjunto público HUPA-UCM (Mendeley Data, doi 10.17632/3hbcscwz44.1, CC BY 4.0) en
     `datos_locales/` y léelo con `t1dsim/data/hupa.py`, que ya trae la columna `heart_rate`. Únela por hora con los
     días de la plataforma de cada persona. Antes, comprueba con HUPA-0027 que las horas calzan: compara una comida y un
     bolo del CSV con los de la plataforma, como dice `guia_datos_hupa.tex` en la rama
     `claude/intelligent-cannon-egvpft`.
  3. Detecta las sesiones con `t1dsim/exercise_hr.py: detect_sessions` y estima el perfil de FC de cada persona con
     `estimate_hr_profile`.
  4. **Subir la FC a la plataforma es tarea de una persona del equipo**, siguiendo esa guía. SR solo la usa
     localmente y nunca sube a git las series, solo resultados agregados.
  5. Si la descarga está bloqueada en la red de la sesión, anótalo en la bitácora y sigue sin FC en HUPA: el
     ejercicio se evalúa solo con P001.
- Para cada modelo, ajustar a cada persona unos pocos parámetros con 14 días y predecir los días siguientes:
  - Deichmann: ya existe (`scripts/gemelo/hupa_pronostico.py`, `scripts/gemelo/platform_validation.py`).
  - UVA/Padova y mGIPsim: ajustar **pocos** parámetros, una escala de sensibilidad a la insulina, la absorción de las
    comidas y la glucosa basal, partiendo de la persona virtual más parecida por peso y dosis diaria. Usar el mismo
    optimizador de `t1dsim/fit.py`.
  - **UVA/Padova solo con días sin ejercicio.** El modelo UVA/Padova de simglucose no tiene ejercicio
    (`mpc/uva_padova.py` lanza un error si recibe una sesión). Por eso, en el replay de UVA/Padova, tanto el ajuste de
    14 días como la predicción usan **solo días sin sesión de ejercicio y sin los dos días siguientes a cada sesión**
    (el ejercicio puede causar bajadas horas después, incluso de noche). Los días con ejercicio y sus dos días
    siguientes se evalúan solo en Deichmann y mGIPsim. Esto limita la comparación entre los tres modelos: no se puede
    decir si UVA/Padova reproduce la respuesta al ejercicio. Se declara como limitación en
    `resultados/gemelo_datos_reales/resultados_replay_real.md`. No se modifica `mpc/uva_padova.py`: el mundo `uva` de las fases sigue igual.
- Métricas: replay del día completo y pronóstico a 30, 60, 120 y 240 min contra la persistencia, y aparte en las
  4 h después de cada sesión de ejercicio (P001).
- **Alternativa barata si el ajuste de UVA/Padova o mGIPsim no converge**: comparar distribuciones, sin ajustar
  persona a persona. Por ejemplo, TIR, bajo 70, variabilidad (CV), subida tras una comida de ~50 g y bajada tras el
  ejercicio, entre las personas reales y las cohortes simuladas.

**Privacidad y credenciales**:
- P001 es un participante: a git solo van resultados agregados, nunca sus series.
- La sesión necesita las credenciales de la plataforma como **variables de entorno del ambiente en la nube**
  (`DM1LAB_MCP_TOKEN`, `DM1LAB_CF_ID`, `DM1LAB_CF_SECRET`, o `DM1LAB_MCP_CONFIG` con la ruta a un archivo). Las agrega
  Kevin en la configuración del ambiente (menú del ambiente en la barra de la sesión → Editar). Nunca se pegan en el
  chat ni se suben al repositorio.

### R2 · Replay del gemelo de Deichmann sobre UVA/Padova y mGIPsim (diagnóstico)

**Pregunta**: ¿qué tan bien logra el gemelo imitar a una persona de otro modelo, con solo su historial?

**¿Sirve metodológicamente?** **Sí, pero como diagnóstico, no como validación.** No dice nada sobre personas reales.
Lo que permite es **explicar** los resultados de prueba: si el MPC falla en una persona, ¿es porque el gemelo quedó
mal ajustado? Ya se hizo en parte: `archivo/experimentos_intermedios/replay_perfiles_mgipsim.md` encontró que el gemelo le gana a la persistencia
solo por 5–15 % en mGIPsim, contra 30–45 % en Deichmann.

**Cómo, casi sin costo extra**: cada persona de prueba de UVA/Padova y mGIPsim ya ajusta su gemelo en la
preparación. Basta con **guardar, por persona**:
- el error del ajuste (RMSD);
- el pronóstico a 2 h contra la persistencia, en 3 días del historial no usados en el ajuste;
- la respuesta del gemelo a 1 U contra la de la persona.

Después, en el análisis, se cruza la **calidad del gemelo** con la **ganancia del MPC** sobre la calculadora.
Si la ganancia cae cuando el gemelo es malo, el resultado es honesto y explicable. Además sugiere una regla práctica:
«usar el MPC solo si el gemelo pasa una validación».

> **Para la IA**
> - **R2** lo implementa S0, porque toca la preparación de las personas: agrega esas métricas a la preparación de
>   `ExternalWorld` y una columna por persona en el CSV o un archivo aparte por tramo. Las fases lo
>   generan solas.
> - **R1** es una sesión aparte, **SR (Kevin)**, que se puede correr en paralelo con las fases porque no usa los mismos
>   mundos. Necesita las credenciales como variables de entorno. Entregable: `resultados/gemelo_datos_reales/resultados_replay_real.md`, con
>   una tabla por modelo y persona y una conclusión de qué modelo se parece más a los datos reales y en qué.

---

## 3. Costos, piloto y N

**La GPU no sirve para esto.** Todo el código corre en CPU, compilado con numba. Pasarlo a GPU tomaría días y podría
introducir errores. Lo que manda es el número de núcleos: 6 sesiones de 4 núcleos son unos 24 núcleos, es decir
≈ 960 núcleo·horas en 48 h con 85 % de uso efectivo.

**Costos medidos** el 2026-11-22 en un contenedor de la nube de 4 núcleos (69 tareas, núcleo·segundos de CPU,
`REVISION.md`):

| Qué | Cohorte | UVA/Padova | mGIPsim |
|---|---|---|---|
| Un día del MPC (mediana; máximo) | 3,8 s (5,4) | 3,1 s (3,3) | 4,9 s (9,1) |
| Un día de una calculadora | 0,1 s | 0,7 s | 0,1 s |
| Preparar una persona nueva (titulación, historial, gemelo) | — (≈ 150 s con la titulación de «anclar todo») | 80–150 s | 80–150 s |
| Calibrar una calculadora | 5 s | incluida | incluida |

Son unas 10 veces menos que lo que suponía este plan (50 s por día del MPC). En la Fase 6 se midió ≈ 0,9 s por
decisión, ≈ 35 s por día, probablemente en otro computador.

**Estimación con 30 días por persona.** Se cuenta la batería después de S0: T11, T12 y las calculadoras sin alarmas
de noche. Por persona quedan ≈ 330 días del MPC y ≈ 450 de calculadoras en la cohorte, 210 y 340 en UVA/Padova, y
350 y 480 en mGIPsim. Como `MPC noche` y el arreglo de B1 aún no existen, se usa **el doble** del costo medido del
MPC:

| Mundo | núcleo·h por persona | 100 personas por sesión: horas de reloj (4 núcleos, 85 % de uso) |
|---|---|---|
| Cohorte | 0,81 | ≈ 24 h |
| UVA/Padova | 0,46 | ≈ 14 h |
| mGIPsim | 1,04 | ≈ 31 h |

**Medición por persona (2026-11-22)**, con la batería final (incluidos los 4 candidatos de la noche) y la población
amplia, contando los días que le tocan a cada persona (`pruebas_finales/persona.py: plan_persona`): **0,47 núcleo·h**
en la cohorte, **0,35** en UVA/Padova y **0,63** en mGIPsim. Es menos que la estimación de arriba, porque las pruebas de ejercicio solo usan los
días con ejercicio y las de sensibilidad solo el 20 % de las personas.

**Decisión: fases de personas nuevas, 30 días por persona** (`pruebas_finales/fases.py`):

| Fase | Personas por mundo | núcleo·h (medido – doble) | Modal (USD) | Reloj en Modal | Reloj en 4 núcleos, por mundo |
|---|---|---|---|---|---|
| 0 · piloto (ajuste) | 3 | 3–5 | < 1 | < 1 h | ≈ 1 h |
| 1 · exploración | 100 | 144–289 | 10–20 | 2–4 h | 10–38 h |
| 2 · pulido | 200 más | 289–578 | 20–40 | 4–8 h | — |
| 3–5 · opcionales | 200 más c/u | 289–578 c/u | 20–40 c/u | 4–8 h c/u | — |

Con Modal, las fases 0 a 2 caben con holgura en las 48 h (≈ 7–13 h de reloj). Lo que limita es el crédito gratuito
de 30 USD al mes (`INSTRUCCIONES.md`, paso 6). Sin Modal, una sesión de 4 núcleos por mundo hace la fase 1 y, con
suerte, parte de la 2.

> **Para la IA (S0)**
> 1. Cuando el MPC final esté listo (noche, B1, anclaje, T11, T12), corre la fase 0 en este computador:
>    `python pruebas_finales/fases.py --fase 0 --local --procesos 4`.
> 2. Revisa `resultados/prueba_final_piloto/fase0/*/personas.csv`. Si la CPU por persona supera el doble de la
>    medición de arriba, anótalo en la bitácora y ajusta la tabla. No bajes los 30 días: las metas por persona los
>    necesitan.
> 3. Escribe «S0 TERMINADA» en la bitácora y haz push a `pruebas-finales`.

---

## 4. La batería de pruebas

Las prioridades deciden el orden y qué se recorta si falta tiempo: A es imprescindible, B importante y C deseable.

**Dos tipos de prueba.** Las de **desempeño y robustez** (T1 a T6, T8 a T11) corren en todas las personas del tramo,
con los parámetros que elegimos en las pruebas anteriores y en la validación de S0. Las de **sensibilidad** (T7 y T12)
prueban los *otros* valores de esos parámetros solo en **20 personas por tramo** (40 por mundo). Sirven para mostrar
que los valores elegidos son los mejores según las simulaciones, o cuánto cuesta cambiarlos. Con 40 personas los
intervalos son anchos: se reportan como sensibilidad, no como prueba definitiva.
`python pruebas_finales/correr.py --listar --mundo <mundo>` muestra las estrategias exactas. En los mundos `uva` y
`mgipsim`, el MPC y la calculadora inteligente de referencia van **anclados** a la terapia titulada.

| ID | Prueba | Tipo | Mundos | Prioridad |
|---|---|---|---|---|
| T1 | **Base**: MPC final contra todas las calculadoras | Desempeño | los 3 | A |
| T2 | **Rescate fijo** de 15 g (`MPC final`) contra cantidad elegida (`MPC mejor`) | Mejora | los 3 | A |
| T3 | **Noche**: tope de 0,1 rescates nocturnos esperados | Realismo | los 3 | A |
| T4 | **Anuncio del ejercicio**: escala de anticipación: al inicio del día (6:00), 180, 90 y 45 min antes, o sin anunciar | Robustez | cohorte, mgipsim | A |
| T11 | **Noche**: 4 candidatos de `MPC noche` (tope de rescates al dormir 0,1 o 0,05; alarma nocturna 75, 70 o 65; colación reservada) contra las calculadoras que no despiertan. La fase 1 elige uno (`METAS.md`, sección 7) | Realismo | los 3 | A |
| T5 | **Qué anunciar**: solo hora y tipo | Realismo | cohorte, mgipsim | B |
| T6 | **Desvíos**: la sesión no ocurre o se atrasa | Robustez | cohorte, mgipsim | B |
| T7 | **Límite por decisión de 6 % y 8 %** (el elegido es 4 %) | Sensibilidad | los 3, solo 20 personas por tramo | B |
| T8 | **Comidas corridas u omitidas** | Robustez | cohorte, uva | B |
| T9 | **Sensor peor**: más retardo y ruido | Robustez | cohorte | C |
| T10 | **Calculadoras sin alarmas de noche**: ahora dentro de T1 (habitual, inteligente anclada y reglas) | Comparador | los 3 | A, en T1 |
| T12 | **Personalización**: rescates, colaciones, 4 comidas, dormir 23:30 (sobre `MPC noche` por defecto) y umbral de la colación al dormir de la calculadora | Sensibilidad | los 3, 20 % de las personas (`k % 5 == 0`) | B |

**Días**: 30 por persona. Cohorte, 30 días con el tipo que le toca según su perfil; UVA/Padova, 30 días sin
ejercicio; mGIPsim, 6 días por cada uno de los 5 tipos. T4 a T6 usan solo los días con ejercicio.

**T4, escala de anticipación.** La persona decide cuándo anuncia la sesión. Con 6 pacientes, el anuncio sirvió porque
el MPC baja el bolo de la comida previa, y avisar 45 min antes dio lo mismo que no avisar
(`resultados/ejercicio/ejercicio_resumen.md`). Las sesiones empiezan 1 a 2 h después de una comida, así que:
180 min antes llega siempre antes de ese bolo, 90 min antes a veces sí y a veces no, y 45 min antes nunca. La
pregunta es cuánto antes hay que avisar para que sirva. Anunciar **días antes** se trata como el anuncio de las 6:00:
ninguna decisión del MPC mira más allá del día (su horizonte más largo termina a las 7:00 desde la hora de dormir).

---

## 5. Lanzar las fases

Todo está en **`pruebas_finales/INSTRUCCIONES.md`**:
- la preparación del computador y de Modal;
- los comandos de cada fase y qué revisar;
- el calendario de 48 h;
- qué hacer si Modal falla (`fases.py --local`, una sesión por mundo);
- un mensaje para la IA que acompaña a quien corre.

Resultados: `resultados/prueba_final/fase<N>/<mundo>_<desde>-<hasta>/`, en la rama `pruebas-finales/resultados`.

## 6. Al final: unir y analizar (una sesión, después de las 48 h)

> **Para la IA**
> 1. Fusiona en `pruebas-finales` la rama `pruebas-finales/resultados` (y las de cada mundo, si se corrió sin Modal).
> 2. `python pruebas_finales/unir.py` y `python pruebas_finales/analizar.py --carpeta final/todo`. El análisis es
>    **por prueba** y con las metas de `METAS.md`: no uses el reporte global de `scripts/control_mpc/bench.py`, que junta todas
>    las estrategias (`REVISION.md`, B2).
> 3. Para cada prueba y mundo: TIR, bajo 70 promedio y del peor 10 % de los pacientes, bajo 54, rescates,
>    colaciones, bolos, **noches con algún despertar** y despertares por 100 noches, Δ TIR con intervalo de 95 %. En
>    T4 a T6, además, bajo 70 en la ventana del ejercicio: desde que empieza la sesión hasta 4 h después.
> 4. Separa por subgrupo: perfil de ejercicio en `cohorte`, grupo de edad en `uva`, tipo de sesión en `mgipsim`.
> 5. Escribe `resultados/prueba_final/resultados_pruebas_finales.md`, con una sección por prueba: qué se preguntaba, la tabla, la
>    respuesta en una frase y si confirma lo visto con pocos pacientes (`archivo/experimentos_intermedios/experimentos_y_objetivos.md`). Agrega
>    figuras como las de `archivo/scripts/informe_final_figuras.py`.
> 6. Con cientos de pacientes los intervalos se achican: distingue las diferencias estadísticamente claras de las
>    clínicamente relevantes, como menos de 1 punto de TIR.
> 7. Actualiza `archivo/planes_y_bitacoras/tareas_pendientes.md` y abre un PR de `pruebas-finales` a `main`.

---

## 7. Lista de entrega

- [x] Rama `pruebas-finales` con las tres ramas fusionadas y `pytest` en verde.
- [x] Anclaje, cohorte de UVA/Padova, corredor por tramos y script de unión.
- [x] S0: noche (2.1–2.2), personalización (2.3), `MPC noche` elegido con días de ajuste, tope de dosis y fases.
- [x] Fases 0, 1 y 2 completas en los tres mundos (300 personas por mundo); fases 3 a 5 no se corrieron.
- [x] R1: `resultados/gemelo_datos_reales/resultados_replay_real.md` (los tres modelos contra datos reales de la plataforma).
- [x] R2: calidad del gemelo por persona (`gemelo.csv` en cada fase), cruzada con la ganancia del MPC en `resultados/prueba_final/resultados_pruebas_finales.md`.
- [x] `resultados/prueba_final/resultados_pruebas_finales.md` con figuras (fusionado directo en `main`).
