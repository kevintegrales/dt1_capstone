# Plan de implementación del simulador (modelo de Deichmann et al., 2023)

> **Estado (24-10-2026): implementado.** Las 10 fases están programadas en el paquete `t1dsim/` y sus 121 pruebas pasan. Qué se hizo y cómo se comprobó: [`simulador_explicado.md`](../../docs/simulador_explicado.md). Números: [`resultados_validacion.md`](../../resultados/validacion_simulador/resultados_validacion.md). Las decisiones abiertas se tomaron como indica la sección 11.
> **Fecha del plan:** 24 de octubre de 2026.
> **Documentos base:** artículo de Deichmann et al. (2023), Propuesta de modelamiento, Informe de Avance oficial y la guía de implementación hecha con IA (todos en [`docs/`](README.md)).

---

## 0. Resumen en una página

**Qué vamos a construir.** Un simulador en Python del modelo glucosa–insulina con ejercicio de Deichmann et al. (2023). A partir de las dosis de insulina, las comidas y el ejercicio, el simulador calcula la glucosa minuto a minuto. Ese mismo simulador será:

- el **gemelo digital** que usa el MPC para probar acciones antes de recomendarlas;
- el **entorno de entrenamiento** del RL;
- con algunos efectos extra, el **mundo de prueba** donde se evalúan ambos.

**En qué orden.**

1. **Deichmann *vanilla*** (Fases 0–1): las ecuaciones del artículo tal cual, verificadas contra el código oficial de los autores.
2. **Las modificaciones elegidas en el Informe de Avance** (Fases 2–7), una por una y cada una con sus pruebas.
3. **La interfaz que usarán el MPC y el RL** (Fase 8) y, al final, el **mundo de prueba** (Fase 9).

**Tres ideas que guían el plan.**

- **Hay una «respuesta correcta» contra la que comparar.** El código oficial de los autores es público. Lo revisamos (commit `6bc0a4f`, 8 de marzo de 2023) y trae los parámetros exactos, los datos de validación y trayectorias ya calculadas. Nuestra reimplementación tiene que coincidir con esas salidas, no solo «parecerse» a las figuras del artículo.
- **Las ecuaciones casi no cambian para el MPC ni para el RL.** Lo que ellos necesitan es sobre todo una buena forma de usar el simulador: simular muchos casos a la vez, pausar y reanudar, y copiar el estado. Esto se diseña desde el principio. El único cambio en las ecuaciones que pide el MPC es un término de perturbación $d(t)$ que vale cero por defecto (sección 7).
- **Cada fase termina con pruebas que pasan y con su sección del documento explicativo.** Así, al final tendrás un documento que explica paso a paso qué se hizo, escrito mientras se construía.

| Fase | Resultado | ¿Necesaria para empezar el MPC? |
|---|---|---|
| 0. Preparación | Estructura del repo, parámetros oficiales y salidas de referencia | Sí |
| 1. Deichmann *vanilla* | Modelo del artículo verificado (Fig. 3, 4, 5, 6 y Tabla 1) | Sí |
| 2. RK4 vectorizado *(Informe, ajuste 4)* | Simulación rápida de miles de casos a la vez; pausar y reanudar | Sí |
| 3. Insulina con lápiz *(Informe, ajuste 3)* | Bolos como pinchazos, basal constante desde la dosis diaria, IOB y CH activos | Sí |
| 4. Sensor CGM *(Informe, ajuste 2)* | Glucosa intersticial con retardo y ruido | Sí |
| 5. Ejercicio desde la FC *(Informe, ajuste 1)* | FC de Strava → %VO₂máx → counts de acelerómetro | Sí |
| 6. Personalización y validación | Ajuste diario de $p_1$, $p_3$, $G_b$ y comidas; validación por tipo de sesión | Para usar datos reales |
| 7. Residuo anaeróbico *(Informe, Anexo A.1)* | Efecto empírico de intervalos y fuerza | No |
| 8. Interfaz para MPC y RL | Clase `Simulator` con las operaciones que ambos necesitan | Sí |
| 9. Mundo de prueba *(Informe, secc. 5.4)* | Glucagón, sensibilidad intradiaria y absorción con ejercicio, solo para evaluar | No (sí para evaluar) |

---

## 1. Fuentes y cuál manda

Cuando dos fuentes no coinciden, se sigue este orden:

1. **Código oficial** de los autores: <https://gitlab.com/csb.ethz/t1d-exercise-model> (commit `6bc0a4f`). Define los valores exactos de los parámetros y los detalles numéricos que el artículo no menciona.
2. **Artículo** (ecuaciones 1–13).
3. **Informe de Avance oficial**: decide **qué modificaciones** entran en esta iteración.
4. **Propuesta de modelamiento**: da el detalle de cada modificación.
5. **Guía de implementación hecha con IA**: se usa como lista de ideas, con las correcciones de la sección 3.

**Reglas de datos** (Informe, secc. 3.4):

- Ningún dato de participantes (Paciente 1 ni pacientes reclutados) se sube al repositorio.
- Los datos del Paciente 1 no se procesan con IA hasta anonimizarlos formalmente. El código se prueba con datos sintéticos y públicos. El equipo lo corre sobre los datos del Paciente 1 en su servidor.
- **Actualización (noviembre de 2026).** La plataforma autorizó para uso con IA a P001, un paciente real, el 31-10-2026; el filtro lo aplica la base de datos del servidor MCP. Sus datos se leen con el adaptador y quedan solo en `datos_locales/` (ignorada por git). Por decisión del equipo, `docs/pronostico_P001_octubre2026.md` incluye figuras con su CGM, comidas y bolos del 8 al 10 de octubre de 2026; el resto de lo que llega al repositorio son resultados agregados.
- Datos públicos que sí se pueden usar: los del repositorio de Deichmann (estudios de validación digitalizados y datos de 5 niños, licencia CC BY-NC 4.0, uso académico con atribución) y HUPA-UCM (CC BY 4.0, autorizado para uso con IA).

---

## 2. Qué encontramos al revisar el código oficial

Revisamos el código de los autores antes de planificar. Estos hallazgos cambian la implementación:

1. **Parámetros exactos.** Están en `parameters/*.csv`. El «paciente estándar» de las simulaciones de día completo (Fig. 4) es `params_standard.csv`: es la condición V1 **más** los parámetros de alta intensidad y de depleción de glucógeno. Ojo: en `params_T1D-V1.csv`, alta intensidad y depleción están **apagadas** ($q_{3h}=q_{4h}=q_5=\beta=q_6=0$). Para un runner necesitamos `params_standard.csv` como base.
2. **Falta un parámetro en las ecuaciones del artículo.** En la ecuación (8), la producción basal de glucosa es $r_{GPb} = (1-\alpha)\,(p_1 + X_b)$, con $\alpha = 0.27$ (línea 111 de `functions/PAmodel.py`). No es un parámetro independiente: sale de la ecuación (13) en reposo. Por eso:

   $$r_m(t) = \beta\left(\frac{q_3}{q_4}\,Y(t) + (1-\alpha)(p_1 + X_b)\right)$$

3. **Cómo integra el código original.** Avanza de a 1 minuto con `odeint` y mantiene **todas** las entradas constantes dentro de cada minuto: insulina $u$, basal $u_b$, acelerómetro $AC$ y también la aparición de glucosa por comidas $Ra$. Esto se llama *retención de orden cero* (ZOH). Para reproducir sus salidas hay que hacer lo mismo.
4. **Condición inicial.** Insulina en equilibrio con la basal; $X = X_b$; $Q_1 = G_0 V_g$, donde $G_0$ es $G_b$ en simulaciones o **la primera lectura de CGM** en los *replays* de pacientes; $Q_2 = (p_4/p_5)\,Q_1$; estados de ejercicio en cero.
5. **El escenario de la Fig. 4 está completo en el código** (`fullday_simulations.py`):
   - Simulación de 1441 min desde las 6:00.
   - Comidas de 40, 60 y 50 g a las 7:00, 13:00 y 19:00.
   - Ejercicio a las 10:00 o a las 16:00, con $AC$ = 2095, 4317 y 6539 counts/min (30, 60 y 90 % VO₂máx), durante 30, 60 o 180 min. Al 90 % solo se simulan 30 min.
   - $G_b = 120$ mg/dL, $I_b = 12$ μU/mL, peso 70 kg.
   - Los bolos los calcula una **calculadora de bolo** en el momento de cada comida, con la glucosa simulada de ese instante: $\text{bolo} = D/\text{ICR} + (G - 120)/\text{CF}$, con ICR = 17 g/U y CF = 28 mg/dL/U, redondeado a 0.5 U.
6. **Errata de la Fig. 3 confirmada.** En `params_validation.csv`, $q_2 = 0.2798$ 1/min, no $2.93\cdot10^{-6}$ como dice la leyenda.
7. **Personalización en los niños.**
   - Los $p_1$ ajustados son prácticamente **cero** (entre $4.5\cdot10^{-11}$ y $4.5\cdot10^{-4}$, contra 0.0126 de V1).
   - $G_b$ va de 30 a 177 mg/dL.
   - Por comida, $f$ va de casi 0 a 5.2 y $\tau_m$ de 10 a 150 min.

   Estos parámetros absorben mucho error del modelo y del registro.
8. **En el artículo, el «día 2» no es una predicción pura.** Los autores fijan $p_1$ y $p_3$ del día 1, pero en el día 2 **vuelven a ajustar** $G_b$ y los parámetros de cada comida con los datos de ese mismo día. Su meta de RMSD < 25 mg/dL se midió en esas condiciones. Para el MPC necesitamos además una predicción real, sin mirar el día que se predice (Fase 6).
9. **El código de personalización no está publicado.** Solo están los parámetros resultantes. Implementaremos el ajuste nosotros y lo validaremos reproduciendo la Tabla 1.
10. **El repositorio trae salidas ya calculadas.** `suppl/results_validation/BGpred_*.csv` son 261 trayectorias por estudio de validación, calculadas con `params_T1D-V1_pred.csv`. Sirven como referencia exacta **sin tener que ejecutar** el código original. Ese mismo archivo de 261 conjuntos de parámetros es una buena fuente para los rangos de aleatorización del RL y de los escenarios del MPC.
11. **Riesgo numérico.** Cuando $q_{4h} = 0$ (V1 y pacientes) y el régimen de alta intensidad se activa, $q_3/q_4$ es una división por cero. En el código original no explota solo porque $\beta = 0$ multiplica ese término. Nuestra implementación lo protegerá explícitamente.
12. **El código original es reproducible hoy** (comprobado al ejecutar D1). Con Python 3.13, numpy 2.5 y scipy 1.18 da las mismas trayectorias que guardaron los autores (diferencia < $1.4\cdot10^{-6}$ mg/dL). Su replay reproduce la Tabla 1 en 9 de 10 días; en el niño #5, día 2, da RMSD 42.0 en vez de 43.1 mg/dL, diferencia que no logramos explicar (detalle en [`reference/README.md`](../../reference/README.md)).

---

## 3. Correcciones a la guía de implementación hecha con IA

La guía está bien orientada: modelo base primero, cada modificación detrás de un interruptor y cada paso con su prueba. Pero tiene errores y supuestos que ya no calzan con el Informe de Avance.

| # | La guía dice | Lo correcto | Fuente |
|---|---|---|---|
| C1 | $r_{GPb}$ es un parámetro «del repo»; $\alpha$ no aparece en las ecuaciones | $r_{GPb} = (1-\alpha)(p_1+X_b)$ con $\alpha=0.27$; $\alpha$ es necesario | Código, `PAmodel.py:111` |
| C2 | El modelo estándar es la condición V1 | El paciente estándar es `params_standard.csv` (V1 + alta intensidad + depleción). V1 tiene esos efectos apagados | Código, `parameters/` |
| C3 | $Ra(t)$ se evalúa de forma exacta en cada etapa del RK4 | Para reproducir el original, $Ra$ se mantiene constante dentro de cada minuto, igual que $u$ y $AC$. Además simplifica la simulación por lotes | Código, `compute_glucose_*` |
| C4 | Horarios de la Fig. 4 «se toman del repo» | Ya están: sección 2, punto 5. Los bolos dependen de la glucosa simulada, así que el simulador debe poder **pausarse** para decidir el bolo | `fullday_simulations.py` |
| C5 | Cotas de personalización: $p_1, p_3 \in [0.2, 5]\times$ V1; $f\in[0.3,1.5]$; $\tau_m\in[20,180]$ | Esas cotas excluyen los ajustes del propio artículo ($p_1\approx0$, $f$ hasta 5, $\tau_m$ desde 10). $p_1$ debe poder llegar a 0 (escala lineal, no logarítmica). Nueva propuesta en la Fase 6 | Código, `params_patient*.csv` |
| C6 | En el día 2, RMSD < 25 en «predicción» | En el artículo el día 2 reajusta $G_b$ y comidas. Se reportan dos modos: *replay* (como el artículo) y predicción real | Artículo, pág. 12 |
| C7 | Basal: además del modelo constante, implementar el modelo PK de glargina (Schiavon 2020) | El Informe eligió **basal constante** (ajuste 3). El modelo PK queda como trabajo futuro | Informe, secc. 5.2 y A.1 |
| C8 | Personalizar $b$, $q_{1l}$, $q_{2l}$ y el umbral $a_h$ (Paso 17) | El Informe deja los parámetros de ejercicio en **valores poblacionales**. Queda fuera de esta iteración | Informe, secc. 5 |
| C9 | Datos de T1DEXI | El Informe usa **HUPA-UCM** (12 personas con inyecciones; 5 con días suficientes) y la plataforma propia | Informe, secc. 3.3 |
| C10 | CGM cada 5 min | En vivo cada 5 min; historia de LibreView y HUPA-UCM cada 15 min. El ajuste usa **solo puntos medidos**, nunca interpolados | Informe, secc. 3.5 |
| C11 | FC de Strava cada ~1 s, promediada por minuto | La plataforma entrega series de Strava **agregadas cada 5 min**. La conversión debe aceptar cualquier resolución | Informe, Tabla 3.1 |
| C12 | Ruido de sensor AR(1) gaussiano | El Informe cita **Breton y Kovatchev (2008)**: AR(1) transformado con una distribución Johnson SU (no gaussiana). Se implementa esa estructura; el AR(1) gaussiano queda como opción simple | Informe, Anexo A.1 |
| C13 | Recalibración diaria con «resorte», ventana de retención, aceptación en dos etapas e historial versionado | El Informe pide algo más simple: ajustar con un día, predecir el siguiente y repetir cada 24 h. Las protecciones de la guía quedan como mejora opcional para producción | Informe, secc. 5.2 |
| C14 | Calidad de datos: criterios propios (huecos > 30 min, etc.) | Usar los criterios de la plataforma: día **completo** y día **válido** (sensor ≥ 70 %, ≤ 3 h sin lecturas, marcado como completo) | Informe, secc. 3.2 |
| C15 | Residuo anaeróbico ajustado en T1DEXI | Se estima con las **sesiones del propio paciente** | Informe, Anexo A.1 |
| C16 | Implementación principal en numba | Primero numpy vectorizado (más legible). Numba solo si la medición de tiempos muestra que hace falta | Decisión del plan |
| C17 | Priors de absorción por tipo de comida (Paso 21) | No está en el Informe; fuera de esta iteración | Informe |
| C18 | No menciona el término de perturbación hasta la API | $d(t)$ entra al núcleo desde el inicio, con valor 0 por defecto, para que el MPC no obligue a tocar las ecuaciones después | Informe, Anexo A.2 |
| C19 | No menciona la incertidumbre de los parámetros personalizados | La personalización debe entregar intervalos o covarianza: el MPC muestrea escenarios «dentro del intervalo de confianza» y el mundo de prueba también | Informe, secc. 5.3 y 5.4 |

Lo que la guía hace bien y se mantiene:

- el orden *vanilla* → modificaciones;
- las pruebas de equilibrio, filtro, superposición y direcciones fisiológicas;
- RK4 de paso fijo de 1 min;
- IOB y CH activos calculados con el propio modelo;
- la conversión FC → %VO₂máx de Swain y Leutholtz, con su ejemplo numérico (verificado: FC 155, reposo 50, máxima 190, VO₂máx 60 ⇒ 76.46 % ⇒ AC ≈ 5536);
- la validación por tipo de sesión con regla de respaldo.

---

## 4. Alcance de esta iteración

**Dentro:**

- Modelo *vanilla* verificado.
- Los cuatro ajustes del Informe (secc. 5.2):
  1. ejercicio desde la FC;
  2. sensor CGM;
  3. basal constante;
  4. RK4 de paso fijo vectorizado.
- Personalización de $p_1$, $p_3$, $G_b$ y comidas, repetida cada 24 h.
- Validación «ajustar un día, predecir el siguiente», por tipo de sesión, con regla de respaldo.
- Residuo anaeróbico (Anexo A.1).
- Interfaz del simulador para MPC y RL.
- Mundo de prueba, como última fase (el Informe lo pide para evaluar el MPC).

**Fuera (trabajo futuro o de otras etapas):**

- Modelo PK de glargina.
- Personalizar los parámetros de ejercicio y el umbral $a_h$.
- Priors por tipo de comida.
- Recalibración con resorte y versionado.
- Lo que es del MPC o del RL y no del simulador: generador de escenarios, muestreador de pacientes virtuales, filtro de Kalman (UKF), entorno Gymnasium, escudo de seguridad, reducciones de Riddell en la calculadora de bolo.

---

## 5. Arquitectura del código (pensada para el MPC y el RL)

### 5.1 Principios

- **El estado es un arreglo de números.** Copiarlo es copiar un arreglo. Así, «clonar» el paciente para probar acciones (MPC) es trivial.
- **Todo se calcula por lotes.** El simulador recibe $N$ casos a la vez: pacientes, escenarios o acciones. Cada fila tiene su estado, sus parámetros y sus entradas. Un solo paciente es simplemente $N = 1$.
- **Las ecuaciones son una función pura.** `rhs(state, params, inputs)` devuelve las derivadas, sin efectos secundarios. Los integradores (RK4 o el de referencia de scipy) solo llaman a esa función.
- **Las entradas son series por minuto:** $u$, $u_b$, $AC$, $Ra$ y $d$. Las «traducciones» viven fuera del núcleo: de eventos (bolo, comida, sesión) a series por minuto, y de la glucosa al CGM.
- **Se puede avanzar por tramos.** `advance(state, inputs, minutes)` avanza y devuelve el nuevo estado. Esto permite decidir entre tramos: la calculadora de bolo de la Fig. 4, la política base del MPC o cada paso del RL.
- **Cada modificación tiene un interruptor** en una configuración (`ModelConfig`). Con todo apagado, el simulador es el artículo.

### 5.2 Estructura de carpetas propuesta

```
dt1_capstone/
├── docs/
│   ├── plan_implementacion_simulador.md   ← este documento
│   ├── simulador_explicado.md             ← documento explicativo (se escribe fase a fase)
│   └── figuras/                           ← figuras generadas por los scripts
├── t1dsim/                                ← paquete del simulador
│   ├── params.py          # carga de parámetros (valor, unidad y fuente)
│   ├── config.py          # ModelConfig: interruptores de cada modificación
│   ├── model.py           # ecuaciones (rhs), vectorizadas
│   ├── integrate.py       # RK4 de paso fijo + integrador de referencia (scipy)
│   ├── steady_state.py    # condición inicial de equilibrio basal
│   ├── inputs.py          # eventos → series por minuto (bolos, basal, comidas → Ra, AC)
│   ├── bolus_calculator.py# calculadora de bolo del código original
│   ├── insulin_carbs.py   # IOB y CH activos
│   ├── sensor.py          # sensor CGM
│   ├── exercise_hr.py     # FC → %VO2máx → AC
│   ├── fit.py             # personalización (mínimos cuadrados) e incertidumbre
│   ├── validation.py      # ajustar un día / predecir el siguiente, por estrato
│   ├── metrics.py         # RMSD, MARD, TIR, TBR, TAR, LBGI, HBGI, CV
│   ├── anaerobic.py       # residuo anaeróbico
│   ├── test_world.py      # módulos del mundo de prueba (Fase 9)
│   ├── simulator.py       # clase Simulator para MPC y RL (Fase 8)
│   └── data/
│       ├── original/      # CSV de parámetros copiados del repo oficial (licencia BSD-3)
│       └── schema.py      # formato de entrada de días reales
├── reference/             # salidas del código original y datos públicos para pruebas
├── scripts/               # reproducir Fig. 3, 4, 5, 6 y Tabla 1; medir tiempos
└── tests/                 # pruebas automáticas (pytest)
```

### 5.3 Convenciones

- **Vector de estado.** Mismo orden que el código original, para comparar directo con sus salidas:

  | Índice | Estado | Unidad | Qué representa |
  |---|---|---|---|
  | 0 | $x_1$ | μU | insulina subcutánea, compartimento 1 |
  | 1 | $x_2$ | μU | insulina subcutánea, compartimento 2 |
  | 2 | $I$ | μU/mL | insulina plasmática |
  | 3 | $X$ | 1/min | acción remota de la insulina |
  | 4 | $Q_1$ | mg/kg | glucosa en plasma |
  | 5 | $Q_2$ | mg/kg | glucosa en compartimento remoto |
  | 6 | $Y$ | counts/min | intensidad de ejercicio filtrada |
  | 7 | $Z$ | – | aumento de sensibilidad a la insulina por ejercicio |
  | 8 | $r_{GU}$ | 1/min | captación de glucosa independiente de insulina |
  | 9 | $r_{GP}$ | 1/min | producción de glucosa independiente de insulina |
  | 10 | $t_{PA}$ | min | duración de la sesión en curso |
  | 11 | $PA_{int}$ | counts | AC acumulado en la sesión |
  | 12 | $r_{depl}$ | 1/min | caída de producción por depleción de glucógeno |
  | 13 | $t_h$ | min | tiempo en alta intensidad |

  Las extensiones (sensor, módulos del mundo de prueba) agregan estados **al final**, según la configuración.
- **Unidades.** Se documentan en el nombre o en la docstring. Tiempo en minutos. 1 U = $10^6$ μU. Carbohidratos en mg dentro del modelo y en g en la interfaz. $G = Q_1/V_g$.
- **Tiempo real.** UTC por dentro. La hora local solo como «hora del día».
- **Azar.** Toda función aleatoria recibe una semilla; los resultados son reproducibles.
- **Idioma.** Nombres de código en inglés, como el código original y las librerías. Comentarios, docstrings y documentación en español.
- **Dependencias.** Python ≥ 3.11, numpy, scipy, pandas, matplotlib y pytest. Numba es opcional (C16).

---

## 6. Fases

Cada fase tiene: **idea** (qué y por qué), **qué se hace**, **pruebas de aceptación** y, cuando aplica, **qué cambia respecto de la guía**. Una fase está terminada cuando todas sus pruebas pasan **y** su sección del documento explicativo está escrita.

### Fase 0 — Preparación

**Idea.** Dejar listo el terreno: estructura del repo, parámetros oficiales con su fuente y las salidas de referencia contra las que se va a comparar.

**Qué se hace.**

1. Crear el paquete `t1dsim/`, `pyproject.toml`, `tests/` y `.gitignore`. El `.gitignore` excluye carpetas de datos locales, para que ningún dato de participantes llegue al repo por accidente.
2. Copiar a `t1dsim/data/original/` los CSV de parámetros del repositorio oficial, con su licencia (BSD-3) y el commit de origen:
   - `standard`, `T1D-V1`, `T1D-V2`, `T1D-V3`, `healthy`, `insulin`, `validation`, `T1D-V1_pred`;
   - los de cada niño, con sus comidas.

   Agregar una tabla con la unidad y el significado de cada parámetro (Anexo A).
3. ✅ **Hecho (D2).** Datos públicos del repositorio oficial en [`reference/deichmann2023/`](../../reference/README.md): estudios de validación, trayectorias `BGpred_*.csv`, datos de los 5 niños (CC BY-NC 4.0, con atribución) y todos los archivos de parámetros.
4. ✅ **Hecho (D1).** `reference/make_reference.py` ejecuta el código original sin modificarlo y guarda en `reference/outputs/` las 15 trayectorias de la Fig. 4, el replay de los 10 días de los niños y las trayectorias ajustadas de los 13 estudios de validación.

**Pruebas.**

- Al cargar cada conjunto de parámetros, están todos los parámetros con unidad y fuente.
- Los archivos de `reference/` se leen sin errores.

### Fase 1 — Deichmann *vanilla*

**Idea.** Programar exactamente el modelo del artículo y demostrar que reproduce los resultados de los autores. Todo lo que venga después se apoya en esto: si algo falla más adelante, sabremos que no es el modelo base.

**Qué se hace.**

1. `model.py`: las ecuaciones (1)–(11), con el $r_{GPb}$ corregido (C1) y protecciones numéricas:
   - funciones de Hill estables, sin desbordes;
   - $t_{depl}$ cuando $t_{PA} = 0$, igual que el original;
   - división segura en $q_3/q_4$.

   Incluye la entrada $d(t)$, con valor 0 por defecto (C18).
2. `integrate.py`: integrador **de referencia**. Avanza minuto a minuto con scipy (`solve_ivp`, tolerancias estrictas) y entradas constantes dentro del minuto, igual que el original. Es lento pero sirve como regla para medir.
3. `steady_state.py`: condición inicial de equilibrio basal. Opción de partir con $G_0$ igual a la primera lectura, como en los *replays*.
4. `inputs.py` (versión base):
   - $Ra$ por minuto desde la lista de comidas, ec. (11). Admite $f$ y $\tau_m$ compartidos o uno por comida, y comidas repartidas en varios minutos, como en los datos de validación.
   - $u$ y $u_b$ por minuto.
   - $AC$ por minuto.
5. Modo «insulina medida»: dos estudios de validación (Maran, Iscoe) entregan la insulina plasmática en vez de las dosis. Se agrega como opción simple: si hay serie de insulina, el subsistema de insulina se congela.
6. `bolus_calculator.py`: la calculadora de bolo del código original. Se usa en la Fig. 4 y más adelante como base del baseline clínico y de la política base del MPC.
7. `scripts/` que reproducen:
   - la Fig. 3 y la Fig. F del material suplementario (13 escenarios de validación, con intervalos de predicción);
   - la Fig. 4 (día completo);
   - la Fig. 5 y la Tabla 1 (*replay* de los 5 niños con sus parámetros);
   - la Fig. 6 (*replays* con cambios de comida, bolo, intensidad y duración).

**Pruebas de aceptación.**

- **V1, equilibrio:** 48 h sin comidas, bolos ni ejercicio desde el equilibrio ⇒ $\max|G - G_b| < 0.01$ mg/dL.
- **V2, equivalencia con el original:** en los 13 estudios de validación, nuestras trayectorias con los 261 conjuntos de `params_T1D-V1_pred.csv` coinciden con `BGpred_*.csv` ⇒ $\max|\Delta G| < 0.5$ mg/dL. *Es la prueba más importante de la fase.*
- **V3, Fig. 4:** $\max|\Delta G| < 0.5$ mg/dL en las 15 trayectorias de `reference/outputs/fig4/`, incluidos los bolos que calcula la calculadora. Además, las tendencias del artículo:
  - más intensidad y duración ⇒ más caída;
  - al 90 % la glucosa sube durante la sesión y después baja más que con ejercicio moderado;
  - la sesión de la tarde deja la glucosa nocturna más baja que la de la mañana.
- **V4, replay de los niños:** $\max|\Delta G| < 0.5$ mg/dL contra `reference/outputs/patients/`. Con eso el RMSD y el MARD coinciden con la Tabla 1, salvo la pequeña diferencia ya documentada del niño #5, día 2.
- **V5, fisiología:**
  - escalón de $AC = 3000$ ⇒ $Y(5\text{ min}) \approx 0.632 \cdot 3000$;
  - en reposo, $Z(t+600)/Z(t) \approx e^{-1}$;
  - 60 min al 50 % bajan $G$; 30 min al 90 % la suben durante la sesión.
- **V6, robustez numérica:** evaluar `rhs` en $10^4$ estados y entradas aleatorias dentro de rangos físicos no produce NaN ni infinitos. Incluye el caso $q_{4h} = 0$ con alta intensidad.
- **V7, perturbación neutra:** con $d(t) = 0$ el resultado es idéntico al de no tener el término.

### Fase 2 — RK4 de paso fijo, vectorizado *(Informe, ajuste 4)*

**Idea.** El integrador de scipy es preciso pero lento. El MPC necesita unas 5.000 simulaciones por decisión y el RL millones de pasos. RK4 con paso fijo de 1 min, aplicado a muchas filas a la vez, resuelve eso. Su precisión se mide contra el integrador de referencia de la Fase 1.

**Qué se hace.**

1. `rk4_step` y `simulate(x0[N,14], params[N,P], inputs[N,T,·])`, con entradas constantes dentro de cada minuto. Guarda el estado cada $k$ minutos (configurable).
2. `advance(...)` para avanzar por tramos. La Fig. 4 se re-implementa con tramos: avanzar hasta la comida, calcular el bolo y seguir. Así queda probado el mecanismo que usarán la política base del MPC y el RL.
3. Recorte de seguridad a cero en los estados que no pueden ser negativos, con contador de advertencias (si ocurre, indica inestabilidad).
4. Marca de glucosa extrema: $G < 40$ mg/dL **no** detiene la simulación; se registra (el RL penaliza ahí).
5. Medir tiempos: carga tipo MPC (198 acciones × 20 escenarios × 6 h) y carga tipo RL (1000 pacientes × 1 día). Si no alcanza (meta: decenas de segundos por decisión de MPC, Informe 5.3), evaluar numba.

**Pruebas de aceptación.**

- **R1:** RK4 contra el integrador de referencia en todos los escenarios de la Fase 1 ⇒ $\max|\Delta G| < 0.5$ mg/dL.
- **R2:** paso $h = 1$ contra $h = 0.5$ ⇒ $< 0.5$ mg/dL.
- **R3:** simular $N$ casos en lote da lo mismo que simularlos uno por uno (diferencia $< 10^{-10}$).
- **R4:** avanzar por tramos da lo mismo que avanzar de una vez.
- **R5:** copiar el estado a mitad de camino y continuar desde la copia reproduce la misma trayectoria.
- **R6:** tiempos medidos y reportados en el documento.
- **V1–V7 siguen pasando** con RK4.

### Fase 3 — Insulina con lápiz: bolos y basal constante *(Informe, ajuste 3)*

**Idea.** El artículo trabaja con bomba: la basal es una tasa continua. Nuestros pacientes usan lápices:

- cada bolo es un pinchazo;
- la basal es una inyección de acción prolongada, que el Informe decide aproximar como una tasa constante.

Aquí también se calculan dos cantidades que el MPC y el RL «ven»: la insulina activa (IOB) y los carbohidratos activos (COB).

**Qué se hace.**

1. Eventos `Bolus(t, units)`, `BasalDose(t, units, insulin_type)`, `Meal(t, grams)` y `ExerciseSession(...)` → series por minuto.
   - Un bolo de $d$ U en el minuto $k$ es $u[k] = d \cdot 10^6$ μU/min durante ese minuto.
   - Redondeo opcional a la escala del lápiz (1 o 0.5 U).
2. Basal constante: $u_b = D_{basal}\,[\text{U/día}] \cdot 10^6 / 1440$ μU/min. Con ella, la insulina basal de equilibrio es

   $$I_b = \frac{k_2\,u_b}{(k_2+k_3)\,k_4\,V_I\,BW}$$

   y $X_b = (p_3/p_2)\,I_b$, como en el artículo. $G_b$ sigue siendo un parámetro del paciente.
3. Rescates de carbohidratos: son comidas (mismo submodelo de absorción).
4. `insulin_carbs.py`:
   - **IOB:** copia del subsistema lineal $x_1 \to x_2$ alimentada **solo con los bolos informados**. IOB $= (x_1 + x_2)/10^6$ U.
   - **COB de cada comida:** $f\,D_j\,(1 + s/\tau_m)\,e^{-s/\tau_m}$, con $s$ el tiempo desde la comida. Se usan los gramos **informados** y $f$, $\tau_m$ de referencia.

**Pruebas de aceptación.**

- La integral de $u$ es igual a la dosis × $10^6$.
- Con paso de 0.5 U, 2.3 U se redondea a 2.5 U.
- Con basal constante, la prueba de equilibrio V1 sigue pasando.
- IOB vale $d$ justo después del bolo, baja de forma monótona y coincide con $x_1 + x_2$ del modelo cuando la basal está apagada.
- COB vale $fD$ al comer y tiende a 0.
- La respuesta de $(x_1, x_2, I)$ a dos bolos es la suma de las respuestas a cada uno (superposición).

**Limitación a documentar.** Una basal constante es más fiel para degludec que para glargina, que tiene picos y valles. Además, la cinética de insulina se calibró con aspart; en equilibrio solo importa el nivel, y lo compensan los parámetros personalizados $G_b$ y $p_3$.

### Fase 4 — Sensor CGM *(Informe, ajuste 2)*

**Idea.** El modelo entrega glucosa en sangre. El CGM mide glucosa intersticial: va 5–15 min atrasada, tiene ruido y llega en muestras cada 5 o 15 min. El MPC y el RL solo verán esa señal, así que el simulador debe producirla.

**Qué se hace.**

1. Estado extra $G_{CGM}$ con un retardo de primer orden:

   $$\frac{dG_{CGM}}{dt} = \frac{G_{tot} - G_{CGM}}{\tau_s}$$

   - $\tau_s$ configurable: 10 min por defecto, con análisis de sensibilidad en 5 y 15.
   - $G_{tot} = G$, o $G + r_{an}$ si el residuo anaeróbico está activo.
2. Ruido según Breton y Kovatchev (2008), C12:
   - un proceso AR(1) transformado con una distribución Johnson SU;
   - parámetros iniciales tomados de la literatura;
   - luego se calibran con los residuos de la personalización para FreeStyle Libre 2 (decisión D8).

   AR(1) gaussiano disponible como opción simple.
3. Muestreo cada 5 o 15 min, redondeo y recorte a 40–400 mg/dL (rango del sensor). Opción de pérdidas de señal.
4. Cada fila del lote tiene su propio generador de números aleatorios con semilla. Esto permite usar los mismos números aleatorios en todas las acciones del MPC (números aleatorios comunes, Propuesta secc. 7).

**Pruebas de aceptación.**

- Ante un escalón en $G$, $G_{CGM}$ llega al 63 % en $\tau_s$.
- Con muchas muestras, la media, la desviación estándar y la autocorrelación del ruido coinciden con las del modelo elegido.
- Con ruido apagado y $\tau_s \to 0$, el CGM es $G$ redondeada.
- Misma semilla ⇒ mismo ruido.
- El módulo apagado no altera V1–V7 ni R1–R5.

### Fase 5 — Ejercicio desde la frecuencia cardíaca *(Informe, ajuste 1)*

**Idea.** El modelo mide el ejercicio en counts de acelerómetro (AC), pero los pacientes registran frecuencia cardíaca (FC) en Strava o Fitbit. El AC es solo la «moneda interna» del modelo: sus parámetros se calibraron convirtiendo %VO₂máx a AC con la ec. (12). Basta entonces con estimar el %VO₂máx desde la FC e invertir esa recta.

**Qué se hace.**

1. Conversión de Swain y Leutholtz (1997), minuto a minuto dentro de cada actividad:
   - fracción de FC de reserva: $HRR = \text{clip}\big((FC - FC_{rep})/(FC_{máx} - FC_{rep}),\ 0,\ 1\big)$;
   - porcentaje de VO₂máx: $\%VO_2^{máx} = 100\,[HRR + (1 - HRR) \cdot 3.5 / VO_2^{máx}]$;
   - counts: $AC = \max\big(0,\ (\%VO_2^{máx} - 1.7228)/0.0135\big)$.
2. Perfil de FC por paciente (`HRProfile`): $FC_{rep}$, $FC_{máx}$ y $VO_2^{máx}$, con fecha. $VO_2^{máx}$ pesa poco en el resultado; $FC_{rep}$ y $FC_{máx}$ pesan mucho. Fuente por paciente: decisión D4.
3. Acepta series de cualquier resolución (5 min de la plataforma, C11): se pasan a una grilla de 1 min manteniendo el valor de cada intervalo. Se interpolan huecos cortos; se marcan las sesiones con huecos largos.
4. Fuera de las sesiones registradas, $AC = 0$: no se usa la FC del resto del día (estrés, cafeína o calor la elevan sin ejercicio). Para HUPA-UCM, que trae FC continua de Fitbit, hay que definir cómo detectar las sesiones (decisión D5).
5. Se guarda el tipo de actividad (carrera, intervalos, fuerza, otro), que usan la Fase 6 (estratos) y la Fase 7 (residuo).

**Pruebas de aceptación.**

- Ejemplo numérico: FC 155, reposo 50, máxima 190, VO₂máx 60 ⇒ $HRR = 0.75$, 76.46 % VO₂máx, AC ≈ 5536.
- FC en reposo ⇒ AC ≈ 304 (bajo el umbral, no cuenta como ejercicio); FC máxima ⇒ AC ≈ 7280.
- AC es monótona en la FC.
- Ida y vuelta con la ec. (12): error $< 10^{-9}$.
- Una serie con huecos y valores imposibles se limpia según las reglas.

**Limitación a documentar.** En sesiones largas la FC sube aunque el ritmo sea constante (deriva cardíaca). En intervalos y fuerza, la FC suaviza los picos; lo que falte lo cubre el residuo anaeróbico.

### Fase 6 — Personalización, re-ajuste cada 24 h y validación

**Idea.** El modelo poblacional describe a una persona promedio. Para que sea el gemelo de *un* paciente se ajustan los pocos parámetros que el CGM sí permite determinar:

- $p_1$ (efectividad de la glucosa);
- $p_3$ (sensibilidad a la insulina);
- $G_b$ (glucosa basal);
- la absorción de cada comida ($f$, $\tau_m$).

Los demás parámetros, incluidos los de ejercicio, quedan poblacionales. Para saber si el gemelo sirve, se ajusta un día y se predice el siguiente.

**Qué se hace.**

1. **Formato de entrada de días reales** (`data/schema.py`):
   - lecturas de CGM con su hora real (5 o 15 min);
   - bolos, basales, comidas y rescates, con hora del evento y hora de registro;
   - sesiones con FC y tipo;
   - peso;
   - marcas de calidad de la plataforma (día completo o válido, C14).

   El adaptador desde la «tabla de modelamiento» de la plataforma se escribe cuando tengamos su esquema (D3).
2. **Ajuste por mínimos cuadrados** (`scipy.optimize.least_squares`) sobre los puntos **medidos** del CGM (C10), con varios puntos de partida.
   - Se compara el CGM con la glucosa del modelo pasada por el sensor sin ruido (Fase 4). Se reporta también el ajuste directo a $G$, como en el artículo.
   - Cotas iniciales propuestas (C5), basadas en los ajustes publicados:

     | Parámetro | Rango inicial |
     |---|---|
     | $p_1$ | $[0,\ 0.05]$ 1/min, en escala lineal |
     | $p_3$ | $[10^{-6},\ 10^{-4}]$ en escala log |
     | $G_b$ | $[30,\ 250]$ mg/dL |
     | $f$ | $[0,\ 3]$ |
     | $\tau_m$ | $[10,\ 150]$ min |

   - Un $f$ en la cota o mayor que 2 se marca como posible comida mal registrada o no registrada.
3. **Calentamiento:** antes de la ventana de ajuste se simulan las 24 h previas con las entradas registradas (48 h si hubo ejercicio), en vez de partir del equilibrio. Si no hay día previo, se usa el método del artículo: $G_0$ igual a la primera lectura.
4. **Incertidumbre** (C19): covarianza aproximada desde el jacobiano, intervalos de confianza y correlación entre $p_1$ y $p_3$, con aviso si $|\rho| > 0.95$. El MPC la usará para muestrear escenarios y el mundo de prueba para crear el paciente «real».
5. **Validación «ajustar un día, predecir el siguiente», en dos modos** (C6):
   - **Modo artículo (*replay*):** día $d+1$ con $p_1$ y $p_3$ del día $d$; se reajustan $G_b$ y las comidas de $d+1$. Comparable con la Tabla 1.
   - **Modo predicción:** todo fijo desde el día $d$; las comidas de $d+1$ usan valores de referencia. Por defecto, la mediana de las comidas ajustadas del paciente (decisión en D9). Es lo que verá el MPC. Desde D11 se recomienda ajustar con las comidas y $G_b$ comunes y usar esos mismos valores.
6. **Re-ajuste cada 24 h:** ventana deslizante sobre la historia de un paciente (ajustar $d$, predecir $d+1$, avanzar). Solo días válidos según la plataforma.
7. **Validación por tipo de sesión** (`validation.py`):
   - Estratos:
     - sin ejercicio;
     - aeróbico bajo 80 % VO₂máx;
     - aeróbico sobre 80 %;
     - intervalos;
     - fuerza.
   - RMSD y MARD en ventanas desde 1 h antes hasta 6 h después de cada sesión (días completos para «sin ejercicio»).
   - Si un estrato tiene RMSD ≥ 25 mg/dL, se guarda la marca de respaldo de ese estrato. La capa de decisión la usará para recomendar con la calculadora de bolo y las reducciones de Riddell.
8. `metrics.py`: RMSD, MARD, TIR, TBR (< 70 y < 54), TAR (> 180 y > 250), LBGI, HBGI y CV.

**Pruebas de aceptación.**

- **P1, recuperación sintética:** se simula un día con parámetros conocidos y ruido de sensor, se ajusta y se recupera $p_3$ con error < 20 %. Se reporta qué tan bien se recupera $p_1$, que puede ser poco identificable.
- **P2, niños del artículo:** nuestro ajuste del día 1 logra un RMSD menor o igual al de la Tabla 1 + 1 mg/dL. El modo artículo en el día 2 es comparable con la tabla.
- **P3:** la tabla de validación sale en ambos modos y por estrato, con el número de sesiones de cada uno.
- **P4:** la incertidumbre es coherente con la recuperación sintética (los intervalos al 95 % cubren el valor verdadero en la mayoría de las repeticiones).
- **P5:** el re-ajuste cada 24 h es reproducible: la misma historia da los mismos parámetros.
- **Datos reales:** HUPA-UCM (pacientes 0027, 0028, 0026, 0017 y 0023) con el código en el repo. El Paciente 1 lo corre el equipo en su servidor (secc. 1). Meta del Informe: RMSD < 25 mg/dL y MARD < 10 %.

### Fase 7 — Residuo anaeróbico *(Informe, Anexo A.1)*

**Idea.** El modelo solo cubre ejercicio aeróbico, y no hay un modelo fisiológico validado de intervalos y fuerza en DT1. La parte aeróbica de una sesión ya entra por la FC. Lo que el modelo no explica se representa con una forma simple, ajustada a las sesiones del paciente: un escalón de amplitud $A$ durante la sesión que se apaga exponencialmente con escala $T$ después.

$$r_{an}(t) = A\,\mathbb{1}\{t_{ini} \le t \le t_{fin}\} + A\,e^{-(t - t_{fin})/T}\,\mathbb{1}\{t > t_{fin}\}$$

**Qué se hace.**

1. Para cada sesión de intervalos o fuerza:
   - calcular el residuo CGM − modelo personalizado, desde el inicio hasta 4 h después;
   - restar el sesgo de los 30 min previos;
   - ajustar $(A, T)$.
2. Guardar los pares $(A, T)$ por tipo de sesión. Para muestrear (MPC y RL) se toman pares completos, que conservan la relación entre $A$ y $T$.
3. En simulación, $G_{tot} = G + r_{an}$ alimenta al sensor y a las métricas.

**Pruebas de aceptación.**

- Sesiones sintéticas con $(A, T)$ conocidos se recuperan.
- Con el módulo apagado nada cambia.
- Con datos reales (cuando haya sesiones suficientes): agregar el residuo baja el RMSD en validación cruzada entre sesiones.

**Limitación a documentar.** El residuo no realimenta la dinámica: no cambia la captación de glucosa ni la acción de la insulina. Los datos de sesiones anaeróbicas del Paciente 1 aún son escasos (Informe 3.5), así que esta fase puede quedar implementada y probada con datos sintéticos, a la espera de datos.

### Fase 8 — Interfaz del simulador para el MPC y el RL

**Idea.** El MPC, el RL y el gemelo digital usan el mismo simulador de formas distintas:

- **el RL** avanza un episodio decisión por decisión;
- **el MPC** copia el estado actual y prueba muchas acciones en muchos escenarios;
- **el gemelo** reconstruye el estado de hoy simulando las últimas 24–48 h.

Esta fase define la interfaz común. Es una capa delgada sobre lo construido en las fases 2–7.

**Qué se hace.**

```python
class Simulator:
    def __init__(self, params, config, seed): ...  # lote de N pacientes/escenarios
    def reset(self, t0, state=None): ...           # None -> equilibrio basal
    def schedule(self, events): ...                # bolos, basal, comidas, ejercicio
    def advance(self, minutes): ...                # RK4, h = 1 min
    def get_state(self): ...                       # copia (estado + eventos pendientes)
    def set_state(self, s): ...                    # restaurar copia (rollouts del MPC)
    def replicate(self, S): ...                    # copiar cada fila en S escenarios
    def observe(self): ...                         # solo lo que vería el paciente: CGM, IOB, COB, hora
    def truth(self): ...                           # G, G_tot, Z... (solo para evaluar)
```

Además:

- `reconstruct(history, hours=24..48)` para estimar el estado actual desde lo registrado;
- los índices de los estados glucémicos ($X$, $Q_1$, $Q_2$), que corrige el UKF del MPC, y de los que se propagan en lazo abierto (insulina y ejercicio);
- la lectura de las marcas de respaldo de la Fase 6.

**Pruebas de aceptación.**

- `get_state` + `set_state` + `advance` reproduce exactamente la trayectoria.
- `observe()` no usa información oculta: se construye solo con CGM muestreado, bolos y comidas informados, ejercicio registrado y hora.
- Un episodio de 2 días con decisiones cada 30 min corre sin errores.
- Una decisión tipo MPC (198 acciones × 20 escenarios × 6 h, más 5 × 200 de certificación) termina en el tiempo objetivo.

### Fase 9 — Mundo de prueba *(Informe, secc. 5.4 y Anexo A.1)*

**Idea.** Evaluar una estrategia en el mismo modelo con que decide infla los resultados. El mundo de prueba es una versión del simulador con efectos que el planificador **no** conoce. Estos módulos nunca se usan para planificar (MPC) ni para entrenar (RL).

**Qué se hace** (cada módulo con su interruptor, apagado por defecto):

1. **Contrarregulación por glucagón**, inspirada en Dalla Man et al. (2014): forma simplificada que agrega producción de glucosa cuando $G$ cae bajo un umbral.
2. **Sensibilidad intradiaria**, inspirada en Visentin et al. (2018): $p_3 \to p_3\,s(t)$, con promedio diario 1.
3. **Ejercicio y absorción de insulina**, inspirado en Frank et al. (2018): las tasas $k_1$ y $k_2$ aumentan con la intensidad.
4. Paciente «real» con parámetros muestreados del intervalo de confianza de la Fase 6 y otro ruido de sensor.

Si no alcanza el tiempo, basta con el glucagón y el desajuste de parámetros (Propuesta, secc. 9).

**Pruebas de aceptación.**

- Con cada módulo apagado, todas las pruebas anteriores siguen pasando.
- Con glucagón, tras un bolo excesivo el mínimo de glucosa es más alto.
- Con $p_3(t)$ y sin comidas, $G$ oscila con período de 24 h.
- Con absorción por ejercicio, el pico de $I$ tras un bolo previo al ejercicio es mayor y más temprano.

---

## 7. ¿Qué necesitan del simulador el MPC y el RL? ¿Hay que modificar el modelo?

**Respuesta corta:** las 14 ecuaciones del modelo **no** cambian para el MPC ni para el RL. Hay un solo término nuevo, la perturbación $d(t)$ que pide el filtro de Kalman del MPC. Entra al núcleo desde la Fase 1 con valor 0, así que no habrá que reabrir el modelo después. Todo lo demás es la forma de usar el simulador, y se construye en las fases indicadas.

| Necesidad | Quién la usa | ¿Cambia las ecuaciones? | Dónde se resuelve |
|---|---|---|---|
| Perturbación aditiva $d(t)$ [mg/kg/min] en $dQ_1/dt$ para absorber comidas o dosis no registradas | MPC (UKF) | **Sí, un término; vale 0 por defecto** | Fase 1 |
| Simular miles de casos a la vez (acciones × escenarios, o pacientes virtuales) | MPC, RL | No | Fase 2 |
| Parámetros distintos por fila (incertidumbre, aleatorización) | MPC, RL | No | Fase 2 |
| Pausar, decidir y reanudar (política base del MPC con calculadora de bolo y rescates; pasos del RL) | MPC, RL | No | Fase 2 |
| Copiar y restaurar el estado | MPC | No | Fases 2 y 8 |
| Marcar $G < 40$ sin detener la simulación | RL | No | Fase 2 |
| IOB y CH activos calculados solo con lo informado | RL (observación), MPC (política base) | No | Fase 3 |
| CGM con ruido reproducible y números aleatorios comunes | MPC, RL | No | Fase 4 |
| Intervalos de confianza de los parámetros personalizados | MPC (escenarios), mundo de prueba | No | Fase 6 |
| Reconstruir el estado desde las últimas 24–48 h; saber qué estados corrige el UKF | MPC | No | Fases 6 y 8 |
| Residuo anaeróbico muestreable $(A, T)$ | MPC, RL | No (se suma a la salida) | Fase 7 |
| Efectos que el planificador no conoce | Evaluación de MPC y RL | Sí, pero solo en el mundo de prueba, apagados por defecto | Fase 9 |

**Lo que no es del simulador y se construirá con el MPC o el RL** (actualización: las piezas del MPC ya están en el paquete `mpc/`; ver `archivo/planes_y_bitacoras/plan_mpc.md` y `docs/mpc_explicado.md`. Queda el entorno Gymnasium y el currículo del RL):

- escenarios con versión verdadera e informada de cada evento (error de carbohidratos por foto, hora de la dosis);
- muestreador de pacientes virtuales y currículo (el RL puede partir de los 261 conjuntos de `params_T1D-V1_pred.csv` y de los ajustes personalizados);
- UKF y test NIS;
- escudo de seguridad;
- calculadora con reducciones de Riddell;
- entorno Gymnasium.

Una nota para el MPC: las restricciones de hipoglicemia deberían evaluarse sobre la glucosa en sangre simulada $G$ y la observación sobre el CGM. Esto se decide en la etapa del MPC, pero el simulador entrega ambas (`truth` y `observe`).

---

## 8. Resumen de pruebas

| ID | Fase | Qué comprueba |
|---|---|---|
| V1–V7 | 1 | Equilibrio; equivalencia con el código original (13 estudios × 261 trayectorias); Fig. 4; Tabla 1; fisiología; robustez numérica; $d = 0$ neutro |
| R1–R6 | 2 | RK4 vs referencia; $h=1$ vs $h=0.5$; lote = uno a uno; tramos = de una vez; clonar estado; tiempos |
| I | 3 | Integral del bolo; redondeo de lápiz; equilibrio con basal constante; IOB; COB; superposición |
| S | 4 | Retardo del sensor; estadística del ruido; caso sin ruido; semillas; módulo apagado neutro |
| E | 5 | Ejemplo numérico de Swain; extremos; monotonía; ida y vuelta; limpieza de series |
| P1–P5 | 6 | Recuperación sintética; niños del artículo; tablas por modo y estrato; incertidumbre; reproducibilidad |
| A | 7 | Recuperación de $(A, T)$; módulo apagado neutro |
| API | 8 | Clonar estado; observación sin información oculta; episodio de 2 días; tiempo de una decisión MPC |
| M | 9 | Módulos apagados neutros; efectos esperados de glucagón, $p_3(t)$ y absorción |

Todas las pruebas se corren con `pytest`. Opcional: correrlas automáticamente en GitHub Actions en cada PR.

---

## 9. El documento explicativo (lo que leerás al final)

Archivo `docs/simulador_explicado.md`, con figuras en `docs/figuras/`. Se escribe **una sección por fase**, al cerrar cada fase. Está pensado para entender a grandes rasgos qué se hizo, sin necesidad de seguir cada ecuación.

Estructura prevista:

1. **El simulador en una página.** Qué entra, qué sale y para qué se usa (MPC, RL, gemelo, mundo de prueba).
2. **El modelo en cinco bloques**, con el diagrama de la Fig. 1:
   - glucosa;
   - acción de la insulina;
   - insulina inyectada;
   - «memoria» del ejercicio;
   - efectos del ejercicio.

   Por cada bloque: qué representa, en palabras, y la ecuación solo como referencia.
3. **Cómo se programó.** Un mapa de los archivos, qué hace cada uno y cómo se conectan.
4. **Cómo sabemos que está bien.** Cada prueba importante con su figura, por ejemplo nuestra curva sobre la de los autores.
5. **Las modificaciones.** Una sección por cada una, con el mismo formato: idea, qué se hizo, cómo se comprobó, limitaciones.
6. **Cómo usarlo.** Ejemplos cortos: simular un día, cambiar una comida, comparar dos dosis.
7. **Qué queda para el MPC y el RL.**
8. **Glosario.** EDO, integrar, RK4, vectorizar, ZOH, función de Hill, mínimos cuadrados, identificabilidad, RMSD y MARD, entre otros.

---

## 10. Cómo trabajaremos

- Cada fase va en su propia rama y su propio *pull request*, con sus pruebas en verde y su sección del documento explicativo.
- Nada de datos de participantes en el repositorio. Las pruebas usan datos sintéticos y públicos.
- Los resultados que dependan de decisiones abiertas (sección 11) se marcan como provisorios hasta que el equipo las confirme.

---

## 11. Decisiones abiertas

| ID | Decisión | Por qué importa | Propuesta |
|---|---|---|---|
| D1 | ¿Autorizan ejecutar el código original (licencia BSD-3) para generar la referencia de la Fig. 4? | Es la única figura sin salidas precalculadas en el repo oficial | ✅ **Autorizado y hecho** (24-10-2026): `reference/outputs/` |
| D2 | ¿Incluimos en `reference/` los datos públicos del repo oficial (estudios de validación y 5 niños, CC BY-NC 4.0)? | Son la base de las pruebas V2, V4 y P2 | ✅ **Autorizado y hecho** (24-10-2026): `reference/deichmann2023/` |
| D3 | Esquema de la «tabla de modelamiento» de la plataforma: columnas, unidades, zona horaria y marcas de calidad | Para escribir el adaptador de datos reales | ✅ **Tomada:** formato común `DayData` (`t1dsim/data/schema.py`), con adaptador para los niños del artículo. La plataforma expone sus datos por un servidor MCP (`gemelo`, `https://api.dm1lab.cl/mcp`, con token y Cloudflare Access). **No cambia el modelo.** Las credenciales nunca van al repo. ✅ **Resuelta (25-10-2026):** cliente `t1dsim/data/mcp_client.py` y adaptador `t1dsim/data/platform.py` (días locales, solo lecturas medidas, basal estimada de las inyecciones recientes, criterio de día válido según el intervalo real del sensor). Resultados con HUPA-0027 en [`resultados_plataforma.md`](../../resultados/gemelo_datos_reales/resultados_plataforma.md) |
| D4 | Perfil de FC de cada paciente ($FC_{rep}$, $FC_{máx}$, $VO_2^{máx}$): ¿prueba de esfuerzo o estimaciones del reloj o de los datos? | Un error de 5 latidos en $FC_{máx}$ cambia el régimen del modelo | ✅ **Tomada:** prueba de esfuerzo si existe. Si no, `estimate_hr_profile`: $FC_{máx}$ = percentil 99.5 en sesiones; $FC_{rep}$ = percentil 5 de toda la FC; $VO_2^{máx}$ = 45 mL/kg/min si falta |
| D5 | En HUPA-UCM (FC continua de Fitbit), ¿cómo se definen las sesiones de ejercicio si no vienen marcadas? | Fuera de las sesiones $AC = 0$; sin sesiones no hay ejercicio en el modelo | ✅ **Tomada:** `detect_sessions`, con FC de reserva ≥ 30 % durante ≥ 10 min, uniendo cortes ≤ 5 min. A revisar cuando se tengan los datos |
| D6 | Peso corporal de cada paciente | Es una entrada del modelo ($BW$) | ✅ **Tomada:** obligatorio en `DayData`. Sin dato, `DEFAULT_WEIGHT_KG = 70` (paciente estándar), anotado en `info["weight_assumed"]` |
| D7 | Tipo y hora de la insulina basal del Paciente 1 | La basal constante es más fiel para degludec que para glargina | ✅ **Tomada:** basal constante (Informe); limitación documentada |
| D8 | Parámetros del ruido del sensor para Libre 2 | Afectan lo que ven el MPC y el RL | ✅ **Tomada:** Breton-Kovatchev con los parámetros de simglucose (verificados en su código) y retardo de 10 min; calibrar con datos reales |
| D9 | Cotas de personalización y valores de comida para el modo predicción | Ver C5 y C6 | ✅ **Tomada:** cotas de la Fase 6 y comidas futuras con la mediana del paciente. Tras medir la identificabilidad se agregó una configuración recomendada: ventana de 3 días con $p_1$ y $p_3$ comunes, más un resorte suave sobre las comidas (`RECOMMENDED_SETTINGS`) |
| D10 | ¿Merge inmediato de cada fase al pasar sus pruebas, o revisión del equipo antes? | Ritmo de trabajo | ✅ **Tomada:** merge a `main` al terminar la implementación, con todas las pruebas en verde (instrucción del usuario) |
| D11 | ¿Con qué parámetros se predice el día siguiente? | Modo predicción y MPC | ✅ **Tomada:** ajustar igual que se predice: 14 días con $f$, $\tau_m$ y $G_b$ comunes (`PREDICTION_SETTINGS`, `share_unknowns=True`). Con comidas libres el modelo predecía peor que una línea plana con los datos de HUPA-0027 (ver documento explicativo, Hallazgo 4) |

---

## Anexo A. Parámetros del paciente estándar

Valores de `parameters/params_standard.csv` y `parameters/params_insulin.csv` del repositorio oficial (commit `6bc0a4f`). Paciente estándar de la Fig. 4: $G_b = 120$ mg/dL, $I_b = 12$ μU/mL, $BW = 70$ kg.

| Parámetro | Valor | Unidad | Qué representa |
|---|---|---|---|
| $p_1$ | 0.0126 | 1/min | efectividad de la glucosa (se personaliza) |
| $p_2$ | 0.0228 | 1/min | velocidad de la acción de la insulina |
| $p_3$ | 2.78·10⁻⁵ | mL/(μU·min²) | sensibilidad a la insulina, junto con $p_2$ (se personaliza) |
| $p_4$, $p_5$ | 0.058, 0.0885 | 1/min | intercambio entre compartimentos de glucosa |
| $V_g$ | 1.289 | dL/kg | volumen de distribución de la glucosa |
| $\tau_{AC}$ | 5 | min | retardo del filtro de intensidad |
| $b$ | 3.64·10⁻⁶ | 1/count | aumento de sensibilidad por ejercicio |
| $\tau_Z$ | 600 | min | decaimiento del aumento de sensibilidad |
| $\alpha$ | 0.27 | – | fracción del término dependiente de insulina atribuida a la producción (C1) |
| $q_1$, $q_2$ | 6.46·10⁻⁷, 0.0617 | 1/(count·min), 1/min | captación independiente de insulina |
| $q_{3l}$, $q_{4l}$ | 4.46·10⁻⁷, 0.0705 | 1/(count·min), 1/min | producción independiente de insulina, intensidad moderada |
| $q_{3h}$, $q_{4h}$ | 1.17·10⁻⁶, 0.0705 | 1/(count·min), 1/min | producción independiente de insulina, alta intensidad |
| $q_5$ | 0.03 | 1/min | retardo de la salida del régimen de alta intensidad |
| $\beta$, $q_6$ | 0.76, 0.1 | –, 1/min | depleción de glucógeno |
| $a_{depl}$, $b_{depl}$ | 0.0108, 180.6 | min²/count, min | tiempo hasta la depleción |
| $a_Y$, $a_{AC}$, $a_h$ | 1500, 1000, 5600 | counts/min | umbrales: ejercicio, inicio de sesión, alta intensidad |
| $n_1$, $n_2$ | 20, 100 | – | pendiente de las transiciones (funciones de Hill) |
| $t_p$ | 2 | min | tiempo en alta intensidad para cambiar de régimen |
| $k_1$, $k_2$, $k_3$, $k_4$ | 0.0085, 0.011, 0.0247, 0.0357 | 1/min | cinética de la insulina subcutánea y plasmática (aspart) |
| $V_I$ | 104 | mL/kg | volumen de distribución de la insulina |
