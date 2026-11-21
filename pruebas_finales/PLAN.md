# Pruebas finales del MPC: plan paso a paso

Rama de trabajo: **`pruebas-finales`**. Las pruebas corren en **sesiones de Claude Code en la nube**, de 4 núcleos
cada una, con un plazo de **48 horas de cómputo**. Hay 7 sesiones en total:

| Sesión | Quién la lanza | Qué hace | Cuándo |
|---|---|---|---|
| **S0 · implementación** | Kevin | Pasos 2 y 3: implementa lo que falta (noche y personalización), verifica, corre el piloto y fija N | primero; las demás esperan a que termine |
| **S1 · cohorte, tramo 1** | Kevin | Paso 5: cohorte de Deichmann, pacientes 0 a N/2 | cuando S0 avisa que está listo |
| **S2 · UVA/Padova, tramo 1** | Kevin | UVA/Padova, personas 0 a N/2 | ídem |
| **S3 · mGIPsim, tramo 1** | Kevin | mGIPsim, personas 0 a N/2 | ídem |
| **S4 · cohorte, tramo 2** | **Vicente** | cohorte de Deichmann, pacientes N/2 a N | ídem |
| **S5 · UVA/Padova, tramo 2** | **Vicente** | UVA/Padova, personas N/2 a N | ídem |
| **S6 · mGIPsim, tramo 2** | **Vicente** | mGIPsim, personas N/2 a N | ídem |

**Vicente: tu parte son las sesiones S4, S5 y S6.** En la sección 5 está el mensaje exacto para pegar al abrir cada
una. No necesitas hacer nada más: cada sesión vigila su corrida, la relanza si se cae y sube sus resultados a su
propia rama.

Todo lo que se mide aquí es **simulado**. Ningún resultado de este plan es una prueba clínica.

---

## 0. Qué queremos responder y reglas para todas las sesiones

Repetimos con **muchos más pacientes** las pruebas que hicimos con 6 a 96 pacientes, en tres simuladores:

| Mundo | Modelo de la persona | Ejercicio | Para qué sirve |
|---|---|---|---|
| `cohorte` | Deichmann con efectos ocultos (glucagón, sensibilidad que varía en el día, absorción con ejercicio), sorteada alrededor de los 6 pacientes del mundo de prueba, en 3 perfiles de ejercicio | sí | mismo modelo que el gemelo, con efectos que el gemelo no conoce |
| `uva` | UVA/Padova 2008 (simglucose): 30 personas originales y una cohorte sorteada alrededor de ellas | **no** | otra fisiología, sin ejercicio |
| `mgipsim` | Hovorka extendido de py-mgipsim: 20 personas originales y una cohorte sorteada | **sí, por frecuencia cardíaca** | otra fisiología, con ejercicio |

Para cada prueba se pregunta lo mismo, en este orden:
1. **Hipoglucemia**: ¿bajo 70 ≤ 4 % y bajo 54 ≤ 1 %, también en el peor 10 % de los pacientes?
2. **Carga realista**: ¿≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día? Y ahora también: **¿cuántas noches
   despierta a la persona?** **Meta: a lo más 10 % de las noches con algún despertar.** El doctor dijo que despertar
   «solo a veces ocurre», sin dar un porcentaje, y el equipo fijó 10 %.
3. **Tiempo en rango** contra la mejor calculadora de ese mundo: diferencia pareada, con intervalo de 95 % que
   remuestrea pacientes completos.

> **Para la IA (reglas que valen en todas las sesiones)**
> - Antes de empezar, lee este archivo completo, `docs/experimentos_y_objetivos.md`, `docs/tareas_pendientes.md`,
>   `docs/simuladores_externos.md` y `docs/ejercicio_resumen.md`.
> - **Nunca** subas a git `datos_locales/`, `secrets/`, `.env` ni datos de participantes. Solo resultados agregados
>   (`docs/experimentos/**/runs.csv`, documentos y figuras).
> - Las pruebas finales usan semillas de **evaluación**. Las de **ajuste** (`--semillas ajuste`) son solo para elegir
>   o arreglar algo antes, en S0, y así queda escrito.
> - No cambies una estrategia después de ver sus resultados de evaluación. Si algo está roto, detente, anótalo en
>   `pruebas_finales/BITACORA.md` y pregunta.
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
      `--desde/--hasta` define el tramo. Cada tramo guarda en `docs/experimentos/final/<mundo>_<desde>-<hasta>/`, y
      la calibración de la cohorte va a un archivo por tramo, para que las ramas no choquen.
- [x] `pruebas_finales/correr_tramo.sh` (prioridades A, B y C en orden) y `pruebas_finales/unir.py` (junta los
      tramos y revisa que no haya días repetidos).
- [x] Pruebas en `tests/test_pruebas_finales.py`.
- [x] Fusionada también `claude/peaceful-meitner-7eyf7a`: revisión de mGIPsim, cohorte sorteada con basal plausible
      (8–60 U/día) y replays del gemelo por perfil (`docs/replay_perfiles_mgipsim.md`). El gemelo le gana a la
      persistencia en mGIPsim solo por poco: 5–15 %.
- [ ] `docs/rangos_parametros.md`: rangos de la literatura para los parámetros personalizables y una prueba rápida
      de si un ajuste del gemelo informado por la literatura mejora el replay de mGIPsim. Lo prepara un subagente en
      la rama `rangos-parametros`; S0 lo usa en 2.3.
- [ ] Piloto con días de ajuste: verificar el anclaje en mGIPsim y medir tiempos. **No se corrió**: lo hace S0
      (paso 3).

---

## 2. S0 · Implementar lo que falta: la noche y la personalización

Hoy, en el mundo de prueba, la persona despierta en la **mitad de las noches**, tanto con el MPC como con la
calculadora inteligente (`docs/resultados_fase3_evaluacion.md`). Además, las calculadoras de reglas que usa la gente
**no despiertan a nadie**: si no hay alarma, la persona duerme, aunque eso cueste tiempo en rango. La comparación
justa de noche es contra eso.

### 2.1 Calculadoras realistas de noche

- Las calculadoras de **reglas** y la **habitual** corren **sin alarmas de noche** (`night_alarms=False`) como
  comparador principal. La versión con alarma queda solo como referencia.
- Agregar una regla clínica simple a la hora de dormir: «si la glucosa al dormir es menor que 120 mg/dL, comer 15 g»,
  como variante «calculadora + colación al dormir».

### 2.2 El MPC minimiza los despertares esperados

Ideas que ya se discutieron (`docs/tareas_pendientes.md`, sección 1):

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
documentados en `docs/tareas_pendientes.md`, sección 5:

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
> 2. **Elige los parámetros de la noche con días de AJUSTE**: 30 pacientes de la cohorte, 2 días cada uno, con
>    variantes de `wake_limit_night` (0,05, 0,1 y 0,2), `wake_weight`, colación reservada sí o no y umbral nocturno
>    75, 70 y 65.
>    Criterio, en orden: bajo 70 del día ≤ 4 %, noches con algún despertar lo más bajo posible, y TIR. Repite con
>    10 personas de mGIPsim para verificar que la elección se sostiene. Escribe la elección y la tabla en la
>    bitácora y congélala como preset **`MPC noche`**.
> 3. Verifica el anclaje en mGIPsim con días de ajuste: personas 0, 2, 6 y 11 (las del diagnóstico de
>    `docs/compatibilidad_mpc_mgipsim.md`), T1 y T2. Criterio: con `MPC final anclado`, bajo 70 promedio ≤ 4 %. Si no
>    se cumple, detente y pregunta. Revisa también que las personas sorteadas de UVA/Padova tengan glucosa basal entre
>    80 y 180 mg/dL y que su terapia titulada no deje más de 10 % bajo 70 en su historial. Reemplaza las que no
>    cumplan y anota cuántas fueron.
> 4. Agrega a `battery()` en `pruebas_finales/correr.py`:
>    - en T1, las calculadoras de reglas y la habitual **sin alarmas de noche** como comparador principal;
>    - **T11** (prioridad A): `MPC noche` y «calculadora + colación al dormir»;
>    - **T12** (prioridad C): personalización. Las variantes de 2.3, de a una, sobre `MPC noche` y sobre la
>      calculadora inteligente, **solo en los primeros 50 pacientes de cada tramo**: usa un `--hasta` interno o una
>      lista de sujetos.
> 5. Corre el **piloto** (paso 3) y fija N. Actualiza la tabla de la sección 5 con los tramos exactos.
> 6. `pytest`, commit y push a `pruebas-finales`. Escribe en la bitácora «S0 TERMINADA: N = …» y avisa a Kevin para
>    que se lancen S1 a S6.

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

Relación con `docs/tareas_pendientes.md`. Al terminar, márcalas allí con el documento de resultados.

| Tarea pendiente | Dónde se cubre |
|---|---|
| Noches con algún despertar bajo 10 % · meta de despertares esperados · colación especial al dormir · más varianza de noche | 2.2 y T11 |
| Comparar contra calculadoras que no despiertan · «noches con algún despertar» como meta | 2.1, T1, T10 y T11 |
| Umbral de la alarma nocturna (consultar con el doctor) | 2.2.5: solo como variante de sensibilidad |
| Anuncio planificado del ejercicio · ejercicio sin anunciar o que no ocurre | ya probado con 6 pacientes (`docs/ejercicio_resumen.md`); aquí T4 a T6 con cientos de pacientes y en mGIPsim |
| py-mgipsim como tercer mundo · cohorte más grande · replay con muchos pacientes de UVA/Padova | mundos `mgipsim`, `cohorte` y `uva` con N pacientes |
| Parámetros de entrada por persona y sus riesgos | 2.3 y T12 |
| Ajustar la insulina basal con un lazo lento | **opcional**: solo si S0 termina con tiempo; variante T13 de prioridad C |
| Validar la conversión FC → ejercicio · otras bases de datos · P001 · identificabilidad | **no** son simulaciones: quedan fuera de estas 48 h |

---

## 3. Costos, piloto y N

**La GPU no sirve para esto.** Todo el código corre en CPU, compilado con numba. Pasarlo a GPU tomaría días y podría
introducir errores. Lo que manda es el número de núcleos: 6 sesiones de 4 núcleos son unos 24 núcleos, es decir
≈ 960 núcleo·horas en 48 h con 85 % de uso efectivo.

Costos medidos con 4 núcleos:

| Qué | Costo |
|---|---|
| Un día del MPC final, mundo de Deichmann, noche tranquila | ≈ 50 núcleo·segundos |
| Un día de una calculadora | unos pocos núcleo·segundos |
| Calibrar una calculadora de un paciente | ≈ 13 núcleo·minutos |
| Preparar una persona de UVA/Padova o mGIPsim (titulación, historial de 28 días y ajuste del gemelo) | se mide en el piloto |

**Estimación**: por paciente y mundo, con unas 15 estrategias del MPC y 5 días, ≈ 1,2 núcleo·horas. Por sesión de
4 núcleos (≈ 160 núcleo·horas): **≈ 100 pacientes por sesión**, es decir **N ≈ 200 por mundo** con 2 sesiones por
mundo.

> **Para la IA (S0)**
> 1. Piloto con días de **ajuste**: 4 pacientes por mundo, todas las prioridades, 1 día por tipo:
>    `python pruebas_finales/correr.py --mundo <mundo> --desde 0 --hasta 4 --semillas ajuste --procesos 4`.
> 2. Con los tiempos del log (`[x min] k/N`), calcula los núcleo·segundos por día de cada estrategia y el costo de
>    preparar a una persona. Escríbelo en la bitácora.
> 3. Elige N entre 100, 200, 300 y 400 por mundo: el mayor que deje **25 % de holgura** en 48 h con 2 sesiones por
>    mundo. Si ni 100 cabe, saca primero la prioridad C, después B.
> 4. Escribe los tramos en la sección 5 y haz push.

---

## 4. La batería de pruebas

Las prioridades deciden el orden y qué se recorta si falta tiempo: A es imprescindible, B importante y C deseable.
`python pruebas_finales/correr.py --listar --mundo <mundo>` muestra las estrategias exactas. En los mundos `uva` y
`mgipsim`, el MPC y la calculadora inteligente de referencia van **anclados** a la terapia titulada.

| ID | Prueba | Tipo | Mundos | Prioridad |
|---|---|---|---|---|
| T1 | **Base**: MPC final contra todas las calculadoras | Desempeño | los 3 | A |
| T2 | **Rescate fijo** de 15 g (`MPC final`) contra cantidad elegida (`MPC mejor`) | Mejora | los 3 | A |
| T3 | **Noche**: tope de 0,1 rescates nocturnos esperados | Realismo | los 3 | A |
| T4 | **Anuncio del ejercicio**: al inicio del día, 45 min antes o sin anunciar | Robustez | cohorte, mgipsim | A |
| T11 | **Noche, versión nueva**: `MPC noche` contra calculadoras que no despiertan (S0 la agrega) | Realismo | los 3 | A |
| T5 | **Qué anunciar**: solo hora y tipo | Realismo | cohorte, mgipsim | B |
| T6 | **Desvíos**: la sesión no ocurre o se atrasa | Robustez | cohorte, mgipsim | B |
| T7 | **Límite de 6 %** por decisión | Sensibilidad | los 3 | B |
| T8 | **Comidas corridas u omitidas** | Robustez | cohorte, uva | B |
| T9 | **Sensor peor**: más retardo y ruido | Robustez | cohorte | C |
| T10 | **Calculadoras sin alarmas de noche** | Comparador | los 3 | C (S0 la sube a A dentro de T1) |
| T12 | **Personalización**: rescates, colaciones, comidas, hora de dormir (S0 la agrega) | Sensibilidad | los 3, primeros 50 pacientes por tramo | C |

**Días**: cohorte, 5 días por paciente con el tipo que le toca según su perfil; UVA/Padova, 3 días sin ejercicio;
mGIPsim, 1 día por cada uno de los 5 tipos. T4 a T6 usan solo días con ejercicio.

---

## 5. Lanzar las sesiones S1 a S6

Cuando S0 escriba «S0 TERMINADA» en la bitácora, cada persona abre sus sesiones en
[claude.ai/code](https://claude.ai/code), con el repositorio `kevintegrales/dt1_capstone`, y pega el mensaje
correspondiente. **Tramos** (S0 los ajusta según el piloto; por defecto N = 200 por mundo):

| Sesión | Quién | Mundo | Desde | Hasta | Rama de resultados |
|---|---|---|---|---|---|
| S1 | Kevin | cohorte | 0 | 100 | `pruebas-finales/cohorte-0-100` |
| S2 | Kevin | uva | 0 | 100 | `pruebas-finales/uva-0-100` |
| S3 | Kevin | mgipsim | 0 | 100 | `pruebas-finales/mgipsim-0-100` |
| S4 | **Vicente** | cohorte | 100 | 200 | `pruebas-finales/cohorte-100-200` |
| S5 | **Vicente** | uva | 100 | 200 | `pruebas-finales/uva-100-200` |
| S6 | **Vicente** | mgipsim | 100 | 200 | `pruebas-finales/mgipsim-100-200` |

**Mensaje para pegar** (cambiando `<mundo>`, `<desde>` y `<hasta>` por los de la tabla):

```text
Eres la sesión trabajadora de las pruebas finales del capstone. Lee pruebas_finales/PLAN.md (secciones 0 y 6) en la
rama pruebas-finales. Tu tramo: mundo <mundo>, pacientes <desde> a <hasta>.
1. Crea la rama pruebas-finales/<mundo>-<desde>-<hasta> desde origin/pruebas-finales e instala con pip install -e ".[dev]".
2. Lanza: setsid nohup bash pruebas_finales/correr_tramo.sh <mundo> <desde> <hasta> 4 > pruebas_finales/logs/<mundo>_<desde>-<hasta>.log 2>&1 &
3. Vigila la corrida con una espera en segundo plano de a lo más 2 horas, y repítela hasta que el log diga FIN TRAMO.
   Cada vez que despiertes: revisa el log, haz commit y push solo de docs/experimentos/final/<mundo>_<desde>-<hasta>/
   (y del archivo de calibración de tu tramo, si existe) y anota el avance en pruebas_finales/BITACORA.md.
   Si el proceso murió o el contenedor se reinició, relánzalo con el mismo comando: reanuda donde quedó.
4. No cambies código ni estrategias. Si aparece un error que no se resuelve relanzando, anótalo en la bitácora, haz
   push y detente.
5. Al terminar, haz push y responde con una línea: tramo, días simulados, horas y errores.
```

> **Para la IA (trabajadora)**: el mensaje de arriba es tu tarea completa. Si la hora estimada de término pasa de
> 44 h desde que empezaste, deja que termine la prioridad en curso y no empieces la siguiente: el script corre A, B y C
> en ese orden.

---

## 6. Al final: unir y analizar (una sesión, después de las 48 h)

> **Para la IA**
> 1. Fusiona en `pruebas-finales` todas las ramas `pruebas-finales/<mundo>-<desde>-<hasta>`. No chocan: cada una
>    tiene su propia carpeta y su propio archivo de calibración.
> 2. `python pruebas_finales/unir.py` y `python scripts/bench.py --experimento final/todo --reporte`.
> 3. Para cada prueba y mundo: TIR, bajo 70 promedio y del peor 10 % de los pacientes, bajo 54, rescates,
>    colaciones, bolos, **noches con algún despertar** y despertares por 100 noches, Δ TIR con intervalo de 95 %. En
>    T4 a T6, además, bajo 70 en la ventana del ejercicio: desde que empieza la sesión hasta 4 h después.
> 4. Separa por subgrupo: perfil de ejercicio en `cohorte`, grupo de edad en `uva`, tipo de sesión en `mgipsim`.
> 5. Escribe `docs/resultados_pruebas_finales.md`, con una sección por prueba: qué se preguntaba, la tabla, la
>    respuesta en una frase y si confirma lo visto con pocos pacientes (`docs/experimentos_y_objetivos.md`). Agrega
>    figuras como las de `scripts/informe_final_figuras.py`.
> 6. Con cientos de pacientes los intervalos se achican: distingue las diferencias estadísticamente claras de las
>    clínicamente relevantes, como menos de 1 punto de TIR.
> 7. Actualiza `docs/tareas_pendientes.md` y abre un PR de `pruebas-finales` a `main`.

---

## 7. Lista de entrega

- [x] Rama `pruebas-finales` con las tres ramas fusionadas y `pytest` en verde.
- [x] Anclaje, cohorte de UVA/Padova, corredor por tramos y script de unión.
- [ ] S0: noche (2.1–2.2), personalización (2.3), `MPC noche` elegido con días de ajuste, piloto y N.
- [ ] S1 a S6: prioridad A completa en los tres mundos; B y C hasta donde alcance.
- [ ] `docs/resultados_pruebas_finales.md` con figuras y PR a `main`.
