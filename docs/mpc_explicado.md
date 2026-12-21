# El MPC explicado paso a paso

Este documento explica **qué se programó en `mpc/`, por qué y cómo sabemos que funciona**.
Acompaña al [plan del MPC](../archivo/planes_y_bitacoras/plan_mpc.md) y a los [resultados en lazo cerrado](../resultados/diseno_mpc/resultados_mpc.md).
Los números se generan con scripts: si cambia el código, se vuelven a calcular.

---

> **Las cifras de este documento son de la etapa de diseño** (pocas personas simuladas, versiones anteriores del
> MPC). Los resultados que respaldan el informe están en
> [`resultados/prueba_final/`](../resultados/prueba_final/README.md).

## 0. En una página

**Qué es.** Un paquete de Python, `mpc`, que en cada evento del día recomienda cuánta insulina
inyectar, cuándo, o cuántos carbohidratos comer. Usa el simulador `t1dsim` como gemelo digital,
sin cambiar sus ecuaciones.

**Cómo decide** (Propuesta secc. 7; Informe 5.3):

1. **Estima el estado oculto** del paciente con un filtro de Kalman (UKF) que corrige el gemelo con cada lectura de CGM.
2. **Enumera las acciones** (dosis × carbohidratos, y en comidas el instante del bolo) y descarta las que prohíbe el escudo de seguridad.
3. **Simula cada acción en escenarios inciertos**: error de la foto, absorción de la comida, ejercicio real, parámetros del paciente y estado actual.
4. **Elige** la que deja menos tiempo sobre 180 mg/dL entre las que cumplen la restricción de hipoglicemia, certificada al 95 %. La restricción puede ser la de la Propuesta (probabilidad de un evento bajo ε) o el tiempo esperado bajo 70 (≤ 4 %).
5. **Explica** la recomendación con la trayectoria prevista.

**Resultados** (6 pacientes virtuales, 60 días en el mundo de prueba; [secc. 9](#9-evaluación-en-lazo-cerrado)):

- **El MPC casi elimina la hipoglicemia.** En todas sus versiones, el tiempo bajo 54 mg/dL quedó en 0,0 % en cada paciente, y el tiempo bajo 70, en 0,2–0,7 % en promedio. La calculadora calibrada tuvo 4,4 % bajo 70 y 0,8 % bajo 54, y pasó la meta de 4 % en 2 de 6 pacientes.
- **A cambio, el MPC deja más tiempo sobre 180.** Con ε = 5 % (el valor de la Propuesta), el TIR es 55 % contra 73 % de la calculadora. Si se restringe el tiempo esperado bajo 70 en vez de la probabilidad de un evento, el TIR sube a 71 %, con 0,7 % bajo 70.
- **Anunciar la comida 20 min antes (pre-bolo) mejora a todas las estrategias.** La calculadora sube a 76 % de TIR y el MPC con la restricción en TBR, a 74 %, con 0,7 % bajo 70 contra 3,9 %.
- **El criterio del Informe se cumple en 1 de 6 pacientes** (el niño 3, con la restricción en TBR). Ese criterio pide metas clínicas, más TIR que la calculadora y no más hipoglicemia.
- **«Como en la práctica»** ([secc. 10](#10-validación-como-en-la-práctica)): personas fijas, un gemelo ajustado solo con 28 días de su historial y calculadoras de uso común.
  - Contra la calculadora **titulada** por el equipo clínico, el MPC con el límite de 4 % tiene 3 puntos menos de TIR, pero una sexta parte de la hipoglicemia. Ese límite resulta muy prudente: con un límite nominal de 8 %, el MPC da más TIR y menos hipoglicemia en 10 de 12 personas (+3,1 puntos de TIR).
  - Con personas de **otro modelo** (UVA/Padova), el MPC con el límite de 4 % ya gana: +3,8 puntos de TIR y menos hipoglicemia que la titulada, y +8,3 puntos contra las reglas 500/1800.
  - **El precio** en ambos casos: más insulina y 2 a 4 veces más carbohidratos extra (colaciones y rescates). Hay que discutirlo con el médico.
- **Es rápido.** En un solo núcleo, la mediana es 0,1–0,15 s por decisión y el p95 está bajo 0,8 s; la más lenta tomó entre 4 y 11 s, según la variante.
- **Con datos reales (HUPA-0027),** el filtro de Kalman del MPC, con los parámetros del modelo D11 del simulador, da el mejor pronóstico a 30–240 min y gana a la persistencia («la glucosa seguirá igual»). En los días no usados para ajustarlo, el error es 13 contra 15 mg/dL a 30 min, y 37 contra 48 a 4 h ([secc. 5](#5-estimar-lo-que-el-cgm-no-mide-el-filtro-de-kalman)). Pero los parámetros de D11 sirven para pronosticar, no para dosificar: antes de recomendar con datos reales hay que mejorar la personalización.

**Qué perillas mueven el resultado:** la restricción (evento con ε o tiempo bajo 70) y su nivel, que hay que titular como la dosis de una calculadora, y si la comida se anuncia antes de comer. Son decisiones clínicas: se discuten con el médico con las fronteras TIR–TBR de las secc. 9 y 10.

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
| `mpc/tuning.py` | Ajuste del UKF a cada paciente con sus datos reales (M34; `scripts/gemelo/tune_estimator.py`) |
| `mpc/scenarios.py` | Escenarios con números aleatorios comunes |
| `mpc/rollout.py` | Simula acciones × escenarios con la política base, por lotes |
| `mpc/controller.py` | Selección en dos etapas con Clopper–Pearson, desempate y explicación |
| `mpc/strategies.py` | Estrategias intercambiables: MPC y calculadora |
| `mpc/closed_loop.py` | Un día en lazo cerrado con el paciente del mundo de prueba |
| `mpc/virtual_patients.py` | Cohorte de evaluación y su paciente «real» |
| `mpc/practice.py` | Validación «como en la práctica»: personas fijas, titulación, historial y gemelo ajustado |
| `mpc/uva_padova.py` | Persona de otro modelo (UVA/Padova de *simglucose*, MIT; datos en `mpc/data/uva_padova/`) |
| `scripts/control_mpc/mpc_evaluation.py` | Evaluación completa → `resultados/diseno_mpc/resultados_mpc.md` |
| `archivo/scripts/mpc_validacion_practica.py` | Validación práctica → `archivo/experimentos_intermedios/resultados_mpc_practica.md` (con `--uva`, `..._uva.md`) |
| `scripts/control_mpc/mpc_decision_figure.py` | Figura de una decisión |
| `tests/test_mpc_*.py` | Pruebas automáticas del MPC |

---

## 2. Cuándo decide y qué puede recomendar

**Eventos** (Propuesta secc. 4; Informe A.2):

| Evento | Cuándo | Acciones | Horizonte |
|---|---|---|---|
| Comida | Al anunciarla, con los gramos estimados por foto (al comer; 20 min antes en la variante con pre-bolo) | dosis × carbohidratos × instante del bolo (ahora, en 15 o en 30 min) | 5 h |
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

**Ajuste con datos reales (HUPA-0027).** Los valores por defecto (R = 10², $τ_d$ = 60 min) se
eligieron con el pronóstico a 30–240 min y los parámetros de 3 días del simulador. Después, el
simulador pasó a ajustar 14 días con la absorción de las comidas y $G_b$ comunes (decisión D11,
[`simulador_explicado.md`](simulador_explicado.md), Hallazgo 4). Con esos parámetros se repitió
la elección en la primera mitad de la ventana 1 (M19). Con lecturas cada 15 min conviene confiar
casi del todo en cada lectura, y que $d$ siga la tendencia y se apague rápido. Eso es la
configuración `PLATFORM_15MIN`: R = 4², ruido de $d$ de 0,8 y $τ_d$ = 15 min.

RMSD [mg/dL] en días no usados para elegirla ([`resultados_plataforma.md`](../resultados/gemelo_datos_reales/resultados_plataforma.md)
y [`resultados_plataforma_ventana2.md`](../resultados/gemelo_datos_reales/resultados_plataforma_ventana2.md), secc. 4):

| Pronóstico | 30 min | 60 min | 120 min | 240 min |
|---|---|---|---|---|
| *Ventana 1, segunda mitad* | | | | |
| Filtro del MPC, parámetros D11 | **13,4** | **22,9** | **32,6** | 37,4 |
| D11, corrección de nivel y tendencia | 14,7 | 24,1 | 32,9 | 37,4 |
| Persistencia | 15,2 | 25,2 | 37,6 | 47,8 |
| *Ventana 2 (otros 90 días)* | | | | |
| Filtro del MPC, parámetros D11 | **16,7** | **28,5** | **39,5** | 45,5 |
| D11, corrección de nivel y tendencia | 17,8 | 29,4 | 39,9 | 45,5 |
| Persistencia | 19,3 | 31,2 | 44,8 | 57,4 |

El filtro gana a la persistencia en todos los horizontes y mejora un poco la corrección simple de
D11 hasta 2 h. A 4 h coinciden, porque la corrección ya se apagó y solo queda el modelo.

**Ajuste por paciente (M34).** `PLATFORM_15MIN` se eligió con un solo paciente. Otro paciente
puede tener otro sensor (5 o 15 min), otra calidad de registro y otra variabilidad. Para eso está
`mpc/tuning.py`: `tune_for_patient(días, parámetros base)` personaliza con D11 y la ventana
deslizante, elige por grilla $R$, el ruido de $d$, el ruido de proceso de la glucosa y $τ_d$ con
el mismo criterio (pronóstico a 30–240 min) en los primeros días predichos, y compara en los
últimos contra los valores por defecto, `PLATFORM_15MIN` y la persistencia. El script
`scripts/gemelo/tune_estimator.py --codigo <paciente> --desde … --hasta …` lo corre con los datos de la
plataforma y escribe un reporte con resultados agregados. La grilla corre en un solo proceso
(~0,05 s por día y configuración); solo los ajustes D11 se reparten en procesos.

**Resultado con P001** (1 de julio al 10 de octubre de 2026: 54 días predichos con D11, 38 para
elegir y 16 de prueba, del 27/8 al 10/10). Configuración elegida: $R$ = 2², ruido de $d$ de 0,4,
ruido de proceso de la glucosa al doble y $τ_d$ = 30 min. RMSD [mg/dL] en los días de prueba:

| Pronóstico | 30 min | 60 min | 120 min | 240 min | Media |
|---|---|---|---|---|---|
| Filtro ajustado a P001 | 18,0 | **25,4** | **32,4** | 34,4 | **27,5** |
| `PLATFORM_15MIN` (HUPA-0027) | **17,9** | 26,3 | 32,7 | 34,3 | 27,8 |
| Valores por defecto | 20,4 | 27,2 | 32,9 | **34,1** | 28,7 |
| Persistencia | 18,3 | 27,2 | 38,0 | 44,2 | 31,9 |

Para P001 la configuración de HUPA-0027 ya estaba casi en el óptimo: las cinco mejores
combinaciones quedan a menos de 0,1 mg/dL entre sí, y el ajuste solo mejora a 60 min. Por eso no
se agregó una configuración fija de P001 en `mpc/config.py`: la función queda para pacientes cuyo
sensor o registro difieran más. El pronóstico del 8 al 10 de octubre con este filtro, para las
configuraciones A, 3 días, 7 días y D11, dio, con D11, 15,9 / 23,3 / 26,6 /
28,4 mg/dL a 30 / 60 / 120 / 240 min, contra 16,5 / 25,2 / 34,6 / 43,4 de la persistencia.

En el lazo cerrado de la secc. 9 se mantienen los valores por defecto. Allí las lecturas llegan
cada 5 min con un sensor más ruidoso (σ ≈ 18 mg/dL), y confiar tanto en cada lectura haría que el
filtro siguiera el ruido.

**Qué parámetros usa el gemelo para dosificar.** D11 achica $p_3$ por atenuación (queda en la cota
inferior en 39 % de los ajustes de la ventana 1 y en 62 % de los de la ventana 2): sirve para pronosticar, pero con él el gemelo creería que la
insulina casi no baja la glucosa y recomendaría dosis demasiado altas. Por eso el gemelo de
HUPA-0027 del MPC usa el $p_3$ del ajuste con comidas libres (M12b), como recomienda el propio
análisis de D11.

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

**Variante: restringir el tiempo bajo 70** (M26, `MPCConfig(constraint="tbr")`). En vez de la
probabilidad de un evento, se acota el **tiempo esperado** bajo 70 y bajo 54 en el horizonte, con
las metas del consenso:

$$\overline{\mathbb{E}}\big[\text{TBR}_{<70}\big] \le 4\,\%,\qquad \overline{\mathbb{E}}\big[\text{TBR}_{<54}\big] \le 1\,\%.$$

- $\overline{\mathbb{E}}$ es la cota superior unilateral al 95 % de la media sobre los 200 escenarios (t de Student): $\bar x + t_{0.95,\,n-1}\, s/\sqrt{n}$.
- En la etapa 1 se filtra por la media en los 20 escenarios.
- El piso nominal (≥ 54 mg/dL) y el resto del procedimiento no cambian.

Con un evento se cuenta igual una hora bajo 70 que 15 min; con el tiempo esperado, una
hipoglicemia breve y poco probable pesa poco. Así la restricción mide lo mismo que la meta
clínica.

**La explicación** que vería el paciente (ejemplo real de `scripts/control_mpc/mpc_decision_figure.py`):

> Comida: inyectar 9 U ahora. Con esta acción, la glucosa prevista se mantiene entre 94 y 352 mg/dL en las próximas 5.0 h (80 % de los escenarios); tiempo esperado sobre 180: 181 min. Probabilidad de una hipoglicemia (15 min o más bajo 70 mg/dL): menor que 2.3 % (cota al 95 %).

![Decisión](figuras/mpc_decision.png)

---

## 9. Evaluación en lazo cerrado

**Cómo se evaluó** (Informe 5.4; `scripts/control_mpc/mpc_evaluation.py`):

- **6 pacientes virtuales:** los 5 niños del artículo (parámetros personalizados por Deichmann et al.) y HUPA-0027 (con los parámetros que se le ajustaron, ya publicados en `resultados_plataforma.md`).
- **El paciente «real» no es el gemelo.** Sus $p_1$, $p_3$ y $G_b$ se muestrean alrededor de los del gemelo. Además tiene glucagón, sensibilidad que cambia en el día, absorción de insulina acelerada por el ejercicio, residuo anaeróbico en intervalos y fuerza, y un sensor más ruidoso. El gemelo no conoce nada de eso.
- **Días:** por paciente, 2 días de cada tipo de sesión (sin ejercicio, aeróbico < 80 %, aeróbico ≥ 80 %, intervalos y fuerza): 60 días, de 6:00 a 6:00.
  - Tres comidas, anunciadas con el error de la foto.
  - El ejercicio real dura e intensa distinto de lo planificado.
  - Cada día es **idéntico para todas las estrategias** y usa semillas que no se usaron para elegir ε ni para calibrar la calculadora.
- **Estrategias:** la calculadora calibrada; el MPC con ε = 5, 20 y 40 %; y el MPC con ε = 20 % sin UKF (ablación). Las variantes con pre-bolo y con la restricción en TBR están más abajo, con los mismos días.

**Promedio de los 6 pacientes** (detalle por paciente y por tipo de sesión en [`resultados_mpc.md`](../resultados/diseno_mpc/resultados_mpc.md)):

| Estrategia | TIR 70–180 | TBR < 70 (máx. por paciente) | TBR < 54 | TAR > 180 | TAR > 250 |
|---|---|---|---|---|---|
| Calculadora calibrada | **72,5 %** | 4,4 % (7,9 %) | 0,8 % | 23,2 % | 10,9 % |
| MPC, ε = 5 % (Propuesta) | 55,2 % | 0,2 % (0,9 %) | **0 %** | 44,6 % | 25,8 % |
| MPC, ε = 20 % | 65,0 % | 0,3 % (1,0 %) | **0 %** | 34,6 % | 19,1 % |
| MPC, ε = 40 % | 69,4 % | 0,6 % (1,6 %) | **0 %** | 30,0 % | 16,3 % |
| MPC, ε = 20 %, sin UKF | 66,5 % | 0,8 % (2,5 %) | **0 %** | 32,7 % | 18,4 % |

![Por paciente](../resultados/diseno_mpc/figuras/mpc_pacientes.png)

![Ejemplo](../resultados/diseno_mpc/figuras/mpc_ejemplo.png)

**Qué muestran.**

1. **El MPC hace lo que su formulación le pide.** Minimiza el tiempo sobre 180 *sujeto a* que la hipoglicemia sea improbable, y la cumple: el tiempo bajo 54 mg/dL quedó en 0,0 % en todos los pacientes. La calculadora, aun calibrada con su mejor ICR y CF, superó la meta de 4 % bajo 70 en los niños 2 y 3. Sobre todo pasó con ejercicio aeróbico intenso (7,1 % bajo 70 y 2,1 % bajo 54) y con fuerza (5,3 % y 0,9 %).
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

### Pre-bolo y restricción en TBR

La versión anterior de este documento proponía dos cambios para acercar el MPC a la
calculadora. Se probaron con los mismos 60 días:

- **Restricción en TBR** (M26): tiempo esperado bajo 70 ≤ 4 % y bajo 54 ≤ 1 % ([secc. 8](#8-elegir-dos-etapas-y-clopperpearson)).
- **Pre-bolo** (M25, `run_day(announce_lead=20)`): la comida se anuncia 20 min antes de comer. La calculadora inyecta al anunciar. El MPC elige entre inyectar al anunciar o 15 o 30 min después. Cada estrategia con pre-bolo se compara con la calculadora con pre-bolo.

| Estrategia | TIR 70–180 | TBR < 70 (máx. por paciente) | TBR < 54 | TAR > 180 | TAR > 250 |
|---|---|---|---|---|---|
| Calculadora calibrada | 72,5 % | 4,4 % (7,9 %) | 0,8 % | 23,2 % | 10,9 % |
| MPC, ε = 40 % | 69,4 % | 0,6 % (1,6 %) | **0 %** | 30,0 % | 16,3 % |
| MPC, TBR ≤ 4 % | 71,2 % | 0,7 % (1,8 %) | **0 %** | 28,1 % | 15,0 % |
| Calculadora, pre-bolo | **76,1 %** | 3,9 % (7,5 %) | 0,7 % | 19,9 % | 8,8 % |
| MPC, ε = 20 %, pre-bolo | 68,5 % | 0,3 % (0,9 %) | **0 %** | 31,3 % | 16,4 % |
| MPC, ε = 40 %, pre-bolo | 73,1 % | 0,5 % (0,9 %) | **0 %** | 26,5 % | 13,2 % |
| MPC, TBR ≤ 4 %, pre-bolo | 74,2 % | 0,7 % (1,1 %) | **0 %** | 25,1 % | 12,6 % |

![Con pre-bolo](../resultados/diseno_mpc/figuras/mpc_prebolo.png)

**Qué muestran.**

1. **La restricción en TBR da la mejor versión del MPC.** Sin pre-bolo, el TIR es 71,2 % (69,4 % con ε = 40 %), con 0,7 % bajo 70 y 0,0 % bajo 54. Queda a 1,3 puntos de TIR de la calculadora, con una sexta parte de su hipoglicemia. Da más TIR que la calculadora en los niños 1, 3 y 4. Usa la holgura que le da la restricción: inyecta 22,5 U/día (17,4 con ε = 20 %) y da 122 g/día de carbohidratos extra.
2. **Metas clínicas: 3 de 6 pacientes** (niños 2 y 3, HUPA-0027), contra 1 de 6 de la calculadora. El criterio completo del Informe (además, más TIR sin más hipoglicemia) lo cumple en el niño 3, con y sin pre-bolo. En los niños 1 y 5 nadie llega a TAR ≤ 25 %, tampoco la calculadora.
3. **El pre-bolo sube el TIR de todas las estrategias en 3 a 4 puntos**, sin más hipoglicemia. Con pre-bolo, el MPC con la restricción en TBR queda a 1,9 puntos de la calculadora (74,2 % contra 76,1 %), con 0,7 % bajo 70 contra 3,9 %. En el niño 4 queda en 25,1 % sobre 180, justo encima de la meta.
4. **Por tipo de sesión** ([`resultados_mpc.md`](../resultados/diseno_mpc/resultados_mpc.md), secc. 4):
   - en **intervalos**, el MPC con la restricción en TBR gana en TIR y en hipoglicemia, con y sin pre-bolo (sin pre-bolo, 75,3 % contra 71,2 % de TIR y 0,3 % contra 3,3 % bajo 70);
   - con **aeróbico intenso** y **fuerza**, la calculadora deja 7,1 % y 5,3 % bajo 70 (2,1 % y 0,9 % bajo 54), y el MPC 0,6 % y 0,9 % (0 % bajo 54), con 1,6 y 0,5 puntos menos de TIR.

**Qué queda por decidir.** Frente a una calculadora calibrada que acepta 4 % bajo 70, el MPC
sacrifica 1 a 2 puntos de TIR para bajar la hipoglicemia a una sexta parte. Si esa es la
compensación correcta, y si se puede pedir que las comidas se anuncien antes de comer, es una
decisión clínica.

---

## 10. Validación «como en la práctica»

**Por qué.** En la secc. 9 el paciente «real» se genera alrededor del gemelo (un paciente distinto
cada día), el gemelo nunca se ajusta con datos y la calculadora es la mejor posible para ese
gemelo. Eso hace justa la comparación entre estrategias, pero no dice cómo funcionarían con una
persona. Aquí se hace como en la práctica (decisión M27; `mpc/practice.py`,
`archivo/scripts/mpc_validacion_practica.py`):

```
persona «real» fija ──► terapia habitual titulada ──► historial de 28 días ──► gemelo ajustado
 (Deichmann + efectos       (reglas 500/1800 y          (solo lo registrable:     (solo con el
  del mundo de prueba)       ajuste semanal del          gramos de la foto,        historial)
                             equipo clínico)             sin colaciones ocultas)
                                                                  │
                           15 días nuevos, iguales para todas las estrategias ◄┘
```

1. **12 personas fijas**, 2 por cada paciente base (5 niños y HUPA-0027). Sus $p_1$, $p_3$ y $G_b$ se sortean una vez y no cambian. Tienen los efectos del mundo de prueba, sensibilidad que cambia ±12 % de un día a otro y, en 30 % de los días, una colación de 10–25 g sin anunciar ni cubrir con insulina.
2. **Terapia habitual titulada.** Parte de las reglas del 500 y del 1800 con TDD = 2 × basal. Cada semana el equipo clínico mira el CGM: baja la dosis si el tiempo bajo 70 pasa de 4 %, la sube si el tiempo sobre 180 pasa de 25 %.
3. **Historial de 28 días** con esa terapia. Queda registrado solo lo que guardaría la plataforma.
4. **Gemelo ajustado solo con el historial**, con el procedimiento del gemelo de HUPA-0027, partiendo de los valores de la población.
5. **15 días nuevos por persona** (3 por tipo de sesión), los mismos para todas las estrategias.

**Estrategias.**

| Estrategia | Qué representa |
|---|---|
| Reglas 500/1800 y 500/1500 | La calculadora que mucha gente usa sin titular: ICR = 500/TDD y CF = 1800/TDD (o 1500/TDD) con la dosis diaria del historial, sin reglas de ejercicio |
| Habitual (titulada) | La práctica bien llevada: la calculadora de la persona, ajustada semana a semana, con Riddell. Se escala ×0,7 a ×1,3 para trazar su frontera TIR–TBR |
| Calibrada en el gemelo | La mejor calculadora que se puede elegir con el gemelo ajustado |
| MPC (TBR ≤ x %) | El MPC con el gemelo ajustado y la restricción en el tiempo bajo 70 (secc. 8), con límites nominales de 2 a 16 % |
| MPC con gemelo exacto | Referencia no realizable: cuánto cuesta equivocarse en el ajuste |

**¿Se parecen las personas simuladas a las reales?** Bastante, con matices
([`resultados_mpc_practica.md`](../archivo/experimentos_intermedios/resultados_mpc_practica.md), secc. 1). La persona de HUPA-0027
termina con 77 % de TIR, 2,0 % bajo 70, 40 U/día de bolo y 4,0 g de comida por unidad. Sus
datos reales: 87 %, 3,7 %, 33 U/día y 3,9 g/U. Las de los niños comen más que en sus dos días
reales (el registro incluye rescates y colaciones) y tienen menos hipoglicemia.

**¿Cuánto se equivoca el gemelo?** Poco en la sensibilidad: el $p_3$ ajustado queda entre 0,68 y
1,36 veces el verdadero (mediana 0,93). $G_b$ queda a −27 a +25 mg/dL (mediana +3).

**Resultados** (promedio de las 12 personas, 15 días cada una):

| Estrategia | TIR | Bajo 70 (máx. por persona) | Bajo 54 | Sobre 180 | Insulina rápida [U/día] | Carbohidratos extra [g/día] |
|---|---|---|---|---|---|---|
| Reglas 500/1800 | 65,8 % | 2,7 % (6,3 %) | 0,34 % | 31,5 % | 18,7 | 54 |
| Habitual (titulada) | 70,4 % | 3,1 % (6,1 %) | 0,42 % | 26,5 % | 24,6 | 64 |
| Calibrada en el gemelo | 69,0 % | 3,3 % (7,4 %) | 0,39 % | 27,7 % | 22,9 | 64 |
| MPC, límite nominal 4 % | 67,2 % | 0,5 % (1,8 %) | 0,00 % | 32,3 % | 25,0 | 118 |
| MPC, límite nominal 8 % | 73,5 % | 0,8 % (2,0 %) | 0,02 % | 25,7 % | 33,4 | 157 |
| MPC, límite nominal 12 % | 76,6 % | 1,0 % (2,3 %) | 0,05 % | 22,4 % | 40,9 | 194 |
| MPC 4 %, gemelo exacto | 69,2 % | 0,4 % (1,5 %) | 0,00 % | 30,4 % | 26,7 | 122 |

![Frontera TIR–TBR](../archivo/experimentos_intermedios/figuras/practica_frontera.png)

![Por persona](../archivo/experimentos_intermedios/figuras/practica_personas.png)

**Qué muestran.**

1. **Con el límite nominal de 4 %, el MPC no le gana en TIR a la calculadora titulada**: 3,2 puntos menos (IC 95 %: −6,6 a −0,3), con 2,6 puntos menos bajo 70. Contra las reglas 500/1800 queda parejo en TIR (+1,4; IC −2,3 a +5,2) y con 2,1 puntos menos bajo 70.
2. **El límite nominal no es el tiempo bajo 70 real.** Con un límite de 4 %, la persona pasa solo 0,5 % bajo 70; con 16 %, 1,3 %. El gemelo no conoce lo que protege a la persona (glucagón y otros efectos del mundo de prueba), así que sobreestima la hipoglicemia. El límite hay que **titularlo**, como la dosis de la calculadora.
3. **En la frontera TIR–TBR, el MPC queda arriba y a la izquierda de todas las calculadoras.** Con un límite nominal de 8 %, el MPC da más TIR y menos tiempo bajo 70 que la calculadora titulada en 10 de 12 personas (+3,1 puntos de TIR, IC +1,8 a +4,6; −2,3 bajo 70). Contra las reglas 500/1800 gana en 11 de 12 (+7,7 TIR). Con 12 %, gana a la titulada en las 12 personas (+6,3 TIR). Ninguna dosis de la calculadora titulada llega a ese punto: escalarla sube el TIR solo hasta 72 %, con 5 % bajo 70.
4. **El precio: más insulina y muchos más carbohidratos extra.** Con 8 %, el MPC inyecta 33 U/día (25 la titulada) y recomienda 157 g/día de carbohidratos extra (64 la titulada): sube la insulina y previene las bajas con comida. Son colaciones en las revisiones (86 g/día) y rescates por alarma (68 g/día); los de la titulada son casi todos rescates (59 g/día). Eso tiene costos que el TIR no mide (calorías, peso, adherencia) y es lo primero que hay que discutir con el médico. El escudo limita las colaciones a 60 g por día calendario (un día evaluado, de 6:00 a 6:00, toca dos) y los rescates no tienen tope.
5. **El error del ajuste cuesta poco.** Con el gemelo exacto, el MPC con 4 % da 69,2 % de TIR, contra 67,2 % con el gemelo ajustado.
6. **El criterio completo del Informe** (metas clínicas, más TIR sin más hipoglicemia) lo cumple el MPC con 4 % en 2 de 12 personas contra las reglas y contra la titulada. Las metas clínicas solas las cumplen 4 de 12 con el MPC y con la titulada, y 2 de 12 con las reglas. En el niño 1, ninguna estrategia baja de 35 % sobre 180.

**Cuidado al leer la frontera.** Los límites de 8 a 16 % se probaron después de ver que el de 4 %
quedaba lejos de su meta. No se eligió uno por persona: el mismo límite vale para las 12, y los
tres (8, 12 y 16 %) dan el mismo resultado. Aun así, el límite final debería elegirse con días
distintos de los de evaluación, como se tituló la calculadora.

### Con personas de otro modelo (UVA/Padova)

Si el gemelo y la persona son el mismo modelo, la evaluación favorece al planificador. Por eso se
repitió todo con los 10 adultos del simulador **UVA/Padova** (la versión abierta *simglucose*,
`mpc/uva_padova.py`; decisión M28). Es el simulador de referencia en este campo y tiene otras
ecuaciones: otra absorción de la comida, otra acción de la insulina y producción de glucosa
hepática. El gemelo del MPC sigue siendo Deichmann, ajustado con el historial de cada adulto. Ese
modelo no tiene ejercicio, así que se evaluaron 10 días sin sesión por persona
([`resultados_mpc_practica_uva.md`](../archivo/experimentos_intermedios/resultados_mpc_practica_uva.md)).

**Realismo.** Con la terapia titulada, los adultos terminan con una dosis diaria total y un ICR
cercanos a los de su tabla clínica en simglucose (por ejemplo, el adulto 1: 56 U/día y 8,2 g/U,
contra 50 U/día y 10 g/U).

| Estrategia | TIR | Bajo 70 (máx. por persona) | Bajo 54 | Sobre 180 | Insulina rápida [U/día] | Carbohidratos extra [g/día] |
|---|---|---|---|---|---|---|
| Reglas 500/1800 | 85,3 % | 1,5 % (7,1 %) | 0,11 % | 13,1 % | 25,1 | 42 |
| Habitual (titulada) | 89,8 % | 1,7 % (3,5 %) | 0,19 % | 8,5 % | 27,6 | 43 |
| Calibrada en el gemelo | 90,2 % | 2,2 % (7,0 %) | 0,16 % | 7,7 % | 29,8 | 53 |
| MPC, límite nominal 4 % | **93,6 %** | 0,7 % (2,9 %) | 0,07 % | 5,7 % | 42,2 | 154 |
| MPC, límite nominal 4 %, pre-bolo | **96,2 %** | 0,8 % (2,4 %) | 0,00 % | 3,0 % | 43,8 | 153 |
| Habitual, pre-bolo | 92,8 % | 1,1 % (2,4 %) | 0,09 % | 6,1 % | 28,0 | 37 |

![Frontera con UVA/Padova](../archivo/experimentos_intermedios/figuras/practica_uva_frontera.png)

![Por persona con UVA/Padova](../archivo/experimentos_intermedios/figuras/practica_uva_personas.png)

**Qué muestran.**

1. **Con personas de otro modelo, el MPC gana con el límite de 4 %.** Contra la calculadora titulada: +3,8 puntos de TIR (IC 95 %: +0,8 a +8,2) y −0,9 bajo 70; más TIR sin más hipoglicemia en 7 de 10 adultos. Contra las reglas 500/1800: +8,3 puntos de TIR (IC +2,5 a +14,6). Cumple las metas clínicas en los 10 adultos (la titulada en 9, las reglas en 6), y el criterio completo del Informe en 7 de 10 contra la titulada.
2. **Aquí el límite nominal se parece más al real.** Con 4 %, los adultos pasan 0,7 % bajo 70; subirlo a 8–16 % ya no da más TIR y sube la hipoglicemia. Estos adultos no tienen el glucagón del mundo de prueba, así que el gemelo exagera menos el riesgo.
3. **El mismo precio**: 42 U/día de insulina (28 la titulada) y 154 g/día de carbohidratos extra (43 la titulada).
4. **Con pre-bolo**, el MPC llega a 96 % de TIR; la titulada con pre-bolo, a 93 %.


---

## 11. Decisiones tomadas

Ver la tabla completa (M1–M31 y M34) en el [plan del MPC](../archivo/planes_y_bitacoras/plan_mpc.md#7-decisiones). Las más importantes:

| ID | Decisión |
|---|---|
| M3, M19 | UKF sobre glucosa + perturbación $d$, ajustado con datos reales (HUPA-0027); con lecturas cada 15 min y los parámetros D11, la configuración `PLATFORM_15MIN` |
| M7, M17, M23 | El escudo nunca bloquea el bolo de una comida; topes y umbrales limitan las correcciones |
| M9 | La calculadora se calibra por paciente: la línea base es fuerte |
| M12b | El gemelo de HUPA-0027 dosifica con el $p_3$ del ajuste con comidas libres, no con el de D11 |
| M15 | Política base = calculadora con Riddell + rescates, como en la Propuesta |
| M16 | La restricción cuenta eventos de hipoglicemia (≥ 15 min bajo 70) |
| M18 | Lecturas en el tope del sensor censuradas |
| M21 | Rondas de certificación crecientes |
| M22 | El UKF estima también la sensibilidad a la insulina |
| M24 | Se evaluó ε = 5, 20 y 40 %; el valor por defecto sigue siendo 5 % y la elección queda para el médico |
| M25 | Variante con las comidas anunciadas 20 min antes de comer (pre-bolo) |
| M26 | Variante que restringe el tiempo esperado bajo 70 (≤ 4 %) y bajo 54 (≤ 1 %) en vez de la probabilidad de un evento |
| M27 | Validación «como en la práctica»: personas fijas, terapia titulada, historial, gemelo ajustado solo con el historial y calculadoras de uso común |
| M28 | Personas de otro modelo (UVA/Padova) para no evaluar con el mismo modelo con que se planifica |
| M29 | Gemelo oráculo (el límite está en el controlador, no en el modelo); stock de inyecciones e ingestas, presupuesto diario de TBR y otras variantes ([`informe_experimentos_mpc.pdf`](../archivo/documentos_previos/informe_experimentos_mpc.pdf)) |
| M30 | Presupuesto de rescates, regla de los 15 inteligente y alarma menos sensible. **Ajuste actual**: `CURRENT_MPC`, `CURRENT_SAFETY` y `CURRENT_CALC` en `mpc/config.py` |
| M31 | El gemelo y el MPC frente a personas UVA/Padova: personalizar es indispensable; el ajuste actual deja demasiada hipoglicemia en ese mundo y la versión conservadora con stock y rescates gana +7 puntos de TIR a las reglas 500/1800 y 500/1500 ([`informe_uva_gemelo.pdf`](../archivo/documentos_previos/informe_uva_gemelo.pdf)) |
| M34 | El UKF se ajusta a cada paciente con sus datos (`mpc/tuning.py`); con P001 quedó casi igual a `PLATFORM_15MIN` |

---

## 12. Limitaciones y próximos pasos

1. **El criterio de éxito del Informe** se cumple en 1 de 6 pacientes en el mundo de prueba (secc. 9). Como en la práctica (secc. 10), en 2 de 12 personas con el límite de 4 % y en 7 de 10 adultos UVA/Padova. Lo que queda es elegir con el médico:
   - la restricción y su nivel. La restricción en TBR es la que da más TIR; el valor por defecto del código sigue siendo el de la Propuesta (evento, ε = 5 %);
   - cómo **titular el límite** para cada persona, igual que se titula la dosis de una calculadora: el límite nominal no es el tiempo bajo 70 que resulta. Falta probar la titulación del límite con días distintos de los evaluados;
   - si se puede pedir al paciente que anuncie las comidas antes de comer.

   Una perilla más, sin probar: el gemelo no tiene glucagón y sobrestima el riesgo de las dosis grandes (secc. 9 y 10). Darle una contrarregulación aproximada podría recuperar TIR, a costa de confiar en un efecto que habría que validar.
2. **Carbohidratos extra.** En la validación práctica, el MPC recomienda 2 a 4 veces más carbohidratos extra que la calculadora titulada (118–194 g/día): sube la insulina y previene las bajas con colaciones y rescates. Hay que acordar con el médico un tope diario que incluya los rescates, o poner un costo a los carbohidratos en el objetivo, y volver a medir.
3. **Datos reales.** Con los parámetros D11, el filtro del MPC gana a la persistencia (secc. 5). Pero para dosificar falta:
   - una sensibilidad a la insulina confiable: la de D11 es demasiado baja (M12b). Los escenarios deberían cubrir el $p_3$ de D11 y el de comidas libres. Con P001, un ajuste de 7 días con comidas libres da una $p_3$ estable ([`simulador_explicado.md`](simulador_explicado.md), Hallazgo 5); el gemelo de HUPA-0027 usa todavía ajustes de 3 días;
   - sumar a P001 (paciente real, autorizado en la plataforma desde el 31-10-2026) a la cohorte del MPC, con su peso real y comidas mejor registradas;
   - el estrato «sin ejercicio» sigue con la marca de respaldo (RMSD de 39 mg/dL con D11).
4. **Cohorte virtual.** En la secc. 9 los pacientes son el mismo modelo que el gemelo, con efectos agregados; en la secc. 10 se probó además con otro modelo (UVA/Padova, sin ejercicio). La realidad será más difícil. A los niños se les acotó $G_b$ a 100–140 mg/dL (basal bien titulada), porque el artículo estimó valores de 30 a 177 mg/dL según el día.
5. **Escudo, dispersión de los escenarios y supuestos de la validación práctica** (titulación semanal, error de registro, variabilidad diaria; `PracticeSettings`). Son valores por defecto razonables, a acordar con el médico.
6. **Supuestos del lazo cerrado:**
   - el paciente cumple siempre la recomendación;
   - la intensidad del ejercicio llega en vivo desde el reloj;
   - la basal no cambia.
7. **Ejercicio de alta intensidad y anaeróbico.** El modelo del planificador sigue sin validarse con datos reales en esos regímenes (Fase 6 del simulador).
