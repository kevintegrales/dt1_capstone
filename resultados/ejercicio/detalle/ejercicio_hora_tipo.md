# ¿Basta con anunciar la hora y el tipo del ejercicio?

<style>body { font-size: 10pt; line-height: 1.42; } h2 { margin-top: 13pt; } table { font-size: 8.6pt; } img { width: 100%; } .k { background: #f4eefb; padding: 5pt 9pt; border-left: 3px solid #7a4fb5; }</style>

Capstone IMT2116 · asistente de dosificación de insulina en DT1 · noviembre de 2026. Todos los resultados son
**simulados**. Continúa el documento `ejercicio_anuncio.pdf`.

<div class="k">

**Respuesta corta: sí, basta.** Si la persona dice a las 6:00 solo la hora de la sesión y su tipo, el MPC queda igual
que cuando conoce todo (hora, duración, tipo e intensidad minuto a minuto). En la ventana del ejercicio queda un
**2,2 %** del tiempo bajo 70 mg/dL, contra 2,4 % con todo, y tiene los mismos rescates. Da lo mismo aunque no diga si
el aeróbico es suave o intenso (2,2 %). Lo que el MPC necesita saber es **que habrá ejercicio y cuándo**. Sin ningún
anuncio, ese tiempo sube a 11,3 %.

</div>

## La pregunta y cómo se probó

En el experimento anterior, la persona anunciaba la sesión completa desde la mañana. En la práctica, nadie dice «a
las 17:00, 37 minutos al 85 % de mi VO₂máx». Lo realista es «a las 17:00 voy a trotar» o «a las 17:00 voy al
gimnasio».

Por eso se repitieron los mismos 120 días con ejercicio (6 pacientes del mundo de Deichmann, días de evaluación, 5 por
paciente y por tipo de sesión). La sesión se anuncia siempre a las 6:00, pero con menos información:

| La persona anuncia | Qué supone el asistente de duración e intensidad |
|---|---|
| **Todo** (lo de siempre) | la sesión planificada exacta |
| **Hora y tipo** (aeróbico suave, aeróbico intenso, intervalos o fuerza) | la sesión típica de ese tipo: 55 % VO₂máx y 50 min; 85 % y 37 min; intervalos 90/40 % y 35 min; 35 % y 52 min |
| **Hora y aeróbico/intervalos/fuerza** (sin decir si el aeróbico es suave o intenso) | para el aeróbico, 70 % VO₂máx y 44 min |
| **Nada** (sin anunciar) | no sabe que habrá sesión; solo ve el reloj mientras ocurre |

La sesión típica es el punto medio de los rangos con que el mundo de prueba genera las sesiones. Como el MPC ya no
conoce la duración ni la intensidad, también se probó con **más incertidumbre**: en sus escenarios sortea ambas con
el doble de variación (0,30 en vez de 0,15).

Se compara en los mismos días, contra el anuncio completo. El intervalo de 95 % remuestrea pacientes completos. La
**ventana del ejercicio** va desde que empieza la sesión hasta 4 horas después de que termina.

## Resultados

| Estrategia · se anuncia | Bajo 70 en la ventana | Δ contra «todo» [IC 95 %] | Bajo 54 en la ventana | Rescates en la ventana | Bajo 70 del día | TIR del día |
|---|---|---|---|---|---|---|
| MPC · todo | 2,4 % | — | 0,12 % | 0,52 | 1,5 % | 69,0 % |
| MPC · hora y tipo | **2,2 %** | −0,2 [−0,7; +0,3] | 0,06 % | 0,53 | 1,4 % | 69,0 % |
| MPC · hora y tipo, más incertidumbre | 2,4 % | −0,0 [−0,5; +0,5] | 0,05 % | 0,47 | 1,5 % | 68,5 % |
| MPC · hora y aeróbico/intervalos/fuerza | **2,2 %** | −0,2 [−0,7; +0,2] | 0,10 % | 0,54 | 1,3 % | 68,7 % |
| MPC · hora y aeróbico/intervalos/fuerza, más incertidumbre | 2,0 % | −0,4 [−1,2; +0,5] | 0,05 % | 0,47 | 1,4 % | 68,4 % |
| MPC · nada | 11,3 % | +8,9 [+6,1; +12,1] | 2,96 % | 1,24 | 3,3 % | 69,9 % |
| Calculadora · todo | 10,3 % | — | 2,46 % | 1,04 | 4,1 % | 69,8 % |
| Calculadora · hora y tipo | 10,2 % | −0,1 [−0,4; +0,2] | 2,46 % | 1,02 | 4,0 % | 69,8 % |
| Calculadora · hora y aeróbico/intervalos/fuerza | **7,4 %** | −2,9 [−4,2; −1,9] | 1,09 % | 0,79 | 3,5 % | 69,7 % |
| Calculadora · nada | 12,6 % | +2,3 [+0,8; +3,5] | 2,87 % | 1,23 | 4,5 % | 70,1 % |

![Tiempo bajo 70 mg/dL en la ventana del ejercicio según qué se anuncia de la sesión](../figuras/ejercicio_anuncio_info.png)

**Qué se ve:**

1. **Para el MPC, la hora y el tipo bastan.** Con esa información queda igual que con el anuncio completo en todos
   los tipos de sesión (entre 1 % y 4 % del tiempo bajo 70, contra 2–3 % con todo). Las diferencias son de décimas y
   sus intervalos incluyen el cero.
2. **Ni siquiera necesita saber si el aeróbico es suave o intenso.** Suponer 70 % VO₂máx, cuando la sesión real es de
   55 % o de 85 %, no cambia el resultado. El MPC usa el anuncio sobre todo para **bajar el bolo de la comida previa**,
   y para eso basta saber que habrá ejercicio y cuándo. Durante la sesión, el reloj le entrega la intensidad real y
   el MPC corrige con ella.
3. **Más incertidumbre no cambia la seguridad.** El tiempo bajo 70 queda igual y el MPC da algo menos de rescates (0,47
   contra 0,53). A cambio, el MPC es un poco más prudente con la insulina: el TIR baja algo, entre −0,5 y −0,6 puntos
   en el día y entre −1,6 y −1,9 en la ventana.
4. **La calculadora mejora con *menos* información, por un motivo que no es bueno.** Cuando no sabe si el aeróbico es
   intenso, supone 70 % VO₂máx. Con ese valor, su regla (Riddell) reduce el bolo, cosa que no hace en sesiones de 80 %
   o más. En el aeróbico intenso, su tiempo bajo 70 baja de 19 % a 8 %. Esto indica que, en este mundo de prueba,
   **no reducir el bolo antes del aeróbico intenso le hace daño a la calculadora**. La regla supone que el ejercicio
   muy intenso puede subir la glucosa, y el modelo de Deichmann no representa ese efecto en el aeróbico.

## Qué significa para el asistente

* **Basta con preguntar «¿vas a hacer ejercicio hoy? ¿A qué hora y de qué tipo?»** No hace falta pedir la duración ni
  la intensidad. Lo que importa es que la respuesta llegue antes del bolo de la comida previa a la sesión (documento
  anterior).
* Para la calculadora, el resultado del punto 4 vale como pregunta para el doctor: ¿se reduce el bolo antes de un
  aeróbico intenso en la práctica? La respuesta decide si al mundo de prueba le falta el efecto que sube la glucosa,
  o si la regla es demasiado prudente.

## Límites

* La «sesión típica» es justo el punto medio de los rangos con que el mundo de prueba genera las sesiones, y las
  sesiones reales caen cerca de ella: dentro de un mismo tipo, la duración varía unos ±20–30 % y la intensidad unos ±10 puntos de VO₂máx. Es un
  supuesto favorable. Una persona real puede tener sesiones mucho más variables (por ejemplo, 20 minutos un día y 2
  horas otro). En el asistente real, la sesión típica debería salir del historial de cada persona.
* La sesión anunciada **siempre ocurre** y empieza a la hora anunciada. Falta probar qué pasa si la persona la mueve
  o no la hace.
* Son 6 pacientes simulados, con 5 días por paciente y por tipo de sesión.

**Siguientes pasos:** (1) sesiones más variables que la «típica» y sesiones que no ocurren o se mueven de hora; (2)
la sesión típica aprendida del historial de cada persona; (3) llevar al doctor la pregunta sobre reducir el bolo
antes del aeróbico intenso.

Datos y código: `scripts/control_mpc/ejercicio_anuncio.py` (tablas completas en `resultados/ejercicio/resultados_ejercicio_anuncio.md`),
`mpc/closed_loop.py` (`announced_session`, `TYPICAL_SESSION`), `scripts/control_mpc/ejercicio_anuncio_figura.py` (figura).
