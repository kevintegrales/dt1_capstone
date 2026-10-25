# El MPC explicado paso a paso

Este documento explica **qué se programó en `mpc/`, por qué y cómo sabemos que funciona**.
Acompaña al [plan del MPC](plan_mpc.md) y a los [resultados en lazo cerrado](resultados_mpc.md).
Los números se generan con scripts: si cambia el código, se vuelven a calcular.

---

## 0. En una página

**Qué es.** Un paquete de Python, `mpc`, que en cada evento del día recomienda cuánta insulina
inyectar, cuándo, o cuántos carbohidratos comer. Usa el simulador `t1dsim` como gemelo digital,
sin cambiar sus ecuaciones.

**Cómo decide** (Propuesta secc. 7; Informe 5.3):

1. **Estima el estado oculto** del paciente con un filtro de Kalman (UKF) que corrige el gemelo con cada lectura de CGM.
2. **Enumera las acciones** (dosis × carbohidratos, y en comidas el instante del bolo) y descarta las que prohíbe el escudo de seguridad.
3. **Simula cada acción en escenarios inciertos**: error de la foto, absorción de la comida, ejercicio real, parámetros del paciente y estado actual.
4. **Elige** la que deja menos tiempo sobre 180 mg/dL entre las que tienen una probabilidad de hipoglicemia certificada bajo ε.
5. **Explica** la recomendación con la trayectoria prevista.

**Resultados** (6 pacientes virtuales, 60 días en el mundo de prueba; [secc. 9](#9-evaluación-en-lazo-cerrado)):

- **El MPC casi elimina la hipoglicemia.** Nunca bajó de 54 mg/dL, y el tiempo bajo 70 quedó en 0,2–0,6 % en promedio. La calculadora calibrada tuvo 4,4 % bajo 70 y 0,8 % bajo 54, y pasó la meta en 2 de 6 pacientes.
- **A cambio, el MPC deja más tiempo sobre 180.** Con ε = 5 % (el valor de la Propuesta), el TIR es 55 % contra 73 % de la calculadora. Con ε = 40 %, el TIR sube a 69 % y el tiempo bajo 70 sigue en 0,6 %.
- **El criterio del Informe no se cumple.** Ninguna versión del MPC logra más TIR que la calculadora sin más hipoglicemia. Con ε = 40 %, el MPC cumple las metas clínicas (TBR ≤ 4 %, < 54 ≤ 1 %, TAR ≤ 25 %) en 3 de 6 pacientes; la calculadora, en 1 de 6.
- **Es rápido.** Mediana de 0,1 s por decisión, p95 de 0,5 s y máximo de unos 6 s, en un solo núcleo.
- **Con datos reales (HUPA-0027),** el filtro de Kalman mejora el pronóstico del gemelo, pero todavía no supera a la persistencia («la glucosa seguirá igual»). Antes de recomendar con datos reales hay que mejorar la personalización.

**Qué perilla mueve el resultado:** ε, la probabilidad de hipoglicemia que se acepta por decisión. Es una decisión clínica: se discute con el médico con la frontera TIR–TBR de la secc. 9.

---

## 1. Mapa de archivos

| Archivo | Qué hace |
|---|---|
| `mpc/config.py` | Todos los números con nombre: escenarios, horizontes, escudo, calculadora, filtro |
| `mpc/events.py` | Eventos de decisión y su horizonte |
| `mpc/actions.py` | Acciones: dosis, carbohidratos e instante del bolo |
| `mpc/record.py` | Lo que el asesor sabe del paciente (solo lo registrado): IOB, COB, pendiente del CGM… |
| `mpc/calculator.py` | Calculadora de bolo con las reglas de ejercicio de Riddell (línea base y política base) |
| `mpc/calibration.py` | Calibración del ICR y del CF de la calculadora para cada paciente |
| `mpc/shield.py` | Escudo de seguridad: qué acciones se descartan y por qué |
| `mpc/estimation.py` | Estimación del estado: reconstrucción + UKF + test NIS + observabilidad |
| `mpc/forecast.py` | Pronóstico con el UKF sobre días de datos reales |
| `mpc/scenarios.py` | Escenarios con números aleatorios comunes |
| `mpc/rollout.py` | Simula acciones × escenarios con la política base, por lotes |
| `mpc/controller.py` | Selección en dos etapas con Clopper–Pearson, desempate y explicación |
| `mpc/strategies.py` | Estrategias intercambiables: MPC y calculadora |
| `mpc/closed_loop.py` | Un día en lazo cerrado con el paciente del mundo de prueba |
| `mpc/virtual_patients.py` | Cohorte de evaluación y su paciente «real» |
| `scripts/mpc_evaluation.py` | Evaluación completa → `docs/resultados_mpc.md` |
| `scripts/mpc_decision_figure.py` | Figura de una decisión |
| `tests/test_mpc_*.py` | Pruebas automáticas del MPC |

---

## 2. Cuándo decide y qué puede recomendar

**Eventos** (Propuesta secc. 4; Informe A.2):

| Evento | Cuándo | Acciones | Horizonte |
|---|---|---|---|
| Comida | Al anunciarla, con los gramos estimados por foto | dosis × carbohidratos × instante del bolo (ahora, en 15 o en 30 min) | 5 h |
| Antes del ejercicio | 45 min antes de una sesión planificada | dosis × carbohidratos | hasta el fin de la sesión + 4 h |
| Revisión | Cada 30 min; «esperar» es una acción más | dosis × carbohidratos | 5 h |
| Alarma | Si el pronóstico baja de 70 en 30 min o el CGM ya está bajo 70 | solo carbohidratos | 3 h |
| Hora de dormir | 22:30 | dosis × carbohidratos | hasta las 7:00 |

Si una sesión de ejercicio empieza dentro del horizonte, este se alarga hasta 4 h después de
la sesión, para ver la caída posterior.

**Acciones.**

- Dosis de 0 a 10 U, en pasos del lápiz (1 U). En comidas, el tope sube si la calculadora pide más.
- Carbohidratos extra: 0, 10, 15, 20, 30 o 45 g.

Son 66 acciones en una revisión y hasta 198 en una comida. Con dosis 0 el instante no importa,
así que en una comida hay 186 acciones distintas.

---

## 3. El escudo de seguridad

Reglas duras que se aplican **antes** de simular. Cada acción descartada queda con su motivo.
Los valores son puntos de partida: **se deben acordar con el médico**.

| Regla | Valor |
|---|---|
| Sin corrección si el CGM está bajo 90 mg/dL o bajando (pendiente < −1 mg/dL/min) | 90; −1 |
| Solo se corrige sobre este CGM (evita microcorrecciones) | 150 mg/dL |
| En una comida con CGM bajo o bajando: solo el bolo de los carbohidratos, sin corrección | — |
| Tiempo mínimo desde el último bolo para corregir | 120 min |
| Tope de insulina activa para correcciones | 0,7 × basal diaria |
| Máximo de inyecciones al día (limita correcciones; nunca el bolo de una comida) | 8 |
| Carbohidratos extra al día (los rescates nunca se bloquean) | 60 g |
| Tras fuerza o intervalos (3 h): corrección solo sobre 250 mg/dL y a lo más la mitad de la de la calculadora | — |
| En una alarma no se inyecta | — |

---

## 4. La calculadora de bolo (línea base y política base)

$$\text{bolo} = \frac{CH}{ICR} + \frac{G - 120}{CF} - IOB,$$

redondeado al lápiz y nunca negativo. La IOB se calcula con la cinética subcutánea del propio
modelo, solo con las dosis registradas. Las reglas de ejercicio son las de Riddell et al. (2017):

| Intensidad de la sesión que viene (próximas 3 h) | Reducción del bolo, 30 min | 60 min |
|---|---|---|
| ~25 % VO₂máx | 25 % | 50 % |
| ~50 % VO₂máx | 50 % | 75 % |
| ~75 % VO₂máx | 75 % | 75 % |
| ≥ 80 %, intervalos o fuerza | 0 % | 0 % |

Además:

- carbohidratos antes del ejercicio: 15 g si el CGM está bajo 90 y 10 g si está entre 90 y 124;
- rescate de 15 g si el CGM baja de 70 (regla de los 15);
- corrección si el CGM pasa de 200 y pasaron 3 h desde el último bolo;
- colación al dormir si el CGM está bajo 120 (20 g si hubo ejercicio de tarde).

**Calibración por paciente** (`mpc/calibration.py`). Una línea base mal ajustada haría que el
MPC pareciera mejor de lo que es. Por eso el ICR y el CF de cada paciente se eligen en su gemelo,
en días distintos de los de evaluación. Se parte de las reglas del 500 y del 1800 y se recorre
una grilla amplia. Se elige el par con más TIR que deja TBR < 70 ≤ 4 %.

---

## 5. Estimar lo que el CGM no mide: el filtro de Kalman

El CGM mide una sola cosa (la glucosa intersticial). El modelo tiene 14 estados. ¿Cómo sabe el
MPC «dónde está» el paciente?

**Dos piezas** (Propuesta secc. 7):

1. **Reconstrucción por simulación.** Los estados de insulina y de ejercicio dependen solo de lo registrado (dosis, Strava), así que se simulan en lazo abierto.
2. **Filtro de Kalman unscented (UKF) solo sobre lo observable:** $z = (X, Q_1, Q_2, G_{cgm}, d, s)$.

- La **perturbación** $d$ [mg/kg/min] es un término que suma o resta glucosa en $dQ_1/dt$. Absorbe lo que el modelo no explica: comidas no registradas, errores en los gramos o en la absorción. Es el único cambio que el MPC necesitó en el modelo, y vale 0 por defecto.
- La **sensibilidad relativa** $s$ multiplica a $p_3$. Si el paciente responde a la insulina menos (o más) de lo que dijo el ajuste, el filtro lo aprende de cómo baja la glucosa tras cada bolo. Los escenarios toman $p_3 · s$ de su distribución posterior: mientras más se aprende, menos incertidumbre (decisión M22, como en el MPC de ETH Zúrich).

**Cómo funciona el UKF, en una idea.** Se toman $2n + 1 = 13$ «puntos sigma» alrededor del
estado estimado, que representan su incertidumbre. Cada punto se simula con el modelo hasta la
siguiente lectura (como filas de un mismo lote, en paralelo). Con los resultados se calcula la
nueva media y covarianza. Luego se corrige con la lectura: más corrección mientras más incierto
esté el modelo comparado con el sensor.

**Detalles que importaron:**

- **Test NIS.** Si la innovación (lectura − predicción, normalizada) sale de su banda en 3 lecturas seguidas, el filtro se reinicia. Los estados de insulina salen de la reconstrucción y la glucosa se ancla a la última lectura.
- **Lecturas censuradas.** Un sensor que marca 400 dice «400 o más». Sin esta regla, con la glucosa sobre 400, el filtro creía que bajaba.
- **Al predecir, $d$ decae** con escala $τ_d$ = 60 min: una comida no registrada no dura para siempre.
- **Observabilidad.** `observability()` calcula el rango de la matriz de observabilidad linealizada. Con insulina y una comida en curso es completo (6 de 6).

**Ajuste con datos reales (HUPA-0027).** El ruido del sensor, el ruido de proceso y $τ_d$ se
eligieron con el pronóstico a 30–240 min en la primera mitad de los días. Se reportan en la
segunda mitad ([`resultados_plataforma.md`](resultados_plataforma.md), secc. 4).

---

## 6. Escenarios: lo que puede salir distinto

Cada escenario fija, para **todas** las acciones (números aleatorios comunes, para que la
comparación entre acciones sea justa):

| Fuente | Cómo se muestrea |
|---|---|
| Error de la foto | factor log-normal sobre los gramos anunciados (σ = 0,25) |
| Absorción de cada comida | $f$ y $τ_m$ log-normales (σ = 0,2 y 0,25) |
| Ejercicio real | intensidad y duración × e^{N(0, 0,15)} |
| Parámetros | $p_1$ y $G_b$ del intervalo de confianza del ajuste (o ±25 % y ±10 mg/dL); $p_3 · s$ de la posterior del UKF |
| Estado actual | de la covarianza del UKF, incluidas $d$ y $s$ |
| Residuo anaeróbico | pares $(A, T)$ de la biblioteca del paciente |

El escenario 0 es el **nominal**: todo en su valor central.

---

## 7. Rollout: simular lo que pasará después de la acción

El MPC no optimiza una sola acción con el resto del día fijo. Después de la acción, las
decisiones futuras dentro del horizonte las toma la **política base**: la calculadora con las
reglas de Riddell más la regla de rescate (Propuesta secc. 7), aplicada fila por fila. Hace
rescates, carbohidratos antes del ejercicio, colación al dormir y bolos de comidas anunciadas.

Las correcciones de la calculadora quedaron fuera (decisión M15). Su propio riesgo de
hipoglicemia se sumaba a todas las acciones, y el MPC vuelve a decidir cada 30 min.

Esto es un *rollout* (Bertsekas). Así el planificador sabe que podrá corregir o rescatar
después, y no se vuelve sobreconservador. Además tiene una garantía: **en el modelo** y con el
valor esperado exacto, nunca es peor que su política base.

**Por lotes.** Las filas del lote son acciones × escenarios (186 × 20 = 3.720 en una comida). Se
simula en tramos de 15 min y entre tramos actúa la política base. Una decisión de comida completa
(3.720 simulaciones de 5 h, más las de certificación) tarda uno a dos segundos en un núcleo.

---

## 8. Elegir: dos etapas y Clopper–Pearson

**El problema** (Informe, ec. 5.1):

$$\min_a\; J(a) = \frac{1}{S}\sum_{s} \int \mathbb{1}\{G_s(t) > 180\}\,dt
\quad\text{s.a.}\quad \overline{P}\big(\text{hipoglicemia}\big) < ε,\qquad G_{nom}(t) \ge 54.$$

- La hipoglicemia es un **evento**: al menos 15 min seguidos bajo 70 mg/dL (definición del consenso internacional de CGM).
- $\overline{P}$ es la cota superior al 95 % de Clopper–Pearson. Con $k$ escenarios con evento de $n$, es el valor $p$ que hace improbable (5 %) ver $k$ o menos. Con $k = 0$ es ≈ $3/n$, así que hacen falta al menos 60 escenarios para certificar 5 %.

**Dos etapas.**

1. **Etapa 1:** todas las acciones en 20 escenarios. Se descartan las que bajan de 54 en el nominal. Pasan primero las que tienen pocas violaciones y se ordenan por $J$, riesgo de Kovatchev, dosis, carbohidratos e instante.
2. **Etapa 2:** las 5 primeras en 200 escenarios nuevos. Se acepta la mejor con cota < ε.
3. **Si ninguna pasa:** las siguientes en rondas que crecen (10, 20 y 40 acciones; decisión M21) y luego las 5 más seguras. Si nada certifica, se recomienda la más segura y se avisa.

Las rondas crecen porque el orden por $J$ pone primero muchas variantes de las dosis más altas
(cada dosis × 3 instantes). Con rondas fijas de 5, la búsqueda no llegaba a la mejor dosis
certificable.

**La explicación** que vería el paciente (ejemplo real de `scripts/mpc_decision_figure.py`):

> Comida: inyectar 9 U ahora. Con esta acción, la glucosa prevista se mantiene entre 94 y 352 mg/dL en las próximas 5.0 h (80 % de los escenarios); tiempo esperado sobre 180: 181 min. Probabilidad de una hipoglicemia (15 min o más bajo 70 mg/dL): menor que 2.3 % (cota al 95 %).

![Decisión](figuras/mpc_decision.png)

---

## 9. Evaluación en lazo cerrado

**Cómo se evaluó** (Informe 5.4; `scripts/mpc_evaluation.py`):

- **6 pacientes virtuales:** los 5 niños del artículo (parámetros personalizados por Deichmann et al.) y HUPA-0027 (con los parámetros que se le ajustaron, ya publicados en `resultados_plataforma.md`).
- **El paciente «real» no es el gemelo.** Sus $p_1$, $p_3$ y $G_b$ se muestrean alrededor de los del gemelo. Además tiene glucagón, sensibilidad que cambia en el día, absorción de insulina acelerada por el ejercicio, residuo anaeróbico en intervalos y fuerza, y un sensor más ruidoso. El gemelo no conoce nada de eso.
- **Días:** por paciente, 2 días de cada tipo de sesión (sin ejercicio, aeróbico < 80 %, aeróbico ≥ 80 %, intervalos y fuerza): 60 días, de 6:00 a 6:00.
  - Tres comidas, anunciadas con el error de la foto.
  - El ejercicio real dura e intensa distinto de lo planificado.
  - Cada día es **idéntico para todas las estrategias** y usa semillas que no se usaron para elegir ε ni para calibrar la calculadora.
- **Estrategias:** la calculadora calibrada; el MPC con ε = 5, 20 y 40 %; y el MPC con ε = 20 % sin UKF (ablación).

**Promedio de los 6 pacientes** (detalle por paciente y por tipo de sesión en [`resultados_mpc.md`](resultados_mpc.md)):

| Estrategia | TIR 70–180 | TBR < 70 (máx. por paciente) | TBR < 54 | TAR > 180 | TAR > 250 |
|---|---|---|---|---|---|
| Calculadora calibrada | **72,5 %** | 4,4 % (7,9 %) | 0,8 % | 23,2 % | 10,9 % |
| MPC, ε = 5 % (Propuesta) | 55,2 % | 0,2 % (0,9 %) | **0 %** | 44,6 % | 25,8 % |
| MPC, ε = 20 % | 65,0 % | 0,3 % (1,0 %) | **0 %** | 34,6 % | 19,1 % |
| MPC, ε = 40 % | 69,4 % | 0,6 % (1,6 %) | **0 %** | 30,0 % | 16,3 % |
| MPC, ε = 20 %, sin UKF | 66,5 % | 0,8 % (2,5 %) | **0 %** | 32,7 % | 18,4 % |

![Por paciente](figuras/mpc_pacientes.png)

![Ejemplo](figuras/mpc_ejemplo.png)

**Qué muestran.**

1. **El MPC hace lo que su formulación le pide.** Minimiza el tiempo sobre 180 *sujeto a* que la hipoglicemia sea improbable, y la cumple: ningún paciente bajó de 54 mg/dL en 60 días. La calculadora, aun calibrada con su mejor ICR y CF, superó la meta de 4 % bajo 70 en los niños 2 y 3. Sobre todo pasó con ejercicio aeróbico intenso (7,1 % bajo 70 y 2,1 % bajo 54) y con fuerza (5,3 % y 0,9 %).
2. **El precio es hiperglicemia.** El MPC inyecta menos insulina (17–21 contra 24 U/día) y da más carbohidratos extra (100–120 contra 86 g/día). Cuando sus escenarios ven riesgo, prefiere una colación de 10 g a esperar.
3. **ε = 5 % es muy estricto.** Exige que la probabilidad de un evento de hipoglicemia en las próximas 5 h quede bajo 5 %, certificado al 95 % con 200 escenarios. En la práctica, eso es a lo más 4 escenarios de 200 (≈ 2 %). El día tiene unas 5 ventanas de 5 h, así que se toleran ≈ 0,1 eventos al día. La meta clínica de 4 % bajo 70 (≈ 58 min al día) admite cerca de 2 eventos de 30 min al día. Con ε = 40 %, el MPC se acerca a la calculadora en TIR (69 % contra 73 %) y sigue muy por debajo en hipoglicemia.
4. **Donde el MPC gana en todo: intervalos.** Con ε = 40 %, el TIR es 72,9 % contra 71,2 %, con 0 % bajo 70 contra 3,3 %.
5. **El UKF en la cohorte virtual: diferencias chicas.** Sin UKF hay un poco más de TIR y algo más de hipoglicemia (2,5 % en el niño 2). El UKF agrega a los escenarios la incertidumbre del estado y de la sensibilidad, y eso lo hace más prudente. Con datos reales, en cambio, sí mejora el pronóstico frente a la corrección simple (secc. 5).

**¿Por qué el gemelo es más prudente de lo necesario?** El paciente real tiene glucagón, que lo protege bajo 70–90 mg/dL, y el gemelo no lo sabe. Por eso el gemelo sobrestima el riesgo de las dosis grandes. Esto es intencional: el mundo de prueba mide la robustez a lo que el planificador no conoce. Pero significa que, con un paciente que sí contrarregula, el MPC deja margen sin usar.

**Cómo decide** (ε = 20 %, en 60 días):

- 2.710 revisiones: solo el 5 % termina en insulina y el 13 % en carbohidratos.
- 180 comidas: el 96 % con la decisión certificada.
- 81 alarmas: el 85 % termina en carbohidratos.
- A la hora de dormir, solo el 47 % de las decisiones se puede certificar: el horizonte de ~8,5 h acumula incertidumbre.

---

## 10. Decisiones tomadas

Ver la tabla completa (M1–M24) en el [plan del MPC](plan_mpc.md#7-decisiones). Las más importantes:

| ID | Decisión |
|---|---|
| M3, M19 | UKF sobre glucosa + perturbación $d$, ajustado con datos reales (HUPA-0027) |
| M7, M17, M23 | El escudo nunca bloquea el bolo de una comida; topes y umbrales limitan las correcciones |
| M9 | La calculadora se calibra por paciente: la línea base es fuerte |
| M15 | Política base = calculadora con Riddell + rescates, como en la Propuesta |
| M16 | La restricción cuenta eventos de hipoglicemia (≥ 15 min bajo 70) |
| M18 | Lecturas en el tope del sensor censuradas |
| M21 | Rondas de certificación crecientes |
| M22 | El UKF estima también la sensibilidad a la insulina |
| M24 | Se evaluó ε = 5, 20 y 40 %; el valor por defecto sigue siendo 5 % y la elección queda para el médico |

---

## 11. Limitaciones y próximos pasos

1. **El criterio de éxito del Informe todavía no se cumple.** Las perillas que pueden cambiarlo, en orden de impacto esperado:
   - **ε**, a elegir con el médico usando la frontera TIR–TBR. Proponemos discutir ε ≈ 40 % como punto de partida. El valor por defecto del código sigue siendo el de la Propuesta (5 %).
   - **Anunciar las comidas antes de comer.** Así el bolo puede ser un pre-bolo (δ = 0 antes de comer). Hoy el anuncio llega con la foto, al momento de comer, y el «pico y caída» del modelo castiga las dosis grandes.
   - **Restringir el tiempo esperado bajo 70 en el horizonte** (≤ 4 %), en vez de la probabilidad de un evento. Eso alinea la restricción con la meta clínica.
2. **Datos reales.** Con HUPA-0027, el gemelo con UKF no supera a la persistencia, y el estrato «sin ejercicio» queda con la marca de respaldo. Antes de recomendar con datos reales hay que mejorar la personalización: comidas mal registradas, $p_3$ inestable, peso supuesto.
3. **Cohorte virtual.** Los pacientes son el mismo modelo con efectos agregados; la realidad será más difícil. A los niños se les acotó $G_b$ a 100–140 mg/dL (basal bien titulada), porque el artículo estimó valores de 30 a 177 mg/dL según el día.
4. **Escudo, dispersión de los escenarios y presupuesto de carbohidratos.** Son valores por defecto razonables, a acordar con el médico. El MPC usa más carbohidratos extra que la calculadora.
5. **Supuestos del lazo cerrado:**
   - el paciente cumple siempre la recomendación;
   - la intensidad del ejercicio llega en vivo desde el reloj;
   - la basal no cambia.
6. **Ejercicio de alta intensidad y anaeróbico.** El modelo del planificador sigue sin validarse con datos reales en esos regímenes (Fase 6 del simulador).
