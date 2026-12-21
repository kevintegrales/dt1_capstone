# ¿Sirve anunciar el ejercicio antes de la sesión?

<style>body { font-size: 10pt; line-height: 1.42; } h2 { margin-top: 13pt; } table { font-size: 8.6pt; } img { width: 100%; } .k { background: #f4eefb; padding: 5pt 9pt; border-left: 3px solid #7a4fb5; }</style>

Capstone IMT2116 · asistente de dosificación de insulina en DT1 · noviembre de 2026. Todos los resultados son
**simulados**.

<div class="k">

**Respuesta corta: sí, y mucho, pero solo si el anuncio llega antes del bolo de la comida previa.** Con la sesión
anunciada desde el inicio del día, el MPC deja la glucosa bajo 70 mg/dL un **2,4 %** del tiempo en la ventana del
ejercicio. Si se entera 45 minutos antes, o no se entera, ese tiempo sube a **11–12 %**: casi cinco veces más. Los
rescates en esa ventana pasan de 0,5 a 1,2–1,3 por sesión. Pasa en los 6 pacientes y en los 4 tipos de sesión. Avisar
recién 45 minutos antes ya no sirve: da casi lo mismo que no avisar.

</div>

## La pregunta y cómo se probó

En todos los experimentos anteriores, el asistente conocía la sesión de ejercicio desde las 6:00. Según el doctor, la
gente no suele planificar el ejercicio con tanta anticipación. Por eso se probó cuánto pierde el asistente si se
entera más tarde. Hay tres casos:

* **Al inicio del día**: la sesión está planificada desde la mañana, como hasta ahora.
* **45 min antes**: justo a tiempo para el evento «antes del ejercicio» (colación según la glucosa), pero **después**
  del bolo de la comida previa. En el mundo de prueba, las sesiones empiezan entre 60 y 120 min después de una comida.
* **Sin anunciar**: el asistente solo ve la actividad que mide el reloj mientras ocurre. No hay colación antes del
  ejercicio y el bolo no se reduce.

Se simularon el **MPC final** y la **calculadora inteligente** en el mundo de Deichmann (6 pacientes, con los efectos
ocultos del mundo de prueba). Se usaron días de evaluación y solo días con ejercicio: 5 días por paciente y por tipo
de sesión (aeróbico suave, aeróbico intenso, intervalos y fuerza). Eso da **120 días por variante y 720 simulaciones
en total**.

Las tres variantes viven exactamente los mismos días: mismas comidas, misma sesión real (que difiere de la planificada
en duración e intensidad) y mismo ruido del sensor. Lo único que cambia es cuándo se entera el asistente. La
**ventana del ejercicio** va desde que empieza la sesión hasta 4 horas después de que termina.

Las diferencias son pareadas (mismo día, dos variantes). Su intervalo de confianza de 95 % se obtiene remuestreando
pacientes completos.

## Resultados

| Estrategia · la sesión se anuncia | Bajo 70 en la ventana | Bajo 54 en la ventana | Rescates en la ventana | Bajo 70 del día | Rescates/día | Insulina en bolos | TIR del día |
|---|---|---|---|---|---|---|---|
| MPC final · al inicio del día | **2,4 %** | 0,12 % | **0,52** | **1,5 %** | 1,6 | 15,4 U | 69,0 % |
| MPC final · 45 min antes | 12,1 % | 3,03 % | 1,33 | 3,4 % | 2,5 | 19,4 U | 69,7 % |
| MPC final · sin anunciar | 11,3 % | 2,96 % | 1,24 | 3,3 % | 2,5 | 19,3 U | 69,9 % |
| Calculadora inteligente · al inicio del día | 10,3 % | 2,46 % | 1,04 | 4,1 % | 2,4 | 16,5 U | 69,8 % |
| Calculadora inteligente · 45 min antes | 12,4 % | 2,80 % | 1,20 | 4,5 % | 2,6 | 17,3 U | 70,1 % |
| Calculadora inteligente · sin anunciar | 12,6 % | 2,87 % | 1,23 | 4,5 % | 2,6 | 17,4 U | 70,1 % |

Diferencia contra anunciar al inicio del día, con su intervalo de 95 %:

| | Δ bajo 70 en la ventana | Δ rescates en la ventana | Δ bajo 70 del día | Δ TIR del día |
|---|---|---|---|---|
| MPC · 45 min antes | +9,7 [+6,5; +13,1] | +0,8 [+0,7; +1,0] | +1,9 [+1,4; +2,6] | +0,7 [−0,1; +1,5] |
| MPC · sin anunciar | +8,9 [+6,0; +12,1] | +0,7 [+0,6; +0,8] | +1,9 [+1,3; +2,5] | +0,9 [+0,4; +1,4] |
| Calculadora · 45 min antes | +2,1 [+1,1; +3,0] | +0,2 [+0,1; +0,2] | +0,4 [+0,2; +0,6] | +0,2 [+0,0; +0,4] |
| Calculadora · sin anunciar | +2,3 [+0,8; +3,5] | +0,2 [+0,2; +0,2] | +0,5 [+0,1; +0,8] | +0,2 [−0,1; +0,5] |

![Tiempo bajo 70 mg/dL en la ventana del ejercicio, por tipo de sesión y momento del anuncio](../figuras/ejercicio_anuncio.png)

**Qué se ve:**

1. **Para el MPC, el anuncio temprano es lo que hace la diferencia.** Sin él, el tiempo bajo 70 en la ventana se
   multiplica por cerca de 5, y el tiempo bajo 54 pasa de 0,1 % a 3 %. El efecto aparece en los 6 pacientes (entre +4
   y +16 puntos) y en los 4 tipos de sesión. Es mayor en las sesiones aeróbicas (de 3 % a 15–21 %) que en intervalos
   y fuerza (de 2 % a 5–7 %).
2. **El mecanismo es el bolo de la comida previa.** Con la sesión anunciada, el MPC pone cerca de 4 U menos de
   insulina al día, casi todo en la comida anterior a la sesión. Así llega al ejercicio con menos insulina activa. Si
   se entera 45 minutos antes, el bolo ya se puso y lo único que puede hacer es dar carbohidratos (19 g más al día
   entre colación y rescates). Eso no alcanza a compensar.
3. **Avisar 45 minutos antes no mejora nada respecto de no avisar** (12,1 % contra 11,3 %, con intervalos que se
   solapan). La colación antes del ejercicio llega tarde para el exceso de insulina.
4. **Sin anuncio, el MPC pierde su ventaja sobre la calculadora en el ejercicio.** El MPC sin anunciar (11,3 %) queda
   como la calculadora con anuncio (10,3 %). En cambio, el MPC con anuncio (2,4 %) es claramente mejor que cualquier
   variante de la calculadora.
5. **La calculadora depende menos del anuncio**, porque su regla (Riddell) solo reduce el bolo en el aeróbico de
   menos de 80 % de VO₂máx. Ahí el anuncio temprano baja su tiempo bajo 70 de 15 % a 7 %. En aeróbico intenso,
   intervalos y fuerza, la regla no reduce el bolo y el anuncio no cambia nada. Por eso la calculadora queda alta en
   aeróbico intenso (19 %) y en fuerza (11 %).
6. **El TIR del día casi no cambia** (+1 punto sin anuncio). La insulina extra baja algo la hiperglucemia, pero lo
   paga con bajas: más tiempo bajo 70, más tiempo bajo 54 y un rescate más al día.

## Qué significa para el asistente

* **Hay que pedir el ejercicio a tiempo: a más tardar al registrar la comida anterior a la sesión.** Con eso, el MPC
  conserva la ventaja que tiene con el ejercicio planificado desde la mañana. Pedirlo 45 minutos antes no basta.
* **Si la persona no anuncia el ejercicio, el asistente debe saber que está en desventaja.** Sin anuncio, el MPC no
  es más seguro que la calculadora durante el ejercicio. Una opción es preguntar «¿vas a hacer ejercicio en las
  próximas 2–3 horas?» al registrar cada comida.

## Límites

* Son simulaciones en 6 pacientes del mundo de Deichmann, con 5 días por paciente y por tipo de sesión. Los
  intervalos remuestrean pacientes, así que con 6 pacientes son aproximados. Aun así, la dirección es la misma en
  todos.
* En el mundo de prueba la sesión siempre empieza entre 1 y 2 horas después de una comida. Si el ejercicio ocurre
  lejos de las comidas, el anuncio debería importar menos.
* La sesión anunciada **siempre ocurre**, aunque con otra duración e intensidad. Falta probar qué pasa si se anuncia
  y después no se hace: el bolo reducido dejaría la glucosa alta.
* No se probó el anuncio al comer («2 horas antes»). Se espera que dé lo mismo que el anuncio de la mañana, porque
  llega antes del bolo, pero falta confirmarlo.

**Siguientes pasos:** (1) probar sesiones anunciadas que no ocurren o que cambian mucho; (2) confirmar que basta
anunciar al registrar la comida; (3) consultar con el doctor si es realista pedir ese anuncio.

Datos y código: `scripts/control_mpc/ejercicio_anuncio.py` (simulaciones y tablas completas en
`resultados/ejercicio/resultados_ejercicio_anuncio.md`), `scripts/control_mpc/ejercicio_anuncio_figura.py` (figura).
