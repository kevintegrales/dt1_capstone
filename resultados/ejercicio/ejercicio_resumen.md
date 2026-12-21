# El MPC y el ejercicio: qué anunciar, cuándo y qué pasa si no se cumple

<style>body { font-size: 10pt; line-height: 1.4; } h2 { margin-top: 12pt; } table { font-size: 8.6pt; } img { width: 100%; } .k { background: #f4eefb; padding: 5pt 9pt; border-left: 3px solid #7a4fb5; }</style>

Capstone IMT2116 · asistente de dosificación de insulina en DT1 · noviembre de 2026. Todos los resultados son
**simulados**. Este documento recopila `ejercicio_anuncio.pdf`, `ejercicio_hora_tipo.pdf` y `ejercicio_desvios.pdf`.

<div class="k">

**Lo principal**

1. **Anunciar el ejercicio es lo que hace seguro al MPC.** Con anuncio, el MPC tiene 2,4 % del tiempo bajo 70 mg/dL en
   la ventana del ejercicio. Sin anuncio tiene 11,3 %, y la calculadora inteligente, 10,3 %.
2. **Basta con la hora y el tipo**, siempre que el anuncio llegue **antes del bolo de la comida previa**. Avisar 45 min
   antes da lo mismo que no avisar.
3. **Con anuncio, el MPC funciona bien a cualquier hora del día.** Es mejor que la calculadora en la mañana, la tarde y
   la noche.
4. **Si la persona no cumple, anunciar sigue conviniendo.** Pero una sesión **atrasada** produce bajas, y una sesión
   **que no ocurre** deja la glucosa alta.

</div>

## Cómo se probó

Se simularon el **MPC final** y la **calculadora inteligente** en el mundo de Deichmann: 6 pacientes, con efectos que
el MPC no conoce, como la sensibilidad a la insulina que cambia durante el día. Se usaron días de evaluación y solo
días con ejercicio: **120 días** (5 por paciente y por tipo de sesión: aeróbico suave, aeróbico intenso, intervalos y
fuerza).

Cada sesión empieza 1 a 2 h después de una de las tres comidas, elegida al azar. Todas las variantes viven los mismos
días. La **ventana del ejercicio** va desde que empieza la sesión hasta 4 h después de que termina. En total son
**2520 simulaciones**.

## 1. Qué hay que anunciar y cuándo

![Bajo 70 en la ventana del ejercicio según qué y cuándo se anuncia](figuras/ej_resumen_anuncio.png)

* **Anunciado a las 6:00, el MPC queda en 1–4 % bajo 70 en los cuatro tipos de sesión**, con todo o solo con hora y
  tipo. Ni siquiera necesita saber si el aeróbico es suave o intenso. Sin anuncio sube a 5–19 %. El mayor efecto está
  en el aeróbico.
* **Avisar 45 min antes no sirve**: da lo mismo que no avisar (15–21 % en aeróbico). Las sesiones empiezan 1 a 2 h
  después de comer, así que a esa altura el bolo de la comida ya se puso.
* **Por qué:** con el anuncio, el MPC **baja el bolo de la comida previa**. Pone 3,7 U menos en las 2,5 h antes de la
  sesión (en una muestra de 24 días) y llega al ejercicio con menos insulina activa. Para eso basta saber que habrá ejercicio y cuándo. Durante la
  sesión, el reloj le entrega la intensidad real.
* **Con más incertidumbre** (el MPC sortea la duración y la intensidad con el doble de variación), la seguridad no
  cambia. El TIR baja algo, entre 0,5 y 0,6 puntos en el día.
* **La calculadora depende menos del anuncio**, porque su regla (Riddell) solo reduce el bolo en el aeróbico de menos
  de 80 % de VO₂máx. Hay una paradoja: si no sabe que el aeróbico es intenso, supone 70 % y reduce el bolo, y así
  mejora (de 19 % a 8 %). Esto sugiere que no reducir el bolo antes del aeróbico intenso le hace daño en este mundo de
  prueba. Queda como pregunta para el doctor.

## 2. Mañana, tarde o noche

![MPC contra calculadora según la franja del día en que ocurre la sesión](figuras/ej_resumen_franja.png)

Hay 37 días de mañana, 43 de tarde y 40 de noche.

* **Con anuncio, el MPC se adapta a las tres franjas**: 1–4 % bajo 70, contra 7–16 % de la calculadora con anuncio.
* **La tarde es la franja más difícil para todos.** En el mundo de prueba, la sensibilidad a la insulina es máxima
  cerca de las 18:00, y el MPC no conoce ese efecto. Aun así, con anuncio queda en 4 %, contra 16 % de la calculadora.
* **El ejercicio de noche sin anunciar arruina la noche.** El MPC pasa de 0,6–0,7 a 1,7 despertares por noche, y el
  tiempo bajo 70 nocturno de 1 % a 6 %. Con anuncio, el MPC tiene menos despertares que la calculadora (0,6–0,7 contra
  1,0).

## 3. Cómo funciona: anuncio, rutina y rescate

El MPC **no espera a que cambie la glucosa** para saber de una comida: se entera cuando la persona la registra (foto ≈
gramos). Decide en cinco momentos y no recomienda solo insulina. En cada uno elige la dosis (pasos de 1 U), el
instante del bolo en las comidas (ahora, en 15 o en 30 min) y carbohidratos (0 a 45 g). Todo pasa por un escudo:
bajo 70 ≤ 4 % del tiempo en los escenarios simulados, ≤ 6 bolos y ≤ 2 colaciones al día, y ≤ 1,5 rescates esperados.

**Ejemplo ilustrativo** (números redondos, que siguen lo que muestran las simulaciones): un adulto va a trotar a las
15:00 y almuerza a las 13:00 (≈ 60 g).

| Hora | Momento | MPC con anuncio («a las 15:00, trote», dicho a las 6:00) | MPC sin anuncio |
|---|---|---|---|
| 6:00 | **Anuncio** | Agrega al gemelo un trote típico a las 15:00 | — |
| 13:00 | **Comida** | Simula 5–6 h con el trote: **2 U** | No sabe del trote: **5 U**, el bolo completo |
| 13:30–14:00 | **Revisión** (cada 30 min) | Nada | Nada |
| 14:15 | **Antes del ejercicio** (45 min antes) | Colación solo si la glucosa lo pide | No existe: no sabe que habrá sesión |
| 15:00–15:45 | Trote | El reloj entrega la intensidad real | El reloj la entrega, pero el bolo ya se puso |
| 16:30 | **Rescate** (alarma) | Rara vez: llega con poca insulina activa | Glucosa < 70: **15 g**, a veces dos veces |
| 22:30 | **Hora de dormir** | Colación o corrección final | Ídem, con más riesgo de despertar |

En promedio, en los 120 días: con anuncio hay **0,5 rescates** en la ventana del ejercicio; sin anuncio, **1,2**.

## 4. Si la sesión no se cumple

Los mismos 120 días, pero la sesión real **no ocurre**, **se atrasa** 1–2 h o **se adelanta** 45–75 min, sin que la
persona avise. El MPC solo lo ve por el reloj.

![Bajo 70 y sobre 180 en la ventana según el desvío y el anuncio](figuras/ejercicio_desvios.png)

* **En todos los desvíos, anunciar sigue siendo mejor que no anunciar** en bajas y rescates. Las diferencias son
  significativas: el IC 95 % no incluye el cero.
* **No ocurre:** casi no hay bajas (0,1 %), pero la glucosa pasa **52 % de la ventana sobre 180** (27 % sin anuncio) y
  el TIR del día baja de 70 % a 64 %.
* **Se atrasa:** bajo 70 sube a **7–8 %** y bajo 54 a **~2 %**, aunque sigue mejor que sin anuncio (10,7 %).
* **Se adelanta:** sin problema (1 % bajo 70), con algo más de hiperglucemia.
* Anunciar todo o solo la hora y el tipo da lo mismo en todos los casos.

## 5. Peligros y debilidades con desvíos

* **El atraso es el caso peligroso.** A la hora anunciada no hay ejercicio y la glucosa está alta (el bolo era menor).
  El MPC deja de esperar el ejercicio y **corrige, con unas 1,9 U** (sin anuncio, 0,2 U; muestra de 12 días aeróbicos). Cuando el ejercicio llega,
  encuentra esa insulina activa. Pasa sobre todo en el aeróbico (13 % bajo 70 en la ventana).
* **Una sesión cancelada sin aviso cuesta horas de hiperglucemia.** El MPC corrige, pero la glucosa tarda en bajar.
  No es un riesgo inmediato, pero si se repite empeora el control del día (−6 puntos de TIR).
* **El MPC no distingue «aún no empieza» de «no va a ocurrir».** No tiene cómo saber si la sesión se canceló o se
  movió. Hoy solo lo descubre por el reloj, minuto a minuto.
* **Depende de que el anuncio llegue antes del bolo previo.** Un aviso tardío deja al MPC como si no supiera nada, y
  sin anuncio el MPC no es más seguro que la calculadora durante el ejercicio.
* **Ejercicio de noche sin anuncio:** casi triplica los despertares.

**Qué proponemos:**
* Que la persona pueda decir «ya no voy» o «lo cambio para las 17:00».
* Que, si a la hora anunciada el reloj no ve actividad, el asistente pregunte **«¿vas a hacer el ejercicio?»**.
* Que el MPC sea prudente con las correcciones mientras la sesión anunciada no empieza.

## Límites

* Son 6 pacientes simulados y 120 días por variante (unos 40 por franja). Los intervalos remuestrean pacientes, así
  que son aproximados.
* La «sesión típica» que supone el MPC es el punto medio de los rangos del mundo de prueba, y las sesiones reales caen
  cerca. Es un supuesto favorable; en la práctica, la sesión típica debería salir del historial de cada persona.
* Las sesiones siempre empiezan 1–2 h después de una comida. Los desvíos son simples (no ocurre, o se mueve completa)
  y la persona nunca avisa el cambio: es el peor caso.

Código: `scripts/control_mpc/ejercicio_anuncio.py`, `scripts/control_mpc/ejercicio_desvios.py`, `scripts/control_mpc/ejercicio_resumen_figuras.py`.
Tablas completas: `resultados/ejercicio/resultados_ejercicio_anuncio.md` y `resultados/ejercicio/resultados_ejercicio_desvios.md`.
