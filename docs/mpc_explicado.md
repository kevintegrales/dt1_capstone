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

**Resultados:** ver [secc. 9](#9-evaluación-en-lazo-cerrado) y [`resultados_mpc.md`](resultados_mpc.md).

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

**Cómo funciona el UKF, en una idea.** Se toman $2n + 1 = 11$ «puntos sigma» alrededor del
estado estimado, que representan su incertidumbre. Cada punto se simula con el modelo hasta la
siguiente lectura (como filas de un mismo lote, en paralelo). Con los resultados se calcula la
nueva media y covarianza. Luego se corrige con la lectura: más corrección mientras más incierto
esté el modelo comparado con el sensor.

**Detalles que importaron:**

- **Test NIS.** Si la innovación (lectura − predicción, normalizada) sale de su banda en 3 lecturas seguidas, el filtro se reinicia. Los estados de insulina salen de la reconstrucción y la glucosa se ancla a la última lectura.
- **Lecturas censuradas.** Un sensor que marca 400 dice «400 o más». Sin esta regla, con la glucosa sobre 400, el filtro creía que bajaba.
- **Al predecir, $d$ decae** con escala $τ_d$ = 60 min: una comida no registrada no dura para siempre.
- **Observabilidad.** `observability()` calcula el rango de la matriz de observabilidad linealizada. Con insulina y una comida en curso es completo (5 de 5).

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
| Parámetros | $p_1$, $p_3$, $G_b$ del intervalo de confianza del ajuste (o ±25 % y ±10 mg/dL) |
| Estado actual | de la covarianza del UKF, incluida $d$ |
| Residuo anaeróbico | pares $(A, T)$ de la biblioteca del paciente |

El escenario 0 es el **nominal**: todo en su valor central.

---

## 7. Rollout: simular lo que pasará después de la acción

El MPC no optimiza una sola acción con el resto del día fijo. Después de la acción, las
decisiones futuras dentro del horizonte las toma la **política base**: la misma calculadora de
la línea base, aplicada fila por fila. Hace rescates, correcciones en las revisiones,
carbohidratos antes del ejercicio, colación al dormir y bolos de comidas anunciadas.

Esto es un *rollout* (Bertsekas). Así el planificador sabe que podrá corregir o rescatar
después, y no se vuelve sobreconservador. Además tiene una garantía: **en el modelo** y con el
valor esperado exacto, nunca es peor que su política base.

**Por lotes.** Las filas del lote son acciones × escenarios (186 × 20 = 3.720 en una comida). Se
simula en tramos de 15 min y entre tramos actúa la política base. Una decisión de comida completa
(3.720 simulaciones de 5 h, más 1.000 para certificar) tarda alrededor de un segundo.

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
3. **Si ninguna pasa:** las 5 siguientes (hasta 3 rondas) y luego las 5 más seguras. Si nada certifica, se recomienda la más segura y se avisa.

**La explicación** que vería el paciente (ejemplo real de `scripts/mpc_decision_figure.py`):

> TEXTO_DECISION

![Decisión](figuras/mpc_decision.png)

---

## 9. Evaluación en lazo cerrado

RESULTADOS_LAZO_CERRADO

---

## 10. Decisiones tomadas

Ver la tabla completa (M1–M21) en el [plan del MPC](plan_mpc.md#7-decisiones).

---

## 11. Limitaciones y próximos pasos

LIMITACIONES
