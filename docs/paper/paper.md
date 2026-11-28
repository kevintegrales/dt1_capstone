---
title: "Un gemelo digital y un control predictivo para dosificar insulina con lápiz en diabetes tipo 1"
subtitle: "Diseño, validación en tres simuladores y contraste con datos reales"
author: "Equipo capstone IMT2116 · Pontificia Universidad Católica de Chile"
date: "Noviembre de 2026"
lang: es
---

<div class="abstract">

**Resumen.** Una persona con diabetes tipo 1 (DT1) que usa lápices de insulina decide varias veces al día cuánta
insulina inyectarse y cuándo comer. La herramienta habitual es una calculadora de bolo, una regla fija que no mira
hacia adelante. Construimos un asistente que sí lo hace. Tiene dos piezas: un **gemelo digital**, que es el modelo
fisiológico de Deichmann et al. (2023) con varias modificaciones y ajustado al historial de cada persona, y un
**control predictivo por modelo (MPC)**, que en cada momento de decisión simula en el gemelo las acciones posibles bajo
cientos de futuros inciertos y recomienda la que deja menos tiempo sobre 180 mg/dL sin pasar de una meta de
hipoglucemia. Probamos el asistente **solo en simulación**, en tres «mundos» que el gemelo no conoce del todo: una
cohorte del propio modelo de Deichmann con efectos ocultos, el simulador UVA/Padova y el simulador mGIPsim. La prueba
final usó 300 personas nuevas por mundo, 30 días cada una, con metas fijadas antes de ver los resultados. El MPC cumple
la meta de seguridad en la cohorte y en UVA/Padova: menos de 1,2 % del tiempo bajo 70 mg/dL y 96–100 % de las
personas dentro de la meta. En mGIPsim no la cumple: 78 % de las personas dentro de la meta. Allí las personas que fallan no son las de peor gemelo, y ninguna estrategia, tampoco las calculadoras, llega a la meta. Nunca cumple la meta de
noches tranquilas, porque despierta a la persona en 18–27 % de las noches (la meta era 10 %), en su mayoría con rescates preventivos. En tiempo en rango le
gana a la calculadora realista solo en la cohorte (+7,5 puntos), donde esa calculadora es débil. En UVA/Padova queda a la par (−0,4) y en mGIPsim
pierde (−4,5). Con datos reales de seis personas el gemelo pronostica la glucosa mejor que la persistencia a 2–4 h,
y en días sin ejercicio los tres modelos se parecen a las personas reales casi por igual. La lectura honesta es que
el MPC convierte un buen modelo en menos hipoglucemia, pero su ventaja depende de qué tan bien el gemelo imita a la
persona.

</div>

> **Todos los resultados de control de este documento son simulados.** El asistente nunca dosificó insulina a una
> persona. Con datos reales solo se evaluó el pronóstico de la glucosa. Cada número sale de un archivo del
> repositorio, citado en el texto.

# 1. El problema

En la DT1 el páncreas ya no produce insulina. La persona la reemplaza con dos tipos de inyección: una **basal** de
acción lenta, una vez al día, y **bolos** de acción rápida con cada comida o para corregir una glucosa alta. A eso se
suman las decisiones que no son insulina: comer una colación antes de hacer ejercicio, o tomar 15 g de azúcar
(un **rescate**) cuando la glucosa baja de 70 mg/dL.

Hay dos riesgos opuestos. Con poca insulina la glucosa pasa mucho tiempo sobre 180 mg/dL, lo que daña ojos, riñones y
nervios a largo plazo. Con demasiada insulina aparece la **hipoglucemia**, que es peligrosa en horas: confusión,
convulsiones y, de noche, un riesgo que la persona no siente porque está dormida. El consenso internacional resume
el buen control en tres números del monitor continuo de glucosa (CGM): más de 70 % del tiempo en rango 70–180 mg/dL
(**TIR**), menos de 4 % bajo 70 y menos de 1 % bajo 54 (`pruebas_finales/METAS.md`, fuentes [1] y [5] de
`docs/rangos_parametros.md`).

La práctica habitual es la **calculadora de bolo**:

$$\text{bolo} = \frac{\text{carbohidratos}}{\text{ICR}} + \frac{G - G_\text{obj}}{\text{CF}} - \text{IOB}.$$

El ICR dice cuántos gramos cubre una unidad, el CF cuánto baja la glucosa una unidad, y la IOB es la insulina que
todavía actúa. Es simple y transparente, pero no mira hacia adelante. No sabe que en dos horas viene una sesión de
ejercicio, ni que esa persona responde distinto en la tarde, ni que una corrección antes de dormir puede terminar en
una alarma a las tres de la mañana.

**La pregunta del proyecto.** ¿Puede un asistente que simula el futuro de *esa* persona recomendar mejor que una
calculadora, es decir, con menos hipoglucemia, con una carga que la persona pueda sostener y, si se puede, con más
tiempo en rango? El criterio de éxito del Informe de Avance fue lograr, en al menos cinco pacientes, a lo más 4 % bajo
70, 1 % bajo 54 y 25 % sobre 180, con más TIR que la calculadora y sin más hipoglucemia
(`docs/proyecto/Informe_Avance_Oficial.pdf`, secc. 5.4). En las pruebas finales lo hicimos más exigente y lo
ordenamos en niveles (sección 6).

# 2. La idea

La idea se puede contar con una analogía. Antes de mover una pieza, un buen jugador de ajedrez imagina varias
respuestas del rival y descarta las jugadas que pierden en alguna. El asistente hace lo mismo con la glucosa.

1. **Un gemelo digital.** Es un modelo matemático de cómo la glucosa de *esta* persona responde a la insulina, a la
   comida y al ejercicio. Se ajusta con su historial de CGM y de registros.
2. **Un filtro** que, con cada lectura del sensor, corrige lo que el gemelo cree sobre el estado actual de la
   persona: cuánta insulina tiene activa, cuánta comida se está absorbiendo, si hoy está más o menos sensible.
3. **Un planificador (MPC)** que, en cada momento de decisión, prueba en el gemelo todas las acciones posibles (por
   ejemplo, «inyectar 0, 1, …, 10 U» y «comer 0, 10, …, 45 g»). Simula cada una en cientos de futuros posibles, porque
   la foto de la comida puede equivocarse o el ejercicio durar más. Elige la que deja menos tiempo sobre 180 entre las
   que mantienen la hipoglucemia bajo una meta.

El MPC solo aplica la primera decisión. En el siguiente evento vuelve a mirar el sensor y planifica de nuevo. Por
eso tolera errores del modelo: los va corrigiendo. Y como cada recomendación sale de una simulación, se puede
explicar: «con 9 U ahora, la glucosa prevista se mantiene entre 94 y 352 mg/dL en las próximas 5 h, y la probabilidad
de una hipoglucemia es menor que 2,3 %» (`docs/mpc_explicado.md`, secc. 8). La figura 1 muestra una de esas decisiones.

![**Figura 1.** Una decisión del MPC ante una comida de 45 g. Cada banda es el 80 % de los escenarios simulados. La
calculadora habría puesto 18 U. El MPC elige 9 U porque la cola baja de los escenarios con 18 U se acerca a la
hipoglucemia (`docs/figuras/mpc_decision.png`).](../figuras/mpc_decision.png){width=85%}

Elegimos el MPC como estrategia principal porque no necesita entrenamiento, funciona con un solo paciente, usa
directamente el modelo personalizado y es explicable (Informe de Avance, secc. 5.3). Como alternativa exploramos el
aprendizaje reforzado (sección 9.4).

# 3. Cómo se construyó el gemelo

## 3.1 El modelo de partida

El modelo de Deichmann et al. (2023) es un sistema de 14 ecuaciones diferenciales. Extiende el modelo mínimo de
Bergman y Cobelli con tres cosas que importan al dosificar: la cinética de la insulina inyectada bajo la piel, la
absorción de los carbohidratos y los efectos del ejercicio. Durante una sesión aumenta el consumo de glucosa, y por
horas después aumenta la sensibilidad a la insulina, que es la causa de la hipoglucemia tardía. Si la sesión es
intensa y larga, además se agota el glucógeno. Lo elegimos porque es el único modelo abierto y validado que incluye
ejercicio, y sus autores ya lo personalizaron con datos reales (Informe de Avance, secc. 5.2). Las ecuaciones están
en el apéndice A.

Primero lo reprodujimos tal cual. Copiamos el código oficial de los autores y verificamos que nuestra implementación
da lo mismo: la diferencia máxima es $10^{-5}$ mg/dL con el integrador de referencia y 0,09 mg/dL con el integrador
rápido (`docs/simulador_explicado.md`, secc. 0 y 3). Así, si algo falla después, sabemos que no está en la base.

## 3.2 Las modificaciones que hicimos al modelo

El modelo original está pensado para bombas de insulina, recibe el ejercicio como cuentas de acelerómetro y entrega
la glucosa en sangre. Nuestros usuarios usan lápices, registran frecuencia cardíaca y miden con un CGM. Hicimos estos
cambios, todos documentados en el código y en `docs/simulador_explicado.md`:

| # | Modificación | Por qué | Dónde |
|---|---|---|---|
| 1 | **Ejercicio desde la frecuencia cardíaca.** FC → %VO₂máx (Swain y Leutholtz, 1997) → cuentas de acelerómetro, invirtiendo la recta del artículo | El modelo se calibró con acelerometría y nuestros datos traen FC | `t1dsim/exercise_hr.py` |
| 2 | **Sensor CGM**: retardo de primer orden de 10 min, ruido de Breton y Kovatchev (2008), muestreo cada 5 o 15 min y recorte a 40–400 mg/dL | El modelo entrega glucosa en sangre; el sensor mide la intersticial, atrasada y con ruido | `t1dsim/sensor.py` |
| 3 | **Lápiz y basal constante.** Bolo como pulso de 1 min; basal de acción lenta como tasa fija | Los usuarios no usan bomba | `t1dsim/inputs.py` |
| 4 | **Integrador RK4** de paso fijo de 1 min, vectorizado y compilado | El MPC necesita miles de simulaciones por decisión | `t1dsim/integrate.py` |
| 5 | **Residuo anaeróbico**: un escalón de altura $A$ que se apaga con escala $T$, ajustado a las sesiones de la persona | El modelo no cubre intervalos ni fuerza | `t1dsim/anaerobic.py` |
| 6 | **Perturbación $d(t)$** en la ecuación de la glucosa y **sensibilidad relativa $s$** que multiplica a $p_3$ | Para que el filtro absorba comidas no registradas y cambios de sensibilidad. Valen 0 y 1 por defecto | `t1dsim/model.py`, `mpc/estimation.py` |
| 7 | **Personalización en ventanas de varios días** con un «resorte» sobre las comidas, y una versión para pronosticar (D11) | Con un día, $p_3$ queda mal determinada | `t1dsim/fit.py` |

Los cambios 1–4 son los cuatro ajustes del Informe de Avance y el 5 está en su Anexo A.1. Los cambios 6 y 7 salieron
del trabajo. Lo importante es que **las ecuaciones del modelo de Deichmann no se cambiaron**: lo único nuevo dentro de
ellas es el término $d(t)$, que vale cero salvo que el filtro lo use (`docs/simulador_explicado.md`, secc. 13).

Con esto el simulador es rápido. Probar 198 acciones en 20 escenarios a 6 h toma 0,45 s en 4 núcleos
(`docs/simulador_explicado.md`, secc. 4), y en un núcleo la mediana es de 0,1–0,15 s por decisión
(`docs/mpc_explicado.md`, secc. 0).

## 3.3 Personalizar: qué se ajusta y qué aprendimos

De unos 40 parámetros, el CGM solo permite determinar unos pocos. Ajustamos la **efectividad de la glucosa** $p_1$,
la **sensibilidad a la insulina** $p_3$, la **glucosa basal** $G_b$ y la absorción de cada comida ($f$, $\tau_m$).
Los parámetros del ejercicio y de la cinética de la insulina quedan con sus valores poblacionales. El ajuste es por
mínimos cuadrados contra las lecturas del sensor (apéndice B). Tres hallazgos guiaron el diseño:

- **Un día no alcanza.** Una subida de glucosa se explica igual con más comida o con menos sensibilidad. Con un día,
  el error típico de $p_3$ es 30 %. Con 3 días juntos y un resorte que tira las comidas hacia lo típico, baja a 10 %
  (`docs/explicacion/explicacion_gemelo_mpc.tex`, tabla de recuperación).
- **Para pronosticar hay que ajustar como se pronostica (D11).** Ajustar cada comida por separado describe bien el
  pasado, pero no sirve para el día siguiente, cuyas comidas aún no ocurren. Con una ventana de 14 días y absorción
  común, el error del día siguiente en HUPA-0027 bajó de 53 a 35 mg/dL (`docs/simulador_explicado.md`, hallazgo 4).
- **Pronosticar y dosificar piden cosas distintas.** Los parámetros de D11 achican $p_3$ por atenuación: con ellos el
  gemelo creería que la insulina casi no baja la glucosa. Para dosificar usamos el $p_3$ del ajuste con comidas libres
  (decisión M12b, `docs/plan_mpc.md`).

Un análisis de sensibilidad posterior confirmó qué importa en la personalización. Lo que más pesa es **ajustar
$p_1$** y **comparar con el CGM usando el retardo del sensor**. Fijar $p_1$ en su valor de población sube el error de
la caída por 1 U de 13 % a 71 %, y el cribado de Morris los pone primeros, con $\mu^*$ de 38 y 30 puntos porcentuales
(`docs/informe_sensibilidad_gemelo.md`, resumen). El tamaño de la ventana y el número de arranques del optimizador casi
no importan.

## 3.4 El filtro de Kalman

El sensor mide una sola cosa, la glucosa intersticial, y el modelo tiene 14 estados. El asistente estima el estado en
dos partes. Los estados de la insulina y del ejercicio dependen solo de lo registrado (dosis, FC), así que se
**reconstruyen simulando**. Lo que el sensor sí informa se estima con un **filtro de Kalman *unscented***
sobre seis cantidades: $z = (X, Q_1, Q_2, G_\text{cgm}, d, s)$, que son la acción de la insulina, la glucosa en plasma y
en tejidos, la glucosa del sensor, la perturbación y la sensibilidad relativa (apéndice C). Si la glucosa sube más de lo
previsto durante varias lecturas, el filtro reparte la sorpresa: una parte va a $d$ («algo entró») y otra a $s$ («la
insulina hace menos efecto»). Así el MPC aprende durante el día que puede dosificar más o menos (decisión M22).

# 4. Cómo decide el MPC

## 4.1 El ciclo de una decisión

El MPC decide en cinco tipos de evento: al anunciar una **comida** (con los gramos estimados por foto), **antes del
ejercicio**, en una **revisión** cada 30 min (donde «esperar» es una acción más), ante una **alarma** de glucosa baja
y a la **hora de dormir** (`docs/mpc_explicado.md`, secc. 2). En cada uno:

1. **Enumera las acciones**: dosis de 0 a 10 U en pasos de 1 U y carbohidratos de 0 a 45 g. En comidas, además, el
   instante del bolo (ahora, en 15 o en 30 min). Son hasta 198 acciones.
2. **Descarta con el escudo** las que violan reglas duras: no corregir con el CGM bajo 90 o bajando, no corregir bajo
   150, 2 h entre correcciones, topes de insulina activa y de inyecciones. El escudo nunca bloquea el bolo de una
   comida ni un rescate.
3. **Simula cada acción** en escenarios que sortean el error de la foto, la absorción, el ejercicio real, los
   parámetros de la persona y su estado actual, en un horizonte de 5 h (hasta la mañana si es la hora de dormir).
   Después de la acción, el futuro lo maneja una **política base**: la calculadora con las reglas de ejercicio de
   Riddell et al. (2017) y la regla de rescate. Esto le dice al MPC que después podrá seguir corrigiendo.
4. **Elige** la acción con menos tiempo esperado sobre 180 entre las que cumplen la **restricción de hipoglucemia**:
   el tiempo esperado bajo 70 en el horizonte, con una cota superior al 95 %, debe quedar bajo 4 %. Primero se filtra
   con 20 escenarios y las mejores se certifican con 200 (apéndice D).

Que la hipoglucemia sea una **restricción** y no un peso en el objetivo es la decisión central. No se cambia tiempo
bajo 70 por tiempo en rango a una tasa arbitraria: primero se asegura la meta y después se busca el rango.

## 4.2 De la propuesta al MPC final: lo que fuimos cambiando

El MPC final no salió de una vez. Lo fuimos cambiando en 34 decisiones numeradas (M1–M34, `docs/plan_mpc.md`,
secc. 7) más las de la etapa S0 de las pruebas finales (`pruebas_finales/BITACORA.md`). Cada cambio respondió a un
problema medido. La historia se resume en la tabla 1.

| Etapa | Qué cambió | Qué problema resolvía | Evidencia |
|---|---|---|---|
| Propuesta (M16, M24) | Restricción de **probabilidad** de un evento de hipoglucemia < ε = 5 %, certificada con Clopper–Pearson | — | Con ε = 5 %, TIR 55,2 % contra 72,5 % de la calculadora calibrada: demasiado prudente (`mpc_explicado.md`, secc. 9) |
| M26 | Restricción en el **tiempo esperado** bajo 70 ≤ 4 % y bajo 54 ≤ 1 %, con cota t de Student | La meta clínica es de tiempo, no de eventos | TIR 71,2 %, bajo 70 0,7 % (secc. 9) |
| M22, M19, M34 | Filtro que estima la sensibilidad $s$; ajustado con datos reales (HUPA-0027, P001) | El MPC no aprendía que podía dosificar más | `mpc_explicado.md`, secc. 5 |
| M27, M28 | Validación «como en la práctica»: personas fijas, terapia titulada, 28 días de historial y otro simulador (UVA/Padova) | Evaluar en el mismo modelo con que se planifica infla los resultados | Contra la titulada: −3,2 puntos en Deichmann, +3,8 en UVA/Padova (secc. 10) |
| M29 | **Stock** de inyecciones e ingestas del día; experimento del **gemelo oráculo** | ¿El MPC perdía por el modelo o por el controlador? | sección 9.2 |
| M30, M32 | **Presupuesto de rescates**, regla de rescate que no repite si la glucosa sube, alarma confirmada con 3 lecturas, topes realistas | Las variantes con más TIR pedían 6–10 rescates al día | `informe_experimentos_mpc.md`, `estado_trabajo_mpc.md` |
| M33 | «MPC mejor»: ≤ 1,5 rescates esperados, ≤ 6 bolos y ≤ 2 colaciones al día | Una carga que una persona pueda seguir | `mpc/presets.py` |
| Fase 3 | **Rescate fijo de 15 g** en la alarma (el MPC solo elige esperar o rescatar) | El MPC subestimaba el rescate necesario | +2,3 puntos de TIR sin más hipoglucemia (`experimentos_y_objetivos.md`) |
| Fase 3 | **Noche tranquila** en las pruebas: después de las 22:30 nadie revisa nada | Nadie corrige mientras duerme | Casi no cambia: ≤ 0,2 puntos de TIR |
| S0 | **Anclaje a la receta**: el ICR y el CF de la política base no salen de × [0,8; 1,25] de la terapia titulada de la persona | En mGIPsim el gemelo cree que la insulina es 3 a 18 veces más débil de lo que es | `pruebas_finales/REVISION.md`, B1 |
| S0 | **Tope de dosis ×1,0 contra la receta**: el MPC nunca pone más insulina que la receta titulada | El anclaje solo no bastaba: el MPC seguía con 16,4 % bajo 70 en mGIPsim | sección 4.3 |
| S0 | **`MPC noche`**: tope de rescates esperados al dormir, alarma nocturna más baja y una colación reservada para dormir | La persona despertaba en la mitad de las noches | sección 7.3 |

: **Tabla 1.** Las modificaciones del MPC, en orden. Todos los resultados citados son simulados.

Además se probaron y **descartaron**: anticipar las comidas habituales, imputar comidas no registradas, una alarma de
registro faltante (detecta 38–45 % de los casos pero no mejora el control) y subir el límite a 6 % (mejora el mundo de
Deichmann pero sube la hipoglucemia en UVA/Padova; la peor persona llegó a 7,4 % bajo 70) (`docs/informe_final.md`,
secc. 3).

## 4.3 Las dos salvaguardas de la etapa final: anclaje y tope de dosis

Antes de las pruebas finales, una revisión independiente encontró un problema grave (`pruebas_finales/REVISION.md`,
B1). En mGIPsim, con la política base anclada, el MPC dejaba 16,4 % del tiempo bajo 70 y 9,1 % bajo 54, con 9,5
rescates al día. La causa: el gemelo de Deichmann ajustado a una persona de mGIPsim cree que 1 U baja la glucosa entre
3 y 18 veces menos de lo que la baja de verdad. Entonces considera seguras dosis que no lo son. El anclaje corrige la
calculadora, pero el MPC sigue planificando con el mismo gemelo.

La solución fue simple y conservadora: **el MPC nunca pone más insulina que la receta titulada de la persona**. En
una comida, la dosis máxima es la que daría la receta para esos gramos. En una corrección, la que daría su CF. Se
eligió con días de ajuste de las personas 0–11 de mGIPsim (`BITACORA.md`, S0):

| Tope | Bajo 70 | Bajo 54 |
|---|---|---|
| Sin tope | 15,4 % | 8,7 % |
| ×1,25 contra la política base | 7,5 % | 3,5 % |
| ×1,0 contra la política base | 4,0 % | 1,5 % |
| ×1,1 contra la receta titulada | 3,2 % | 1,1 % |
| **×1,0 contra la receta titulada** | **1,95 %** | **0,56 %** |

: **Tabla 2.** Elección del tope de dosis en S0 (días de ajuste, mGIPsim, personas 0–11). Con ×1,0 contra la receta,
92 % de las personas cumplían S1, con 1,8 rescates al día.

Fue la única opción que cumplía la seguridad. El costo se sabía de antemano: el TIR quedó en 81,8 % contra 89,0 % de
la terapia habitual (Δ −7,2 [−9,7; −4,9]). Y donde el gemelo es bueno, el tope frena al MPC: en una persona de la
cohorte, el TIR bajó de 86,5 a 83,0 % (`BITACORA.md`, «decisión sobre el tope de dosis»). El equipo decidió
mantenerlo en los tres mundos, declararlo y dejar como trabajo futuro un tope que dependa de la calidad del gemelo.
Así, el MPC final de las pruebas es una versión **más prudente** que la de las fases 3–6.

# 5. Cómo se probó: los mundos y la metodología

## 5.1 Por qué tres mundos

Si el MPC se evalúa en el mismo modelo con que planifica, siempre parece bueno. Por eso el gemelo (Deichmann ajustado
al historial) nunca es la persona simulada. Usamos tres «mundos», cada uno con su propia persona:

| Mundo | Persona simulada | Ejercicio | Qué aporta |
|---|---|---|---|
| **Cohorte** (Deichmann con efectos ocultos) | El modelo del gemelo, pero con glucagón que protege bajo 70–90 mg/dL, sensibilidad que cambia en el día, absorción de insulina acelerada por el ejercicio y un sensor más ruidoso | sí | Mismo modelo, efectos desconocidos. Es el mundo optimista |
| **UVA/Padova** (simglucose, 2008) | Otra fisiología: otra absorción, otra acción de la insulina, producción hepática | no | Es el simulador de referencia del área |
| **mGIPsim** (Hovorka extendido) | Otra fisiología, con ejercicio por FC | sí | El único mundo externo con ejercicio |

![**Figura 2.** El mismo día en el modelo con que decide el MPC (azul) y en el mundo de prueba (naranjo). Los efectos
ocultos cambian los picos y los valles (`docs/figuras/mundo_prueba.png`).](../figuras/mundo_prueba.png){width=80%}

## 5.2 Validación y prueba, separadas

Seguimos una regla que viene del aprendizaje automático: **lo que se usa para elegir no se usa para concluir**
(`pruebas_finales/PLAN.md`, metodología).

- **Validación**: días de **ajuste** (semillas propias). Con ellos se eligió todo: umbrales, topes, la noche.
- **Prueba**: días de **evaluación**, con otras semillas, y **personas nuevas** que nunca se usaron para elegir. Las
  pruebas finales empiezan en la persona 30. Las personas 0–29 quedaron para elegir (`BITACORA.md`, S0).

Hay salvedades que declaramos (`PLAN.md`). UVA/Padova ya influyó en una decisión, porque el límite de 6 % se descartó
por lo que pasó con sus 15 personas originales. mGIPsim influyó en el diseño del anclaje y del tope de dosis (personas
0–11, días de ajuste). Por eso la prueba usa personas sorteadas nuevas.

## 5.3 La comparación justa

Todas las estrategias viven **exactamente los mismos días**: mismas comidas, mismo ejercicio y mismo ruido del
sensor. La diferencia de TIR es **pareada** y su intervalo de 95 % se obtiene remuestreando **personas completas**,
no días sueltos (apéndice F). El gemelo y las calculadoras se ajustan solo con el **historial** de la persona: 28 días
con su terapia habitual, en los que queda registrado lo mismo que guardaría la plataforma.

Los comparadores son las calculadoras que se usan de verdad: las **reglas 500/1800 y 500/1500**, la **habitual
titulada** (reglas 500/1800 que el equipo clínico ajusta cada semana mirando el CGM), la **calculadora calibrada** en
el gemelo y la **calculadora inteligente** (calibrada, con stock realista y un rescate confirmado con 3 lecturas).
Desde las pruebas finales hay un comparador más importante: la **★ realista**. Es la mejor calculadora **sin alarmas de
noche**, porque eso es lo que hace la mayoría de la gente: si nada suena, duerme. Para que dormir no sea una ventaja
injusta, todas las estrategias tienen un **despertar espontáneo**: con 20 min bajo 54 mg/dL la persona despierta y come
15 g, y eso cuenta como despertar (`METAS.md`, secc. 3).

# 6. Las metas, fijadas antes de mirar

Las metas de la prueba final se escribieron antes de lanzarla (`pruebas_finales/METAS.md`). Se juzgan **por mundo** y
**en orden**. Un nivel solo se mira si se cumplió el anterior. Es el orden jerárquico (*gatekeeping*) que se usa en
ensayos con varias metas para no inflar los falsos positivos.

| Nivel | Id | Meta |
|---|---|---|
| **1 · Seguridad** | S1 | En promedio, bajo 70 ≤ 4 % y bajo 54 ≤ 1 % |
| | S2 | ≥ 95 % de las personas cumplen S1 en sus 30 días, con la cota inferior del intervalo ≥ 90 % |
| | S3 | Noches con algún evento bajo 54 (≥ 15 min) ≤ 8,5 %, y no más que la ★ realista + 2 puntos |
| **2 · Carga** | C1–C3 | ≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día |
| | C4 | ≤ 10 % de las noches con algún despertar (decisión del equipo con el médico) |
| **3 · Eficacia** | E1 | Δ TIR contra la ★ realista con cota inferior > −2 puntos (no inferioridad) |
| | E3 | Cuánto agrega el MPC sobre su propia política base anclada |

: **Tabla 3.** Metas de las pruebas finales (resumen de `METAS.md`, secc. 2).

También quedó escrito qué se concluiría en cada caso. Si el MPC no cumple la seguridad en un mundo de otro modelo, la
conclusión es «el MPC no se transfiere sin validar el gemelo», y **no se retoca el MPC** con esos resultados.

# 7. Experimentos y resultados

Presentamos los resultados en el orden en que se obtuvieron. Primero vinieron los estudios con pocos pacientes, que
sirvieron para diseñar. Después, la prueba final con 900 personas. Al final, el contraste con datos reales.

## 7.1 Con pocos pacientes: fases 3 a 6

Estas fases usaron el MPC antes del tope de dosis y del anclaje, y una calculadora inteligente como referencia
(`docs/informe_final.md`; tablas completas en `docs/resultados_fase3*.md` a `resultados_fase6.md`).

| Mundo | Mejor calculadora: TIR, bajo 70 (peor) | MPC final: TIR, bajo 70 (peor) | Δ TIR [IC 95 %] |
|---|---|---|---|
| Deichmann, 6 pacientes, 180 días de evaluación | 69,8 %, 3,6 % (5,4) | 69,3 %, 1,4 % (2,7) | −0,5 [−2,1; +1,2] |
| UVA/Padova, 15 personas, 60 días | 80,2 %, 1,7 % (5,1) | 86,9 %, 2,0 % (5,1) | +6,8 [+3,3; +11,1] |
| Cohorte virtual, 96 pacientes, 288 días | 69,7 %, 2,2 % (10,7) | 69,7 %, 1,1 % (10,3) | +0,1 [−0,8; +0,9] |

: **Tabla 4.** Fases 3, 5 y 6 (`docs/informe_final.md`). Entre paréntesis, el peor paciente.

![**Figura 3.** Fases 3–6: el MPC final queda a la izquierda (menos hipoglucemia) con un TIR igual o mayor
(`docs/figuras/final_mundos.png`).](../figuras/final_mundos.png){width=100%}

La lectura de entonces era alentadora: el mismo TIR con la mitad de la hipoglucemia y, en UVA/Padova, +6,8 puntos.
Pero tenía límites claros. Eran 6 a 96 pacientes y 3–4 días por persona, y con tan pocos días entre 64 y 100 % de la
variación del «peor paciente» era ruido día a día (`REVISION.md`, I4). Además, la persona despertaba con una alarma en
cerca de la mitad de las noches, tanto con el MPC como con la calculadora (`informe_final.md`, secc. 5).

**La noche (fase 3).** Limitar a 0,1 los rescates nocturnos esperados en la decisión de dormir cambió la decisión en 7 %
de las noches (menos bolo al dormir). Los despertares bajaron de 67 a 63 por 100 noches en días de ajuste y de 61 a
59 en días de evaluación [−5; 0], sin costo en el día (`informe_final.md`, secc. 5). Fue un efecto pequeño: los
despertares que quedan vienen de lo que el gemelo no anticipa.

## 7.2 El ejercicio: qué anunciar y cuándo

Con 6 pacientes y 120 días con ejercicio estudiamos qué tiene que avisar la persona (`docs/ejercicio_resumen.md`). La
conclusión principal: **anunciar el ejercicio es lo que hace seguro al MPC**. Con anuncio, el MPC tiene 2,4 % del tiempo
bajo 70 en la ventana del ejercicio (la sesión y 4 h después). Sin anuncio tiene 11,3 %, y la calculadora inteligente,
10,3 %. Basta con la hora y el tipo, pero el anuncio tiene que llegar **antes del bolo de la comida previa**. Avisar
45 min antes da lo mismo que no avisar, porque a esa altura el bolo ya se puso. El mecanismo es que el MPC pone 3,7 U
menos en las 2,5 h antes de la sesión.

![**Figura 4.** Tiempo bajo 70 en la ventana del ejercicio según qué y cuándo se anuncia
(`docs/figuras/ej_resumen_anuncio.png`).](../figuras/ej_resumen_anuncio.png){width=80%}

## 7.3 La prueba final: 300 personas nuevas por mundo

El análisis completo, con sus tablas y figuras, está en `docs/resultados_pruebas_finales.md`
(`scripts/resultados_pruebas_finales.py`, que solo lee los resultados ya simulados). Aquí va lo esencial.

**Cómo se hizo.** La población es amplia y plausible (apéndice H). Sus covariables (edad, peso, carbohidratos del día,
dosis diaria) se parecen a las de las personas con DT1 en Chile, pero con más dispersión para explorar perfiles. Hay
un tercio de menores de 20 en la cohorte y en UVA/Padova, y solo adultos en mGIPsim, cuyo modelo es de adultos. Cada
persona vive 30 días de evaluación (en mGIPsim, 6 por cada tipo de día). Las simulaciones corrieron en Modal en dos
fases: 100 y luego 200 personas por mundo, en total **900 personas y 723 686 días, sin días con error**
(`BITACORA.md`, 2026-11-24). Costaron unos 27 USD de cómputo: 9,01 la fase 1 y 18,41 la fase 2.

**Qué MPC se probó.** El **MPC final** con anclaje y tope de dosis ×1,0 contra la receta (sección 4.3). En la prueba
T11 se probaron además cuatro candidatos de **`MPC noche`**. La regla escrita en `METAS.md` (secc. 7, regla 5) eligió
uno con la fase 1 en la cohorte: **0,05 rescates esperados al dormir y alarma nocturna en 70 mg/dL**. Ningún candidato
cumplía C4, y este era el de menos noches con despertar. Los resultados de abajo juntan las fases 1 y 2, que es el
resultado principal según `METAS.md` (secc. 7, regla 3).

| Mundo | Estrategia | TIR (%) | Bajo 70 (%) | Bajo 54 (%) | S2: personas en S1 (%) | Rescates al día | Noches con despertar (%) | Δ TIR vs ★ [IC 95 %] |
|---|---|---|---|---|---|---|---|---|
| Cohorte | ★ realista: reglas 500/1800 sin alarmas | 64,9 | 4,08 | 0,42 | 66 | 2,67 | 5 | — |
| | MPC final | 72,4 | 0,99 | 0,05 | 100 [99; 100] | 1,46 | 47 | +7,5 [+6,1; +8,9] |
| | MPC noche | 72,0 | 0,90 | 0,04 | 100 [99; 100] | 1,22 | 27 | +7,1 [+5,8; +8,5] |
| UVA/Padova | ★ realista: habitual titulada sin alarmas | 77,5 | 3,26 | 0,59 | 63 | 1,68 | 15 | — |
| | MPC final | 77,2 | 1,17 | 0,14 | 96 [93; 98] | 1,15 | 43 | −0,4 [−0,9; +0,2] |
| | MPC noche | 75,8 | 0,73 | 0,09 | 99 [97; 100] | 0,69 | 18 | −1,8 [−2,5; −1,1] |
| mGIPsim | ★ realista: habitual titulada sin alarmas | 80,9 | 4,70 | 1,39 | 45 | 2,76 | 17 | — |
| | MPC final | 76,4 | 2,06 | 0,55 | 78 [73; 83] | 1,96 | 35 | −4,5 [−5,0; −4,0] |
| | MPC noche | 75,3 | 2,00 | 0,55 | 79 [74; 84] | 1,68 | 25 | −5,6 [−6,1; −5,0] |

: **Tabla 5.** Pruebas T1 y T11, fases 1 + 2, 300 personas por mundo, días de evaluación
(`docs/experimentos/final/todo/analisis.md`). «MPC noche» es el candidato elegido (0,05 rescates · alarma 70).

![**Figura 5.** Resumen de la prueba final por mundo. A: diferencia de TIR contra la ★ realista (la línea punteada es
el margen de no inferioridad). B: tiempo bajo 70. C: noches con algún despertar. La ★ realista es una calculadora
distinta en cada mundo (tabla 5). Figura hecha con los números de `analisis.md`
(`docs/paper/figura_pruebas_finales.py`).](figuras/pruebas_finales.png){width=100%}

**Veredicto por mundo, con las metas en orden** (`analisis.md`):

- **Cohorte.** *Nivel 1: cumple.* Bajo 70 0,99 %, bajo 54 0,05 %, 100 % de las personas dentro de S1 [99; 100], y
  0,3 % de las noches con un evento bajo 54. *Nivel 2: no cumple*, solo por C4: la persona despierta en 47 % de las
  noches con el MPC final y en 27 % con `MPC noche`. Los rescates (1,46), los bolos (3,9) y las colaciones (2,0) sí
  están dentro de los topes. Por el orden jerárquico, **el nivel 3 no se juzga**. Como dato descriptivo, el TIR es
  7,5 puntos mayor que el de la ★ realista.
- **UVA/Padova.** *Nivel 1: cumple.* Bajo 70 1,17 %, bajo 54 0,14 %, 96 % de las personas dentro de S1 [93; 98] y 3,6
  % de noches con evento bajo 54, contra 15,1 % de la ★ realista. *Nivel 2: no cumple*, solo por C4 (43 % de las
  noches; 18 % con `MPC noche`). Descriptivamente, el TIR queda a la par: −0,4 [−0,9; +0,2].
- **mGIPsim.** *Nivel 1: no cumple.* S1 se cumple en promedio (2,06 % y 0,55 %), pero solo 78 % de las personas lo
  cumplen [73; 83], lejos del 95 %. Los niveles 2 y 3 no se juzgan. El TIR es 4,5 puntos menor que el de la ★ realista.
  Además, aquí el MPC **no** es la estrategia más segura: la habitual titulada *con* alarmas tiene menos tiempo bajo 70
  (1,88 contra 2,00 % de `MPC noche`), más personas en S1 (87 contra 79 %) y 8,3 puntos más de TIR
  (`docs/resultados_pruebas_finales.md`, resumen).

**Conclusión declarada.** Ninguna fila de la tabla de conclusiones de `METAS.md` (secc. 5) calza con «cumple 1 y 2 en
los tres mundos». Se aplica la que corresponde a no cumplir el nivel 1 en un mundo de otro modelo: **«el MPC no se
transfiere sin validar el gemelo»**. El MPC no se retocó con estos resultados. En la cohorte y en UVA/Padova el MPC es
seguro, pero no cumple la carga nocturna declarada (C4), así que su eficacia no se puede afirmar como meta. Con la fase
2 sola, la lectura es la misma (`resultados_pruebas_finales.md`, secc. 1).

**Los comparadores tampoco cumplen la seguridad.** Ninguna calculadora cumple el nivel 1 en ningún mundo. La ★ realista
deja a 66 % [60; 71] (cohorte), 63 % [58; 69] (UVA/Padova) y 45 % [40; 51] (mGIPsim) de las personas dentro de S1. La
mejor calculadora en S2 es siempre una con alarmas de noche: 74 % en la cohorte (habitual o calculadora anclada), 91 %
[87; 94] en UVA/Padova y 87 % [82; 90] en mGIPsim (ambas, la habitual) (`resultados_pruebas_finales.md`, secc. 1).

**Reponderado a Chile.** Con 83 % de adultos y 17 % de menores de 20, nada cambia de forma relevante. En la cohorte,
el bajo 70 del MPC final pasa a 0,94 % y en UVA/Padova a 1,11 %, con S2 de 100 % y 96 % (`analisis.md`, T1).

**Lo que la tabla no dice a primera vista.** Tres cosas matizan el +7,5 de la cohorte:

1. **La ★ realista de la cohorte es débil.** Ninguna calculadora sin alarmas cumplía la seguridad, así que la regla
   eligió la de menos tiempo bajo 70: las reglas 500/1800, con 64,9 % de TIR. La calculadora inteligente anclada *con*
   alarmas logra 74,5 % de TIR, pero con 3,05 % bajo 70 y solo 74 % de las personas en S1. Frente a ella el MPC tiene
   2,1 puntos menos de TIR y un tercio de su hipoglucemia (`analisis.md`, cohorte T1). Contra las otras calculadoras
   *sin* alarmas, `MPC noche` también pierde un poco: −2,0 [−2,3; −1,7] contra la habitual y −1,6 [−1,9; −1,2] contra
   la calculadora anclada. Las dos fallan S1, con 5,3 y 4,7 % bajo 70 (`resultados_pruebas_finales.md`, secc. 1).
2. **El MPC no agrega TIR sobre su propia política base (E3).** La política base anclada, usada sola como
   calculadora, logra más TIR en los tres mundos: Δ del MPC −3,2 en la cohorte, −2,1 en UVA/Padova y −9,3 en mGIPsim.
   Pero la política base sola no es segura: 4,09 % bajo 70 y 53 % de personas en S1 en la cohorte, y 5,35 % y 35 % en
   mGIPsim. **Lo que el MPC agrega es seguridad, no rango.**
3. **El tope de dosis frena al MPC donde el gemelo es bueno.** Es el costo que se declaró en S0.

**La noche.** `MPC noche` reduce las noches con despertar a cerca de la mitad en los tres mundos (47 → 27 %, 43 → 18 %
y 35 → 25 %). Al mismo tiempo baja los rescates y el tiempo bajo 70, a cambio de 0,4–1,4 puntos de TIR. No llega a la
meta de 10 %. Por la regla 5, la conclusión sobre la noche debe salir solo de la fase 2. En la fase 2 sola, `MPC noche`
sigue siendo el candidato de menos despertares en los tres mundos: 27 % en la cohorte, 18 % en UVA/Padova y 26 % en
mGIPsim (`docs/experimentos/final/fase2/analisis.md`, T11).

**¿De dónde salen tantos despertares?** La meta C4 cuenta igual cualquier despertar. Al separarlos por causa
(figura 5b) aparecen dos cosas. Primero, la definición premia no tratar: las calculadoras sin alarmas solo despiertan
cuando la persona pasa 20 min bajo 54 mg/dL, así que su 5–17 % de noches con despertar coincide casi exactamente con
sus noches con un evento de nivel 2 (4,7 contra 4,9 %, 15,0 contra 15,1 % y 16,7 contra 16,8 %), y pasan 6,6–10,9 % de
la noche bajo 70, contra 0,4–2,6 % del MPC. Segundo, el MPC sí despierta mucho, pero casi siempre de forma preventiva:
el 83 % (cohorte), 61 % (UVA/Padova) y 59 % (mGIPsim) de sus noches con despertar son alarmas con rescate en las que la
glucosa en sangre nunca bajó de 70. Las falsas alarmas puras (alarma sin rescate) son ≤ 0,3 %. La carga es real: el
MPC despierta 33–92 veces cada 100 noches, y solo 14 % (cohorte), 44 % (UVA/Padova) y 22 % (mGIPsim) de las personas
quedan bajo el 10 %. Por eso el nivel 2 se declara no cumplido, pero se explica que el MPC está comprando seguridad
nocturna con rescates preventivos.

![**Figura 5b.** Noches con algún despertar, por causa. Naranjo: despertar espontáneo por ≥ 20 min bajo 54; azul
oscuro: alarma con rescate y glucosa bajo 70; azul claro: rescate preventivo (la glucosa nunca bajó de 70). La línea
negra marca las noches con un evento bajo 54 (`docs/figuras/pruebas_finales_noches.png`).](../figuras/pruebas_finales_noches.png){width=100%}

**¿Explica la calidad del gemelo quién falla en mGIPsim? (R2).** `METAS.md` preveía cruzar la calidad del gemelo con
los resultados, y proponer la regla «usar el MPC solo si el gemelo pasa la validación». Con lo que se guardó (el error
del ajuste y cuánto cree el gemelo que pega la insulina, comparado con la receta), la respuesta es distinta en cada
mundo (figura 5c):

- **UVA/Padova.** Un gemelo peor ajustado le quita ganancia al MPC (cuartil de peor ajuste: −6,8 puntos de TIR contra
  la ★, frente a +1,2 en el mejor), pero no seguridad: 97–100 % de las personas cumplen S1 en todos los cuartiles. El
  gemelo malo cuesta eficacia, no seguridad.
- **mGIPsim.** Las personas que fallan S1 *no* son las de peor gemelo (correlación ≈ 0). 55 de las 62 que fallan con
  `MPC noche` también fallan con la ★ realista, y el fallo se agrupa por la persona virtual de origen: entre 43 y 67 %
  cumplen S1 en las derivadas de cinco personas virtuales, contra 95–100 % en las de otras tres. Son personas difíciles
  para cualquier estrategia: **ninguna llega a S2 en mGIPsim** (la mejor, 88 % [83; 91]). Ningún umbral sobre el
  error del ajuste deja a las personas restantes en el 95 % (el mejor, 84 % [78; 88], usando el MPC en 69 % de ellas).

Conclusión: la regla de uso propuesta en `METAS.md` no se puede sostener con la validación del gemelo que se guardó.
Hace falta una validación por persona más directa (sección 11).

![**Figura 5c.** Calidad del gemelo y resultado del MPC. Izquierda y centro: en mGIPsim, ni el error del ajuste ni el
desajuste de la insulina separan a quienes cumplen S1 (azul) de quienes no (naranjo). Derecha: personas que cumplen S1
por cuartil del error del ajuste (`docs/figuras/pruebas_finales_gemelo.png`).](../figuras/pruebas_finales_gemelo.png){width=100%}

**Subgrupos.** En la cohorte, los menores de 20 quedan seguros (S2 100 %) pero casi sin ganancia de TIR contra la ★
(+1,4 [+0,1; +2,8], contra +9,9 en los adultos), con un TIR de 63 %. Más actividad física trae más noches con
despertar (19 → 33 %). En mGIPsim, la pérdida de TIR se concentra en los días con ejercicio (aeróbico intenso: −16,2
puntos); en los días sin ejercicio el MPC empata con la ★ (−0,4 [−1,1; +0,2]). Reponderar a la composición de Chile
(83 % adultos) no cambia ningún veredicto (`resultados_pruebas_finales.md`, sección 4).

![**Figura 5d.** Δ TIR de `MPC noche` contra la ★ realista por subgrupo
(`docs/figuras/pruebas_finales_subgrupos.png`).](../figuras/pruebas_finales_subgrupos.png){width=62%}

**Pruebas de robustez** (exploratorias, `analisis.md`):

- **Anuncio del ejercicio (T4).** En la cohorte se repite lo visto con 6 pacientes. El MPC anunciado a las 6:00 deja
  1,27 % bajo 70. Con aviso 90 min antes, 2,05 %. Con aviso 45 min antes, 3,01 %, y sin anuncio, 2,85 %. En mGIPsim
  ocurre algo distinto: anunciar mantiene baja la hipoglucemia (1,99 % contra 2,74 % sin anuncio), pero baja el TIR
  (74,3 % contra 83,7 %). Es coherente con lo que mostró el replay real (sección 7.4): la respuesta de mGIPsim al
  ejercicio no se parece a la de las personas, así que lo que el MPC aprende del ejercicio con Deichmann no le sirve
  allí.
- **Comidas corridas u omitidas (T8).** El MPC mantiene la seguridad en la cohorte (0,93 % bajo 70) y en UVA/Padova
  (1,20 %).
- **Sensor peor (T9, cohorte).** El bajo 70 sube de 0,99 a 1,82 % y 98 % de las personas siguen dentro de S1. La
  calculadora inteligente anclada pasa a 3,69 % y 64 %.
- **Límite por decisión de 6 y 8 % (T7, 60 personas por mundo).** Recupera 1,3–2,8 puntos de TIR en UVA/Padova y en
  mGIPsim, con algo más de hipoglucemia (bajo 70 ≤ 1,9 % en los tres mundos).
- **Sesión que no ocurre (T6, cohorte).** El MPC queda seguro (0,53 % bajo 70), pero el TIR cae a 68,0 %, porque se
  preparó para un ejercicio que no llegó.

## 7.4 Con datos reales: pronóstico y replay

El control no se probó en personas. Lo que sí se probó con datos reales es la mitad del asistente que se puede probar
sin riesgo: **el pronóstico**.

**El gemelo pronostica mejor que la persistencia.** En 10 personas del conjunto público HUPA-UCM, el gemelo con el
filtro del MPC le gana a la persistencia («la glucosa seguirá igual») a 4 h en las 10 personas, y a 2 h en 9 de 10
(`docs/experimentos/hupa_ucm/pronostico.md`). La ventaja crece con el horizonte. En HUPA-0027, el error a 6 h es 39,6
contra 52,2 mg/dL (`docs/resultados_ventanas.md`). Imputar comidas no registradas no mejora el pronóstico
(`docs/resultados_imputacion.md`).

**¿Cuál de los tres mundos se parece más a las personas reales? (R1).** Con las seis personas autorizadas en la
plataforma (cinco de HUPA-UCM y P001) ajustamos cada modelo con 14 días y predijimos el día siguiente
(`docs/resultados_replay_real.md`; apéndice G). Se evaluaron 200 días de prueba.

| Días | Modelo | Replay del día | Pronóstico a 2 h |
|---|---|---|---|
| Sin ejercicio (los tres modelos) | UVA/Padova | 41,9 | 37,8 |
| | Deichmann | 42,3 | 39,1 |
| | mGIPsim | 46,4 | 40,8 |
| | persistencia | — | 44,8 |
| Ventana del ejercicio (sesión + 4 h) | Deichmann | 40,2 | 43,3 |
| | mGIPsim | 53,4 | 94,3 |
| | persistencia | — | 44,6 |

: **Tabla 6.** Error típico (RMSD, mg/dL) al predecir días reales con parámetros ajustados con los 14 días previos
(`docs/resultados_replay_real.md`, tablas 2 y 4).

En días sin ejercicio los tres modelos se parecen a las personas casi por igual: UVA/Padova ≈ Deichmann y mGIPsim algo
peor, y los tres le ganan a la persistencia a 2 h en 5 o 6 de las 6 personas. **Con ejercicio, mGIPsim se aleja
mucho**: su error a 2 h es 94 mg/dL, contra 43 de Deichmann. Ningún modelo explica bien la insulina de corrección:
los tres predicen demasiado bajo después de un bolo sin comida (sesgo de −18 a −29 mg/dL). Deichmann, además,
**diverge** en 2 días de HUPA-0027 con FC muy cercana al máximo: el efecto de alta intensidad sube la glucosa sin freno.

Del control diario de las personas reales (TIR mediano 81 %, CV 28 %), el más parecido es UVA/Padova (TIR 83 %, CV
25 %). mGIPsim es más fácil y más estable que la realidad (TIR 92 %, CV 20 %), y la cohorte de Deichmann es más
variable (CV 41 %) (`docs/experimentos/replay_real/distribuciones.md`).

# 8. Discusión: qué significa

**El MPC convierte un buen modelo en menos hipoglucemia.** En los dos mundos donde el gemelo imita bien a la persona
(la cohorte, por construcción, y UVA/Padova, que según R1 se parece a las personas reales tanto como el gemelo) el MPC
cumple la seguridad con holgura. Tiene un tercio o menos del tiempo bajo 70 de las calculadoras y 96–100 % de las
personas dentro de la meta, contra 63–66 % de la ★ realista. Es el resultado más robusto del proyecto: aparece con 6
pacientes, con 96 y con 300, y en dos fisiologías.

**La ventaja en tiempo en rango no se transfiere sola.** Con pocos pacientes el MPC empataba a la mejor calculadora en
TIR, y en UVA/Padova le ganaba por 6,8 puntos. En la prueba final empata en UVA/Padova y pierde en mGIPsim. Hay dos
causas que se refuerzan. La primera es el **tope de dosis**, que pusimos a sabiendas: el MPC nunca da más insulina que
la receta, así que solo puede ganar TIR con el *momento* de la dosis y con colaciones, no con más insulina. La segunda
es el **gemelo**: en mGIPsim, un gemelo que cree la insulina varias veces más débil de lo que es planifica mal. El
tope evitó que eso terminara en hipoglucemia grave, pero no lo vuelve un buen planificador. El experimento del oráculo
(sección 9.2) apunta en la misma dirección: con el modelo exacto, el MPC gana 1,5 puntos de TIR y baja la
hipoglucemia. Una parte de la distancia está en el modelo.

**La noche es el pendiente principal.** Ninguna versión cumplió la meta de 10 % de noches con despertar. `MPC noche`
reduce los despertares a la mitad sin perder seguridad, a cambio de 0,4–1,4 puntos de TIR, pero sigue despertando a la
persona en una de cada cuatro o cinco noches. Las calculadoras realistas casi no despiertan (5–17 %), pero dejan 15–17
% de noches con un evento bajo 54 en UVA/Padova y mGIPsim. El MPC deja 1,2–3,8 %. Es un intercambio real entre dormir
y estar seguro, y hay que discutirlo con el equipo clínico.

**Qué peso darle a cada mundo.** Según R1, los resultados de UVA/Padova pesan al menos tanto como los de la cohorte.
La cohorte es optimista en el modelo (es el mismo del gemelo), pero más variable que la realidad. Los resultados de
mGIPsim con ejercicio son de **robustez frente a otra fisiología**, no una estimación realista, porque su respuesta al
ejercicio no se parece a la de las personas. Aun así, mGIPsim es la advertencia más útil: muestra qué pasa cuando el
gemelo está mal especificado. `METAS.md` (secc. 5) proponía para ese caso la regla «MPC solo si el gemelo pasa una
validación; si no, la calculadora anclada». Con la validación que se guardó, la regla **no se sostiene**: en mGIPsim
fallan S1 tanto las personas con buen gemelo como las con mal gemelo (sección 7.3, R2).

**Qué cumplió y qué no del objetivo original.** El criterio del Informe de Avance pedía metas clínicas, más TIR que la
calculadora y no más hipoglucemia en al menos cinco pacientes. En la cohorte, el MPC lo cumple en promedio frente a la
★ realista, salvo el TAR: 26,6 % sobre 180, contra la meta de 25 %. En UVA/Padova cumple las metas de hipoglucemia y
empata en TIR. En mGIPsim no lo cumple.

## 8.1 Por qué el MPC gana donde gana y pierde donde pierde

Las cifras de la tabla 5 no se explican con una sola razón. Se explican con cuatro: con quién se compara, cómo está
hecha la restricción, qué tan bien el gemelo imita a la persona y el tope de dosis. Todos los números de esta sección
salen de `docs/experimentos/final/todo/analisis.md`, salvo donde se indica otra fuente.

**1. La ventaja grande de la cohorte depende en buena parte del comparador.** La regla de `METAS.md` (secc. 3) elige
como ★ realista la calculadora sin alarmas de noche con más TIR entre las que cumplen los niveles 1 y 2. Si ninguna
cumple, elige la de menos tiempo bajo 70. En la cohorte ninguna cumplía, y la regla eligió las **reglas 500/1800 sin
alarmas**, con 64,9 % de TIR. Esa es la calculadora más débil de la tabla. Por eso el Δ de +7,5 (+7,1 con `MPC
noche`) es grande. Contra calculadoras mejores el signo cambia:

- Contra la **habitual titulada** con alarmas (75,2 % de TIR, pero solo 74 % de las personas en S1), el MPC final queda
  unos 2,7 puntos abajo. Es la diferencia entre sus Δ contra la misma ★: +10,2 y +7,5.
- Contra la **habitual titulada sin alarmas**, la comparación pareada directa da −2,0 [−2,3; −1,7] para `MPC noche`
  (`docs/resultados_pruebas_finales.md`).
- Contra su **política base anclada**, que es la receta calibrada y anclada, usada sola, el MPC final pierde −3,2
  [−3,5; −2,9] y `MPC noche` −3,6 [−3,9; −3,2]. Esa política base deja 4,09 % bajo 70 y solo 53 % de las personas
  dentro de S1.

Se suman dos ventajas propias de este mundo. La primera es que **el gemelo es del mismo modelo que la persona**
simulada, la ventaja optimista que ya se declaró en el PLAN. La segunda es que la cohorte es **más variable que la
realidad**: el CV mediano es 41 %, contra 28 % en las personas reales
(`docs/experimentos/replay_real/distribuciones.md`). Mucha variabilidad castiga más a una calculadora que no tiene red
de seguridad de noche que a una estrategia que planifica con escenarios. En resumen, el +7,5 mide sobre todo la
distancia entre el MPC y las reglas 500/1800 en un mundo difícil, no una ventaja general sobre una buena receta.

**2. Por qué gana en seguridad frente a la ★ realista en los tres mundos.** El MPC gana en seguridad por
construcción, y por cuatro vías:

- La **restricción por decisión**: el tiempo esperado bajo 70 en el horizonte, con su cota al 95 %, debe quedar bajo
  4 % (apéndice D).
- Los **escenarios**: decide mirando la cola de cientos de futuros posibles, no solo el futuro promedio.
- Los **rescates y colaciones planificados**. El MPC usa 1,7–2,0 colaciones al día, contra 0,3–0,7 de la ★ realista,
  y en `MPC noche` sube a 2,3–2,6. Previene las bajas con comida en vez de corregirlas después.
- El **tope de dosis**: el MPC nunca pone más insulina que la receta, así que frente a ella solo puede **quitar**
  insulina, adelantarla o retrasarla.

Por eso el bajo 70 baja en los tres mundos: de 4,08 a 0,99 % en la cohorte, de 3,26 a 1,17 % en UVA/Padova y de 4,70
a 2,06 % en mGIPsim. Las noches con un evento bajo 54 bajan de 15,1 a 3,6 % en UVA/Padova y de 16,8 a 3,8 % en
mGIPsim. El patrón ya aparecía en el oráculo: todas las fronteras TIR–hipoglucemia del MPC quedan a la izquierda de
las de la calculadora (`docs/resultados_oraculo_expansion.md`). Hay un límite: en mGIPsim, la habitual titulada *con*
alarmas es más segura que el MPC (1,88 contra 2,00 % bajo 70 y 87 contra 79 % en S1) y tiene 8,3 puntos más de TIR
(`docs/resultados_pruebas_finales.md`). Ahí, frente a una receta buena que sí corrige de noche, las cuatro vías no
alcanzan.

**3. Por qué pierde tiempo en rango en UVA/Padova y, sobre todo, en mGIPsim.**

- **El tope pone un techo.** Si el MPC solo puede dar a lo más la insulina de la receta, para ganar TIR depende del
  momento de la dosis y de las colaciones. Contra su propia política base pierde −2,1 en UVA/Padova y −9,3 en mGIPsim
  (−3,5 y −10,3 con `MPC noche`). Lo que gana es seguridad.
- **El gemelo queda mal especificado frente a otra fisiología.** En mGIPsim el gemelo de Deichmann le gana a la
  persistencia solo por 5–15 %, contra 30–45 % frente a personas del propio modelo de Deichmann
  (`docs/replay_perfiles_mgipsim.md`). Además cree que 1 U baja la glucosa entre 3 y 18 veces menos de lo que la baja
  (`pruebas_finales/REVISION.md`, B1). Un planificador con un modelo así reparte mal la insulina dentro del techo.
- **La insulina de corrección está mal modelada en los tres modelos.** Con datos reales, los tres predicen
  demasiado bajo después de un bolo sin comida, con sesgos de −18 a −29 mg/dL (`docs/resultados_replay_real.md`,
  tabla 4). Esto empuja hacia corregir menos de lo necesario.
- **El ejercicio de mGIPsim no se parece al real.** Su error a 2 h en la ventana del ejercicio es 94 mg/dL, contra 43
  de Deichmann (R1). En T4, anunciar el ejercicio, que en la cohorte es lo que protege, en mGIPsim baja el TIR del MPC
  de 83,7 % (sin anunciar) a 74,3 % (anunciado a las 6:00). El MPC se prepara para un ejercicio que no actúa como su
  gemelo cree.
- **La pérdida se concentra en los días con ejercicio.** En mGIPsim, el Δ TIR de `MPC noche` contra la ★ es −16,2
  [−17,3; −15,1] en los días de aeróbico intenso, entre −3,2 y −4,2 en los otros tipos de sesión y −0,4 [−1,1; +0,2]
  en los días sin ejercicio, donde además tiene menos de la mitad del tiempo bajo 70 (2,05 contra 4,62 %)
  (`resultados_pruebas_finales.md`, secc. 4).
- **En UVA/Padova, la calidad del gemelo explica la ganancia.** En el peor cuartil del error de ajuste el Δ TIR es
  −6,8, contra +1,2 en el mejor, con 97–100 % de las personas en S1 en todos los cuartiles. Un gemelo peor cuesta
  eficacia, no seguridad (`resultados_pruebas_finales.md`, secc. 3).
- **El promedio esconde la cola, y la cola no es del gemelo.** En mGIPsim el promedio cumple S1 (2,06 % bajo 70 y 0,55
  % bajo 54), pero 22 % de las personas quedan fuera de S1 con el MPC final y 21 % con `MPC noche`. No son las de peor
  gemelo: la correlación entre cumplir S1 y la calidad del ajuste es ≈ 0, 55 de las 62 que fallan también fallan con la
  ★ realista, y los fallos se agrupan por la persona virtual de origen. Son personas difíciles para cualquier
  estrategia: en mGIPsim ninguna llega a S2 (la mejor, 88 %).

**4. El mismo patrón ya estaba en los avances.** En la fase 3 (6 pacientes del mundo de Deichmann, 300 días de
ajuste), el «MPC mejor» quedó en −3,4 [−6,2; −0,3] puntos frente a la calculadora inteligente, con 1,0 % contra 3,5 %
bajo 70 (`docs/resultados_fase3.md`). En el resumen del 16 de noviembre quedó en −2,9 [−6,1; +0,3] frente a la
calculadora inteligente, pero en +0,2 [−4,3; +6,0] frente a las reglas 500/1800 (`docs/resultados_mpc_final.md`). Con
otro comparador, el mismo MPC pasa de «perder» a «empatar». La prueba final repite eso a mayor escala: el signo del
Δ TIR lo decide en buena parte el comparador. Lo que no cambia con el comparador es la reducción de la hipoglucemia.

**5. Cuánto cuesta el error del gemelo.** El experimento del oráculo lo cuantifica en el mundo de Deichmann
(`docs/resultados_oraculo_expansion.md`). Con el modelo exacto de la persona, el TIR del MPC sube +1,5 [+0,3; +2,9]
puntos. Si además conoce las comidas y el ejercicio reales, +3,5 [+2,0; +4,6]. Sin ninguna incertidumbre, +4,6 [+3,4;
+5,7]. En ese mundo el gemelo es casi correcto. En mGIPsim, donde el gemelo es mucho peor, el costo del modelo es
mayor, y es razonable atribuirle una parte importante de los −10,3 puntos de TIR contra la política base. Esta es
una inferencia, no una medición: en mGIPsim no se corrió el oráculo, y R2 muestra que la calidad del ajuste que se
guardó no predice quién falla en seguridad.

# 9. Experimentos complementarios

## 9.1 Sensibilidad de la personalización del gemelo

Con 12 personas de verdad conocida y un diseño de un factor a la vez más un cribado de Morris, medimos qué
hiperparámetros del ajuste importan (`docs/informe_sensibilidad_gemelo.md`). Los dos primeros son ajustar $p_1$ y usar
el retardo del sensor al comparar con el CGM, y la configuración actual hace bien las dos cosas. El tercer grupo es el
resorte sobre la absorción de las comidas, que tiene interacciones fuertes. Hay un **conflicto entre pronosticar y
dosificar**: fijar $p_1$ mejora el pronóstico pero arruina el modelo de la insulina. **No se puede elegir el gemelo
mirando solo su error de pronóstico.**

## 9.2 El gemelo oráculo

¿El MPC perdía TIR contra la calculadora por culpa del modelo o del controlador? Le dimos al MPC, por etapas, el modelo
exacto de la persona (O1), además las comidas y el ejercicio reales (O2) y, al final, ninguna incertidumbre (O3). En 90
días del mundo de Deichmann (`docs/resultados_oraculo_expansion.md`), el TIR del MPC final fue 69,4 % con el gemelo,
70,9 % con O1, 72,9 % con O2 y 74,0 % con O3. La calculadora logró 72,6 %, pero con 4,6 % bajo 70. Saber el modelo
exacto vale +1,5 [+0,3; +2,9] puntos. Saber lo que realmente pasa vale +3,5. Las fronteras TIR–hipoglucemia del MPC
quedan siempre a la izquierda de las de la calculadora, y no se solapan.

![**Figura 6.** Fronteras TIR–hipoglucemia del MPC (azul, variando el límite por decisión) y de la calculadora
(naranjo, variando la dosis). Con trazo punteado, el MPC con el modelo exacto
(`docs/figuras/oraculo_fronteras.png`).](../figuras/oraculo_fronteras.png){width=58%}

## 9.3 Sensibilidad del límite y del rescate

El límite por decisión funciona como una perilla de titulación, igual que la dosis de una calculadora. En la
validación «como en la práctica», con 12 personas, un límite nominal de 8 % dio más TIR y menos tiempo bajo 70 que la
calculadora titulada en 10 de 12 personas (+3,1 puntos), a cambio de más insulina y 157 g/día de carbohidratos extra
(`docs/mpc_explicado.md`, secc. 10). En la prueba final, subir el límite a 6–8 % (T7) recuperó 1–3 puntos de TIR con
el tiempo bajo 70 aún bajo 1,9 % en los tres mundos (60 personas por mundo; T7 no se juzga con S2).

## 9.4 Una alternativa: aprendizaje reforzado

Entrenamos una política con PPO-Lagrangiano sobre el mismo simulador. Decide en los mismos eventos, usa el mismo escudo
como máscara de acciones y actúa como un residuo sobre la calculadora (`docs/resumen_rl.md`). La primera versión subió
el TIR 6,5 puntos [+4,1; +9,8] sobre el mejor MPC en la cohorte de diseño, pero con más hipoglucemia. En 60 pacientes
nuevos, solo 60 % cumplió la meta de bajo 70, contra 98 % con el MPC. Cuando se le exigió la meta, la ventaja dejó de
ser significativa. El RL **no generaliza** fuera de la población con que se entrenó, mientras que el MPC planifica con
el gemelo de cada persona. Lo más prometedor es una política condicionada a los parámetros del gemelo.

# 10. Limitaciones

- **Todo el control es simulado.** Con datos reales solo se validó el pronóstico, en seis personas, tres de ellas con
  unas dos semanas de datos.
- **Supuestos del lazo cerrado:** la persona sigue siempre la recomendación, la basal no cambia y la intensidad del
  ejercicio llega en vivo del reloj. Los errores de conducta (gramos mal contados, bolos olvidados) se probaron solo
  en parte: las comidas corridas u omitidas sí, el error de conteo no (`REVISION.md`, secc. 4).
- **El tope de dosis ×1,0** hace al MPC más seguro y menos ambicioso. Se eligió mirando mGIPsim y se mantuvo en los
  tres mundos.
- **El gemelo no tiene glucagón** y sobrestima el riesgo de las dosis grandes. En el mundo de Deichmann el límite
  nominal de 4 % termina en menos de 1–2 % real (`mpc_explicado.md`, secc. 10).
- **La restricción no es una garantía.** Su cota del 95 % cubre el error de muestreo de los escenarios del gemelo, no
  el error del modelo. En la fase 6, solo 69 % de las decisiones quedaron certificadas (`REVISION.md`, I5). Hay que
  leerla como «tiempo esperado bajo 70 ≤ 4 % según el gemelo, cuando es factible».
- **mGIPsim no reproduce bien la respuesta real al ejercicio**, y UVA/Padova no tiene ejercicio. El ejercicio solo se
  contrastó con la cohorte de Deichmann, que es el mismo modelo del gemelo.
- **La titulación de la terapia habitual** sube o baja la dosis ×1,3 por visita, un paso más grande que el clínico
  (10–20 %) (`PLAN.md`, 2.3b).
- **La población no cubre** el fenómeno del alba, gastroparesia, embarazo, mayores de 75, obesidad severa ni niños en
  mGIPsim (`POBLACION.md`).
- **R2 quedó incompleto.** No se guardaron el pronóstico fuera de muestra ni la respuesta a 1 U del gemelo, y el RMSD
  del ajuste es un error dentro de la muestra. Los umbrales de la regla de uso se exploraron mirando los datos de
  prueba (`resultados_pruebas_finales.md`, limitaciones).
- **C4 es una decisión propia** y no distingue un rescate preventivo de una hipoglucemia. El despertar espontáneo
  (20 min bajo 54) es un supuesto del simulador.
- **En UVA/Padova no se corrió el MPC sin anclar** en la prueba final, como recomendaba la revisión (`REVISION.md`,
  I6). Por eso no se puede separar cuánto de la diferencia con la fase 5 viene del anclaje y cuánto del tope.

# 11. Trabajo futuro

1. **Un tope de dosis según la calidad del gemelo**: liberar al MPC donde el gemelo pasa una validación y volver a la
   calculadora anclada donde no (`BITACORA.md`). Para eso hace falta una validación por persona más directa que el
   RMSD del ajuste: pronóstico fuera de muestra, la respuesta a una corrección o un período en modo sugerencia que
   revise el bajo 70 de la persona (`resultados_pruebas_finales.md`, «Qué decidir»). Además, una meta nocturna que
   cuente solo los despertares con glucosa bajo 70 o los eventos bajo 54.
2. **La noche**: medir la calibración del riesgo nocturno que predice el gemelo, aumentar la varianza de los escenarios
   de noche y considerar los despertares esperados como restricción y no solo los rescates (`PLAN.md`, 2.2).
3. **Un gemelo más fiel**: contrarregulación aproximada, una respuesta a la insulina de corrección que calce con los
   datos reales (el sesgo de R1), y un efecto de alta intensidad que no diverja.
4. **Datos reales del proyecto**: sumar a P001 y más personas con FC al gemelo del MPC, con ventanas de 7 días para
   $p_3$, y validar la conversión FC → ejercicio.
5. **Un estudio clínico supervisado**, primero en modo «sugerencia» sin dosificar, comparando lo que recomienda el
   asistente con lo que decide la persona.

# 12. Conclusión

Construimos un asistente de dosificación para personas con DT1 que usan lápices. Tiene un gemelo digital basado en
Deichmann et al. (2023), al que agregamos FC, sensor, lápiz, residuo anaeróbico y un filtro que aprende la sensibilidad
del día, y un MPC que elige la acción con menos hiperglucemia entre las que mantienen la hipoglucemia bajo una meta.
Lo probamos con el rigor de un ensayo: metas escritas antes de mirar, validación separada de la prueba, personas
nuevas y tres fisiologías. El resultado tiene dos caras. **Cuando el gemelo se parece a la persona, el MPC es más
seguro que cualquier calculadora realista, con un TIR mayor o algo menor según el comparador. Cuando no se parece, sigue siendo más
seguro que la calculadora realista, pero no que una receta titulada con alarmas: ya no cumple la meta en suficientes
personas y pierde tiempo en rango.** Por eso el siguiente
paso no es un controlador más astuto, sino un gemelo que se pueda validar antes de confiarle una dosis.

# Referencias

- Deichmann J, Bachmann S, Burckhardt MA, Pfister M, Szinnai G, Kaltenbach HM. *New model of glucose-insulin regulation
  characterizes effects of physical activity and facilitates personalized treatment evaluation in children and adults
  with type 1 diabetes.* PLoS Comput Biol 2023;19(2):e1010289.
- Battelino T, Danne T, Bergenstal RM, et al. *Clinical targets for continuous glucose monitoring data interpretation:
  recommendations from the International Consensus on Time in Range.* Diabetes Care 2019;42(8):1593-1603.
- Riddell MC, Gallen IW, Smart CE, et al. *Exercise management in type 1 diabetes: a consensus statement.* Lancet
  Diabetes Endocrinol 2017;5(5):377-390.
- Breton M, Kovatchev B. *Analysis, modeling, and simulation of the accuracy of continuous glucose sensors.* J Diabetes
  Sci Technol 2008;2(5):853-862.
- Swain DP, Leutholtz BC. *Heart rate reserve is equivalent to %VO2 reserve, not to %VO2max.* Med Sci Sports Exerc
  1997;29(3):410-414.
- Dalla Man C, Micheletto F, Lv D, Breton M, Kovatchev B, Cobelli C. *The UVA/PADOVA type 1 diabetes simulator: new
  features.* J Diabetes Sci Technol 2014;8(1):26-34. Xie J. *simglucose v0.2.1* (2018), github.com/jxx123/simglucose.
- Hovorka R et al. (2004): modelo glucosa–insulina, en su versión extendida de py-mgipsim (GPL-3.0); detalles en
  `docs/simuladores_externos.md`.
- Hidalgo JI, Alvarado J, Botella M, Aramendi A, Velasco JM, Garnica O. *HUPA-UCM diabetes dataset.* Data in Brief
  2024;55:110559. Datos: Mendeley Data, doi 10.17632/3hbcscwz44.1 (CC BY 4.0).
- International Hypoglycaemia Study Group. *Glucose concentrations of less than 3.0 mmol/L (54 mg/dL) should be
  reported in clinical trials.* Diabetes Care 2017;40:155-157.
- U.S. FDA. *Multiple Endpoints in Clinical Trials: Guidance for Industry* (2022).
- Grassi B et al. Rev Med Chile 2019;147:451-457. International Diabetes Federation, *IDF Diabetes Atlas*, 11.ª ed.
  (2025).
- Las demás fuentes de los rangos de parámetros están en `docs/rangos_parametros.md`.

<div class="apendice">

# Apéndice

Los apéndices guardan las fórmulas y desarrollos que conviene entender a fondo una vez entendida la idea general. Las
fuentes son el código (`t1dsim/`, `mpc/`, `pruebas_finales/`) y los documentos citados.

## A. El modelo de Deichmann y nuestras modificaciones

**Núcleo glucosa–insulina** (ec. 1 del artículo, `t1dsim/model.py`). $Q_1$ y $Q_2$ son la glucosa en plasma y en
tejidos [mg/kg], $G = Q_1/V_g$, y $X$ es la acción de la insulina [1/min]:

$$
\frac{dQ_1}{dt} = -\big[p_1 + r_{GU} - (r_{GP} - r_\text{depl}) + (1+Z)X\big]Q_1 - p_4 Q_1 + p_5 Q_2
+ (p_1 + X_b)\,Q_b + \frac{R_a}{BW} + \underbrace{d(t)}_{\text{nuevo}},
$$

$$
\frac{dQ_2}{dt} = p_4 Q_1 - p_5 Q_2, \qquad \frac{dX}{dt} = -p_2 X + p_3\,s\,I, \qquad
Q_b = G_b V_g,\quad X_b = \frac{p_3}{p_2} I_b .
$$

El factor $s$ (sensibilidad relativa) vale 1 salvo en el filtro del MPC (decisión M22).

**Insulina subcutánea** (ec. 10). Con $u$ los bolos y $u_b$ la basal [μU/min]:

$$
\frac{dx_1}{dt} = -k_1 x_1 + u + u_b, \qquad \frac{dx_2}{dt} = k_1 x_1 - (k_2 + k_3) x_2, \qquad
\frac{dI}{dt} = \frac{k_2}{V_i\,BW} x_2 - k_4 I .
$$

**Modificación 3 (lápiz y basal).** Un bolo de $D$ U es un pulso de un minuto, $u(t) = D \cdot 10^6\,
\mathbb{1}\{t \in [t_0, t_0 + 1)\}$, y la basal es constante, $u_b = \text{dosis diaria}\cdot 10^6/1440$. La insulina
activa de un bolo tiene forma cerrada, $\text{IOB}(t_0 + \tau) = D\,r(\tau)$ con $r(0) = 1$. La absorción de una comida de
$D_c$ gramos con fracción absorbida $f$ y tiempo $\tau_m$ es $R_a(t) = f D_c\,\frac{t}{\tau_m^2}e^{-t/\tau_m}$, y los
carbohidratos que faltan por absorber son $\text{COB}(t) = f D_c (1 + t/\tau_m) e^{-t/\tau_m}$
(`docs/simulador_explicado.md`, secc. 5).

**Ejercicio** (ecs. 2–9). La intensidad filtrada es $\dot Y = (AC - Y)/\tau_{AC}$. Los efectos se encienden con
«interruptores suaves» de Hill, $f(x;p,n) = \frac{(x/p)^n}{1 + (x/p)^n}$:

$$
\dot Z = b\,f_Y\,Y - \frac{1 - f_Y}{\tau_Z} Z, \qquad \dot r_{GU} = q_1 f_Y Y - q_2 r_{GU}, \qquad
\dot r_{GP} = q_3 f_Y Y - q_4 r_{GP}, \qquad \dot r_\text{depl} = q_6\big(f_t\,r_m - r_\text{depl}\big),
$$

con $f_Y = f(Y; a_Y, n_1)$. $Z$ es el aumento de sensibilidad que dura horas, y $r_\text{depl}$ el agotamiento del
glucógeno, que se activa cuando la sesión dura más que $t_\text{depl} = -a_\text{depl}\,PA_\text{int}/t_{PA} +
b_\text{depl}$. Los estados $t_{PA}$, $PA_\text{int}$ y $t_h$ llevan la «memoria» de la sesión.

**Modificación 1 (FC → ejercicio).** Con la cadena de Swain y Leutholtz y la recta del artículo:

$$
HRR = \frac{FC - FC_\text{rep}}{FC_\text{máx} - FC_\text{rep}}, \qquad
\%VO_2^\text{máx} = 100\Big[HRR + (1 - HRR)\frac{\text{3,5}}{VO_2^\text{máx}}\Big], \qquad
AC = \frac{\%VO_2^\text{máx} - \text{1,7228}}{\text{0,0135}}.
$$

Fuera de las sesiones registradas, $AC = 0$. Sin prueba de esfuerzo, $FC_\text{máx}$ es el percentil 99,5 de las
sesiones y $FC_\text{rep}$ el percentil 5 (decisión D4).

**Modificación 2 (sensor).** $\dot G_\text{cgm} = (G - G_\text{cgm})/\tau_s$ con $\tau_s = 10$ min. A eso se suma el
ruido de Breton y Kovatchev (un proceso autorregresivo transformado con una Johnson SU), y luego se muestrea cada 5 o
15 min y se recorta a 40–400 mg/dL.

**Modificación 5 (residuo anaeróbico).** En intervalos y fuerza, lo que ve el sensor suma un escalón de altura $A$
durante la sesión que se apaga con escala $T$ después. Los pares $(A, T)$ se ajustan por sesión y se sortean completos
de una biblioteca de la persona. No cambia la glucosa en sangre.

**Efectos ocultos del mundo de prueba** (`t1dsim/test_world.py`; nunca están en el gemelo):

$$
\dot H = \frac{k_g \max(0,\,G_{th} - G) - H}{\tau_g} \ \ (\text{glucagón, suma } H \text{ a } \dot Q_1), \qquad
p_3(t) = p_3\Big[1 + A_c\cos\frac{2\pi(t - \varphi)}{1440}\Big], \qquad k_{1,2} \leftarrow k_{1,2}\Big(1 + \kappa\,f_Y\frac{Y}{Y_\text{ref}}\Big).
$$

## B. Personalización

Para un vector de parámetros libres $\theta = (p_1, p_3, G_b, \{f_j, \tau_{m,j}\})$, se resuelve

$$
\hat\theta = \arg\min_\theta \sum_k \big(G_\text{cgm}(t_k;\theta) - y_k\big)^2
+ \sigma_\text{cgm}^2 \sum_j\left[\Big(\frac{f_j - f_\text{ref}}{\sigma_f}\Big)^2
+ \Big(\frac{\ln\tau_{m,j} - \ln\tau_\text{ref}}{\sigma_{\ln\tau}}\Big)^2\right],
$$

con $f_\text{ref} = 1$, $\tau_\text{ref} = 45$ min, $\sigma_f = \text{0,3}$ y $\sigma_{\ln\tau} = \text{0,4}$. Se usan solo
lecturas medidas, 3 días juntos con $p_1$ y $p_3$ comunes, y el gemelo final toma la mediana de las ventanas. La
covarianza aproximada es

$$
\widehat{\operatorname{Cov}}(\hat\theta) = s^2\,\frac{1+\rho}{1-\rho}\,(J^\top J)^{-1}, \qquad s^2 = \frac{\sum_k r_k^2}{n - k},
$$

donde $\rho$ es la autocorrelación de los residuos. El factor corrige que el error del sensor tiene memoria. **D11**,
la versión para pronosticar, usa una ventana de 14 días con un solo $f$, un solo $\tau_m$ y un solo $G_b$ en toda la
ventana (`docs/explicacion/explicacion_gemelo_mpc.tex`, secc. 1; `docs/simulador_explicado.md`, D11).

## C. Filtro de Kalman *unscented*

El estado filtrado es $z = (X, Q_1, Q_2, G_\text{cgm}, d, s)$. El modelo de proceso y el de medición son

$$
z_{k+1} = F(z_k, u_k) + w_k,\quad w_k \sim \mathcal N(0, Q\,\Delta t); \qquad y_k = G_\text{cgm}(t_k) + v_k,\quad v_k \sim \mathcal N(0, R),
$$

donde $F$ simula el modelo de Deichmann entre lecturas. $d$ y $s$ siguen caminatas aleatorias. Al predecir hacia el
futuro, $d$ decae con escala $\tau_d$. **Predicción**: $2n + 1 = 13$ puntos sigma se simulan con $F$ y dan $\hat z^-$
y $P^-$. **Corrección**, lineal porque se mide $G_\text{cgm}$ directamente:

$$
\nu = y_k - \hat G^-_\text{cgm},\qquad S = P^-_{GG} + R,\qquad K = \frac{P^-_{\cdot G}}{S},\qquad
\hat z = \hat z^- + K\nu,\qquad P = P^- - K K^\top S.
$$

**Test NIS**: si $\nu^2/S > \text{10,83}$ (percentil 99,9 de $\chi^2_1$) en 3 lecturas seguidas, el filtro se reinicia desde
la reconstrucción. Las lecturas de 40 o 400 mg/dL se tratan como censuradas. En lazo cerrado, $R = 10^2$ y $\tau_d =
60$ min. Con datos de la plataforma cada 15 min, $R = 4^2$ y $\tau_d = 15$ min (`PLATFORM_15MIN`, M19). Con P001 el
ajuste por persona (M34) eligió $R = 2^2$ y $\tau_d = 30$ min (`docs/mpc_explicado.md`, secc. 5).

## D. Formulación del MPC

**Acciones.** $a = (\text{dosis}, \text{carbohidratos}, \delta)$ con dosis $\in \{0, 1, \dots, 10\}$ U (en comidas, hasta
la dosis de la calculadora + 3 U), carbohidratos $\in \{0, 10, 15, 20, 30, 45\}$ g y $\delta \in \{0, 15, 30\}$ min en
comidas. En una alarma del MPC final solo hay dos acciones: esperar o el rescate fijo de 15 g (0,3 g/kg en niños).

**Escenarios.** Cada escenario $\omega$ sortea, con números aleatorios comunes a todas las acciones: el error de la
foto, un factor log-normal con $\sigma = \text{0,25}$; la absorción, con $f$ y $\tau_m$ log-normales de $\sigma = \text{0,2}$ y
$\text{0,25}$; el ejercicio real, con intensidad y duración $\times e^{\mathcal N(0, \text{0,15})}$; los parámetros, con $p_1$ y
$G_b$ de su intervalo y $p_3 s$ de la posterior del filtro; el estado actual, de la covarianza del filtro; y el residuo
anaeróbico, de la biblioteca. El escenario 0 es el nominal (`docs/mpc_explicado.md`, secc. 6).

**Política base (rollout).** Después de la acción, cada escenario sigue con la calculadora de la persona: bolos de las
comidas anunciadas con las reducciones de Riddell, carbohidratos antes del ejercicio, colación al dormir si el CGM está
bajo 120 y la regla de rescate (decisión M15). Las correcciones de la calculadora quedan apagadas en el rollout.

**Problema.** Con $G_\omega(t; a)$ la glucosa en sangre simulada y $H$ el horizonte,

$$
\min_{a \in \mathcal A_\text{escudo}} \; J(a) = \frac{1}{N}\sum_{\omega=1}^{N}\int_0^H \mathbb 1\{G_\omega(t;a) > 180\}\,dt
$$

$$
\text{s.a.}\quad \overline{\mathbb E}\big[\text{TBR}_{70}(a)\big] = \bar x_{70} + t_{\text{0,95},\,N-1}\frac{\hat\sigma_{70}}{\sqrt N} \le 4\,\%,\qquad
\overline{\mathbb E}\big[\text{TBR}_{54}(a)\big] \le 1\,\%,\qquad G_0(t;a) \ge 54,
$$

$$
\overline{\mathbb E}\big[\text{rescates}(a)\big] \le \operatorname{clip}\Big(2\,R_\text{rest}\,\frac{H}{T_\text{rest}},\ \text{0,2},\ 2\Big),
$$

donde $\text{TBR}_{70}(a)$ es la fracción del horizonte bajo 70 en un escenario, $G_0$ es el escenario nominal,
$R_\text{rest}$ son los rescates que quedan del presupuesto diario (1,5) y $T_\text{rest}$ son los minutos que quedan del
día (`mpc/config.py`, `rescue_budget_gain` y `rescue_budget_bounds`). **Dos etapas**: todas las acciones en $N = 20$
escenarios, filtrando por la media; las mejores en $N = 200$ escenarios nuevos, en rondas crecientes de 5, 10, 20 y 40
candidatas (M21). Si nada certifica, se recomienda la acción más segura y se marca como no certificada (M6).

**La restricción original de la propuesta** usaba un evento ($\ge 15$ min seguidos bajo 70) y la cota de
Clopper–Pearson al 95 % sobre $k$ escenarios con evento de $n$:
$\overline P = \sup\{p : \Pr[\text{Bin}(n, p) \le k] \ge \text{0,05}\}$, que con $k = 0$ es $\approx 3/n$. Exigía
$\overline P < \varepsilon$ (M16, M24).

**Escudo** (`docs/mpc_explicado.md`, secc. 3): no corregir si CGM < 90 o la pendiente < −1 mg/dL/min; corregir solo
sobre 150; 120 min desde el último bolo para corregir; IOB de corrección ≤ 0,7 × basal diaria; ≤ 6 bolos al día con
stock que reserva inyecciones para las comidas que faltan; ≤ 2 colaciones al día sin contar rescates; ningún bloqueo
del bolo de una comida ni de un rescate.

**Anclaje** (`mpc/bench.py: anchored`). La política base usa $\text{ICR} \leftarrow \operatorname{clip}(\text{ICR},
\text{0,8}\,\text{ICR}^\text{tit}, \text{1,25}\,\text{ICR}^\text{tit})$, y lo mismo para el CF, donde «tit» es la terapia
titulada de la persona.

**Tope de dosis** (`mpc/controller.py`, factor $c = \text{1,0}$). En una comida de $g$ gramos, la dosis máxima es
$\lceil c \cdot b^\text{tit}(g, G, \text{IOB}) \rceil$, con $b^\text{tit}$ el bolo que daría la receta titulada con
sus reducciones por ejercicio. En una revisión o al dormir, la dosis máxima es
$\lfloor c \cdot \max(0, (G - G_\text{obj})/\text{CF}^\text{tit} - \text{IOB}) \rfloor$.

**`MPC noche`** (`mpc/presets.py`, `pruebas_finales/correr.py`). En la decisión de la hora de dormir (22:30), además
se exige $\overline{\mathbb E}[\text{rescates después de dormir}] \le \text{0,05}$. La alarma nocturna se dispara con
CGM < 70 en 3 lecturas (de día, < 75), y hay una colación de 0–20 g reservada para dormir que no gasta el tope de
colaciones.

## E. Métricas

Se calculan con la **glucosa en sangre por minuto** en los tres mundos, de 6:00 a 6:00. El CGM solo se usa para
decidir (`METAS.md`, secc. 1):

$$
\text{TIR} = \frac{1}{1440}\sum_{t} \mathbb 1\{70 \le G_t \le 180\},\qquad
\text{TBR}_{70} = \frac{1}{1440}\sum_t \mathbb 1\{G_t < 70\},\qquad \text{TAR}_{180},\ \text{TAR}_{250}\ \text{análogos}.
$$

Las métricas de una persona son el promedio de sus días. Un **evento de nivel 2** es ≥ 15 min seguidos bajo 54. Un
**despertar** es cualquier alarma después de la hora de dormir, termine o no en rescate, o el despertar espontáneo con
20 min bajo 54. La noche va de la hora de dormir a la de despertar.

## F. Estadística

**Diferencia pareada con bootstrap por persona** (`mpc/bench.py: paired`). Para cada persona $i$ y día $j$ comunes,
$\Delta_{ij} = \text{TIR}^\text{MPC}_{ij} - \text{TIR}^\star_{ij}$. El estimador es la media de todos los $\Delta_{ij}$.
El intervalo de 95 % son los percentiles 2,5 y 97,5 de $B = 4000$ réplicas: en cada réplica se sortean $n$ personas con
reemplazo y se promedian **todos sus días**. Remuestrear personas, no días, respeta que los días de una misma persona
se parecen.

**Proporción de personas (S2): intervalo de Wilson.** Con $k$ de $n$ personas que cumplen S1, $\hat p = k/n$ y
$z = \text{1,96}$:

$$
\frac{\hat p + \frac{z^2}{2n} \pm z\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}} .
$$

S2 exige $\hat p \ge \text{0,95}$ y cota inferior $\ge \text{0,90}$.

**Orden jerárquico (gatekeeping).** La pregunta principal se prueba por mundo y en secuencia: nivel 1 → nivel 2 →
nivel 3. Una meta solo se juzga si las anteriores se cumplieron, así que el error de tipo I global queda en el nivel de
cada prueba sin otra corrección. Las pruebas T2–T12 y los subgrupos son exploratorios. Si se quisiera afirmar una
diferencia en ellas, se corrige con Holm.

**Elección de la ★ realista.** Es la calculadora sin alarmas de noche con más TIR entre las que cumplen los niveles 1 y
2. Si ninguna cumple, es la de menos tiempo bajo 70. Se elige en los mismos días en que se compara, lo que favorece a
la calculadora: es el lado prudente del sesgo.

**Reponderación a Chile.** Es una postestratificación: $\bar m^\text{CL} = \text{0,83}\,\bar m_\text{adultos} +
\text{0,17}\,\bar m_{<20}$. No cambia ninguna simulación.

## G. Replay con datos reales (R1)

Para cada persona y cada día de prueba se ajusta con los 14 días anteriores y se predice el día (`mpc/replay_real.py`).

- **Deichmann**: $p_1$, $p_3$, $G_b$ y una absorción común a la ventana ($f$, $\tau_m$), con `fit_days`.
- **UVA/Padova y mGIPsim**: se parte de la persona virtual adulta con la basal diaria más parecida y se ajustan 4
  escalas comunes a la ventana: sensibilidad a la insulina $s_\text{ins} \in [\text{0,03}; 5]$, glucosa de reposo $G_b$
  (la producción de glucosa se fija para que la basal real la mantenga), velocidad de absorción $s_\text{vel} \in [\text{0,1};
  5]$ y cantidad efectiva de las comidas $s_\text{cho} \in [\text{0,1}; 3]$. En UVA/Padova, $I_b$ es la insulina de la basal
  real. Se usa el mismo optimizador (`least_squares`, `trf`) con 3 partidas.
- **UVA/Padova solo en días sin ejercicio** y sin sesión en los dos días anteriores, porque no tiene ejercicio.
- **Replay**: el día completo desde el equilibrio con la primera lectura, sin volver a mirar el CGM. **Pronóstico**:
  desde una lectura cada 30 min, corrigiendo solo el nivel. **Divergencia**: un día en que algún modelo pasa de 600
  mg/dL se cuenta aparte y sale de las tablas de todos los modelos, para que la comparación siga pareada.

## H. Población amplia

(`pruebas_finales/POBLACION.md`, `mpc/poblacion.py`). Para la persona $k$, las mismas covariables en los tres mundos:

| Covariable | Adultos | Menores de 20 |
|---|---|---|
| Proporción | 2 de cada 3 | 1 de cada 3 ($k \bmod 3 = 0$) |
| Edad | $\mathcal N(36; 13)$ recortada a 20–75 | uniforme 6–19,9 |
| Peso | IMC × talla², IMC $\mathcal N(\text{25,0}; \text{5,1})$ en 17–42, talla $\mathcal N(\text{1,65}; \text{0,09})$ m | mediana por edad ± 20 % |
| Carbohidratos del día | mediana 210 g ± 25 % (90–350) | $\text{0,10}(1000 + 100\cdot\text{edad})$ g ± 20 % |
| Dosis diaria buscada | 0,65 U/kg ± 25 % (0,3–1,2) | 0,9 U/kg (0,5–1,5) |

La fisiología se sortea alrededor de las personas publicadas de cada simulador. En la cohorte se sortean $p_1$ y $p_3$
± 40 % y $G_b$ ± 12 mg/dL. En UVA/Padova, la utilización, la producción y la absorción. En mGIPsim, la sensibilidad,
la producción y las velocidades de la insulina y de la comida. Se rechazan las personas cuya basal de equilibrio da una
dosis diaria fuera del rango de su edad. En total hay 22 % de menores de 20, contra ≈ 17 % en Chile. Las semillas de
evaluación parten en 20 000 000 y las de ajuste en 40 000 000.

## I. Pruebas de la batería final

| Id | Prueba | Mundos |
|---|---|---|
| T1 | MPC final contra todas las calculadoras, con y sin alarmas de noche | los 3 |
| T2 | Rescate fijo (`MPC final`) contra cantidad elegida (`MPC mejor`) | los 3 |
| T3 | Tope de 0,1 rescates nocturnos | los 3 |
| T4 | Anuncio del ejercicio: 6:00, 180, 90 o 45 min antes, o sin anunciar | cohorte, mGIPsim |
| T5 | Anunciar solo hora y tipo | cohorte, mGIPsim |
| T6 | La sesión no ocurre o se atrasa | cohorte, mGIPsim |
| T7 | Límite por decisión de 6 y 8 % (20 % de las personas) | los 3 |
| T8 | Comidas corridas u omitidas | cohorte, UVA/Padova |
| T9 | Sensor peor (más retardo y ruido) | cohorte |
| T11 | Cuatro candidatos de `MPC noche` | los 3 |
| T12 | Personalización: rescates, colaciones, 4 comidas, dormir 23:30 (20 % de las personas) | los 3 |

: **Tabla A1.** La batería de las pruebas finales (`pruebas_finales/PLAN.md`, secc. 4). T10 quedó dentro de T1.

</div>
