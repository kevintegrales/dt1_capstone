# El simulador explicado paso a paso

Este documento explica, sin entrar en cada ecuación, **qué se programó, por qué y cómo
sabemos que funciona**. Acompaña al [plan de implementación](../archivo/planes_y_bitacoras/plan_implementacion_simulador.md)
y a los [resultados de validación](../resultados/validacion_simulador/resultados_validacion.md). Los resultados se generan con un
script: si cambia el código, se vuelven a calcular.

Cada fase tiene el mismo formato:

- **Idea**: qué problema resuelve.
- **Qué se hizo**: qué archivo y qué hace.
- **Cómo sabemos que funciona**: pruebas y figuras.
- **Limitaciones**: lo que no resuelve.

---

## 0. En una página

**Qué es.** Un paquete de Python, `t1dsim`, que simula la glucosa de una persona con DT1
minuto a minuto. Sus entradas son la insulina (bolos y basal), las comidas y el ejercicio.
Implementa el modelo de Deichmann et al. (2023) y las modificaciones elegidas en el Informe de
Avance.

**Para qué sirve.** Es la pieza que comparten las tres partes del proyecto:

| Quién lo usa | Para qué |
|---|---|
| **Gemelo digital** | Personalizarlo con los datos de un paciente y predecir su glucosa |
| **MPC** | Copiar el estado del paciente y probar todas las acciones posibles antes de recomendar |
| **RL** | Entrenar una política con millones de días simulados |
| **Mundo de prueba** | Evaluar MPC y RL en un «paciente» con efectos que ellos no conocen |

**Estado.**

- **Las 10 fases del plan están implementadas**, con **137 pruebas automáticas** que pasan.
- **El modelo base reproduce al código original de los autores:**
  - diferencia máxima de 0.09 mg/dL con el integrador rápido (RK4);
  - de $10^{-5}$ mg/dL con el integrador de referencia.
- **Es rápido.** Una decisión completa del MPC tarda ~0.5 s: 3.960 simulaciones de 6 h, más 1.000 para certificar. El Informe estimaba decenas de segundos.
- **Para el MPC y el RL no hubo que cambiar las ecuaciones.** Solo se agregó un término de perturbación $d(t)$, que vale cero por defecto.

**Hallazgos importantes** (detalle en la Fase 6):

1. Con **un solo día** de CGM, la sensibilidad a la insulina $p_3$ queda mal determinada (error típico ~30 %). Ajustar **3 días juntos**, con un «resorte» suave sobre las comidas, la baja a ~10 %.
2. En los niños del artículo, el modo «como el artículo» cumple la meta en promedio (RMSD 22 mg/dL en el día 2). En ese modo, las comidas del día predicho se reajustan con sus propios datos.
3. **Predecir un día completo a ciegas** da errores mucho mayores (RMSD medio 67 mg/dL). Predecir desde la lectura actual, corrigiendo nivel y tendencia con el CGM, gana a la persistencia a 30 min y es algo mejor a 2–4 h. Estos datos de niños son muy volátiles.
4. **Con datos reales de la plataforma (HUPA-0027, 81 días)** el modelo se ajusta bien (RMSD 14 mg/dL) y en modo artículo cumple la meta en el 69 % de los días. Al predecir, en cambio, perdía contra una simple línea plana: ajustaba cada comida y cada día por separado, y eso no se puede hacer con un día que aún no ocurre.
5. **Ajustar igual que se predice (D11)** lo corrige en buena parte: ventana de 14 días con las comidas y $G_b$ comunes. El error del día siguiente baja de 53 a 35 mg/dL (de 64 a 44 en una segunda ventana que no se usó para decidir), cerca de lo máximo que permiten los registros, y el pronóstico desde la lectura actual gana a la persistencia en todos los horizontes en ambas ventanas (un poco más con el filtro de Kalman del MPC). **Pero** esos parámetros achican el efecto de la insulina: sirven para pronosticar, no para dosificar.
6. **Con un segundo paciente real (P001)** se repite lo mismo. El ajuste de un día describe bien ese día pero no predice el siguiente: su $p_3$ cambia hasta 35 veces entre días. D11 predice el día siguiente al nivel de una línea plana y gana a la persistencia desde la lectura actual. **Con 7 días**, $p_3$ queda estable (factor ~4 en 10 bloques de julio a octubre, nunca en la cota) y se puede usar para dosificar sin empeorar el pronóstico (Hallazgo 5).

---

## 1. El modelo en cinco bloques

El modelo es un sistema de **14 ecuaciones diferenciales**. Cada una dice cómo cambia una
cantidad (un «estado») en el tiempo. Simular es avanzar todas juntas, paso a paso. Se leen
en cinco bloques:

| Bloque | Estados | Qué representa |
|---|---|---|
| 1. Glucosa | $Q_1$, $Q_2$ | Glucosa en la sangre y en un compartimento remoto (tejidos), que se intercambian. La glucosa en sangre es $G = Q_1/V_g$. |
| 2. Acción de la insulina | $X$ | La insulina no actúa al instante: $X$ la sigue con retardo y hace desaparecer glucosa. |
| 3. Insulina inyectada | $x_1 \to x_2 \to I$ | La insulina pasa por dos depósitos bajo la piel antes de llegar a la sangre ($I$). |
| 4. «Memoria» del ejercicio | $Y$, $t_{PA}$, $PA_{int}$, $t_h$ | Intensidad suavizada, duración de la sesión, intensidad acumulada y tiempo en alta intensidad. |
| 5. Efectos del ejercicio | $r_{GU}$, $r_{GP}$, $r_{depl}$, $Z$ | Durante la sesión: más captación y más producción de glucosa (independientes de la insulina) y, si la sesión es larga, agotamiento del glucógeno. Después, por horas: más sensibilidad a la insulina ($Z$), causa de la hipoglicemia tardía. |

La ecuación central (ec. 1 del artículo) dice cómo cambia la glucosa en sangre:

$$\frac{dQ_1}{dt} = -\big[p_1 + r_{GU} - (r_{GP} - r_{depl}) + (1+Z)\,X\big]\,Q_1 - p_4 Q_1 + p_5 Q_2 + (p_1 + X_b)\,Q_{1b} + \frac{Ra}{BW}$$

En palabras: la glucosa baja por su propio efecto ($p_1$), por la insulina ($X$, amplificada
por el ejercicio con $1+Z$) y por el ejercicio ($r_{GU}$). Sube por la producción del hígado
(el término basal y $r_{GP}$) y por las comidas ($Ra$).

**Los «interruptores suaves».** Muchos efectos del ejercicio se encienden y apagan con la
función

$$f(x;\,p,\,n) = \frac{(x/p)^n}{1 + (x/p)^n},$$

que vale casi 0 cuando $x < p$ y casi 1 cuando $x > p$. Por ejemplo, «¿hay ejercicio?» se
pregunta con $f(Y;\,1500,\,20)$. Es un «si … entonces» que no rompe la suavidad de las ecuaciones.

**Lo que hay que saber del modelo** (Anexo A del plan tiene todos los parámetros):

- **El ejercicio entra como counts de acelerómetro (AC).** Es la «moneda interna» del modelo; la Fase 5 la calcula desde la frecuencia cardíaca.
- **$p_1$ y $p_3$ son los que se personalizan.** $p_1$ es la efectividad de la glucosa y $p_3$ (junto con $p_2$) la sensibilidad a la insulina.
- **$G_b$ es la glucosa basal del paciente.** Es un parámetro, no una consecuencia de la basal.

---

## 2. Cómo se programó

### Mapa de archivos

| Archivo | Qué hace | Fase |
|---|---|---|
| `t1dsim/layout.py` | Qué significa cada posición de los arreglos de estados y entradas | 0 |
| `t1dsim/params.py` | Parámetros con su unidad y descripción; carga los archivos oficiales | 0 |
| `t1dsim/model.py` | **Las ecuaciones** (el único lugar donde están escritas) | 1 |
| `t1dsim/integrate.py` | Integradores: RK4 rápido y el de referencia (odeint) | 1–2 |
| `t1dsim/steady_state.py` | Condición inicial: el paciente en reposo con su basal | 1 |
| `t1dsim/inputs.py` | De eventos (bolo, comida, sesión) a series por minuto | 1, 3 |
| `t1dsim/bolus_calculator.py` | Calculadora de bolo del código original | 1 |
| `t1dsim/datasets.py` | Casos del repositorio oficial listos para simular | 1 |
| `t1dsim/simulator.py` | La clase `Simulator`: avanzar, pausar, copiar, observar | 2, 8 |
| `t1dsim/insulin_carbs.py` | Insulina activa (IOB) y carbohidratos activos (COB) | 3 |
| `t1dsim/sensor.py` | Sensor CGM: retardo, ruido y muestreo | 4 |
| `t1dsim/exercise_hr.py` | Frecuencia cardíaca → %VO₂máx → AC | 5 |
| `t1dsim/data/schema.py` | Formato común de un día de datos reales (`DayData`) | 6 |
| `t1dsim/data/mcp_client.py` | Cliente del servidor MCP de la plataforma (solo lectura; credenciales por entorno) | 6 |
| `t1dsim/data/platform.py` | Datos de la plataforma → un `DayData` por día local | 6 |
| `t1dsim/fit.py` | Personalización (mínimos cuadrados) e incertidumbre | 6 |
| `t1dsim/validation.py` | «Ajustar un día, predecir el siguiente», por tipo de sesión | 6 |
| `t1dsim/baselines.py` | Predictores de referencia sin modelo (línea plana, regresión lineal, persistencia, tendencia) | 6 |
| `t1dsim/metrics.py` | RMSD, MARD, TIR, TBR, TAR, LBGI, HBGI, CV | 6 |
| `t1dsim/synthetic.py` | Días sintéticos con parámetros conocidos (para probar) | 6 |
| `t1dsim/anaerobic.py` | Residuo anaeróbico | 7 |
| `t1dsim/test_world.py` | Mundo de prueba | 9 |
| `t1dsim/config.py` | Interruptores del mundo de prueba (todo apagado = artículo) | 9 |
| `reference/` | Código original, sus datos y sus salidas (la «respuesta correcta») | 0 |
| `tests/` | Las 137 pruebas del simulador (más las 64 del MPC, `tests/test_mpc_*.py`) | todas |
| `scripts/` | Figuras, tiempos y reporte de resultados | — |

### Cuatro ideas de diseño

1. **El estado es un arreglo de números.** Copiar al paciente es copiar un arreglo. Por eso el MPC puede probar 198 acciones partiendo exactamente del mismo estado.
2. **Todo se calcula por lotes.** El simulador recibe $N$ casos a la vez (pacientes, escenarios o acciones), cada uno con sus parámetros y entradas.
3. **Las ecuaciones se escriben una sola vez**, para una fila y con números simples, lo más parecido al artículo (`model.py`). La librería **numba** las traduce a código de máquina y recorre las filas en paralelo. Sin numba, el mismo código corre como Python normal, solo que más lento.
4. **Las entradas son constantes dentro de cada minuto**, igual que en el código original. Es necesario para reproducirlo y además simplifica todo.

---

## 3. Fases 0 y 1 — Deichmann *vanilla* y cómo sabemos que es fiel

**Idea.** Antes de modificar nada, el modelo base debe ser exactamente el del artículo. Si
algo falla más adelante, así sabemos que el error no está en la base.

**Qué se hizo.**

- Se copió el código oficial de los autores a [`reference/`](../reference/README.md), sin modificarlo (licencia BSD-3), junto con sus datos públicos: estudios de validación y 5 niños.
- `reference/make_reference.py` **ejecuta ese código original** y guarda sus trayectorias (decisión D1). Son la «respuesta correcta».
- Se programaron las ecuaciones (`model.py`) y un integrador que avanza minuto a minuto con el mismo método del original (`odeint`).

**Lo que encontramos en el código original** y no está en el artículo:

- **Falta un parámetro.** La producción basal de glucosa del agotamiento de glucógeno es $r_{GPb} = (1-\alpha)(p_1 + X_b)$, con $\alpha = 0.27$.
- **El «paciente estándar» no es V1.** Es `params_standard.csv`, que incluye alta intensidad y depleción de glucógeno; en V1 están apagadas.
- **Las comidas también se mantienen constantes dentro de cada minuto**, igual que las demás entradas.
- **La Fig. 4 decide los bolos durante la simulación.** Una calculadora usa la glucosa simulada en el momento de cada comida.

**Cómo sabemos que funciona.** Comparamos con todo lo que el código original produce:

| Conjunto | Integrador de referencia | RK4 (Fase 2) |
|---|---|---|
| 13 estudios de validación | $3\cdot10^{-6}$ mg/dL | 0.09 mg/dL |
| 13 × 261 trayectorias guardadas por los autores | $5\cdot10^{-6}$ mg/dL | 0.09 mg/dL |
| Fig. 4: 15 días completos (bolos idénticos) | $3\cdot10^{-6}$ mg/dL | 0.06 mg/dL |
| Replay de 5 niños × 2 días | $2\cdot10^{-5}$ mg/dL | 0.04 mg/dL |

![Validación](figuras/validacion_rabasa.png)

*Las 8 condiciones del estudio de Rabasa-Lhoret:*

- *gris grueso: código original;*
- *azul: nuestra implementación (encima, coinciden);*
- *banda: intervalo de predicción;*
- *puntos: datos.*

![Fig. 4](figuras/fig4_dia_completo.png)

*Fig. 4 del artículo reproducida. Se ven las tendencias que el artículo describe:*

- *más intensidad y duración, más caída;*
- *al 90 % la glucosa sube durante la sesión y después baja más;*
- *180 min llevan a hipoglicemia por agotamiento del glucógeno;*
- *el ejercicio de la tarde deja la noche más baja.*

*Estas tendencias también son pruebas automáticas.*

![Niños](figuras/ninos_replay.png)

*Fig. 5 del artículo: el replay de dos niños con sus parámetros publicados. Como en el
artículo, cada día tiene tres paneles: glucosa con los carbohidratos consumidos; insulina
plasmática modelada con los bolos y la basal; y acelerómetro con la intensidad modelada $Y$.
En los tres, nuestra implementación (azul) va encima del código original (gris grueso). El RMSD y el
MARD de los 10 días coinciden con la Tabla 1 del artículo. La única excepción es el niño #5,
día 2: 42.0 en vez de 43.1 mg/dL. El propio código original da 42.0, así que es una
diferencia del artículo, no nuestra.*

**Limitaciones.** El artículo no valida de forma independiente el régimen de alta intensidad
(> 80 % VO₂máx), y la depleción de glucógeno se calibró con personas sin diabetes.

---

## 4. Fase 2 — RK4 de paso fijo, vectorizado *(Informe, ajuste 4)*

**Idea.** El integrador de referencia es preciso pero lento: elige solo el tamaño de sus
pasos. El MPC necesita miles de simulaciones por decisión y el RL, millones.

**Qué se hizo.**

- **RK4 con paso fijo de 1 minuto.** RK4 estima la pendiente cuatro veces por paso (al inicio, dos veces a la mitad y al final) y las promedia. Con el mismo paso es mucho más preciso que avanzar con una sola pendiente.
- **Vectorizado y en paralelo.** Simula muchas filas a la vez.
- **Se puede pausar.** `advance(minutos)` avanza y se detiene; así se decide algo (un bolo) y se sigue. La Fig. 4 se reprodujo así, y es lo mismo que necesitan la política base del MPC y los pasos del RL.

**Cómo sabemos que funciona.**

- La tabla de arriba: RK4 difiere menos de 0.1 mg/dL del original (meta: 0.5).
- Pruebas que se cumplen:
  - simular por lotes da lo mismo que fila por fila;
  - avanzar por tramos da lo mismo que de una vez;
  - copiar el estado y seguir reproduce exactamente la trayectoria.
- **Tiempos** (contenedor con 4 núcleos):

| Carga | Tiempo |
|---|---|
| 1 paciente × 1 día | 0.002 s |
| MPC: 198 acciones × 20 escenarios × 6 h | 0.45 s |
| MPC: certificar 5 acciones × 200 escenarios | 0.10 s |
| RL: 1000 pacientes × 1 día | 0.24 s |

---

## 5. Fase 3 — Insulina con lápiz y basal constante *(Informe, ajuste 3)*

**Idea.** El artículo trabaja con bomba de insulina. Nuestros pacientes usan lápices: cada
bolo es un pinchazo y la basal es una inyección de acción prolongada.

**Qué se hizo.**

- **Bolo.** Un pulso de 1 minuto con la dosis completa en el primer depósito, $x_1$. Hay redondeo opcional a la escala del lápiz (1 o 0.5 U).
- **Basal.** Tasa constante, $u_b = \text{dosis diaria} \cdot 10^6/1440$ μU/min (decisión del Informe). Con ella se calcula la insulina basal de equilibrio $I_b$.
- **Insulina activa (IOB).** Cuánta insulina rápida sigue bajo la piel, con la misma cinética del modelo y solo con los bolos **registrados**. Tiene fórmula cerrada: tras un bolo de $d$ U, a los $s$ minutos queda $d\cdot r(s)$, con $r(0) = 1$.
- **Carbohidratos activos (COB).** Lo que falta por absorber de cada comida: $f\,D\,(1 + s/\tau_m)\,e^{-s/\tau_m}$. Se usan los gramos **informados**, no los verdaderos.

**Cómo sabemos que funciona.**

- El bolo integra exactamente la dosis.
- La basal constante es un equilibrio (48 h quietas).
- La IOB coincide con la insulina del modelo (diferencia < 1.5 % de la dosis, por el pulso de 1 minuto).
- El COB es exactamente lo que aparece en la sangre.
- La insulina de dos bolos es la suma de la de cada uno (superposición).

**Limitación.** Una basal constante describe bien la degludec, pero no los picos y valles de la
glargina. El modelo farmacocinético de glargina queda como trabajo futuro (plan, C7).

---

## 6. Fase 4 — Sensor CGM *(Informe, ajuste 2)*

**Idea.** El modelo entrega la glucosa en sangre, pero el CGM mide la del líquido intersticial:
va unos 10 minutos atrasada, tiene ruido y llega cada 5 o 15 minutos. El MPC y el RL solo
verán esa señal.

**Qué se hizo.**

1. **Retardo.** Un estado extra sigue a la glucosa con 10 min de atraso (parámetro `tau_s`): $\frac{dG_{CGM}}{dt} = (G - G_{CGM})/\tau_s$. No afecta al resto del modelo.
2. **Ruido** de Breton y Kovatchev (2008), el mismo que usa el simulador abierto simglucose (verificamos sus valores en su código):
   - un proceso aleatorio con memoria, cada 15 min;
   - transformado para tener «colas» realistas (distribución Johnson SU);
   - en promedio da +0.7 mg/dL con desviación estándar de ~11.7 mg/dL.
3. **Muestreo** cada 5 o 15 min, recorte al rango 40–400 mg/dL, redondeo y pérdidas de señal opcionales.
4. **Ruido reproducible.** Cada fila tiene su propio generador aleatorio con semilla: la misma semilla da exactamente el mismo ruido.

![Sensor](figuras/sensor.png)

**Cómo sabemos que funciona.**

- Ante un escalón, el retardo llega al 63 % en $\tau_s$ minutos (5, 10 y 15).
- La media, la desviación y la correlación del ruido coinciden con las fórmulas teóricas.
- Sin ruido, la lectura es la glucosa redondeada.
- El sensor no cambia la glucosa en sangre.

**Limitación.** Los parámetros del ruido son de sensores Dexcom y Guardian. Para el FreeStyle
Libre 2 hay que calibrarlos con los residuos de la personalización (decisión D8).

---

## 7. Fase 5 — Ejercicio desde la frecuencia cardíaca *(Informe, ajuste 1)*

**Idea.** El modelo mide el ejercicio en counts de acelerómetro, pero los pacientes registran
frecuencia cardíaca (FC). Los parámetros del modelo se calibraron convirtiendo %VO₂máx a counts
con una recta (ec. 12 del artículo). Basta con estimar el %VO₂máx desde la FC e invertir esa recta.

**Qué se hizo.** La cadena de Swain y Leutholtz (1997):

$$HRR = \frac{FC - FC_{rep}}{FC_{máx} - FC_{rep}}, \qquad
\%VO_2^{máx} = 100\left[HRR + (1-HRR)\frac{3.5}{VO_2^{máx}}\right], \qquad
AC = \frac{\%VO_2^{máx} - 1.7228}{0.0135}$$

Además:

- **Cualquier resolución.** Las series de FC pueden venir cada segundo o agregadas cada 5 min (como las entrega la plataforma), y se llevan a una grilla de 1 minuto.
- **Limpieza.** Se descartan valores imposibles y se interpolan huecos cortos; una sesión con huecos largos se marca incompleta.
- **Fuera de las sesiones registradas, AC = 0.** El estrés, el café o el calor suben la FC sin que haya ejercicio.
- **Detección de sesiones** en FC continua (para HUPA-UCM, decisión D5): 10 min o más con FC de reserva ≥ 30 %.

![FC a AC](figuras/fc_a_ac.png)

*$FC_{rep}$ y $FC_{máx}$ importan mucho; el VO₂máx, poco. Con FC 155: si la FC máxima es 190,
el AC queda bajo el umbral de alta intensidad (5536). Si es 185, queda sobre él (5730).*

**Cómo sabemos que funciona.**

- El ejemplo numérico del plan da exacto: 76.46 % → AC 5536.
- La FC de reposo da AC ≈ 304: no cuenta como ejercicio.
- La conversión es monótona, y la ida y vuelta con la ec. (12) es exacta.

**Limitación.** En sesiones largas la FC sube aunque el ritmo sea constante (deriva cardíaca).
En intervalos y fuerza, la FC suaviza los picos; eso lo cubre el residuo anaeróbico (Fase 7).

---

## 8. Fase 6 — Personalización y validación

**Idea.** El modelo poblacional describe a una persona promedio. Para que sea el gemelo de
*un* paciente se ajustan los pocos parámetros que el CGM sí permite determinar:

- $p_1$ (efectividad de la glucosa);
- $p_3$ (sensibilidad a la insulina);
- $G_b$ (glucosa basal);
- $f$ y $\tau_m$ de cada comida (cuánto se absorbe y qué tan rápido).

Los parámetros del ejercicio quedan poblacionales, como decidió el Informe.

### Cómo se ajusta

**Mínimos cuadrados.** Se buscan los parámetros que hacen que la glucosa del modelo pase lo
más cerca posible de las lecturas del CGM: se minimiza la suma de los errores al cuadrado.
Detalles:

- Solo se usan lecturas **medidas**, nunca interpoladas.
- Se parte desde varios puntos distintos, para no quedar atrapados en un mal resultado.
- Para que sea rápido, la sensibilidad del error a cada parámetro se calcula con **una sola simulación en lote**. Un ajuste de un día tarda ~0.4 s.

**Incertidumbre.** Además del valor, cada ajuste entrega un intervalo de confianza. El MPC lo
usará para muestrear escenarios y el mundo de prueba para crear el paciente «real». Como los
errores del sensor tienen memoria, el intervalo se ensancha para no ser optimista.

**Comidas sospechosas.** Las comidas con $f > 2$ se marcan como posiblemente mal registradas.

### Hallazgo 1: un día no alcanza para conocer la sensibilidad

Con días sintéticos de parámetros conocidos:

- **Sin ruido de sensor**, el ajuste recupera los parámetros exactos. El método funciona.
- **Con ruido realista**, $p_3$ se recupera con un error típico de ~30 %.

La razón: una subida grande de glucosa se puede explicar con más carbohidratos absorbidos
($f$ alto) **o** con menos sensibilidad ($p_3$ bajo). Con cada comida libre, ambos se
compensan.

![Identificabilidad](figuras/identificabilidad.png)

Dos remedios, que se combinan en la **configuración recomendada**:

1. **Un «resorte» suave** que tira $f$ hacia 1 y $\tau_m$ hacia 45 min. Las comidas siguen
   ajustándose; solo cuesta más alejarlas de lo típico.
2. **Ajustar varios días juntos** con $p_1$ y $p_3$ comunes, y $G_b$ y comidas propios de cada día.

| Configuración | Error típico de $p_3$ |
|---|---|
| 1 día, comidas libres (como el artículo) | 30 % |
| 1 día, con resorte | 20 % |
| **3 días, con resorte (recomendada)** | **10 %** |

En los datos reales de los niños, el resorte empeora el ajuste menos de 0.5 mg/dL.

### Hallazgo 2: qué tan bien predice el gemelo

Se usaron los 5 niños del artículo (2 días cada uno); los datos reales de la plataforma están
en el Hallazgo 3. En tres modos:

| Modo | Qué significa | RMSD medio, día 2 |
|---|---|---|
| Ajuste del día 1 (como el artículo) | Qué tan bien se ajusta el modelo a un día | **9.8 mg/dL** (Tabla 1: 15.7) |
| **Modo artículo** | Día 2 con $p_1$ y $p_3$ del día 1, reajustando $G_b$ y comidas con el día 2 | **22.2 mg/dL** (Tabla 1: 39.4) |
| **Modo predicción** | Día 2 completo con todo fijo desde el día 1, sin ver el CGM | 67.1 mg/dL |

- **Modo artículo:** cumple en promedio la meta del Informe (< 25 mg/dL). Es comparable con el artículo, que validó así.
- **Modo predicción:** el error es mucho mayor. Los niños cambian mucho de un día a otro (el propio artículo estimó $G_b$ = 168 un día y 30 el otro para el niño #1), y la absorción de las comidas futuras no se conoce.

![Personalización](figuras/personalizacion.png)

**Lo que importa para el MPC** no es predecir un día entero a ciegas, sino unas horas
partiendo de la lectura actual. Se agregó un tercer modo, `horizon_forecast`: en cada momento
se corrige la glucosa del modelo con el CGM y se predicen 30 min a 4 h. La corrección tiene
dos partes (la segunda se agregó con D11, Hallazgo 4):

- **Nivel:** la glucosa del modelo se iguala a la lectura actual.
- **Tendencia:** si en los últimos 15 min el CGM se fue alejando del modelo, esa pendiente
  entra como perturbación $d(t)$ y se apaga en ~30 min. Es lo que el modelo no explica
  (una comida mal anotada, un día con otra sensibilidad), estimado en línea.

![Horizonte](figuras/horizonte.png)

*Con estos datos, el gemelo gana a la persistencia («la glucosa se queda igual») a 30 min
(28.8 contra 30.7 mg/dL; solo con el nivel eran 31.8) y es algo mejor a 2–4 h. Los días de los
niños son muy volátiles: la persistencia misma falla por 31 mg/dL a 30 min. El filtro de
Kalman del MPC, con la perturbación $d(t)$, es la versión completa de esta corrección.*

### Hallazgo 3: datos reales de la plataforma (HUPA-0027)

**Qué se hizo.**

- `t1dsim/data/mcp_client.py` lee el servidor MCP de la plataforma, en modo solo lectura. Las credenciales se pasan por el entorno y nunca entran al repositorio.
- `t1dsim/data/platform.py` arma un `DayData` por día.
- `scripts/gemelo/platform_validation.py` repite la validación de esta fase con esos datos. Solo guarda agregados en [`resultados_plataforma.md`](../resultados/gemelo_datos_reales/resultados_plataforma.md).
- Hay dos pacientes autorizados para IA:
  - **HUPA-0027** (HUPA-UCM, CC BY 4.0). Se usó una ventana de 90 días seguidos con 81 días válidos (y luego una segunda, para el Hallazgo 4).
  - **P001**, un paciente real de la plataforma, autorizado desde el 31-10-2026: 659 días entre enero de 2025 y octubre de 2026, con un sensor de 15 min que desde mediados de 2026 agrega tramos de 5 min, y 59 actividades con FC (Hallazgo 5).

**Decisiones del adaptador.**

| Tema | Decisión | Por qué |
|---|---|---|
| Día | De medianoche a medianoche en la hora local del paciente. Los días con cambio de hora duran 1380 o 1500 min | Las comidas y la basal siguen la hora local |
| CGM | Solo lecturas medidas, nunca las que interpola la plataforma | Ajustar a datos inventados sesga los parámetros |
| Eventos | En la hora del evento, no en la de recepción | Es lo que realmente pasó |
| Día válido | ≥ 70 % de las casillas del intervalo real del sensor con al menos una lectura, hueco ≤ 3 h, ≥ 2 comidas con gramos y ≥ 2 bolos | La plataforma mide la cobertura en celdas de 5 min. Con un sensor de 15 min, como el de HUPA, ningún día pasaría |
| Intervalo del sensor | Se infiere **día por día**: el mayor intervalo estándar (1, 5 o 15 min) presente en al menos un 25 % de las separaciones entre lecturas | Un paciente puede cambiar de sensor (P001 pasó de 15 a 5 min en 2026). El FreeStyle Libre guarda una lectura cada 15 min y agrega tramos cada 5 min: esos días se miden contra la serie de 15 min y no quedan con coberturas sobre 100 % |
| Basal | Tasa constante con la dosis diaria estimada de las inyecciones recientes (mediana de 14 días) | En HUPA-0027, 11 de los 90 días no traen la basal anotada; la dosis es muy estable (18–20 U) |
| Peso | 70 kg | La plataforma no lo entrega |
| Ejercicio | Intensidad (AC) desde la FC cada 5 min de cada actividad (Fase 5) | HUPA-0027 no trae actividades (la FC del Fitbit de HUPA no está importada). P001 sí (fuerza y carrera, casi todas con FC) |

**Primeros resultados** (antes de D11; RMSD en mg/dL):

| Prueba | Niños del artículo (media) | HUPA-0027 (mediana) |
|---|---|---|
| Ajuste de un día | 9.8 | **13.8** (MARD 9.9 %) |
| Día siguiente, modo artículo | 22.2 | **20.0** (69 % de los días bajo 25) |
| Día siguiente, modo predicción (3 días + resorte) | 67.1 | 52.8 |
| Pronóstico a 30 min: modelo / persistencia | 31.8 / 30.7 | 20.2 / **16.3** |
| Pronóstico a 4 h: modelo / persistencia | 66.3 / 70.9 | 56.5 / **47.8** |

El modelo describía bien los días ya vistos, pero al predecir perdía contra la persistencia
en todos los horizontes. El Hallazgo 4 explica por qué y cómo se corrigió.

### Hallazgo 4: ajustar igual que se predice (D11)

**Diagnóstico.** Se probó una hipótesis a la vez, con los datos de HUPA-0027
([`resultados_plataforma.md`](../resultados/gemelo_datos_reales/resultados_plataforma.md)):

| Pregunta | Resultado | Conclusión |
|---|---|---|
| ¿Faltan los gramos de algunas comidas? | Las 329 comidas de la ventana traen gramos | No hay nada que imputar |
| ¿Están corridos los tiempos de comidas y bolos? | Cuando la comida se anota 15–180 min después del bolo (79 casos), la glucosa **baja** 25 mg/dL en la hora siguiente al bolo | El prebolo es real; los tiempos son coherentes |
| ¿El modelo gana a una línea plana en la media de los 7 días previos? | Línea plana: **36.0**; modelo: 52.8 | **No.** El modelo inventa subidas y bajadas: su error varía más (41 mg/dL\*) que la propia glucosa dentro del día (32\*) |
| ¿Cuánto se puede predecir con estos registros? | Una regresión lineal flexible sobre comidas, insulina y hora del día: **34.3** | Un día a ciegas tiene un piso de ~34 mg/dL para este paciente |
| ¿Es culpa del $G_b$ elegido? | Con el mejor $G_b$ posible para cada día (mirando el día predicho): 40.1\* | Ayuda, pero no basta: el problema es la forma, no solo el nivel |

\* Experimentos de diagnóstico hechos una vez; no están en el reporte automático.

**La causa.** El ajuste de cada día deja libres $G_b$ y el $f$ y $\tau_m$ de **cada comida**.
Con esa libertad, cada comida se acomoda a su propio día (por eso el ajuste es tan bueno, 14
mg/dL), y $p_1$ y $p_3$ quedan calibrados *para comidas perfectamente conocidas*. Pero al
predecir no se conocen: se usan valores típicos. Los parámetros se entrenaron en
condiciones distintas a las que se usan.

**La solución (D11).** Ajustar igual que se predice: lo que no se conocerá del día
siguiente no queda libre en el ajuste.

- Todas las comidas de la ventana comparten un solo $f$ y un solo $\tau_m$, los mismos que se usarán para el día predicho.
- Todos los días de la ventana comparten un solo $G_b$.
- La ventana es de 14 días: con menos parámetros libres, hacen falta más días para determinarlos.

Así $p_1$, $p_3$ y $G_b$ absorben el comportamiento **promedio** de las comidas. En código:
`fit_days(..., share_meals=True, share_Gb=True)` y
`rolling_validation(..., window_days=14, share_unknowns=True)`.

**Resultados** (RMSD en mg/dL). La ventana 2 es otro tramo de 90 días que no se cruza con el
primero y que **no se usó para decidir** nada: es la prueba independiente
([`resultados_plataforma_ventana2.md`](../resultados/gemelo_datos_reales/resultados_plataforma_ventana2.md)).

| Predecir el día siguiente | Ventana 1 | Ventana 2 |
|---|---|---|
| Referencia: línea plana | 36.0 | 42.0 |
| Referencia: regresión lineal sobre los registros | 34.3 | 42.2 |
| Modo predicción anterior (3 días + resorte) | 52.8 | 63.6 |
| **Modo predicción D11 (14 días, comunes)** | **35.4** | **44.3** |

| Pronóstico desde la lectura actual | 30 min | 60 min | 2 h | 4 h |
|---|---|---|---|---|
| Modelo anterior (solo nivel), ventana 1 | 20.2 | 33.2 | 46.7 | 56.5 |
| **Modelo D11 (nivel + tendencia), ventana 1** | **15.4** | **25.2** | **33.9** | **37.3** |
| Modelo D11 + filtro de Kalman del MPC, ventana 1 | 14.3 | 24.4 | 33.7 | 37.3 |
| Persistencia, ventana 1 | 16.3 | 26.8 | 39.3 | 47.8 |
| Tendencia de las lecturas (sin modelo), ventana 1 | 14.4 | 25.7 | 39.3 | 48.6 |
| **Modelo D11 (nivel + tendencia), ventana 2** | **17.8** | **29.4** | **39.9** | **45.5** |
| Modelo D11 + filtro de Kalman del MPC, ventana 2 | 16.7 | 28.5 | 39.5 | 45.5 |
| Persistencia, ventana 2 | 19.3 | 31.2 | 44.8 | 57.4 |

![Plataforma](../resultados/gemelo_datos_reales/figuras/plataforma.png)

**Qué significa.**

- **Predecir el día siguiente.** El error baja un tercio en ambas ventanas (53 → 35 y 64 → 44 mg/dL) y queda cerca del piso de los registros: en la ventana 1 apenas gana a la línea plana (35.4 contra 36.0) y en la ventana 2 queda 2 mg/dL por encima (44.3 contra 42.0). Llegar a 25 mg/dL para un día entero a ciegas no parece posible con estos registros: ni la regresión flexible se acerca.
- **Pronóstico desde la lectura actual** (lo que usará el MPC). Gana a la persistencia en todos los horizontes y en ambas ventanas, y por mucho a 2–4 h (ventana 1: 34 y 37 contra 39 y 48; ventana 2: 40 y 46 contra 45 y 57). A 30 min, la tendencia de las propias lecturas sigue siendo un poco mejor: ahí manda el sensor, no la fisiología.
- **Con el filtro de Kalman del MPC** (mismos parámetros D11; `mpc.config.PLATFORM_15MIN`) el pronóstico mejora un poco más hasta 2 h y empata a 4 h, y a 30 min pasa a ser el mejor de todos (14.3 contra 14.4 de la tendencia de las lecturas en la ventana 1; 16.7 contra 17.4 en la ventana 2). Su configuración se eligió con la primera mitad de la ventana 1 ([`mpc_explicado.md`](mpc_explicado.md), secc. 5).
- **Parámetros más estables.** $p_1$ deja de quedar en 0 y $G_b$ queda en 121–132 mg/dL en la ventana 1 (antes 95–148). $p_3$ casi no cambia de un día al siguiente, pero por una mala razón (ver abajo).

**Cuidado: son parámetros para pronosticar, no una medición fisiológica.**

- Las comidas comunes quedan con $f$ entre 0.16 y 0.27 y $\tau_m$ casi siempre en la cota de 150 min: el modelo aprende que, en promedio, los gramos anotados explican poco y llegan lentos. Es lo esperable cuando los registros son imprecisos: el efecto promedio se achica (**atenuación**).
- $p_3$ también se achica: mediana 1.7·10⁻⁶ en la ventana 1 y 10⁻⁶ en la ventana 2, contra 5–7·10⁻⁶ con las comidas libres. **Queda en la cota inferior (10⁻⁶) en el 39 % y el 62 % de las ventanas**. El modelo que mejor pronostica casi apaga la insulina y predice con el nivel ($G_b$) y el regreso a él ($p_1$).
- Para el MPC esto importa: con una insulina casi sin efecto, el MPC creería que hacen falta dosis mayores.
- Se revisó con los 19 bolos sin comida cerca de la ventana 1 (mediana 2 U)\*: ambos modelos predicen la bajada observada con errores parecidos (D11 se queda corto en ~6 mg/dL a las 2 h; el ajuste con comidas libres se pasa en ~8). Con tan pocos bolos aislados no se puede decidir cuál $p_3$ es el correcto.
- **Alternativa en dos etapas**\* (ventana 1): tomar $p_3$ del ajuste con comidas libres (3 días + resorte) y ajustar con D11 solo $p_1$, $G_b$, $f$ y $\tau_m$ (`FitSettings(fit_p3=False)` con ese $p_3$ en los parámetros base). El día siguiente queda igual (36.0 mg/dL, con $f \approx 0.7$), pero el pronóstico desde la lectura actual empeora (19.1 / 29.2 / 36.1 / 38.5 mg/dL a 30 / 60 / 120 / 240 min) y pierde contra la persistencia a 30–60 min.

**Recomendación.**

- **Para pronosticar** (este reporte, y el filtro del MPC): D11.
- **Para decidir dosis**, el MPC no debe usar el $p_3$ de D11 tal cual. Debe tomar la sensibilidad del ajuste con comidas libres, o muestrear escenarios que cubran ambos valores, y dejar la seguridad a la capa de respaldo.
- Con P001 se revisó (Hallazgo 5): una $p_3$ de 7 días con comidas libres es estable y no empeora el pronóstico.

### Hallazgo 5: un segundo paciente real (P001)

**Qué se hizo.** Los mismos análisis con P001, solo con resultados agregados (los scripts de
análisis no están en el repositorio; el documento con sus figuras sí:
[`pronostico_P001_octubre2026.md`](pronostico_P001_octubre2026.md)).

**1. Un día no alcanza (igual que en HUPA-0027).** Ajustar con el día anterior y predecir el
siguiente (como el artículo) falla:
- el intervalo de confianza de $p_3$ con un día cubre todo el rango permitido (10⁻⁶–10⁻⁴), con
  correlación de 0.8–0.9 con la absorción de la primera comida;
- su $p_3$ cambia hasta 35 veces entre días seguidos;
- $G_b$ absorbe lo que el modelo no explica del nivel de fondo (72 a 118 mg/dL en días seguidos).

Ajustando 3 días juntos con $p_1$ y $p_3$ comunes y las comidas libres, los tres días se
describen bien (RMSD 16, 24 y 10 mg/dL), pero las comidas tienen que aportar entre 0 y 60 % de
lo registrado y un porcentaje distinto cada día: lo que varía es el efecto de las comidas, no la
fisiología.

**2. D11 en 23 días seguidos** (2 al 24 de mayo de 2026; cada día predicho sin mirarlo). RMSD
mediano del día siguiente en mg/dL:

| A (estándar) | 1 día | 3 días + resorte | **D11 (14 días)** | Línea plana |
|---|---|---|---|---|
| 42.0 | 41.7 | 35.5 | **31.4** | 31.9 |

Como en HUPA-0027, D11 empata con la línea plana y deja $p_3$ en la cota inferior (21 de 22
ventanas), con $f \approx 0.12$. Desde la lectura actual (corrección de nivel y tendencia) le gana
a la persistencia en todos los horizontes: 17.1 / 25.7 / 31.0 / 31.5 contra 18.9 / 29.1 / 39.2 /
43.2 mg/dL a 30 / 60 / 120 / 240 min.

**3. $p_3$ con 7 días.** Ajustando bloques de 7 días válidos seguidos (`fit_days` con
`RECOMMENDED_SETTINGS`, $p_1$ y $p_3$ comunes, comidas libres con resorte):

- en 10 bloques de julio a octubre de 2026, $p_3$ va de 6.4·10⁻⁶ a 2.4·10⁻⁵ (mediana 9.7·10⁻⁶),
  con un cambio típico de 42 % entre bloques y los intervalos de confianza cruzados;
- nunca queda en la cota, y siempre bajo el valor del paciente estándar (2.78·10⁻⁵);
- $G_b$ sigue variando día a día dentro de cada bloque: es propio de cada día por diseño.

**4. Pronóstico del 8 al 10 de octubre** con los días previos, con el filtro de Kalman ajustado a
P001 (`mpc/tuning.py`; ver [`mpc_explicado.md`](mpc_explicado.md), secc. 5). RMSD medio de los
cuatro horizontes: A 32.3, 3 días 25.8, 7 días 25.1 y **D11 23.5 mg/dL**. D11 con la $p_3$ de 7
días fija (`FitSettings(fit_p3=False)`) da lo mismo que D11 libre (23.7). En octubre, D11 no dejó
$p_3$ en la cota (1.0–1.2·10⁻⁵, dentro del intervalo de la de 7 días). Detalle por día y
horizonte en [`pronostico_P001_octubre2026.md`](pronostico_P001_octubre2026.md).

**Recomendación (P001).**

- **Para dosificar:** $p_3$ de un ajuste de **7 días o más** con comidas libres. La ventana de 3
  días (`RECOMMENDED_WINDOW_DAYS`) viene de días sintéticos. Con P001, 3 días todavía dejan
  valores extremos: en las 22 ventanas de mayo, $p_3$ fue de 1·10⁻⁶ (la cota) a 2.1·10⁻⁵, 21 veces
  de diferencia, contra 4 veces con 7 días.
- **Para pronosticar:** D11. Con P001, fijar en D11 la $p_3$ de 7 días no empeora el pronóstico
  (en HUPA-0027 sí lo empeoraba: ver la alternativa en dos etapas, más arriba).
- **El límite lo ponen los registros.** La desviación de la glucosa dentro del día es de ~30
  mg/dL y ningún método baja mucho de eso al predecir un día completo a ciegas. Faltan la hora
  real y la composición de las comidas, y los rescates nocturnos.

**Ruido del sensor (D8).** Los residuos del ajuste de cada día tienen desviación de 16.7 mg/dL
y autocorrelación de 0.87 entre lecturas seguidas. Ese residuo mezcla el error del modelo con
el del sensor, así que todavía no se recalibra el ruido.

### Re-ajuste cada 24 h y validación por tipo de sesión

- **`rolling_validation`.** Avanza día a día: ajusta con los últimos días y predice el siguiente. Solo usa días válidos. Para predecir se recomienda D11: `window_days=14, share_unknowns=True` (los días se pueden repartir en procesos con `n_jobs`).
- **`stratified_report`.** Mide el error en ventanas de 1 h antes a 6 h después de cada sesión, separado por tipo:
  - sin ejercicio;
  - aeróbico < 80 %;
  - aeróbico ≥ 80 %;
  - intervalos;
  - fuerza.
- **Marca de respaldo.** Si un tipo tiene RMSD ≥ 25 mg/dL, el `Simulator` la expone con `fallback_active(tipo)`. Ahí la capa de decisión usará la calculadora de bolo con las reducciones de Riddell. En los niños, todas las sesiones son aeróbicas moderadas y en modo predicción quedan marcadas.

**Limitaciones.**

- Con datos reales solo está HUPA-0027, sin ejercicio. Los estratos con ejercicio siguen probados solo con los niños del artículo y con días sintéticos.
- Con datos del Paciente 1 (adulto, runner) los números pueden cambiar; por eso todo se calcula con scripts.

---

## 9. Fase 7 — Residuo anaeróbico *(Informe, Anexo A.1)*

**Idea.** El modelo solo cubre ejercicio aeróbico, y no hay un modelo fisiológico validado de
intervalos y fuerza en DT1. Lo que el modelo no explica en esas sesiones se representa con una
forma simple, ajustada a las sesiones del propio paciente: un escalón de altura $A$ durante la
sesión que se apaga con escala $T$ después.

![Residuo](figuras/anaerobico.png)

**Qué se hizo.**

- Ajuste de $(A, T)$ por sesión, restando el sesgo previo.
- Una biblioteca de pares por tipo de sesión, que se muestrean completos (así se conserva la relación entre $A$ y $T$).
- `Simulator.add_anaerobic`, que suma el residuo a lo que ve el sensor.

**Cómo sabemos que funciona.**

- Se recuperan $(A, T)$ conocidos a pesar del ruido.
- El residuo cambia lo que ve el sensor, pero no la glucosa en sangre.

**Limitación.** El residuo no cambia la dinámica del modelo. Faltan sesiones reales de
intervalos y fuerza para calibrarlo.

---

## 10. Fase 8 — El `Simulator`, la interfaz para el MPC y el RL

**Idea.** El MPC, el RL y el gemelo usan el mismo simulador de formas distintas:

- **el RL** avanza decisión por decisión;
- **el MPC** copia el estado y prueba muchas acciones;
- **el gemelo** reconstruye el estado de hoy a partir de lo registrado.

```python
from t1dsim import load_original
from t1dsim.simulator import Simulator

sim = Simulator(load_original("standard"), horizon=1440, tod0=360)  # parte a las 6:00
sim.add_meal(60, 45)          # 45 g a las 7:00
sim.add_bolus(60, 3.0)        # 3 U con la comida
sim.add_exercise(600, 660, 4317)  # 1 h al 60 % VO2máx a las 16:00
sim.advance(420)              # avanzar hasta las 13:00
sim.add_meal(420, 70)         # llega el almuerzo: 70 g
obs = sim.observe()           # lo que ve el paciente: CGM, IOB, COB, hora...
copia = sim.replicate(11)     # 11 copias del paciente
copia.add_bolus(420, range(11))  # cada copia prueba una dosis distinta (0 a 10 U)
copia.advance(360)            # 6 h hacia adelante
```

![MPC](figuras/mpc_demo.png)

*Lo que hará el MPC en cada decisión: probar todas las dosis desde el mismo estado y elegir
la mejor que no cause hipoglicemia.*

**Operaciones disponibles:**

| Grupo | Operaciones |
|---|---|
| Inicio | `reset` (equilibrio basal) |
| Eventos | `add_bolus`, `add_meal`, `add_exercise`, `set_basal`, `add_perturbation` (la $d(t)$ del UKF), `add_anaerobic`, `schedule` |
| Avanzar | `advance`, `advance_to` |
| Copiar | `get_state` / `set_state`, `replicate`, `select`, `set_params` |
| Mirar | `observe` (solo lo que vería el paciente, con valores **informados**) y `truth` (lo oculto, solo para evaluar) |
| Reconstruir | `Simulator.from_history(params, día, hasta)`: simula lo registrado y deja el simulador «en el presente», con la insulina activa, el efecto del ejercicio y las comidas que aún se absorben |
| Para el UKF | `GLUCOSE_STATES` y `OPEN_LOOP_STATES`, para que el filtro corrija solo $X$, $Q_1$ y $Q_2$ |
| Respaldo | `fallback_active(tipo)` |

**Cómo sabemos que funciona.**

- Reconstruir partiendo de glucosas iniciales distintas (80 y 200 mg/dL) termina en la misma glucosa tras 24 h (diferencia < 1 mg/dL): lo que pasó antes se olvida.
- `observe` no contiene información oculta: un bolo no registrado no aparece en la IOB.
- Un episodio de 2 días con decisiones cada 30 min corre sin errores.
- Una decisión del tamaño del MPC tarda ~0.5 s (la prueba exige menos de 30 s, para no depender de la máquina).

---

## 11. Fase 9 — Mundo de prueba *(Informe, secc. 5.4)*

**Idea.** Evaluar una estrategia en el mismo modelo con que decide infla los resultados. El
mundo de prueba agrega efectos que el MPC y el RL **no** conocen. Se usa solo para evaluar,
nunca para planificar ni para entrenar.

**Qué se hizo** (cada efecto con su interruptor, apagado por defecto):

1. **Contrarregulación por glucagón.** Bajo un umbral (70–90 mg/dL), el hígado produce glucosa extra, más mientras más baja la glucosa.
2. **Sensibilidad que varía en el día**, con mínimo cerca de las 6:00 (fenómeno del alba). Su promedio diario no cambia.
3. **El ejercicio acelera la absorción de la insulina inyectada.**
4. **Un paciente «real» distinto del estimado:**
   - para el MPC, parámetros muestreados de la incertidumbre del ajuste;
   - para el RL, parámetros ±30 % fuera de su rango;
   - en ambos casos, un sensor más ruidoso: desviación del ruido ≈ 18 mg/dL contra 12 del planificador (MARD ≈ 9 %, del orden del FreeStyle Libre 2).

![Mundo de prueba](figuras/mundo_prueba.png)

**Cómo sabemos que funciona.**

- Con los interruptores apagados, todo da lo mismo que el modelo base.
- Con glucagón, tras una sobredosis el mínimo es más alto.
- Con sensibilidad variable y sin comidas, la glucosa oscila con período de 24 h.
- Con absorción acelerada, el pico de insulina es mayor y más temprano.

**Limitación.** Son formas simplificadas, inspiradas en la literatura, con parámetros
muestreados en rangos amplios. Sirven para probar robustez, no son modelos validados.

---

## 12. Cómo usarlo

```bash
pip install -e ".[dev]"                    # instala t1dsim y las herramientas de prueba
pytest                                     # corre todas las pruebas (201, ~1 min; 137 del simulador)
python scripts/gemelo/make_figures.py             # regenera las figuras de este documento
python scripts/gemelo/validation_report.py        # regenera resultados/validacion_simulador/resultados_validacion.md
python scripts/gemelo/timing.py                   # mide tiempos
python reference/make_reference.py         # regenera las salidas del código original
```

Personalizar con datos propios:

```python
from t1dsim.data.schema import DayData
from t1dsim.fit import RECOMMENDED_SETTINGS, fit_days
from t1dsim.params import load_original

dias = [DayData(...), DayData(...), DayData(...)]  # CGM, bolos, comidas, basal, AC, peso
ajuste = fit_days(dias, load_original("T1D-V1"), RECOMMENDED_SETTINGS)
print(ajuste.days[-1].summary())                   # p1, p3, Gb con intervalos
```

Para predecir el día siguiente (D11), ajustar 14 días con las comidas y $G_b$ comunes:

```python
from t1dsim.fit import PREDICTION_SETTINGS, fit_days
from t1dsim.validation import predict_day

ajuste = fit_days(dias_14, load_original("T1D-V1"), PREDICTION_SETTINGS, share_meals=True, share_Gb=True)
ultimo = ajuste.days[-1]
manana = predict_day(dia_siguiente, ultimo.params, ajuste.shared("f"), ajuste.shared("tau"), x0=ultimo.x_end)
```

---

## 13. Qué queda para el RL

**Las ecuaciones no hubo que tocarlas.** Lo único nuevo en ellas es la perturbación $d(t)$,
que vale 0 salvo que el filtro de Kalman del MPC la use.

Todo lo que el MPC y el RL necesitan del simulador ya existe:

- simulación por lotes con parámetros por fila;
- pausar, copiar y restaurar;
- observación sin información oculta;
- IOB y COB;
- sensor reproducible;
- reconstrucción del estado;
- incertidumbre de los parámetros;
- marcas de respaldo;
- mundo de prueba.

**El MPC ya está implementado** en el paquete `mpc/` (ver [`mpc_explicado.md`](mpc_explicado.md)):
escenarios con eventos verdaderos e informados, pacientes virtuales, filtro de Kalman (UKF) con
test NIS, escudo de seguridad y calculadora con reducciones de Riddell.

Lo que falta es del RL (Anexo B del Informe):

- entorno Gymnasium;
- muestreador de pacientes virtuales y currículo para entrenar.

---

## 14. Decisiones tomadas para completar la implementación

| ID | Decisión |
|---|---|
| D1, D2 | Se ejecutó el código original y se incluyeron sus datos públicos (autorizado). |
| D3 | Formato común `DayData`. Adaptador de la plataforma por MCP (`t1dsim/data/platform.py`): días locales, solo lecturas medidas, eventos en su hora, basal estimada de las inyecciones recientes y criterio de día válido según el intervalo real del sensor, inferido día por día. Validado con HUPA-0027 (Hallazgo 3). |
| D4 | Perfil de FC: prueba de esfuerzo si existe. Si no, `estimate_hr_profile`: FC máx = percentil 99.5 en sesiones; FC reposo = percentil 5; VO₂máx = 45 si falta. |
| D5 | Sesiones en FC continua: FC de reserva ≥ 30 % durante ≥ 10 min, uniendo cortes ≤ 5 min. |
| D6 | El peso es obligatorio en `DayData`. Sin dato, se usa `DEFAULT_WEIGHT_KG = 70` (paciente estándar) y se anota `info["weight_assumed"] = True`. |
| D7 | Basal constante (Informe); la limitación con glargina queda documentada. |
| D8 | Ruido de Breton-Kovatchev con parámetros de simglucose y retardo de 10 min; calibrar para Libre 2 con datos. |
| D9 | Dos configuraciones de ajuste con nombre: `PAPER_SETTINGS` (como el artículo) y `RECOMMENDED_SETTINGS` (resorte en comidas), con ventana de 3 días. Las comidas futuras usan la mediana de las comidas ajustadas del paciente. |
| D10 | Merge a `main` al terminar con todas las pruebas en verde (instrucción del usuario). |
| D11 | **Para predecir, ajustar igual que se predice:** ventana de 14 días con un solo $f$, un solo $\tau_m$ y un solo $G_b$ para toda la ventana (`PREDICTION_SETTINGS`, `share_unknowns=True`). `RECOMMENDED_SETTINGS` (D9) queda para describir días ya vistos. El pronóstico a horizonte corrige nivel y tendencia con el CGM. Validado con dos ventanas de HUPA-0027 (Hallazgo 4). Sirve para pronosticar; para dosificar, $p_3$ sale del ajuste con comidas libres (atenuación, Hallazgo 4). |
| D12 | **Intervalo del sensor por día y cobertura por casillas** (`t1dsim/data/platform.py`: `day_sensor_interval`, `slot_coverage`). Cada día usa el mayor intervalo estándar (1, 5 o 15 min) presente en al menos un 25 % de sus separaciones, y la cobertura es la fracción de casillas de ese intervalo con al menos una lectura. `DayRules(sensor_interval_min=…)` sigue fijando uno para todos los días. Con HUPA-0027 no cambia nada (528 días válidos); con P001 corrige coberturas que llegaban a 270 %. |
| C16 | Se usa numba: la personalización lo necesita para ser rápida. Sin numba, el código sigue funcionando, más lento. |
| — | Se agregaron piezas no previstas en el plan: el ajuste de varios días (`fit_days`), el pronóstico a horizonte (`horizon_forecast`) y los predictores de referencia (`baselines.py`). Responden a los hallazgos de la Fase 6. |

---

## 15. Limitaciones y próximos pasos

1. **Datos reales del proyecto.**
   - La plataforma ya está conectada y se validó con HUPA-0027 (Hallazgo 3) y P001 (Hallazgo 5).
   - Falta generar con `scripts/gemelo/platform_validation.py` el reporte completo de P001, que tiene ejercicio (fuerza y carrera) y días con sensor de 5 min, y sumar más pacientes de HUPA-UCM, idealmente con su FC importada.
   - Falta el peso real de P001 (hoy se suponen 70 kg).
   - Si los números difieren, se ajustarán:
     - las cotas de los parámetros;
     - el resorte de las comidas;
     - el ruido del sensor;
     - la detección de sesiones.
2. **Alta intensidad y anaeróbico.** Necesitan sesiones reales para validarse por tipo de sesión.
3. **Predicción a horizonte.** Ya se midió con el filtro de Kalman del MPC y los parámetros D11: gana a la persistencia en todos los horizontes en HUPA-0027 (Hallazgo 4) y en P001 (Hallazgo 5). El filtro ahora se ajusta a cada paciente (`mpc/tuning.py`, decisión M34). Con P001 la configuración ajustada quedó casi igual a `PLATFORM_15MIN`. Falta probarlo con un paciente que mida siempre cada 5 min.
4. **Sensibilidad a la insulina para dosificar.** Con D11, $p_3$ sale 3 a 6 veces menor que con las comidas libres, y en HUPA-0027 (y en P001 en mayo) queda a menudo en la cota inferior (atenuación por registros imprecisos). El MPC debe tomar $p_3$ del ajuste con comidas libres o muestrear escenarios que cubran ambos (Hallazgo 4). Con P001, un ajuste de 7 días con comidas libres da una $p_3$ estable (Hallazgo 5); falta pasar esa ventana al gemelo que usa el MPC (`mpc/virtual_patients.py` usa hoy ajustes de 3 días) y sumar P001 a la cohorte.
5. **Privacidad.** Los datos de la plataforma se descargan solo a `datos_locales/` (ignorada por git) y al repositorio llegan resultados agregados. Única excepción, por decisión del equipo: las figuras de [`pronostico_P001_octubre2026.md`](pronostico_P001_octubre2026.md), que muestran el CGM, las comidas y los bolos de P001 del 8 al 10 de octubre de 2026.

---

## Glosario

| Término | Qué significa |
|---|---|
| **Ecuación diferencial (EDO)** | Una regla que dice cuánto cambia una cantidad por minuto según el estado actual. |
| **Integrar / simular** | Avanzar el estado en el tiempo aplicando esas reglas paso a paso. |
| **RK4** | Método de integración que en cada paso estima la pendiente 4 veces y las promedia; preciso con pasos grandes. |
| **Vectorizar / lote** | Simular muchos casos a la vez con las mismas instrucciones. |
| **Entradas constantes por minuto (ZOH)** | Dentro de cada minuto, la insulina, las comidas y el ejercicio no cambian. |
| **Función de Hill** | Interruptor suave entre 0 y 1; con exponente grande, casi un escalón. |
| **Mínimos cuadrados** | Elegir parámetros que minimizan la suma de los errores al cuadrado. |
| **Identificabilidad** | Si los datos alcanzan para determinar un parámetro. Si dos parámetros se compensan, no se pueden separar. |
| **Intervalo de confianza 95 %** | Rango de valores del parámetro compatibles con los datos. |
| **RMSD / MARD** | Error típico en mg/dL / error relativo medio en %. Metas del artículo: < 25 mg/dL y < 10 %. |
| **TIR / TBR / TAR** | % del tiempo en rango 70–180 / bajo 70 (y 54) / sobre 180 (y 250) mg/dL. |
| **IOB / COB** | Insulina activa / carbohidratos que aún se absorben. |
| **Persistencia** | Predicción trivial: «la glucosa seguirá igual». Sirve de vara mínima. |
| **Mundo de prueba** | Versión del simulador con efectos extra, solo para evaluar. |
| **UKF** | Filtro de Kalman *unscented*: combina lo simulado con lo medido para estimar el estado (etapa del MPC). |
