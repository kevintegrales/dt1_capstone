# Plan de mejoras del MPC: ganarle a las calculadoras siendo práctico

Este documento propone mejoras para implementar más adelante, cada una con un experimento que muestre si tuvo
efecto. Parte de los resultados de la validación «como en la práctica»
([`mpc_explicado.md`](../../docs/mpc_explicado.md), secc. 10; [`resultados_mpc_practica.md`](../experimentos_intermedios/resultados_mpc_practica.md) y
[`..._uva.md`](../experimentos_intermedios/resultados_mpc_practica_uva.md)). Las cifras de diagnóstico de la secc. 2 salen de esas mismas
corridas.

---

## 0. En una página

**El problema.** En la validación práctica, el MPC le gana a las calculadoras en tiempo en rango (TIR) y en
hipoglicemia. Pero, para hacerlo, pide casi el doble de acciones al día:

- 5,7 a 6,1 inyecciones al día, contra 3,4 a 3,7 de las calculadoras;
- 118 a 157 g de carbohidratos extra al día, contra 43 a 64 g;
- de 8 a 10 tomas de carbohidratos al día, contra 3 a 4.

El MPC «compra» TIR con insulina y luego la protege con comida.

**Por qué pasa** (secc. 2):

1. Su objetivo no le pone costo a los carbohidratos ni a las inyecciones.
2. El gemelo exagera el riesgo de hipoglicemia, así que el MPC se protege de más.
3. Cuando ninguna acción se certifica, la de respaldo agrega comida aunque la glucosa esté alta.
4. Sus alarmas se disparan por el pronóstico del gemelo: solo 1 de cada 10 rescates es seguido de una glucosa real bajo 70.

**La meta.** Un MPC que, con personas nuevas y días nunca vistos:

- dé **al menos 2 puntos más de TIR** que la calculadora titulada;
- **no tenga más tiempo bajo 70**;
- use **a lo más 4 inyecciones** al día;
- use **no más de 1,25 veces los carbohidratos extra** de la calculadora titulada.

**Las mejoras**, en el orden sugerido (detalle en la secc. 4):

| # | Mejora | Qué arregla | Efecto esperado (personas Deichmann, contra el MPC actual con límite de 4 %) | Esfuerzo |
|---|---|---|---|---|
| 1 | Respaldo sensato cuando nada se certifica | Colaciones con glucosa alta | −10 a −20 g/día de carbohidratos | bajo |
| 2 | Alarmas que exijan una baja real | Rescates innecesarios | −15 a −45 g/día; bajo 70: +0,1 a +0,3 puntos | bajo |
| 3 | Precio de los carbohidratos y de las inyecciones en el objetivo | «Insulina y después comida» | −40 a −70 g/día; −1 a −1,5 correcciones/día; TIR −1 a −3 | medio |
| 4 | Correcciones junto con la comida y umbral más alto | Inyecciones de corrección | 5,7 → 4,0–4,5 inyecciones/día; TIR −0,5 a −2 | bajo |
| 5 | Calibrar el pesimismo del gemelo | Límite nominal ≠ hipoglicemia real | TIR +3 a +5; bajo 70 a 1–1,5 % | medio |
| 6 | Presupuesto diario con planificación del día | Garantizar topes sin agotarlos temprano | Topes garantizados; TIR −0,5 a −1,5 frente a no tener topes | medio-alto |
| 7 | Anclar el bolo de comida en la calculadora titulada | Gemelo que se equivoca en la dosis de comida | TIR +0 a +2 | bajo |

**Estimación final** (secc. 6), en personas del modelo de Deichmann:

| Estrategia | TIR | Bajo 70 | Inyecciones/día | Carbohidratos extra |
|---|---|---|---|---|
| Calculadora titulada (hoy) | 70,4 % | 3,1 % | 3,5 | 64 g/día |
| MPC mejorado (estimación) | 71–74 % | 1,0–1,8 % | 3,8–4,3 | 55–85 g/día |

Es probable que el MPC mejorado gane en TIR y en hipoglicemia y quede cerca en carga. Lo menos seguro es lograr las
cuatro metas a la vez: estimo una probabilidad de 50–60 % en las personas Deichmann y algo más con las personas
UVA/Padova.

---

## 1. Dónde estamos

Promedio de las personas de la validación práctica. «Correcciones» son las inyecciones fuera de las comidas.
«Tomas» son las veces al día que se recomienda comer algo fuera de las comidas (rescates y colaciones). «Acciones» son
las inyecciones más las tomas: lo que la persona tiene que hacer.

**12 personas del modelo de Deichmann** (15 días cada una):

| Estrategia | TIR | Bajo 70 | Inyecciones/día (correcciones) | Carbohidratos extra | Tomas/día | Acciones/día |
|---|---|---|---|---|---|---|
| Reglas 500/1800 | 65,8 % | 2,7 % | 3,7 (0,7) | 54 g | 3,5 | 7,2 |
| Calculadora titulada | 70,4 % | 3,1 % | 3,5 (0,5) | 64 g | 4,2 | 7,7 |
| MPC, límite 4 % | 67,2 % | 0,5 % | 5,7 (2,8) | 118 g | 8,5 | 14,2 |
| MPC, límite 8 % | 73,5 % | 0,8 % | 5,7 (2,7) | 157 g | 10,1 | 15,8 |

**10 adultos UVA/Padova** (10 días cada uno, sin ejercicio):

| Estrategia | TIR | Bajo 70 | Inyecciones/día (correcciones) | Carbohidratos extra | Tomas/día | Acciones/día |
|---|---|---|---|---|---|---|
| Reglas 500/1800 | 85,3 % | 1,5 % | 3,5 (0,5) | 42 g | 2,8 | 6,3 |
| Calculadora titulada | 89,8 % | 1,7 % | 3,4 (0,4) | 43 g | 2,9 | 6,3 |
| MPC, límite 4 % | 93,6 % | 0,7 % | 6,1 (3,0) | 154 g | 9,5 | 15,6 |

Los carbohidratos extra de las calculadoras son casi todos rescates por CGM bajo 70 (regla de los 15) y alguna
colación al dormir.

---

## 2. Diagnóstico: por qué el MPC pide tantas acciones

Cifras del MPC con límite de 4 % (entre paréntesis, adultos UVA/Padova cuando difieren).

| Observación | Dato | Qué indica |
|---|---|---|
| **Colaciones en las revisiones** | 6,1 al día (7,1), casi todas de 10 g | Es la mayor fuente de carbohidratos extra (81 g/día; 100 g) |
| Glucosa real al dar la colación | Mediana 142 mg/dL (123); el 33–38 % de los gramos se da con glucosa sobre 180 (3 %) | La mayoría no responde a una baja inminente |
| Glucosa mínima en las 2 h siguientes | Mediana 129 mg/dL (114); baja de 70 en solo 0–1 % de los casos | Casi todas eran innecesarias **en la persona real**; el gemelo las veía necesarias |
| Colaciones hasta 3 h después de una corrección | 44 % (51 %) | Patrón «corregir y después dar de comer» |
| Colaciones de decisiones no certificadas | 19 % de los gramos (2 %) | Cuando nada se certifica, el respaldo elige la acción con menos riesgo previsto, y eso suele ser comer |
| **Correcciones** | 2,8 al día (3,0), con glucosa real mediana de 159 mg/dL (149); mediana de 2–4 U | Corrige casi todo lo que pasa del umbral del escudo (150 mg/dL) |
| Correcciones hasta 2 h antes de una comida | 28–32 % | Podrían ir dentro del bolo de esa comida, sin otra inyección |
| **Rescates por alarma** | 2,1 al día (2,3); 3,6 con límite de 8 % | La alarma del MPC se dispara si **el pronóstico** baja de 70 en 30 min |
| Rescates seguidos de una glucosa real bajo 70 en 30 min | 9 % (13 %); en la calculadora titulada, 32 % | Casi todas las alarmas del MPC son falsas |
| Límite nominal y tiempo bajo 70 real | Límite 4 % → 0,5 % real (0,7 %) | El gemelo exagera el riesgo; el MPC se protege de más |
| Presupuesto de colaciones del escudo | 60 g por **día calendario**, sin contar rescates | Un día evaluado (6:00 a 6:00) cruza la medianoche: en la práctica son hasta 120 g |
| Objetivo | $J$ = tiempo sobre 180; carbohidratos e inyecciones solo como último desempate; los rescates del rollout son gratis | Para el MPC, comer no cuesta nada |

**En una frase.** El gemelo cree que la persona se va a bajar más de lo que en verdad se baja. El MPC, que no
paga nada por recomendar comida, se protege con colaciones y rescates. Y como corrige casi todo lo que pasa de
150 mg/dL, inyecta más y luego necesita más comida.

---

## 3. Meta y cómo se mide

**Criterio de éxito de este plan.** Con las personas de la validación práctica y días **nuevos**, el MPC mejorado
debe cumplir las cuatro condiciones, en promedio y con IC 95 % por bootstrap sobre personas:

| # | Condición | Umbral (personas Deichmann) | Umbral (UVA/Padova) |
|---|---|---|---|
| 1 | TIR mayor que la calculadora titulada | ≥ +2 puntos | ≥ +2 puntos |
| 2 | Tiempo bajo 70 no mayor que el de la titulada | ≤ 3,1 % | ≤ 1,7 % |
| 3 | Inyecciones por día | ≤ 4 (titulada: 3,5) | ≤ 4 (3,4) |
| 4 | Carbohidratos extra | ≤ 1,25 × titulada (≤ 80 g/día) | ≤ 1,25 × (≤ 55 g/día) |

Y, como guía de carga: tomas de carbohidratos a lo más 1 por día más que la titulada, y acciones por día a lo más
1,5 más.

**Métricas nuevas en los reportes** (hoy solo están las de glucosa, insulina y gramos):

- inyecciones y correcciones por día;
- tomas de carbohidratos por día, separando rescates y colaciones;
- acciones por día;
- precisión de la alarma: fracción de alarmas seguidas de una glucosa real bajo 70 en 30 min;
- sensibilidad de la alarma: fracción de los eventos de hipoglicemia reales (≥ 15 min bajo 70) precedidos de una alarma;
- con presupuestos: fracción de días en que el presupuesto se agota antes de las 18:00.

**Días de ajuste y días de prueba.** Los días de la validación actual (semillas 730 000+) ya guiaron este plan:
están «vistos».

- Todo valor que se elija (precios, umbrales, límites) se elige en **días de ajuste**, con semillas nuevas (740 000+).
- La comparación final usa **días de prueba nuevos** (750 000+), una sola vez, al final.

Así se evita el problema que tuvo la frontera de la secc. 10, donde los límites de 8–16 % se eligieron después de
ver los resultados.

---

## 4. Las mejoras

Cada mejora dice: el problema, qué se busca, el cambio, el experimento, qué mostraría que funcionó, la estimación y
los riesgos. Las estimaciones son contra el MPC actual con límite de 4 %, en personas del modelo de Deichmann, salvo
que se diga otra cosa.

### Mejora 1. Respaldo sensato cuando nada se certifica

**Problema.** En 11–19 % de las revisiones ninguna acción cumple la restricción con la cota al 95 %. Entonces el
controlador elige la acción con menos tiempo bajo 70 previsto (`controller.py`), y eso casi siempre es comer. Así
se dan colaciones con glucosa de 250–300 mg/dL. En las personas Deichmann es el 19 % de los gramos de colación.

**Qué se busca.** Que, sin certificación, el MPC haga lo prudente que haría una persona: esperar si no hay una baja
a la vista, y comer solo si la trayectoria nominal baja de 70.

**Cambio.** Si nada se certifica:

- si el CGM está sobre 120 mg/dL y la trayectoria nominal **sin acción** no baja de 70 en las próximas 2 h → esperar, y avisar que la decisión no se pudo certificar;
- si baja → la colación más chica que mantenga la nominal sobre 70;
- nunca comida con CGM sobre 180.

**Experimento.** Comparación pareada contra el MPC actual, en los días de ajuste.

**Qué mostraría que funcionó:**

- las colaciones con glucosa sobre 180 bajan a casi cero;
- los carbohidratos extra bajan;
- el tiempo bajo 70 no sube más de 0,2 puntos.

**Estimación.** −10 a −20 g/día de carbohidratos; TIR entre +0 y +0,5; bajo 70 entre +0 y +0,1. En UVA/Padova, poco
efecto (allí casi todas las decisiones se certifican).

**Riesgo.** Bajo. Es casi una corrección de un caso borde.

### Mejora 2. Alarmas que exijan una baja real

**Problema.** El MPC dispara una alarma si **el pronóstico del gemelo** baja de 70 en 30 min
(`strategies.py`, `wants_alarm`). Como el gemelo es pesimista, solo 9–13 % de sus rescates terminan con una glucosa
real bajo 70. La alarma de la calculadora (CGM bajo 70) acierta 32 %.

**Qué se busca.** Rescatar cuando hay una baja de verdad, sin perder las bajas reales.

**Cambio.** Una alarma por pronóstico exige además que el CGM ya esté cerca, por ejemplo bajo 85 mg/dL. El
pronóstico usaría la mediana de los escenarios del filtro, no la trayectoria del gemelo sola. La regla de los 15 (CGM
bajo 70) no cambia. El tamaño del rescate lo sigue eligiendo el MPC, empezando por 10 g.

**Experimento.** Una grilla del umbral de CGM (sin umbral, 90, 85 y 80 mg/dL) en los días de ajuste.

**Qué mostraría que funcionó:**

- la precisión de la alarma sube;
- la sensibilidad (hipoglicemias reales precedidas de una alarma) no baja más de 5 puntos;
- el tiempo bajo 54 sigue en ~0.

**Estimación.** Rescates −50 a −70 % (−15 a −45 g/día; más con límites altos); bajo 70 +0,1 a +0,3 puntos.

**Riesgo.** Medio. Si el umbral es muy bajo, llega tarde a bajas rápidas, como después del ejercicio. Por eso se mide
la sensibilidad y se revisa por tipo de sesión.

### Mejora 3. Precio de los carbohidratos y de las inyecciones en el objetivo

**Problema.** El MPC minimiza solo el tiempo sobre 180. Los carbohidratos y las inyecciones son el último criterio de
desempate. Los rescates que la política base hará en el rollout son gratis. Por eso le conviene «inyectar y después
dar de comer» (44–51 % de las colaciones llegan hasta 3 h después de una corrección).

**Qué se busca.** Que cada acción tenga que «pagar» lo que le cuesta a la persona: una colación de 10 g debe
evitar suficiente hiperglicemia para valer la pena.

**Cambio.** Objetivo con precios, en minutos equivalentes de hiperglicemia:

$$J'(a) = \underbrace{\tfrac{1}{S}\textstyle\sum_s \int \mathbb{1}\{G_s > 180\}\,dt}_{J(a)} \;+\; \lambda_c\Big(\text{carbs}(a) + \mathbb{E}_s\big[\text{rescates del rollout}\big]\Big) \;+\; \lambda_i\,\mathbb{1}\{a \text{ es una corrección}\}$$

- $\lambda_c$ [min/g]: con $\lambda_c = 2$, una colación de 10 g debe ahorrar al menos 20 min sobre 180.
- $\lambda_i$ [min]: con $\lambda_i = 60$, una corrección debe ahorrar al menos 1 h sobre 180.
- Contar los rescates **futuros** del rollout es clave: así una dosis que obligará a comer después también paga esa comida.

**Experimento.** Grilla $\lambda_c \in \{0, 1, 2, 4\}$ × $\lambda_i \in \{0, 30, 60, 120\}$ en los días de ajuste.
Se dibuja la frontera de tres ejes (TIR contra carbohidratos e inyecciones) y se elige el «codo».

**Qué mostraría que funcionó:**

- el patrón «corregir y después comer» baja a menos de 15 % de las colaciones;
- las colaciones bajan a 2–3 al día;
- la frontera TIR–carbohidratos se mueve hacia menos carbohidratos con igual TIR.

**Estimación.**

- Colaciones de 6 a 2–3 al día: −40 a −70 g/día.
- Correcciones de 2,8 a 1,5–2 al día.
- TIR −1 a −3 puntos si se aplica sola, porque parte del TIR se compraba con comida. La mejora 5 lo recupera.

**Riesgo.** Medio. Con precios altos, el MPC vuelve a ser conservador. Los precios se eligen en la frontera, no a ojo.

### Mejora 4. Correcciones junto con la comida y umbral más alto

**Problema.** El MPC corrige 2,8–3 veces al día, con glucosa real mediana de 150–160 mg/dL. El 28–32 % de esas
correcciones llega hasta 2 h antes de una comida, cuyo bolo ya incluye una corrección. Las calculadoras corrigen
0,4–0,7 veces al día, sobre 200 mg/dL.

**Qué se busca.** Menos inyecciones sin perder control: corregir solo cuando vale la pena una inyección aparte.

**Cambio.**

- **Juntar con la comida.** Si la persona suele comer dentro de las próximas 2 h (horarios aprendidos del historial), la corrección se pospone al bolo de esa comida. El MPC de comidas ya puede dar más que la calculadora.
- **Umbral y espera.** Corregir solo con CGM sobre 180 (hoy 150) y al menos 3 h después del último bolo (hoy 2 h). De noche, solo sobre 250.

**Experimento.** Umbral {150, 180, 200} × juntar con la comida {sí, no}, en los días de ajuste.

**Qué mostraría que funcionó:**

- las inyecciones bajan a ≤ 4,5 al día;
- el TIR no baja más de 1,5 puntos;
- las correcciones aplazadas quedan dentro de bolos de comida, sin más hiperglicemia antes de la comida.

**Estimación.** Inyecciones de 5,7 a 4,0–4,5 al día; TIR −0,5 a −2.

**Riesgo.** Bajo. Con horarios de comida irregulares, juntar sirve menos. Se puede limitar a personas con horarios
estables en el historial.

### Mejora 5. Calibrar el pesimismo del gemelo

**Problema.** El gemelo no conoce lo que protege a la persona (en el mundo de prueba, el glucagón). Por eso un límite
nominal de 4 % da 0,5 % real bajo 70. El MPC deja TIR sobre la mesa y se cubre con comida. En la secc. 10 de
`mpc_explicado.md`, subir el límite a 8–12 % dio +3 a +6 puntos de TIR, pero eligiendo el límite después de ver los
resultados.

**Qué se busca.** Que el límite del MPC corresponda a la hipoglicemia **real** de cada persona, elegido sin mirar los
días de prueba. Así el MPC deja de sobreprotegerse.

**Cambio.** Tres opciones, de más simple a más ambiciosa:

1. **Recalibrar con el historial (sin días extra).** En los 28 días del historial, el filtro y el gemelo pronostican el tiempo bajo 70 de cada ventana de 5 h, y se compara con el observado. Si el gemelo predice $k$ veces más hipoglicemia de la que hubo, el límite efectivo es meta × $k$. Es como la titulación de la calculadora, pero con datos ya disponibles.
2. **Titular el límite** en un período de prueba de 2 semanas con el MPC, como se tituló la calculadora:
   - si el tiempo real bajo 70 es menor que 1 % y el tiempo sobre 180 pasa de 25 %, se sube el límite;
   - si el tiempo bajo 70 pasa de 3 %, se baja.
3. **Contrarregulación en el gemelo.** Agregar al gemelo una respuesta aproximada al glucagón y estimarla del historial (las bajas que se recuperan solas). Ataca la causa, pero es difícil de identificar con datos de CGM: es investigación.

**Experimento.** Las opciones 1 y 2 contra el límite fijo de 4 % y contra el 8 % elegido a posteriori, con la
comparación final en días de prueba nuevos.

**Qué mostraría que funcionó:**

- el tiempo bajo 70 real queda a ±0,5 puntos de la meta elegida (por ejemplo, 1,5 %);
- el TIR supera al de la titulada en ≥ 2 puntos sin haber mirado los días de prueba.

**Estimación.**

- Sola: TIR +3 a +5 sobre el MPC de 4 % y bajo 70 de 1 a 1,5 %; es decir, lo que se vio con 8–12 %.
- Junto con las mejoras 2 y 3: +2 a +4 neto, porque parte de esa ganancia venía de comer más.
- En UVA/Padova, poco efecto: allí el límite nominal ya se parece al real.

**Riesgo.** Medio. Si la persona cambia, por ejemplo con ejercicio nuevo, la calibración queda vieja: hay que
repetirla cada cierto tiempo, como una titulación.

### Mejora 6. Presupuesto diario con planificación del día

**Lo que preguntaste: ¿basta con un tope diario de inyecciones y de carbohidratos?** Ayuda, pero un tope simple trae
tres problemas:

1. **Es miope.** El MPC no sabe que existe el tope hasta que lo toca. Gasta las correcciones en la mañana y llega a la noche sin margen, que es justo cuando una hiperglicemia dura más.
2. **No puede bloquear rescates.** Si la glucosa está bajo 70, siempre hay que comer, haya presupuesto o no. El tope solo puede aplicarse a lo preventivo: colaciones y correcciones.
3. **Hoy cuenta mal.** El escudo ya tiene topes (8 inyecciones y 60 g de colaciones al día), pero por día calendario. Un día de la persona, de 6:00 a 6:00, toca dos días calendario, y el tope se duplica en la práctica.

**¿Hace falta planificar el día entero?** No con un horizonte de 24 h: las comidas y el ejercicio de la tarde no se
conocen en la mañana, la incertidumbre crece con el horizonte y el cómputo se multiplicaría por 5. Lo que sí sirve es
que **cada decisión sepa cuánto presupuesto queda y cuánto día falta**. Es lo que se hace en otros problemas de
presupuesto, como repartir el gasto en avisos a lo largo de un día.

**Cambio.**

1. **Día de la persona.** Los topes cuentan desde la hora en que se levanta, no desde la medianoche.
2. **Topes duros en el escudo**, solo para lo preventivo:
   - a lo más $K$ correcciones al día; por ejemplo, $K = 1$, con 3 bolos de comida da 4 inyecciones;
   - a lo más $C$ g de colaciones al día; por ejemplo, $C = 45$;
   - los rescates con CGM bajo 70 siempre se permiten, pero se cuentan.
3. **Precio sombra que depende del día.** El precio de usar una corrección (y un gramo de colación) sube cuando queda poco presupuesto para las horas que faltan, y baja al final del día (lo que no se usa, se pierde):
   $$\lambda_i(t) = \lambda_i^0 \cdot \frac{\text{fracción del día de la persona que queda}}{\text{fracción del presupuesto que queda}}$$
   (y lo mismo con $\lambda_c$), dentro del objetivo de la mejora 3.
4. **Rollout consciente del presupuesto.** Dentro del horizonte, la política base tampoco puede corregir ni dar colaciones si no queda presupuesto. Así el MPC sabe que, si gasta ahora, después no podrá corregir.
5. **Ajuste entre días.** Si la persona agota el presupuesto antes de las 18:00 en más de 1 de cada 5 días, $\lambda^0$ sube un poco al día siguiente; si casi nunca lo usa, baja. Funciona como un termostato.

**Experimento.** Con los mismos topes ($K \in \{1, 2\}$, $C \in \{30, 45, 60\}$), comparar:

- (a) el tope simple en el escudo;
- (b) el tope con precio sombra y rollout consciente.

**Qué mostraría que funcionó:**

- (b) da más TIR que (a) con los mismos topes;
- en (b) son menos los días en que el presupuesto se agota antes de las 18:00;
- el tiempo sobre 180 en la noche no es mayor.

**Estimación.** Con $K = 1$ y $C = 45$:

- inyecciones ≤ 4 al día garantizadas, y colaciones ≤ 45 g más los rescates necesarios;
- el tope simple cuesta −1 a −3 puntos de TIR frente a no tener topes; con precio sombra, −0,5 a −1,5.

**Riesgo.** Medio-alto, por la cantidad de piezas. Conviene implementarla después de las mejoras 3 y 4, que ya bajan
la carga y dejan menos que racionar.

### Mejora 7. Anclar el bolo de comida en la calculadora titulada

**Problema.** La política base del MPC y su búsqueda de dosis en las comidas usan una calculadora calibrada en el
gemelo ajustado. Esa calculadora puede ser muy distinta de la que la persona ya tiene titulada. Por ejemplo, en
«niño 1 · A», 19 g/U en el gemelo contra 6,3 g/U en la titulada. En la práctica, la titulada ya está probada en la
persona.

**Qué se busca.** Partir de lo que ya funciona y que el MPC lo ajuste, en vez de reemplazarlo.

**Cambio.**

- La política base del rollout usa la calculadora titulada de la persona.
- En las comidas, la búsqueda de dosis se centra en el bolo de la titulada (por ejemplo, entre 0,5 y 1,5 veces esa dosis).

**Experimento.** Comparación pareada contra la calculadora calibrada en el gemelo, en los días de ajuste.

**Qué mostraría que funcionó.** Más TIR, o el mismo con menos dispersión entre personas, sin más tiempo bajo 70.

**Estimación.** TIR +0 a +2. Además, recomendaciones más parecidas a las que la persona conoce, lo que ayuda a la
adherencia (no se mide en la simulación).

**Riesgo.** Bajo. En la práctica real exige que la persona tenga su calculadora titulada registrada.

---

## 5. Cómo se harán los experimentos

| Etapa | Qué | Personas y días | Tiempo aprox. (4 núcleos) |
|---|---|---|---|
| Selección | Cada mejora y sus parámetros, contra el MPC de la etapa anterior | 6 personas Deichmann (1 por paciente base) × 5 días (1 por tipo de sesión) + 5 adultos UVA/Padova × 5 días, en **días de ajuste** | 15–25 min por variante |
| Combinación | Las mejoras que funcionaron, juntas; ablación (quitar una a la vez) | 12 personas × 5 días + 10 adultos × 5 días, días de ajuste | ~1 h |
| Prueba final | MPC mejorado contra reglas 500/1800, calculadora titulada y MPC actual | 12 personas × 15 días + 10 adultos × 10 días, **días de prueba nuevos** | ~2 h |

- **Pareado.** Todas las estrategias viven los mismos días; las diferencias se reportan por persona, con IC 95 % por bootstrap sobre personas.
- **La carga también es resultado.** Cada tabla de resultados incluye inyecciones, tomas, gramos y acciones por día, no solo TIR.
- **Lo que hay que agregar al código** antes de empezar:
  - las métricas nuevas de la secc. 3 en `archivo/scripts/mpc_validacion_practica.py`;
  - un parámetro `--semillas ajuste|prueba`;
  - una opción para correr solo un subconjunto de estrategias (hoy corre todas: 16 o 17).
- **Archivos que tocarían las mejoras:**
  - `mpc/controller.py`: objetivo, precios y respaldo;
  - `mpc/config.py`: precios, umbrales y topes;
  - `mpc/strategies.py`: alarmas;
  - `mpc/shield.py` y `mpc/record.py`: topes y día de la persona;
  - `mpc/rollout.py`: rescates con costo y política base con presupuesto;
  - `mpc/practice.py`: recalibración del límite y período de prueba.
- **Pruebas automáticas nuevas:**
  - el respaldo no da comida con CGM sobre 180;
  - la alarma no se dispara con CGM de 120 aunque el pronóstico baje;
  - con $\lambda_c > 0$, una colación que no reduce el tiempo sobre 180 no se elige;
  - el tope cuenta desde la hora de levantarse;
  - un rescate con CGM bajo 70 nunca se bloquea.

---

## 6. Orden sugerido y estimación final

**Orden:**

1. **Mejora 1** (respaldo) y **mejora 2** (alarmas): baratas y casi sin riesgo; bajan los carbohidratos más evidentes.
2. **Mejora 3** (precios): ataca la causa de fondo de la comida extra.
3. **Mejora 4** (correcciones): baja las inyecciones.
4. **Mejora 5** (calibrar el pesimismo): recupera el TIR que las mejoras 3 y 4 cuestan.
5. **Mejora 6** (presupuesto con planificación del día): garantiza los topes; se ajusta al final porque depende de cuánto quede por racionar.
6. **Mejora 7** (anclar en la titulada): opcional; se puede probar en paralelo.

**Estimación del resultado final** (días de prueba nuevos; los rangos reflejan la incertidumbre de cada mejora y de
cómo se combinan):

| | TIR | Bajo 70 | Inyecciones/día | Carbohidratos extra | Tomas/día |
|---|---|---|---|---|---|
| *Personas Deichmann:* calculadora titulada (hoy) | 70,4 % | 3,1 % | 3,5 | 64 g | 4,2 |
| MPC actual, límite 4 % | 67,2 % | 0,5 % | 5,7 | 118 g | 8,5 |
| **MPC mejorado (estimación)** | **71–74 %** | **1,0–1,8 %** | **3,8–4,3** | **55–85 g** | **3–5** |
| *UVA/Padova:* calculadora titulada (hoy) | 89,8 % | 1,7 % | 3,4 | 43 g | 2,9 |
| MPC actual, límite 4 % | 93,6 % | 0,7 % | 6,1 | 154 g | 9,5 |
| **MPC mejorado (estimación)** | **91–93 %** | **0,7–1,3 %** | **3,8–4,3** | **40–70 g** | **2,5–4** |

**Qué tan seguro es:**

- **Muy probable:** que el MPC mejorado siga con menos hipoglicemia que las calculadoras y que baje mucho los carbohidratos extra (las mejoras 1 a 3 atacan causas medidas).
- **Probable:** que gane en TIR a la calculadora titulada por 1–3 puntos en personas Deichmann y por 1–3 en UVA/Padova. En UVA/Padova parte de la ventaja actual viene de comer más, así que se reduce.
- **Incierto:** cumplir las cuatro metas a la vez, en especial ≤ 4 inyecciones con ≥ +2 de TIR. Estimo 50–60 % en personas Deichmann y 60–70 % en UVA/Padova. Si no se logra, lo que quedará es una frontera clara para decidir con el médico: cuánto TIR se gana por cada inyección o cada 10 g de comida extra.

**Lo que este plan no resuelve** (sigue en [`mpc_explicado.md`](../../docs/mpc_explicado.md), secc. 12):

- la validación con el Paciente 1 y datos reales;
- el ejercicio intenso en un modelo distinto del de Deichmann;
- los supuestos de adherencia: la persona sigue cada recomendación.

Si cada acción tiene un costo para la persona, también conviene medir qué pasa cuando la persona **no** sigue algunas
recomendaciones (por ejemplo, ignora 1 de cada 4 colaciones). Un MPC que depende menos de la comida debería ser más
robusto a eso.
