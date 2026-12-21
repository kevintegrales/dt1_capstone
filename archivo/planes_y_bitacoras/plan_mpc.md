# Plan de implementación del MPC sobre el gemelo digital

Este plan baja a código lo que la [Propuesta](../../docs/proyecto/Propuesta_modelamiento_RL_MPC.pdf)
(secc. 4 y 7) y el [Informe de Avance](../../docs/proyecto/Informe_Avance_Oficial.pdf) (secc. 5.3, 5.4
y Anexo A.2) dicen del MPC. El MPC usa el simulador `t1dsim` sin cambiar sus ecuaciones. Va
en una carpeta aparte, `mpc/`.

---

## 0. En una página

**Qué hace.** En cada evento (comida, antes del ejercicio, revisión cada 30 min, alarma de
glucosa baja y hora de dormir), el MPC sigue cinco pasos:

1. estima el estado oculto del paciente;
2. enumera las acciones posibles y descarta las prohibidas por el escudo de seguridad;
3. simula cada acción en escenarios inciertos;
4. recomienda la de menor tiempo sobre 180 mg/dL que cumpla la restricción de hipoglicemia;
5. muestra la trayectoria prevista y la explicación.

**Qué se entrega.**

| Pieza | Archivo |
|---|---|
| Paquete del MPC | `mpc/` |
| Pruebas | `tests/test_mpc_*.py` |
| Evaluación en lazo cerrado contra la calculadora con reducciones de Riddell | `scripts/control_mpc/mpc_evaluation.py` → `resultados/diseno_mpc/resultados_mpc.md` |
| Pronóstico con el filtro de Kalman sobre datos reales (HUPA-0027) | sección nueva en `scripts/gemelo/platform_validation.py` |
| Documento explicativo y su PDF | `docs/mpc_explicado.md` |

**Lo que motiva el diseño.** Con HUPA-0027, el modelo corregido solo en el nivel de glucosa
predice peor que la persistencia (ver [`resultados_plataforma.md`](../../resultados/gemelo_datos_reales/resultados_plataforma.md)).
Por eso el filtro de Kalman, con su perturbación $d(t)$, no es opcional: es lo que permite
planificar.

---

## 1. Qué piden los documentos

| Elemento | Qué dice | Fuente |
|---|---|---|
| Épocas de decisión | Comida anunciada; 30–60 min antes del ejercicio; revisión cada 30 min («esperar» es una acción); alarma si se predice < 70 mg/dL en 30 min; hora de dormir | Propuesta 4; Informe A.2 |
| Acciones | Dosis 0…10 U × carbohidratos {0, 10, 15, 20, 30, 45} g = 66; en comidas × instante del bolo δ ∈ {0, 15, 30} min = 198 | Propuesta 4 y 7; Informe 5.3 |
| Escudo | Sin bolo si el CGM está bajo ~90 o bajando; ≥ 2–3 h entre correcciones; topes de IOB y de inyecciones diarias; presupuesto diario de carbohidratos extra; tras sesión anaeróbica solo corrección conservadora; dosis a la escala del lápiz | Propuesta 4; Informe A.2 |
| Estado | Reconstrucción simulando 24–48 h; UKF solo sobre los estados de glucosa más una perturbación $d(t)$; insulina y ejercicio en lazo abierto; rango de observabilidad; test NIS con reinicio | Propuesta 7; Informe 5.3 y A.2 |
| Escenarios | Error de carbohidratos por foto; intensidad y duración reales del ejercicio; parámetros en su intervalo de confianza; números aleatorios comunes | Propuesta 7 |
| Horizonte | Comida o corrección: 4–6 h; pre-ejercicio: ejercicio + 4 h; dormir: hasta la mañana | Propuesta 7 |
| Rollout | Política base: calculadora con reducciones de Riddell más la regla de rescate | Propuesta 7 |
| Objetivo | $\min J = \frac{1}{S}\sum_s \int \mathbb{1}\{G_s > 180\}\,dt$, s.a. cota de Clopper–Pearson al 95 % de $P(G < 70) < 5\,\%$ y $G_{nom} \ge 54$ | Propuesta 7; Informe 5.3 (ec. 5.1) |
| Dos etapas | 20 escenarios para todos; los 5 mejores, en 200 escenarios nuevos | Propuesta 7; Informe A.2 |
| Desempate | $J$, luego riesgo de Kovatchev esperado, luego dosis total, luego carbohidratos | Propuesta 7 |
| Respaldo | Donde el gemelo falle (por tipo de sesión), calculadora con reducciones de Riddell | Informe 5.2 |
| Explicación | Cada sugerencia trae su trayectoria prevista; la decisión final es del paciente | Informe 5.3 y A.2 |
| Evaluación | Mundo de prueba con parámetros del intervalo de confianza, otro ruido y efectos que el MPC no conoce; mismos escenarios para MPC y calculadora; TIR, TBR, TAR, LBGI/HBGI, CV por tipo de sesión; éxito en ≥ 5 pacientes | Informe 5.4; Propuesta 9 |

---

## 2. Arquitectura

### 2.1 Carpeta `mpc/`

```
mpc/
├── config.py           # MPCConfig, SafetyConfig, CalculatorSettings (todos los números con nombre)
├── events.py           # Event: comida, pre-ejercicio, revisión, alarma, dormir; horizonte de cada uno
├── actions.py          # Action (dosis, carbohidratos, δ) y enumeración por evento
├── calculator.py       # calculadora de bolo con IOB, reducciones de Riddell, carbohidratos pre-ejercicio,
│                       # regla de rescate y calibración de ICR/CF por paciente
├── shield.py           # escudo de seguridad: qué acciones se descartan y por qué
├── scenarios.py        # muestreo de escenarios con números aleatorios comunes
├── estimation.py       # reconstrucción + UKF (X, Q1, Q2, Gcgm, d) + test NIS + observabilidad
├── forecast.py         # pronóstico a 30–240 min con el UKF sobre días de datos reales
├── tuning.py           # ajuste del UKF a cada paciente con sus datos (M34)
├── rollout.py          # simula acciones × escenarios con la política base (por lotes)
├── controller.py       # MPCController.decide: dos etapas, Clopper–Pearson, desempate, explicación
├── strategies.py       # estrategias intercambiables: MPC y calculadora (línea base)
├── closed_loop.py      # un día en lazo cerrado: paciente del mundo de prueba + estrategia
└── virtual_patients.py # cohorte de evaluación (5 niños del artículo + HUPA-0027)
```

`pyproject.toml` incluye el paquete `mpc` junto a `t1dsim`.

### 2.2 Una decisión, paso a paso

```
CGM cada 5 min ──► estimation.StateEstimator (UKF) ──► estado x̂ y su covarianza
                                                          │
evento ──► actions.enumerate ──► shield.filter ──► acciones permitidas
                                                          │
scenarios.sample (S = 20, números comunes) ──► rollout.evaluate (acciones × escenarios)
                                                          │
           etapa 1: filtro (nominal ≥ 54, pocas violaciones en 20) y orden lexicográfico
           etapa 2: las 5 mejores en 200 escenarios nuevos → Clopper–Pearson < 5 %
                                                          │
                                   Decision: acción, trayectoria, banda, motivos, texto
```

### 2.3 Qué usa de `t1dsim` (sin tocar las ecuaciones)

| Necesidad | Pieza existente |
|---|---|
| Simular miles de filas con parámetros y entradas por fila | `t1dsim.integrate.simulate` |
| Reconstruir el estado desde lo registrado | `Simulator.from_history`, `initial_states` |
| Perturbación $d(t)$ en $dQ_1/dt$ | canal de entrada `d` |
| IOB y COB solo con lo informado | `t1dsim.insulin_carbs` |
| Incertidumbre de $p_1$, $p_3$, $G_b$ | `FitResult.sample_params` / `cov_theta` |
| Residuo anaeróbico muestreable | `AnaerobicLibrary`, canal `ran` |
| Mundo de prueba (glucagón, sensibilidad intradiaria, absorción, otro sensor) | `t1dsim.test_world` |
| Métricas clínicas y riesgo de Kovatchev | `t1dsim.metrics` |
| Marcas de respaldo por tipo de sesión | `stratified_report().fallback_flags()` |

---

## 3. Cada pieza

### 3.1 Eventos y horizontes (`events.py`)

| Evento | Cuándo | Acciones | Horizonte |
|---|---|---|---|
| `meal` | Al anunciar la comida (con los gramos estimados por foto) | dosis × carbohidratos × δ (198) | 300 min |
| `pre_exercise` | 45 min antes de una sesión planificada | dosis × carbohidratos (66) | fin del ejercicio + 240 min |
| `review` | Cada 30 min, si no hay otro evento | dosis × carbohidratos (66); (0, 0) = esperar | 300 min |
| `alarm` | Si el pronóstico nominal sin acción baja de 70 en los próximos 30 min | solo carbohidratos (6) | 180 min |
| `bedtime` | A la hora de dormir (22:30 por defecto) | dosis × carbohidratos (66) | hasta las 7:00 |

### 3.2 Acciones (`actions.py`)

- Dosis de 0 a 10 U en pasos del lápiz (1 U por defecto; 0,5 U configurable).
- En comidas, el tope sube si la calculadora pide más de 10 U (dosis de la calculadora + 3 U). Así un adulto con comidas grandes no queda limitado por la grilla.
- Los carbohidratos extra se comen en el minuto del evento. El bolo se inyecta en $t + δ$.

### 3.3 Escudo de seguridad (`shield.py`)

Todos los valores viven en `SafetyConfig` y están **a acordar con el médico**. Cada acción
descartada lleva su motivo (para la explicación).

| Regla | Valor por defecto |
|---|---|
| Sin corrección si CGM < 90 mg/dL o bajando (pendiente < −1 mg/dL/min en los últimos 15–30 min) | 90; −1 |
| Solo se corrige sobre este CGM (M23) | 150 mg/dL |
| En comidas con CGM bajo o bajando: bolo limitado a la parte de los carbohidratos (sin corrección) | — |
| Tiempo mínimo desde el último bolo para corregir | 120 min |
| Tope de insulina activa para correcciones (IOB + dosis) | 0,7 × dosis basal diaria |
| Máximo de inyecciones al día (limita correcciones; nunca el bolo de una comida) | 8 |
| Presupuesto diario de carbohidratos extra (los rescates nunca se bloquean) | 60 g |
| Tras fuerza o intervalos: ventana con corrección conservadora | 180 min; solo si CGM > 250; ≤ 50 % de la corrección de la calculadora |
| Alarma | dosis = 0 |
| Respaldo | si el tipo de sesión tiene la marca de respaldo, se recomienda con la calculadora y se avisa |

### 3.4 Calculadora y política base (`calculator.py`)

- **Bolo:** $\text{bolo} = \frac{CH}{ICR} + \frac{G - G_{obj}}{CF} - IOB$, sin negativos y redondeado al lápiz. $G_{obj} = 120$ mg/dL.
- **Reducción de Riddell et al. (2017)** si hay ejercicio en las 3 h siguientes (tabla de Rabasa-Lhoret et al., 2001):

| Intensidad | 30 min | 60 min |
|---|---|---|
| ~25 % VO₂máx | −25 % | −50 % |
| ~50 % VO₂máx | −50 % | −75 % |
| ~75 % VO₂máx | −75 % | −75 % |
| ≥ 80 %, intervalos o fuerza | 0 % | 0 % |

- **Carbohidratos antes del ejercicio (Riddell):** 15 g si G < 90; 10 g si G está entre 90 y 124; 0 g si no.
- **Rescate (regla de los 15):** 15 g de absorción rápida ($τ_m$ = 20 min) si G < 70, revisando cada 15 min.
- **Corrección de la línea base:** solo si CGM > 200 y pasaron ≥ 180 min desde el último bolo.
- **Colación al dormir:** 15 g si CGM < 120 mg/dL, y 20 g si además hubo ejercicio después de las 14:00.
- **Calibración de ICR y CF por paciente:** búsqueda en grilla sobre el gemelo nominal, en días de calibración distintos de los de evaluación. Se elige el par que maximiza el TIR con TBR < 4 %. Parte de las reglas 500/TDD y 1800/TDD, con $TDD ≈ 2 ×$ basal. Así la línea base es fuerte y la comparación es justa.

La **política base del rollout** es esta misma calculadora dentro del horizonte:

- bolo en las comidas futuras ya conocidas, con reducciones de Riddell;
- rescate de 15 g si $G < 70$, revisando cada 15 min.

### 3.5 Escenarios (`scenarios.py`)

Cada escenario $s$ fija, para **todas** las acciones (números aleatorios comunes):

| Fuente de incertidumbre | Modelo | Valor por defecto |
|---|---|---|
| Error de carbohidratos por foto | factor log-normal sobre los gramos anunciados | σ = 0,25 |
| Absorción de cada comida | $f$ y $τ_m$ log-normales alrededor de la mediana del paciente | σ = 0,2 y 0,25 |
| Ejercicio real | intensidad × e^{N(0, 0,15)}; duración × e^{N(0, 0,15)} | — |
| Parámetros | $p_1$ y $G_b$ de `FitResult.sample_params` o desviaciones relativas por defecto; $p_3 · s$ de la posterior del UKF (M22) | $p_1$: 25 %; $G_b$: 10 mg/dL; $s$: 25 % a priori |
| Estado actual | estados filtrados muestreados de la covarianza del UKF | — |
| Residuo anaeróbico | pares $(A, T)$ de la biblioteca del paciente, si hay sesión de fuerza o intervalos | — |

- El escenario 0 es el nominal: todo en su valor central.
- Al muestrear $p_3$, el estado $X$ se reescala por $p_3^{(s)}/\hat p_3$. Así queda coherente con la insulina ya presente.

### 3.6 Estimación del estado (`estimation.py`)

1. **Reconstrucción** (`Simulator.from_history`): simula las últimas 24–48 h con lo registrado. Da los 14 estados.
2. **UKF** sobre $z = (X, Q_1, Q_2, G_{cgm}, d, s)$, con $s$ la sensibilidad relativa a la insulina (M22):
   - Los demás estados (insulina subcutánea y plasmática, ejercicio) se propagan en lazo abierto.
   - Los puntos sigma ($2n+1 = 11$) son **filas de un mismo lote** de `simulate`, cada una con su propio $d$ en el canal de entrada.
   - $d$ es una caminata aleatoria en el filtro.
   - La medición es el CGM: $y = G_{cgm} + v$, con $v \sim N(0, R)$ y $R = 10^2$ (mg/dL)² (M19). Las lecturas en el tope del sensor son censuradas (M18).
3. **Test NIS:** si $ν^2/S > χ^2_{1;0,999} = 10,8$ en 3 lecturas seguidas, se reinicia con la reconstrucción.
4. **Observabilidad:** se calcula el rango numérico (y la condición) de la matriz de observabilidad linealizada por diferencias finitas, y se reporta.
5. **En la predicción**, $d$ decae: $d(t) = \hat d\, e^{-(t - t_0)/τ_d}$. $Q$ y $τ_d$ se eligen con el pronóstico a 30–240 min sobre la primera mitad de la ventana de HUPA-0027 y se reportan sobre la segunda mitad.
6. **Ajuste por paciente** (`tuning.py`, M34): `tune_for_patient` repite esa elección con los días del paciente (D11 con ventana deslizante; grilla de $R$, ruido de $d$, ruido de la glucosa y $τ_d$; calibración con los primeros días predichos y prueba con los últimos). `scripts/gemelo/tune_estimator.py` lo corre con los datos de la plataforma.

### 3.7 Rollout por lotes (`rollout.py`)

- Filas = acciones × escenarios (198 × 20 = 3.960 en una comida).
- Se simula en tramos de 15 min. Entre tramos se aplica la política base fila por fila y de forma vectorizada:
  - bolo de la calculadora en las comidas futuras;
  - rescate si $G < 70$.
- La IOB de cada fila se lleva con la fórmula cerrada de `insulin_carbs`.
- Se guarda $G$ por minuto. Las restricciones se evalúan sobre la glucosa en sangre $G$ (más el residuo anaeróbico), no sobre el CGM ruidoso: es lo que le pasa al cuerpo.

### 3.8 Selección (`controller.py`)

1. **Etapa 1** (20 escenarios): se descartan las acciones con el escenario nominal bajo 54 mg/dL. Se pasan primero las que tienen a lo más max(1, ⌊ε·20⌋) escenarios con un evento de hipoglicemia (M16, M20), y se ordenan por $J$, riesgo de Kovatchev, dosis, carbohidratos y δ.
2. **Etapa 2** (200 escenarios nuevos): las 5 primeras. Se acepta una acción si la cota de Clopper–Pearson al 95 % de $P(G < 70)$ es < 5 %. Si ninguna pasa, se prueban las siguientes en rondas de 10, 20 y 40 (M21).
3. **Sin ninguna certificada:** se elige la acción más segura (la de menor cota). Se marca `certified = False` y se avisa.
   - **Variante `constraint="tbr"` (M26):** la etapa 1 filtra por la media de la fracción de minutos bajo 70 en los 20 escenarios, y la etapa 2 exige que la cota t de Student al 95 % de esa media sea ≤ 4 % (y ≤ 1 % la de bajo 54). Sin ninguna certificada, la más segura es la de menor tiempo medio bajo 70.
4. **Salida (`Decision`):** acción, trayectoria nominal y banda p10–p90, $J$ y cota de hipoglicemia, tabla de candidatos, acciones bloqueadas por el escudo con su motivo, si se usó el respaldo, tiempo de cómputo y un texto en español para la aplicación.

---

## 4. Evaluación (`closed_loop.py`, `virtual_patients.py`, `scripts/control_mpc/mpc_evaluation.py`)

**Pacientes virtuales** (Informe 5.4: al menos cinco):

- **Los 5 niños del artículo:** paciente estándar con sus $p_1$, $p_3$, $G_b$, $I_b$ y peso personalizados.
- **HUPA-0027:** $p_1$, $p_3$ y $G_b$ medianos del ajuste de 3 días (agregados ya publicados en `resultados_plataforma.md`), 70 kg y basal de 19 U/día.

**Paciente «real» del mundo de prueba.** Sus parámetros se muestrean del intervalo de
confianza. Además tiene:

- glucagón, sensibilidad intradiaria y absorción acelerada por ejercicio;
- sensor `TEST_SENSOR`;
- residuo anaeróbico en fuerza e intervalos.

El gemelo (MPC y calibración de la calculadora) usa la estimación puntual y el modelo sin esos
efectos.

**Días.**

- Tres comidas (más una colación opcional) con hora y tamaño aleatorios, proporcionales al peso.
- El paciente anuncia cada comida con el error de la foto.
- Un tipo de sesión por día: sin ejercicio, aeróbico moderado, aeróbico ≥ 80 %, intervalos o fuerza. El paciente la planifica con intensidad y duración nominales y la hace con variación real.
- La misma semilla genera el mismo día para todas las estrategias.
- El paciente cumple la recomendación.

**Estrategias comparadas.**

- Calculadora calibrada con reducciones de Riddell (línea base).
- MPC.
- Ablación: MPC sin UKF, solo con reconstrucción.
- Variantes evaluadas después de la primera corrida: ε = 5, 20 y 40 % (M24); restricción en el tiempo esperado bajo 70 (M26); y comidas anunciadas 20 min antes, con pre-bolo (M25).

**Métricas.** TIR, TBR < 70 y < 54, TAR > 180 y > 250, LBGI, HBGI y CV, por paciente y por
tipo de sesión. Se reportan también:

- la fracción de decisiones certificadas;
- el tiempo por decisión;
- las dosis y carbohidratos por día.

**Criterio de éxito (Informe 5.4).** En ≥ 5 pacientes: TBR < 70 ≤ 4 %, TBR < 54 ≤ 1 %, TAR > 180
≤ 25 %, y más TIR que la calculadora sin más hipoglicemia.

**Datos reales.** El pronóstico del UKF a 30–240 min sobre HUPA-0027 (contra la persistencia)
se agrega a `resultados_plataforma.md`. Solo se publican agregados.

**Validación «como en la práctica»** (M27; `mpc/practice.py`, `archivo/scripts/mpc_validacion_practica.py`).
La evaluación anterior genera al paciente «real» desde el gemelo y no ajusta el gemelo con datos.
Esta la complementa:

1. Personas fijas (2 por paciente base): $p_1$, $p_3$ y $G_b$ sorteados una vez, con los efectos del mundo de prueba, sensibilidad que cambia de un día a otro y colaciones sin anunciar.
2. Terapia habitual titulada: reglas del 500 y del 1800 con TDD = 2 × basal, ajustadas cada semana mirando el CGM (baja si TBR > 4 % o < 54 > 1 %; sube si TAR > 25 %).
3. Historial de 28 días con esa terapia; queda solo lo registrable (comidas con el error de la foto y hora aproximada, sin las colaciones no anunciadas).
4. Gemelo ajustado solo con el historial (ventanas de 3 días con resorte; mediana), partiendo de la población.
5. Días nuevos, idénticos para todas las estrategias: calculadora de las reglas 500/1800 y 500/1500 sin reglas de ejercicio; la habitual (y escalada ×0,7–×1,3 para su frontera); la calibrada en el gemelo; el MPC con restricción en TBR (límite nominal 2–16 %); con pre-bolo; y el MPC con gemelo exacto como referencia.

**Otro modelo como persona** (M28; `mpc/uva_padova.py`, `--uva`). Los 10 adultos del simulador
UVA/Padova (versión abierta *simglucose*) viven el historial y los días evaluados; el gemelo sigue
siendo Deichmann. Sin ejercicio (ese modelo no lo tiene).

---

## 5. Pruebas (`tests/test_mpc_*.py`)

| Grupo | Qué se prueba |
|---|---|
| Acciones y escudo | 66/198 acciones; cada regla del escudo bloquea lo que debe y deja pasar lo demás; los motivos quedan registrados |
| Calculadora | fórmula con IOB; tabla de Riddell; carbohidratos pre-ejercicio; la calibración encuentra un ICR razonable en el paciente estándar |
| Clopper–Pearson | 0 de 200 → 1,49 %; 0 de 60 → 4,87 %; valores contra `scipy.stats.beta` |
| Rollout | sin política base = `Simulator.advance`; el rescate se activa bajo 70; bolo de la calculadora en una comida futura; números comunes entre acciones |
| UKF | con una comida no registrada, $\hat d > 0$ y el pronóstico mejora frente al lazo abierto; el NIS reinicia ante un desajuste grande; observabilidad de rango completo |
| Ajuste del UKF (M34) | la grilla devuelve su mejor fila y coincide con `evaluate`; la configuración elegida no es peor que la por defecto; calibración con los días anteriores y prueba con los posteriores; proceso completo con días sintéticos |
| Controlador | glucosa alta y sin IOB → corrige; glucosa baja → no inyecta y la alarma da carbohidratos; desempate hacia menos dosis; respeta el piso de 54; tiempo de decisión acotado |
| Lazo cerrado | un día corre de punta a punta con ambas estrategias; mismas comidas y sesiones para ambas; métricas finitas |
| Práctica (M27, M28) | personas fijas y días reproducibles; lo registrado tiene los gramos anunciados y no las colaciones ocultas; reglas 500/1800 y 1500; escala de dosis; titulación, historial y ajuste del gemelo; la copia del modelo UVA/Padova da los mismos valores que simglucose; `run_day` con otro «mundo» |

---

## 6. Orden de ejecución

1. `config`, `events`, `actions`, `shield`, `calculator` (+ pruebas).
2. `scenarios`, `rollout` (+ pruebas, tiempos).
3. `estimation`: UKF, NIS, observabilidad (+ pruebas); ajuste de $Q$ y $τ_d$ con HUPA-0027.
4. `controller` (+ pruebas).
5. `strategies`, `closed_loop`, `virtual_patients` (+ pruebas).
6. `scripts/control_mpc/mpc_evaluation.py` → `resultados/diseno_mpc/resultados_mpc.md`; sección del UKF en `resultados_plataforma.md`.
7. `docs/mpc_explicado.md` + PDF; README; PR y merge.

---

## 7. Decisiones

| ID | Decisión | Por qué |
|---|---|---|
| M1 | El MPC es un paquete aparte (`mpc/`) que solo **usa** `t1dsim` | Pedido del usuario; las ecuaciones no cambian (plan del simulador, secc. 7) |
| M2 | Filas del lote = acciones × escenarios, con números aleatorios comunes; política base en tramos de 15 min | Vectoriza las ~5.000 simulaciones por decisión; comparaciones justas entre acciones |
| M3 | UKF sobre $(X, Q_1, Q_2, G_{cgm}, d)$; $d$ como caminata aleatoria al filtrar y con decaimiento $τ_d$ al predecir | Propuesta 7 («filtrar solo lo observable»); el decaimiento evita extrapolar una comida no registrada para siempre |
| M4 | Restricciones sobre la glucosa en sangre $G$ (+ residuo anaeróbico), no sobre el CGM | Es lo que le pasa al cuerpo; el ruido del sensor no debe decidir |
| M5 | Etapa 1 con filtro (nominal ≥ 54 y ≤ 1/20 bajo 70) antes de ordenar por $J$; certificación en rondas de 5 (hasta 3) | Sin filtro, las 5 de menor $J$ son las más agresivas y casi nunca certifican |
| M6 | Si nada certifica: la acción más segura, marcada como no certificada | Siempre hay una recomendación, y es explícita sobre su riesgo |
| M7 | En comidas con CGM bajo o bajando, bolo solo para los carbohidratos (sin corrección), en vez de prohibirlo | La regla de la Propuesta está pensada para correcciones; prohibir el bolo de una comida causa hiperglicemia segura |
| M8 | Valores por defecto del escudo (secc. 3.3) | Puntos de partida razonables; **a acordar con el médico** |
| M9 | La calculadora se calibra por paciente en el gemelo (grilla, días de calibración) | Línea base fuerte: si el MPC gana, no es porque la calculadora estaba mal ajustada |
| M10 | Tope de 10 U, ampliado en comidas si la calculadora pide más | El Informe fija 0–10 U; un adulto con una comida grande puede necesitar más |
| M11 | Rescates de absorción rápida ($τ_m$ = 20 min) | Glucosa en tabletas o jugo, no una comida mixta |
| M12 | Pacientes virtuales: 5 niños del artículo + HUPA-0027 (con parámetros agregados) | Son los gemelos personalizados que existen hoy; el Paciente 1 se suma cuando esté anonimizado |
| M12b | El gemelo de HUPA-0027 usa el $p_3$ del ajuste con comidas libres (3 días + resorte), no el de D11 | D11 (ajustar igual que se predice) achica $p_3$ por atenuación: sirve para pronosticar, no para dosificar (`simulador_explicado.md`, Hallazgo 4). Muestrear escenarios que cubran ambos valores queda como próximo paso |
| M13 | Marcas de respaldo: el mecanismo se implementa; en la evaluación virtual no se activan | El modelo del gemelo es el del paciente virtual salvo los efectos del mundo de prueba. Con datos reales, el criterio de la marca debe medirse con el pronóstico corregido por el UKF (se propone al equipo) |
| M14 | El sensor del mundo de prueba pasa de σ ≈ 29 a σ ≈ 18 mg/dL (MARD del ruido ≈ 9 %) | El valor anterior era más ruidoso que cualquier sensor actual; el nuevo sigue siendo distinto y más ruidoso que el del planificador (σ ≈ 12) |
| M15 | La política base del rollout es la calculadora con reglas de Riddell más la regla de rescate: bolos de comidas anunciadas, carbohidratos antes del ejercicio, colación al dormir y rescates. Las correcciones de la calculadora quedan como opción (`base_corrections`), apagada | Con solo rescates, el MPC no «sabía» que habría carbohidratos antes del ejercicio y se adelantaba. Con las correcciones de la calculadora, su propio riesgo de hipoglicemia se sumaba a todas las acciones; además, el MPC vuelve a decidir cada 30 min |
| M16 | Una violación es un **evento** de hipoglicemia: ≥ 15 min seguidos bajo 70 mg/dL | Definición de evento del consenso internacional de CGM; un cruce de un minuto no es un evento clínico |
| M17 | El tope de insulina activa y el tope diario de inyecciones limitan las **correcciones**; nunca bloquean el bolo de una comida | Con el tope sobre todo, un paciente resistente a la insulina no podía cubrir sus comidas, y las correcciones agotaban el tope antes de la cena |
| M18 | Las lecturas en el tope del sensor (40 o 400 mg/dL) son censuradas en el filtro | Con la glucosa sobre 400, una lectura plana hacía creer al filtro que la glucosa bajaba |
| M19 | UKF del MPC (valores por defecto, usados en el lazo cerrado): R = 10², ruido de proceso de Q1 y Q2 de 1 mg/kg por √min, de d de 0.15 mg/kg/min por √min, τ_d = 60 min. Para pronosticar con datos reales cada 15 min y los parámetros D11 se agregó `PLATFORM_15MIN` (R = 4², d de 0.8, τ_d = 15 min) | Los primeros se eligieron con HUPA-0027 y los parámetros de 3 días. Tras D11 se repitió la elección con sus parámetros (primera mitad de la ventana 1): con lecturas cada 15 min conviene confiar casi del todo en la lectura, como la corrección de nivel y tendencia de D11, a la que el filtro iguala o mejora levemente en la segunda mitad y en la ventana 2. Con lecturas cada 5 min y más ruido (mundo de prueba) ese ajuste perseguiría el ruido, así que el lazo cerrado conserva los valores por defecto |
| M20 | El filtro de la etapa 1 tolera max(1, ⌊ε·20⌋) violaciones | Con un filtro fijo de 1/20, cambiar ε no cambiaba qué acciones llegaban a certificarse |
| M21 | Las rondas de certificación crecen: 5, 10, 20 y 40 candidatas | El orden por J pone primero muchas variantes de las dosis más altas (cada dosis × 3 instantes); con rondas fijas de 5, la búsqueda no llegaba a la mejor dosis certificable y caía en el respaldo más seguro |
| M22 | El UKF estima también la sensibilidad relativa a la insulina $s$ (multiplica a $p_3$), y los escenarios toman $p_3·s$ de su posterior | El paciente real puede ser mucho menos (o más) sensible que el ajuste; sin $s$, el MPC no aprendía que podía dosificar más. Lo hace el MPC de ETH Zúrich |
| M23 | Solo se corrige con CGM sobre 150 mg/dL | Sin la regla, el desempate por riesgo de Kovatchev (mínimo en 112) producía microcorrecciones de 1 U que agotaban las inyecciones del día |
| M24 | ε se evalúa en 5 % (Propuesta), 20 % y 40 %, en días distintos de los usados para elegirlo. El valor por defecto queda en 5 % | El 5 % resultó mucho más estricto que la meta clínica de TBR; el valor final es una decisión clínica y se discute con el médico con la frontera TIR–TBR (`docs/mpc_explicado.md`, secc. 9) |
| M25 | Variante de evaluación: comidas anunciadas 20 min antes de comer (`run_day(announce_lead=20)`); la calculadora inyecta al anunciar (pre-bolo) y el MPC elige δ | Con el anuncio al comer, el «pico y caída» del modelo castiga las dosis grandes; el pre-bolo de 15–20 min es el consejo clínico habitual |
| M26 | Opción `MPCConfig(constraint="tbr")`: restringir el tiempo esperado bajo 70 (≤ 4 %) y bajo 54 (≤ 1 %) en el horizonte, con una cota t de Student al 95 % sobre los 200 escenarios | ε = 5 % resultó mucho más estricto que la meta clínica; así la restricción usa las mismas metas que el consenso |
| M27 | Validación «como en la práctica»: personas fijas, terapia habitual titulada, historial de 28 días con registro imperfecto, gemelo ajustado solo con el historial y calculadoras de uso común (reglas 500/1800 y 1500) | En la evaluación anterior el paciente sale del gemelo y la calculadora está calibrada en él: la comparación es justa entre estrategias pero optimista. Supuestos (titulación semanal, error de registro, ±12 % de sensibilidad diaria, colaciones ocultas) en `PracticeSettings` |
| M28 | Personas de otro modelo (UVA/Padova de *simglucose*, MIT) para la validación práctica; copia de sus ecuaciones en `mpc/uva_padova.py`, sin importar el paquete | Evita evaluar con el mismo modelo con que se planifica. El paquete depende de `gym`, que no funciona con Python 3.13; la copia se verificó contra el original (diferencia 0) |
| M29 | Opciones nuevas, todas apagadas por defecto (`scripts/control_mpc/mpc_experiments.py` las compara; resultados en `resultados/diseno_mpc/resultados_experimentos_mpc.md`): **stock** del día (`SafetyConfig(stock=True)`: ≤ 8 bolos contando los de comida, con inyecciones reservadas para las comidas típicas que faltan; `max_snacks_per_day`: ≤ 4 ingestas extra, una guardada para un rescate; el día del stock empieza a las 6:00; los rescates nunca se bloquean); **precio sombra** de inyecciones y colaciones (`injection_price`, `snack_price`); **horizonte de noche** (`horizon_night`) y **ventana del objetivo** (`objective_minutes`, `objective_minutes_night`: J en la ventana corta, la restricción en todo el horizonte); **cola proyectada** G(H) + CF·(COB/ICR − IOB) (`terminal_minutes`); **objetivo por exceso** (`objective="excess"`); **presupuesto diario** de tiempo bajo 70 (`tbr_daily_budget`); gemelo con otros módulos (`MPCStrategy(model_config=…)`) y `run_day(oracle_info=True)` para el **experimento del gemelo oráculo** | El equipo pidió horizontes cortos (1 h de día, 3–5 h de noche), un umbral de 65 mg/dL y un tope de inyecciones y de ingestas; el stock es un problema de capacidad limitada (niveles de protección y precio sombra de la gestión de ingresos, Talluri y van Ryzin 2004). El oráculo separa el costo del modelo del costo del controlador |
| M30 | Rescates: **regla de los 15 inteligente** (`CalculatorSettings(rescue_smart=True)`: no repetir el rescate mientras el CGM ya suba, dentro de 30 min; también en el rollout), **alarma predictiva menos sensible** (`alarm_cgm_max=80`, `alarm_confirm=2`: CGM < 80 y bajando, y 2 lecturas seguidas con pronóstico < 70) y **presupuesto diario de rescates** en la restricción (`rescue_budget`: los rescates esperados en el horizonte, con cota al 95 %, bajo una parte del presupuesto restante) | Las variantes que más subían el TIR lo hacían con 6–10 rescates al día; el equipo pide ≤ 4 (idealmente 2) |
| M31 | El gemelo y el MPC frente a 15 personas UVA/Padova (5 niños, 5 adolescentes, 5 adultos; `scripts/control_mpc/uva_gemelo.py`): pronóstico de varias versiones del gemelo (sin ajustar, ajustado, $p_1$ fijo, con glucagón), respuesta a una comida y a un bolo, y lazo cerrado con el ajuste actual y variantes. Resultado: personalizar es indispensable; el ajuste actual deja demasiada hipoglicemia en ese mundo y la versión conservadora (TBR ≤ 4 % + stock + rescates ≤ 3) gana +7 puntos de TIR a las reglas 500/1800 y 500/1500 sin más hipoglicemia ([`informe_uva_gemelo.pdf`](../documentos_previos/informe_uva_gemelo.pdf)) | Probar con personas de otro modelo antes de confiar en el ajuste elegido; el equipo pidió comparar con las calculadoras de uso común |
| M34 | El UKF se ajusta a cada paciente con `mpc/tuning.py` (`tune_for_patient`, `scripts/gemelo/tune_estimator.py`): grilla de R, ruido de d, ruido de proceso de la glucosa y τ_d, elegidos con el pronóstico a 30–240 min en los primeros días predichos con D11 y probados en los últimos | `PLATFORM_15MIN` (M19) salió de un solo paciente; P001 tiene otro sensor (15 min con tramos de 5) y otra variabilidad. Se elige igual que en M19, sin mirar los días de prueba. Con P001 (16 días de prueba) quedó R = 2², ruido de d de 0,4, ruido de glucosa ×2 y τ_d = 30 min: RMSD medio 27,5 mg/dL contra 27,8 de `PLATFORM_15MIN` y 31,9 de la persistencia. Como la diferencia es mínima, no se agregó una configuración fija de P001 |

---

## 8. Fuera de alcance y riesgos

- **Fuera de alcance:**
  - la interfaz de la aplicación (el MPC entrega el `Decision` y su texto);
  - el RL;
  - la «práctica actual del paciente» real como línea base (no hay reglas suyas registradas; en simulación se aproxima con la terapia habitual titulada, M27).
- **Riesgos:**
  - Los valores del escudo y la dispersión de los escenarios cambian el resultado y deben acordarse con el médico. Se reportan análisis de sensibilidad básicos.
  - El mundo de prueba usa un sensor más ruidoso que el del planificador (σ ≈ 27 contra 11 mg/dL). Es una prueba dura a propósito.
