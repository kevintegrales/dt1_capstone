---
title: "Del modelo de Deichmann al MPC — resumen de estudio para la Presentación 3"
---

# Del modelo de Deichmann al MPC

**Resumen de estudio para la Presentación 3 (Modelamiento y Resultados Preliminares).**
Asistente digital para la dosificación de insulina · IMT2116 · 2026-2. Lectura estimada: 40 min.

> **Cómo leerlo.** Cada sección parte con un recuadro **«Sí o sí hay que decir»**: son las ideas que no pueden faltar en
> una presentación de 12 minutos. El resto del texto es para entenderlas y para responder preguntas. Todos los números
> salen de los documentos generados por scripts del repositorio (se indica cuál) y **todos son en simulación**.
>
> **Resultados pendientes.** Hay dos corridas en otras ramas que todavía no terminan y que no están en este resumen:
> (1) el MPC con su **ajuste actual** frente a personas **UVA/Padova** (niños, adolescentes y adultos), en la rama
> `claude/mpc-stock-oraculo` (hoy solo hay una prueba con una persona, que no sirve para concluir); y (2) el **filtro
> de Kalman ajustado a cada paciente**, en la rama `claude/wizardly-archimedes-0si619`. Donde corresponda dice
> **[PENDIENTE]**.

## 0. El hilo conductor en una página

La crítica central del profesor al informe fue: *«desarrollan extensamente la propuesta metodológica, pero todavía falta
evidencia del funcionamiento efectivo de sus componentes»*. La P3 tiene que responder con datos. El hilo que pidió es:

| Biología | → Modelo | → Ajustes | → MPC | → Decisiones con datos | → Siguientes pasos |
|---|---|---|---|---|---|
| Glucosa, insulina y ejercicio: por qué es difícil dosificar | Deichmann (2023): 14 EDO, abierto, validado, con ejercicio | Lápiz, sensor, FC → AC, RK4; personalizar (D11) | En cada evento: estimar, simular, elegir con restricción | ε → TBR → prebolo → validación práctica → oráculo → presupuestos de TBR y rescates (R1) | Unificar presupuestos; sensibilidad para dosificar; glucagón en el gemelo; datos del Paciente 1 |

**La historia en seis frases** (si solo recuerdas esto, basta):

1. La glucosa sube con la comida y baja con la insulina, pero **la insulina inyectada llega ~1,5 h más tarde que la
   comida** y **el ejercicio la baja durante y hasta muchas horas después**. Eso es lo que hace difícil dosificar.
2. Elegimos el modelo de **Deichmann et al. (2023)** porque es el único **abierto, validado y con ejercicio**; lo
   reprogramamos y **reproduce el código original con error < 0,1 mg/dL**.
3. Le hicimos **cuatro ajustes** (lápiz, sensor CGM, frecuencia cardíaca → ejercicio, integrador rápido) y aprendimos a
   **personalizarlo**: con un día no alcanza (la sensibilidad queda con ~30 % de error); con datos reales (HUPA-0027) el
   pronóstico a horas **le gana a «la glucosa seguirá igual»** en todos los horizontes.
4. Sobre ese gemelo construimos un **MPC**: en cada evento simula todas las acciones posibles en escenarios inciertos y
   elige la que deja **menos tiempo sobre 180 con la hipoglicemia acotada**. Decide en ~0,1 s.
5. La primera versión era **demasiado prudente** (55 % de TIR contra 72 % de la calculadora). Cada cambio se decidió
   con un experimento: la restricción en tiempo bajo 70, el prebolo, y el **gemelo oráculo**, que mostró que **el límite
   estaba en el controlador, no en el modelo**.
6. El ajuste actual (**R1**) le gana a la calculadora en **+2,5 puntos de TIR** (IC 95 %: +0,5 a +4,7; 300 días) con
   **casi la mitad de su hipoglicemia** (2,7 % contra 4,6 % bajo 70) y **menos rescates**. Lo siguiente: ordenar los
   presupuestos en una sola formulación, darle al gemelo una sensibilidad confiable para dosificar y probar con datos
   del Paciente 1.

---

## 1. La biología mínima

::: decir
**Sí o sí hay que decir**

- En DT1 el páncreas no produce insulina: el paciente se inyecta **basal** (lenta, todo el día) y **bolos** (rápida,
  en comidas y correcciones).
- **El problema de fondo es de tiempos:** la comida eleva la glucosa en ~1 h, pero la insulina rápida actúa con máximo
  a las ~2 h. Por eso hay picos después de comer y bajas horas después.
- **El ejercicio** baja la glucosa durante la sesión y **hasta el día siguiente** (más sensibilidad a la insulina), y
  en alta intensidad puede subirla. Es la variable que más mueve la glucosa del paciente deportista.
- Las metas se miden con el CGM: **TIR** (70–180) ≥ 70 %, **TBR** < 70 ≤ 4 % y < 54 ≤ 1 %, **TAR** > 180 ≤ 25 %.
:::

### 1.1 Glucosa e insulina

- La **glucosa** es el combustible de las células. En la sangre se mide en mg/dL; en una persona sana se mantiene entre
  ~70 y ~140 mg/dL.
- La **insulina** es la hormona que «abre la puerta» de músculos y grasa para que la glucosa entre, y le dice al
  **hígado** que deje de producir glucosa. Sin insulina, la glucosa se acumula en la sangre.
- Entre comidas, el hígado libera glucosa de su reserva (**glucógeno**) para mantener el nivel.
- En la **diabetes tipo 1 (DT1)** el sistema inmune destruye las células que fabrican insulina. El paciente la
  reemplaza con dos tipos:
  - **basal** (glargina, degludec): de acción lenta, una o dos inyecciones al día, imita la insulina «de fondo»;
  - **bolo** (rápida): con cada comida (cubre los carbohidratos) o para **corregir** una glucosa alta.
- El paciente mide con un **CGM** (monitor continuo; p. ej. FreeStyle Libre), un sensor bajo la piel que lee la glucosa
  del **líquido intersticial** cada 5–15 min. Va **~10 min atrasado** respecto de la sangre y tiene ruido.

**Los dos peligros** son asimétricos:

| | Hiperglicemia (> 180) | Hipoglicemia (< 70; grave < 54) |
|---|---|---|
| Cuándo daña | Si es persistente (meses, años) | En minutos u horas |
| Daño | Vasos, riñón, retina, nervios | Confusión, convulsiones, pérdida de conciencia |
| Cómo se corrige | Insulina (tarda ~2 h) | Comer ~15 g de carbohidratos («rescate», actúa en ~15 min) |

Por eso **la hipoglicemia se trata como restricción** (no se negocia) y **la hiperglicemia como objetivo** (se
minimiza). Las metas del consenso internacional (Battelino et al., 2019) son TIR ≥ 70 %, TBR < 70 ≤ 4 %, TBR < 54 ≤ 1 %
y TAR > 180 ≤ 25 %.

### 1.2 Qué pasa al comer y al inyectar

La figura muestra el modelo (paciente estándar) en tres experimentos. Las **líneas verticales** marcan el instante de
la comida (naranja continua) y de la inyección (aqua discontinua).

![Comida, insulina y ambas. Simulación con el modelo de Deichmann (paciente estándar).](figuras/glicemia_eventos.png)

- **(a) Solo comida:** la glucosa sube unos 140 mg/dL en ~1,5 h y vuelve sola, muy lenta (el cuerpo tiene algo de
  «efectividad de la glucosa» propia, el parámetro $p_1$).
- **(b) Solo insulina:** 4 U en ayunas bajan la glucosa ~50 mg/dL, con el **mínimo 3 h después** de inyectar. Una dosis
  que sobra produce hipoglicemia horas después, no al tiro.
- **(c) Comida + insulina:** la insulina recorta el pico (de ~260 a ~215) y devuelve la glucosa al rango. **Inyectar 20
  min antes (prebolo)** recorta más el pico, porque la insulina parte con ventaja. Esto será una de las decisiones del MPC.

**¿Por qué la insulina llega tarde?** La insulina rápida inyectada pasa por **dos depósitos bajo la piel** antes de
llegar a la sangre, y desde la sangre actúa sobre los tejidos con otro retardo. Cada etapa alcanza su máximo más tarde:

![Cinética de la insulina y desfase con la comida.](figuras/cinetica_insulina.png)

En el modelo, la glucosa de la comida entra a la sangre con máximo a los **~45 min**, y la acción de la insulina tiene su
máximo a los **~2,3 h**: un **desfase de ~1,6 h**. Esa es la razón biológica de los picos después de comer y de las
bajas tardías, y la razón de que **decidir mirando solo la glucosa actual sea mala idea**: hay que **proyectar** lo que
viene. Eso es exactamente lo que hace un MPC.

### 1.3 El ejercicio: tres efectos distintos

| Efecto | Cuándo | Mecanismo | Consecuencia |
|---|---|---|---|
| Agudo | Durante la sesión | El músculo consume glucosa **sin necesitar insulina**; el hígado produce más para compensar | La glucosa baja (aeróbico moderado) |
| Tardío | Hasta ~24–48 h | El músculo repone su glucógeno y queda **más sensible a la insulina** | **Hipoglicemia nocturna** tras ejercicio de tarde |
| Alta intensidad / larga | > 80 % VO₂máx, o sesiones de horas | Adrenalina: el hígado libera mucha glucosa; en sesiones largas se **agota el glucógeno** | Sube durante el esfuerzo intenso; cae bruscamente al agotarse |

Esto coincide con lo que vimos en los datos de la P2: las noches después de correr tenían mínimos más bajos (la
figura 11 de la P2), aunque con 14 carreras es una **asociación, no una causa** (crítica del profesor).

![Un día con tres comidas y sus bolos (líneas naranjas; la insulina va con cada comida). Con un trote de 1 h a las 17:00 sin reducir la insulina, la glucosa cae bajo 70 y sigue más baja toda la noche.](figuras/dia_con_ejercicio.png)

**VO₂máx** es el consumo máximo de oxígeno; «60 % VO₂máx» es un trote cómodo, «90 %» casi un sprint. Las guías clínicas
(Riddell et al., 2017) recomiendan **reducir el bolo** antes del ejercicio (25–75 % según intensidad y duración) y
comer carbohidratos si la glucosa está baja. Nuestra calculadora de comparación usa esas reglas.

---

## 2. La matemática mínima

::: decir
**Sí o sí hay que decir**

- El modelo es un sistema de **ecuaciones diferenciales ordinarias** (14 estados): cada ecuación dice cuánto cambia una
  cantidad por minuto. Lo resolvemos con **Runge-Kutta 4** con paso de 1 min, **por lotes** (miles de simulaciones a la vez).
- Se **personaliza** por **mínimos cuadrados** con el CGM, y no todo es identificable con el CGM: por eso solo se ajustan
  $p_1$, $p_3$, $G_b$ y la absorción de las comidas.
:::

**Ecuación diferencial (EDO).** Una regla del tipo $\frac{dx}{dt} = f(x, u, \theta)$: dado el estado $x$ (cuánta
glucosa, cuánta insulina…), las entradas $u$ (comida, dosis, ejercicio) y los parámetros $\theta$ (rasgos del paciente),
dice cuánto cambia $x$ por minuto. **Simular** es avanzar paso a paso desde un estado inicial.

**Modelo compartimental.** Se imagina el cuerpo como «estanques» (compartimentos) que se pasan una sustancia. Cada flecha
es una tasa proporcional al contenido: si el estanque $x_1$ se vacía a tasa $k_1$, entonces $\frac{dx_1}{dt} = -k_1 x_1
+ \text{entrada}$. Es la base de toda la farmacocinética.

**Runge-Kutta 4 (RK4).** Para avanzar un paso de $h = 1$ min, en vez de usar una sola pendiente se evalúan cuatro (al
inicio, dos a la mitad, al final) y se promedian. Error por paso del orden de $h^5$: con paso fijo de 1 min reproduce al
integrador de referencia del artículo con 0,09 mg/dL de diferencia, y es **vectorizable**: miles de pacientes,
escenarios o acciones avanzan con las mismas instrucciones.

**Función de Hill (interruptor suave).** El modelo enciende y apaga los efectos del ejercicio con

$$f(x;\,p,\,n) = \frac{(x/p)^n}{1 + (x/p)^n},$$

que vale ~0 bajo el umbral $p$ y ~1 sobre él. Con $n$ grande es casi un escalón, pero sigue siendo suave (derivable), lo
que permite integrar sin saltos y ajustar parámetros con gradientes.

![](figuras/hill.png){width=55%}

**Mínimos cuadrados.** Para personalizar, se buscan los parámetros $\theta$ que minimizan
$\sum_k \big(G_{\text{modelo}}(t_k;\theta) - G_{\text{CGM}}(t_k)\big)^2$: que la curva simulada pase lo más cerca posible
de las lecturas.

**Identificabilidad.** Un parámetro es identificable si los datos alcanzan para determinarlo. Si dos parámetros se
compensan (una subida grande se explica con **más carbohidratos absorbidos** *o* con **menos sensibilidad a la
insulina**), los datos no los separan.

**Persistencia: la vara mínima para un pronóstico.** Es el pronóstico más tonto posible: **«la glucosa dentro de
$h$ minutos será igual a la de ahora»**, es decir $\hat G(t+h) = G_{\text{CGM}}(t)$. No usa ningún modelo, ni comidas,
ni insulina. Se usa como **línea base**: si un modelo con 14 ecuaciones no le gana a «nada va a cambiar», no está
aportando nada. Ejemplo: son las 13:00 y el CGM marca 140; la persistencia predice 140 para las 13:30, las 14:00 y
las 17:00. Si a las 14:00 la glucosa real es 190, la persistencia se equivocó en 50 mg/dL. A 30 min es difícil de
superar (la glucosa no cambia tanto en media hora), pero **a 2–4 h falla mucho** porque no ve venir la comida ni la
insulina. Por eso, que nuestro gemelo **le gane a la persistencia en todos los horizontes** (secc. 5.2) es la prueba de
que el modelo sí sirve para proyectar. Otras referencias parecidas que aparecen en el repo: la **línea plana** (predecir
para todo el día siguiente el promedio de los últimos 7 días) y la **tendencia de las lecturas** (prolongar en línea
recta la pendiente de los últimos minutos del CGM).

**Métricas de error.** **RMSD** (raíz del error cuadrático medio, en mg/dL: «error típico») y **MARD** (error relativo
medio, en %). Metas del artículo de Deichmann: RMSD < 25 mg/dL y MARD < 10 %.

---

## 3. El modelo de Deichmann: de la biología a las ecuaciones

::: decir
**Sí o sí hay que decir**

- Es una extensión del **modelo mínimo de Bergman/Cobelli** con **14 estados en cinco bloques**: glucosa, acción de la
  insulina, insulina inyectada, memoria del ejercicio y efectos del ejercicio.
- La ecuación central dice que la glucosa en sangre baja por su propio efecto, por la insulina (**amplificada por el
  ejercicio**, $1+Z$) y por el consumo del músculo, y sube por el hígado y por las comidas.
- El ejercicio entra como **counts de acelerómetro**; nosotros lo calculamos desde la **frecuencia cardíaca**.
:::

### 3.1 Los cinco bloques

![El modelo de Deichmann como flujos entre compartimentos. Celeste: insulina; naranjo claro: glucosa; gris: ejercicio.](figuras/esquema_modelo.png)

| Bloque | Estados | Qué representa (biología) |
|---|---|---|
| 1. Glucosa | $Q_1$, $Q_2$ | Glucosa en la sangre ($G = Q_1/V_g$) y en tejidos «lentos»; se intercambian a tasas $p_4$, $p_5$ |
| 2. Acción de la insulina | $X$ | La insulina actúa desde los tejidos, con retardo: $\dot X = -p_2 X + p_3 I$. $p_3/p_2$ es la **sensibilidad a la insulina** |
| 3. Insulina inyectada | $x_1 \to x_2 \to I$ | Dos depósitos bajo la piel y la sangre; $I$ se elimina a tasa $k_4$ |
| 4. Memoria del ejercicio | $Y$, $t_{PA}$, $PA_{int}$, $t_h$ | Intensidad suavizada, duración de la sesión, intensidad acumulada y tiempo en alta intensidad |
| 5. Efectos del ejercicio | $r_{GU}$, $r_{GP}$, $r_{depl}$, $Z$ | Más consumo ($r_{GU}$) y más producción ($r_{GP}$) independientes de la insulina; agotamiento del glucógeno ($r_{depl}$); **más sensibilidad por horas** ($Z$) |

### 3.2 La ecuación central, término a término

$$\frac{dQ_1}{dt} = -\big[p_1 + r_{GU} - (r_{GP} - r_{depl}) + (1+Z)\,X\big]\,Q_1 \;-\; p_4 Q_1 + p_5 Q_2 \;+\; (p_1 + X_b)\,Q_{1b} \;+\; \frac{Ra}{BW}$$

| Término | Significado biológico |
|---|---|
| $-p_1 Q_1$ | **Efectividad de la glucosa**: la glucosa alta se «autocorrige» un poco (captación sin insulina extra, freno al hígado) |
| $-(1+Z)\,X\,Q_1$ | **La insulina** saca glucosa de la sangre; el ejercicio la **amplifica** con $1+Z$ (efecto tardío) |
| $-r_{GU} Q_1$ | El **músculo en ejercicio** consume glucosa sin insulina (efecto agudo) |
| $+(r_{GP} - r_{depl}) Q_1$ | El **hígado** produce más durante el ejercicio, salvo si el glucógeno se agotó |
| $-p_4 Q_1 + p_5 Q_2$ | Intercambio con los tejidos lentos |
| $(p_1 + X_b) Q_{1b}$ | **Producción basal del hígado**: hace que, sin comida ni ejercicio y con la basal, la glucosa se quede en $G_b$ |
| $Ra/BW$ | **Glucosa de la comida** que entra a la sangre (por kg de peso) |

La comida entra con la forma $Ra(t) \propto f\,D\,\frac{t}{\tau_m^2}e^{-t/\tau_m}$: $D$ son los gramos, $f$ la fracción que
se absorbe y $\tau_m$ el tiempo del máximo (~45 min). Estos $f$ y $\tau_m$ son los que se ajustan por comida.

### 3.3 Los efectos del ejercicio en el tiempo

![Los efectos del ejercicio en el modelo. Durante la sesión suben el consumo y la producción; en la sesión de 3 h se agota el glucógeno; el aumento de sensibilidad (Z) dura toda la noche.](figuras/efectos_ejercicio.png)

Las ecuaciones son del tipo $\dot r_{GU} = q_1\,f(Y)\,Y - q_2\,r_{GU}$: crece mientras hay ejercicio ($f(Y) \approx 1$) y
decae cuando termina. $Z$ crece durante la sesión y decae con una escala de horas ($\tau_Z$): por eso **una sesión a las
17:00 deja la glucosa más baja a las 3:00**.

El artículo reproduce estas tendencias (su Fig. 4, que reprodujimos exactamente): más intensidad y duración → más caída;
al 90 % la glucosa sube durante la sesión y después baja; 180 min llevan a hipoglicemia por agotamiento del glucógeno.

![Fig. 4 del artículo reproducida con nuestra implementación.](../../../docs/figuras/fig4_dia_completo.png)

---

## 4. Por qué Deichmann (y no otro)

::: decir
**Sí o sí hay que decir**

- Es el **único modelo abierto y validado que incluye el ejercicio**. UVA/Padova es la referencia (aceptado por la FDA)
  pero es **comercial y cerrado**; simglucose es abierto pero **sin ejercicio**; los modelos solo basados en datos piden
  mucho más de lo que tenemos.
- **Evidencia de que lo usamos bien:** nuestra implementación reproduce el código original con **< 0,1 mg/dL** de diferencia.
- **Evidencia de que el modelo no es el cuello de botella:** con el **gemelo oráculo** (el modelo exacto del paciente), el
  MPC **no** sube su TIR. Cambiar de modelo no habría arreglado nada.
:::

| Opción | Abierto | Ejercicio | Validado con DT1 | Por qué no / por qué sí |
|---|---|---|---|---|
| UVA/Padova (Dalla Man et al., 2014) | No (comercial) | Parcial (versiones recientes) | Sí (FDA) | Cerrado: no podemos personalizarlo ni simular miles de veces |
| simglucose (Xie, 2018) | Sí | **No** | Hereda de UVA/Padova | Sin ejercicio, que es lo que más mueve la glucosa de nuestro paciente. **Lo usamos para validar** (persona de «otro modelo») |
| Modelos solo de datos (redes, regresiones) | — | Si los datos lo traen | — | Necesitan mucho más que ~1 paciente con meses de datos; no extrapolan a acciones nunca vistas |
| **Deichmann et al. (2023)** | **Sí** (BSD-3) | **Sí**: agudo, tardío, alta intensidad, glucógeno | **Sí**: 13 estudios + 5 niños, RMSD < 25 en la mayoría | **Elegido** |

**Evidencia 1: la implementación es fiel.** Antes de modificar nada, ejecutamos el código original de los autores y
comparamos (Fases 0–2 del simulador, [`simulador_explicado.md`](../../../docs/simulador_explicado.md), secc. 3):

| Conjunto | Diferencia máxima con nuestro RK4 |
|---|---|
| 13 estudios de validación | 0,09 mg/dL |
| Fig. 4: 15 días completos | 0,06 mg/dL |
| Replay de 5 niños × 2 días | 0,04 mg/dL (RMSD y MARD iguales a la Tabla 1 del artículo) |

De paso encontramos cosas del código que el artículo no dice (falta un parámetro $\alpha = 0{,}27$; el «paciente
estándar» no es V1). Esto se puede mencionar como muestra de rigor.

**Evidencia 2: el gemelo oráculo** (decisión M29; [`informe_experimentos_mpc.pdf`](../informe_experimentos_mpc.pdf),
secc. 3). Se le dio al MPC, de a poco, el modelo **exacto** del paciente, luego la información exacta del día, y luego se
le quitó toda la incertidumbre:

![](figuras/oraculo.png)

El TIR del MPC casi no cambia (72,1 % → 73,7 %). **Conclusión: el límite estaba en el controlador (lo prudente de la
restricción y del objetivo), no en el modelo de Deichmann.** Es el argumento más fuerte para defender la elección.

**Evidencia 3: validar con otro modelo.** Para no evaluar con el mismo modelo con que se planifica (crítica del
profesor), también probamos el MPC con personas de **UVA/Padova** (simglucose): el gemelo sigue siendo Deichmann,
ajustado solo con el historial de cada persona (secc. 8.4).

---

## 5. Los ajustes a Deichmann y la personalización

::: decir
**Sí o sí hay que decir**

- **Cuatro ajustes** para nuestro caso: (1) **frecuencia cardíaca → ejercicio**, (2) **sensor CGM** (retardo + ruido),
  (3) **lápiz y basal constante**, (4) **RK4 por lotes** (una decisión del MPC en ~0,1–0,5 s; el informe estimaba decenas
  de segundos). **Las ecuaciones no cambiaron**; solo se agregó una perturbación $d(t)$ que usa el filtro de Kalman.
- **Un día no alcanza** para personalizar: la sensibilidad $p_3$ queda con ~30 % de error; con 3 días y un «resorte» en
  las comidas, ~10 %.
- Con datos reales (HUPA-0027, 81 días): predecir un día entero a ciegas tiene un piso de ~35 mg/dL, pero **el
  pronóstico desde la lectura actual (lo que usa el MPC) gana a la persistencia en todos los horizontes** (37 contra 48
  mg/dL a 4 h).
- **Advertencia honesta:** los parámetros que mejor pronostican achican la sensibilidad a la insulina; **para dosificar**
  se usa la del ajuste con comidas libres.
:::

### 5.1 Los cuatro ajustes (Informe, secc. 5.2 y Anexo A)

| Ajuste | Por qué | Cómo | Cómo sabemos que funciona |
|---|---|---|---|
| **1. FC → ejercicio** | El modelo usa counts de acelerómetro (AC); el paciente registra frecuencia cardíaca (Strava) | Cadena de Swain y Leutholtz (1997): FC → % de reserva → %VO₂máx → AC (invirtiendo la recta del artículo) | Ejemplo numérico exacto; la FC de reposo da AC ≈ 304 (no cuenta como ejercicio) |
| **2. Sensor CGM** | El modelo da glucosa en sangre; el CGM mide la intersticial, atrasada y con ruido | Retardo de primer orden ($\tau_s$ = 10 min) + ruido de Breton y Kovatchev (2008) | Media, desviación y correlación del ruido iguales a las teóricas |
| **3. Lápiz y basal** | El artículo usa bomba | Bolo = pulso de 1 min; basal = tasa constante. IOB (insulina activa) con la misma cinética | El bolo integra la dosis exacta; la basal es un equilibrio de 48 h |
| **4. RK4 por lotes** | El MPC necesita miles de simulaciones por decisión | Paso fijo de 1 min, vectorizado, compilado con numba | 0,09 mg/dL del original; 198 acciones × 20 escenarios × 6 h en 0,45 s |

Se agregó también un **residuo anaeróbico** para intervalos y fuerza, que el modelo no cubre (explicado en el **Anexo
A.2**). Además se construyó un **mundo de prueba**: el paciente «real» con que se evalúa tiene efectos que el MPC **no conoce**
(contrarregulación por **glucagón**, sensibilidad que cambia en el día, absorción más rápida con ejercicio, sensor más
ruidoso). Sirve para medir robustez y responde a la crítica de «evaluar con el mismo modelo».

**Limitaciones de los ajustes** (para decirlas si preguntan): la basal constante describe bien la degludec, no los picos
de la glargina; el ruido del sensor es de Dexcom/Guardian, falta calibrarlo para el Libre 2; la alta intensidad y el
ejercicio anaeróbico no están validados con datos reales.

### 5.2 Personalizar: qué se ajusta y qué aprendimos

Se ajustan solo los parámetros que el CGM permite determinar: $p_1$ (efectividad de la glucosa), $p_3$ (sensibilidad a la
insulina), $G_b$ (glucosa basal) y $f$, $\tau_m$ de cada comida. Los del ejercicio quedan **poblacionales** (no hay
suficientes sesiones para estimarlos).

**Hallazgo 1 — un día no alcanza** (responde directamente a la pregunta del profesor *«¿es suficiente un día?»*). Con
días sintéticos de parámetros conocidos y ruido de sensor realista:

![](../../../docs/figuras/identificabilidad.png){width=72%}

| Configuración | Error típico de $p_3$ |
|---|---|
| 1 día, comidas libres (como el artículo) | 30 % |
| 1 día, con «resorte» (tira $f$ hacia 1 y $\tau_m$ hacia 45 min) | 20 % |
| **3 días juntos, con resorte** | **10 %** |

La causa es la identificabilidad: una subida grande se explica con más absorción *o* con menos sensibilidad.

**Hallazgo 2 — qué tan bien predice** (niños del artículo, RMSD del día 2):

| Modo | Qué es | RMSD |
|---|---|---|
| Ajuste del día | Qué tan bien describe un día ya visto | 9,8 mg/dL |
| «Como el artículo» | Día 2 con $p_1$, $p_3$ del día 1, reajustando comidas | 22,2 mg/dL (cumple < 25) |
| Predicción a ciegas | Día 2 completo sin ver su CGM | 67,1 mg/dL |

**Hallazgos 3 y 4 — datos reales (HUPA-0027, 81 días válidos, CC BY 4.0).** Al principio el gemelo describía bien los días
vistos (RMSD 14 mg/dL) pero **perdía al predecir contra una línea plana**. El diagnóstico (probando una hipótesis a la
vez) fue que cada comida se ajustaba libre, y eso no se puede hacer con un día que aún no ocurre. La solución **D11**:
**ajustar igual que se predice** (14 días, una sola absorción común para las comidas y un solo $G_b$).

![Izquierda: predecir el día siguiente a ciegas. Derecha: pronosticar desde la lectura actual, que es lo que usa el MPC.](../../../resultados/gemelo_datos_reales/figuras/plataforma.png)

| Pronóstico desde la lectura actual, RMSD [mg/dL] | 30 min | 60 min | 2 h | 4 h |
|---|---|---|---|---|
| Persistencia («seguirá igual») | 15,2 | 25,2 | 37,6 | 47,8 |
| **Filtro de Kalman del MPC + D11** (días no usados para elegirlo) | **13,4** | **22,9** | **32,6** | **37,4** |
| Ventana 2 (otros 90 días, nunca usados para decidir): persistencia / filtro | 19,3 / **16,7** | 31,2 / **28,5** | 44,8 / **39,5** | 57,4 / **45,5** |

- **Predecir un día entero a ciegas** quedó en 35 mg/dL (antes 53): cerca del piso de los registros (una regresión
  flexible da 34). **No llega a la meta de 25**, y lo decimos: la meta del informe era para el modo «como el artículo».
- **El pronóstico a horas, que es lo que importa para decidir, gana a la persistencia en todos los horizontes y en las dos
  ventanas.**
- **Estabilidad de parámetros** (otra pregunta del profesor): con D11, $G_b$ queda en 121–132 mg/dL entre ventanas
  (antes 95–148).
- **Cuidado:** D11 achica $p_3$ (queda en la cota inferior en el 39 % y 62 % de las ventanas): por **atenuación**, el modelo
  aprende que los gramos anotados explican poco. Sirve para pronosticar, **no para dosificar** (con una insulina «débil»
  el MPC recomendaría dosis mayores). Por eso el gemelo que dosifica usa el $p_3$ del ajuste con comidas libres
  (decisión **M12b**).

---

## 6. El MPC: idea y piezas

::: decir
**Sí o sí hay que decir**

- **MPC = control predictivo basado en modelo**: en cada evento, **simula el futuro** de cada acción posible en el gemelo,
  elige la mejor, se aplica solo esa, y en el evento siguiente se repite con datos nuevos (**horizonte móvil**).
- **Problema:** minimizar el tiempo esperado sobre 180 **sujeto a** que la hipoglicemia quede acotada, certificada con una
  **cota estadística al 95 %**.
- Es **robusto**: no decide para el caso promedio, sino sobre **escenarios** (error al contar carbohidratos, absorción,
  ejercicio real, parámetros).
- Es **seguro y explicable**: un **escudo** de reglas fijas descarta lo peligroso antes de simular, y cada recomendación
  viene con su trayectoria prevista y su riesgo.
- Es **rápido**: mediana 0,1–0,15 s por decisión en un núcleo (lo verificamos; el informe estimaba decenas de segundos).
:::

### 6.1 La idea en una analogía

Un MPC es como un **GPS que recalcula**: en cada esquina mira el mapa (el gemelo), prueba las rutas posibles (acciones),
considera el tráfico incierto (escenarios), elige la mejor que no viole las reglas (restricciones) y, en la siguiente
esquina, vuelve a calcular con la posición real. Nunca se compromete con todo el plan, solo con el siguiente paso.

![El ciclo de una decisión del MPC.](figuras/esquema_mpc.png)

### 6.2 Las piezas

**Eventos y acciones** (cuándo decide y qué puede recomendar):

| Evento | Cuándo | Acciones | Horizonte |
|---|---|---|---|
| Comida | Al anunciarla (gramos estimados por foto) | dosis 0–10 U × carbohidratos extra {0, 10, 15, 20, 30, 45 g} × instante del bolo (ahora, +15, +30 min) | 5 h |
| Revisión | Cada 30 min («esperar» es una acción) | dosis × carbohidratos | 5 h |
| Antes del ejercicio | 45 min antes | dosis × carbohidratos | fin de la sesión + 4 h |
| Alarma | Pronóstico < 70 en 30 min o CGM < 70 | solo carbohidratos | 3 h |
| Hora de dormir | 22:30 | dosis × carbohidratos | hasta las 7:00 |

Hasta **198 acciones** por comida: el espacio es pequeño y discreto, así que se puede **revisar entero** (no hace falta
optimización por gradiente; no hay riesgo de quedar en un óptimo local).

**1. Estimar el estado (filtro de Kalman).** El CGM mide 1 de los 14 estados. Los de insulina y ejercicio se calculan
simulando lo registrado (dependen solo de dosis y sesiones). Los de glucosa se corrigen con un **filtro de Kalman
unscented (UKF)**: se toman 13 «puntos sigma» alrededor del estado estimado, se simulan hasta la siguiente lectura y se
combina la predicción con la medición, confiando más en la que tenga menos incertidumbre. Además estima:

- una **perturbación** $d$ que suma o resta glucosa en $dQ_1/dt$: absorbe lo que el modelo no explica (comidas no
  anotadas, gramos mal contados). Explicación detallada con un ejemplo en el **Anexo A.1**;
- una **sensibilidad relativa** $s$ que multiplica a $p_3$: aprende en línea si el paciente responde más o menos a la
  insulina.

**2. Escudo de seguridad** (reglas fijas, sin modelo; valores a acordar con el médico): no corregir con CGM < 90 o
bajando; corregir solo sobre 150; ≥ 120 min entre correcciones; tope de insulina activa; ≤ 8 inyecciones al día; **el
bolo de una comida nunca se bloquea y los rescates tampoco**.

**3. Escenarios** (lo que puede salir distinto), con **números aleatorios comunes** (todas las acciones ven los mismos
escenarios, para compararlas en igualdad):

| Fuente | Cómo se muestrea |
|---|---|
| Error al estimar los gramos (foto) | factor log-normal, σ = 0,25 |
| Absorción de cada comida | $f$, $\tau_m$ log-normales |
| Ejercicio real | intensidad y duración × $e^{N(0,\,0{,}15)}$ |
| Parámetros del paciente | del intervalo de confianza del ajuste; $p_3 \cdot s$ de la posterior del UKF |
| Estado actual | de la covarianza del UKF |

**4. Rollout** (Bertsekas): después de la acción, las decisiones futuras dentro del horizonte las toma una **política base**
(la calculadora con reglas de Riddell y rescates). Así el MPC «sabe» que podrá rescatar o dar el bolo de la próxima
comida, y no se vuelve sobreconservador. Garantía teórica: en el modelo, nunca es peor que su política base.

### 6.3 La formulación matemática

Versión de la Propuesta (restricción **probabilística**, *chance constraint*):

$$\min_{a \in \mathcal{A}_{\text{seguras}}}\; J(a) = \frac{1}{S}\sum_{s=1}^{S} \int_0^H \mathbb{1}\{G_s(t; a) > 180\}\,dt
\quad\text{s.a.}\quad \overline{P}\big(\text{hipoglicemia} \mid a\big) < \varepsilon,\qquad G_{\text{nom}}(t; a) \ge 54.$$

- $G_s(t;a)$: glucosa simulada en el escenario $s$ con la acción $a$; $J$ es el **tiempo esperado sobre 180**.
- «Hipoglicemia» = un **evento** de ≥ 15 min seguidos bajo 70 (definición del consenso).
- $\overline{P}$ es la **cota superior al 95 % de Clopper–Pearson**: si en $n$ escenarios hubo $k$ con evento, es la
  probabilidad más alta que todavía hace creíble (al 5 %) haber visto tan pocos. Con $k=0$, $\overline P \approx 3/n$:
  por eso **20 escenarios no alcanzan para certificar 5 %** (daría 15 %) y se usan **200** (≈ 1,5 %).
- **En dos etapas:** todas las acciones en 20 escenarios → las 5 mejores en 200 escenarios nuevos → se acepta la mejor que
  certifica. Si ninguna certifica, se prueban rondas crecientes (10, 20, 40 acciones); **si nada certifica, se recomienda
  la acción más segura y se avisa** (responde a la pregunta *«¿qué ocurre cuando ninguna acción satisface las
  restricciones?»*).

Versión que usamos ahora (**M26**: restricción en **tiempo esperado bajo 70**):

$$\overline{\mathbb{E}}\big[\text{TBR}_{<70}\big] \le 4\,\%,\qquad \overline{\mathbb{E}}\big[\text{TBR}_{<54}\big] \le 1\,\%,
\qquad \overline{\mathbb{E}} = \bar x + t_{0{,}95,\,n-1}\,\frac{s}{\sqrt n}.$$

**Por qué el cambio** (responde a la crítica *«¿cómo se relaciona la probabilidad de hipoglicemia con el objetivo de < 4 %
del tiempo bajo 70?»*): **no son lo mismo**. Con ε = 5 % y 200 escenarios se toleran ~4 escenarios con evento en cada
ventana de 5 h, es decir ≈ 0,1 eventos al día, mientras que la meta clínica de 4 % (≈ 58 min/día) admite ~2 eventos de
30 min al día. La restricción en TBR mide **lo mismo que la meta clínica**, y en los datos fue la que dio más TIR (secc. 8).

**La explicación que vería el paciente** (ejemplo real):

> Comida: inyectar 9 U ahora. Con esta acción, la glucosa prevista se mantiene entre 94 y 352 mg/dL en las próximas 5 h
> (80 % de los escenarios); tiempo esperado sobre 180: 181 min. Probabilidad de una hipoglicemia: menor que 2,3 % (cota
> al 95 %).

![Una decisión de comida: sin insulina (gris), lo que daría la calculadora (naranjo) y lo que elige el MPC (azul), con la banda del 80 % de los escenarios.](../../../docs/figuras/mpc_decision.png)

---

## 7. Cómo se valida (y por qué así)

::: decir
**Sí o sí hay que decir**

- Se validan **por separado el simulador y la estrategia**.
- La estrategia se evalúa en un **paciente distinto del gemelo**, en tres niveles cada vez más exigentes: (1) mundo de
  prueba, (2) **«como en la práctica»** (gemelo ajustado solo con 28 días de historial), (3) personas de **otro modelo**
  (UVA/Padova).
- Siempre **contra una línea base fuerte** (la calculadora **calibrada** por paciente, o **titulada** como la ajustaría el
  equipo clínico), con **los mismos días** para todas las estrategias (comparación **pareada**) y días de prueba **nunca
  usados para elegir** parámetros.
:::

| Nivel | Paciente «real» | Gemelo del MPC | Línea base | Para qué |
|---|---|---|---|---|
| 1. Mundo de prueba (6 pacientes: 5 niños + HUPA-0027; 60 días) | Deichmann + glucagón, sensibilidad variable, absorción con ejercicio, sensor ruidoso; parámetros sorteados alrededor del gemelo | El gemelo publicado | Calculadora **calibrada** en el gemelo (su mejor ICR y CF) | Comparar estrategias de forma justa |
| 2. «Como en la práctica» (12 personas fijas; 15 días cada una) | Igual + variabilidad diaria ±12 % y colaciones no anunciadas | **Ajustado solo con 28 días** de historial registrable | Calculadora **titulada** semana a semana; reglas 500/1800 | Medir el costo de equivocarse en el ajuste |
| 3. Otro modelo (10 adultos UVA/Padova; 10 días, sin ejercicio) | **simglucose** (otras ecuaciones) | Deichmann ajustado con el historial | Titulada; reglas 500/1800 | Que el MPC no gane solo porque el paciente se parece a su modelo |

**El criterio de éxito del Informe (5.4)**, por paciente: TBR < 70 ≤ 4 %, TBR < 54 ≤ 1 %, TAR > 180 ≤ 25 %, **y** más TIR
que la calculadora sin más hipoglicemia. Siguiendo al profesor, el objetivo de **mejorar frente a la calculadora** está
explícito (no basta con cumplir umbrales).

**Las calculadoras** usan $\text{bolo} = \frac{CH}{ICR} + \frac{G - 120}{CF} - IOB$ (ICR: gramos que cubre 1 U; CF: cuánto
baja 1 U; IOB: insulina aún activa), con las reducciones por ejercicio de Riddell y rescates de 15 g bajo 70. Una línea base
débil haría ver al MPC mejor de lo que es: por eso **se calibra por paciente** en días distintos de los de evaluación.

---

## 8. Resultados: cada decisión, con su dato

::: decir
**Sí o sí hay que decir**

- **El MPC siempre tuvo mucha menos hipoglicemia** que la calculadora (0 % bajo 54 en todas las versiones del mundo de
  prueba). El problema era el **TIR**: la primera versión era demasiado prudente.
- Cada cambio se probó con un experimento y días nuevos: **ε = 5 % → 40 % → restricción en TBR → prebolo → stock →
  presupuestos (R1)**. La figura de la historia del MPC lo resume.
- El **oráculo** mostró que el límite era el controlador; las **ablaciones** mostraron que **el TIR extra se compra con
  rescates**, y por eso se agregó un **presupuesto de rescates**.
- **Ajuste actual (R1):** +2,5 puntos de TIR [IC +0,5; +4,7] en 300 días, 2,7 % bajo 70 (calculadora 4,6 %), 3,6
  rescates/día (calculadora 5,0). Cumple el criterio en 3/6 pacientes (la calculadora en 0/6).
- **Como en la práctica:** con el límite de 4 % el MPC pierde 3 puntos de TIR frente a la titulada; con **otro modelo
  (UVA/Padova) gana +3,8**. El límite nominal **hay que titularlo** como una dosis.
:::

### 8.1 La historia del MPC en una figura

Cada fila es una versión del MPC contra la calculadora **en los mismos días**. A la izquierda el TIR (y la diferencia
ΔTIR), a la derecha el tiempo bajo 70 (la zona rosada es sobre la meta de 4 %).

![La historia del MPC: cada versión contra la calculadora en los mismos días. Filas 1–4: mundo de prueba, 60 días (mpc_explicado.md, secc. 9). Filas 5–7: experimentos M29–M30, días nuevos (informe_experimentos_mpc.pdf, secc. 5).](figuras/historia_mpc.png)

| # | Versión | Qué cambió y por qué | Resultado (contra la calculadora) |
|---|---|---|---|
| 1 | ε = 5 % | La formulación de la Propuesta | TIR 55,2 % vs 72,5 %; TBR 0,2 % vs 4,4 %. **Demasiado prudente** |
| 2 | ε = 40 % (M24) | Barrido de ε (5, 20, 40 %) | TIR 69,4 %: se acerca, sigue sin hipoglicemia |
| 3 | TBR ≤ 4 % (M26) | Medir lo mismo que la meta clínica | TIR 71,2 % (−1,3), TBR 0,7 %; metas clínicas en 3/6 pacientes (calculadora 1/6) |
| 4 | + prebolo 20 min (M25) | Anunciar la comida antes | **Sube 3–4 puntos a todas las estrategias**: 74,2 % vs 76,1 % |
| 5 | + stock (M29) | ≤ 8 inyecciones/día y ≤ 4 ingestas extra | Empate en TIR (+0,3), TBR 0,6 % vs 4,6 % |
| 6 | **R1** (M29–M30) | Presupuesto diario de TBR (3 %) + presupuesto de rescates (≤ 3/día) + regla de los 15 inteligente + alarma menos sensible | **+3,2** [+0,2; +6,2], TBR 2,3 % vs 4,6 %, 3,5 rescates vs 4,7 |
| 7 | R1, prueba larga | 300 días (10 por paciente y tipo de sesión) | **+2,5** [+0,5; +4,7]; gana en 5/6 pacientes y el 64 % de los días |

### 8.2 Barrido de parámetros y ablaciones en el mundo de prueba

**ε y la restricción** (6 pacientes, 60 días; [`resultados_mpc.md`](../../../resultados/diseno_mpc/resultados_mpc.md)):

| Estrategia | TIR | TBR < 70 (máx. paciente) | TBR < 54 | TAR > 180 |
|---|---|---|---|---|
| Calculadora calibrada | **72,5 %** | 4,4 % (7,9 %) | 0,8 % | 23,2 % |
| MPC, ε = 5 % | 55,2 % | 0,2 % (0,9 %) | 0 % | 44,6 % |
| MPC, ε = 20 % | 65,0 % | 0,3 % (1,0 %) | 0 % | 34,6 % |
| MPC, ε = 40 % | 69,4 % | 0,6 % (1,6 %) | 0 % | 30,0 % |
| MPC, TBR ≤ 4 % | 71,2 % | 0,7 % (1,8 %) | 0 % | 28,1 % |
| MPC, ε = 20 %, **sin filtro de Kalman** (ablación) | 66,5 % | 0,8 % (2,5 %) | 0 % | 32,7 % |

- **Ablación del UKF:** sin el filtro hay un poco más de TIR pero más hipoglicemia (2,5 % en el niño 2). En la cohorte
  virtual la diferencia es chica; con **datos reales** el filtro sí mejora el pronóstico (secc. 5.2).
- **Por tipo de sesión:** donde la calculadora más falla es en **aeróbico intenso** (7,1 % bajo 70, 2,1 % bajo 54) y
  **fuerza** (5,3 %); el MPC queda en 0,6 % y 0,9 %. En **intervalos** el MPC gana en todo (75,3 % vs 71,2 % de TIR).
- **Costo computacional** (pregunta del profesor): mediana 0,1–0,15 s por decisión, p95 < 0,8 s, la más lenta 4–11 s, en
  un núcleo.

**Ablación de modificaciones, de a una** (30 días de ajuste;
[`informe_experimentos_mpc.pdf`](../informe_experimentos_mpc.pdf), secc. 5):

![](figuras/ablacion_rescates.png)

Las variantes que más TIR ganan (presupuesto diario de TBR, umbral de 65, horizonte de 1 h) **recetan casi el doble de
insulina y la compensan con 6–10 rescates al día**: una pelea entre insulina y comida, inaceptable para el paciente. El
**horizonte de 1 h** gana TIR solo porque no ve la caída de 2–4 h y la arregla comiendo. Las que no ganan nada (precio
sombra, objetivo en ventana corta, dosis de 0,5 U, 3 h entre bolos) o pierden mucho (cola proyectada, −11,5) se
descartaron. **Por eso el ajuste final combina el presupuesto de TBR con un presupuesto de rescates.**

### 8.3 El ajuste actual: R1

| Hiperparámetro | Valor | Qué hace |
|---|---|---|
| Restricción | tiempo esperado bajo 70 (cota 95 %) | Igual que la meta clínica |
| Presupuesto diario de TBR | 3 % al día | El tope de cada horizonte sale de lo que **queda** del presupuesto del día |
| Presupuesto de rescates | 3 al día | Rescates esperados en el horizonte ≤ lo que queda |
| Alarma | CGM < 80, bajando, 2 lecturas seguidas | Menos rescates por ruido del sensor |
| Regla de los 15 inteligente | sí | No repetir el rescate si la glucosa ya sube |
| Stock | ≤ 8 inyecciones, ≤ 4 ingestas extra | Carga razonable para el paciente |

**Prueba larga (300 días):**

| | TIR | ΔTIR [IC 95 %] | Bajo 70 (máx.) | Bajo 54 | Rescates/día | Cumplen criterio |
|---|---|---|---|---|---|---|
| Calculadora + stock + regla | 71,2 % | — | 4,6 % (7,6) | 0,58 % | 5,0 | 0/6 |
| **R1 + rescates ≤ 3** | **73,7 %** | **+2,5 [+0,5; +4,7]** | **2,7 % (3,5)** | 0,18 % | **3,6** | **3/6** |
| R0 (MPC de referencia, conservador) | 70,7 % | −0,4 [−1,6; +0,9] | 1,1 % (1,8) | 0,02 % | 2,4 | 1/6 |

**Interpretación crítica.** Fortalezas: más TIR con la mitad de la hipoglicemia y menos rescates; ningún paciente pasa el
4 % bajo 70 (la calculadora en 4 de 6). Limitaciones: la ganancia es modesta (+2,5); en el niño 2 pierde 1,6 puntos de TIR
(aunque baja su hipoglicemia de 7,6 % a 3,5 %); en aeróbico intenso gana apenas +0,4; **las ingestas totales siguen
altas** (~6 extra al día, ~9 con las comidas, más que las 7 pedidas). **R0** queda como versión conservadora para
conversar con el médico.

### 8.4 «Como en la práctica» y con otro modelo

Estos resultados son del **MPC por defecto con TBR ≤ x %**, no de R1 ([PENDIENTE]: repetirlos con R1).

**12 personas Deichmann, gemelo ajustado con 28 días** ([`resultados_mpc_practica.md`](../../experimentos_intermedios/resultados_mpc_practica.md)):

| Estrategia | TIR | Bajo 70 | Bajo 54 | Insulina [U/día] | Carbohidratos extra [g/día] |
|---|---|---|---|---|---|
| Reglas 500/1800 | 65,8 % | 2,7 % | 0,34 % | 18,7 | 54 |
| Calculadora titulada | 70,4 % | 3,1 % | 0,42 % | 24,6 | 64 |
| MPC, límite 4 % | 67,2 % | 0,5 % | 0,00 % | 25,0 | 118 |
| MPC, límite 8 % | 73,5 % | 0,8 % | 0,02 % | 33,4 | 157 |
| MPC 4 %, gemelo exacto (referencia) | 69,2 % | 0,4 % | 0,00 % | 26,7 | 122 |

![Frontera TIR–TBR: escalar la dosis de la calculadora (gris) no llega donde llega el MPC (naranjo).](../../experimentos_intermedios/figuras/practica_frontera.png)

- Con el límite de 4 %, el MPC **pierde 3,2 puntos de TIR** frente a la titulada, con una sexta parte de su hipoglicemia.
- **El límite nominal no es el TBR real**: con 4 % la persona pasa solo 0,5 % bajo 70 (el gemelo no conoce el glucagón y
  exagera el riesgo). Con límite de 8 % el MPC gana en TIR **y** hipoglicemia en 10 de 12 personas (+3,1 puntos). Ojo: ese
  8 % se eligió después de mirar; falta elegirlo en días de ajuste.
- **El error del ajuste cuesta poco:** con el gemelo exacto el TIR sube solo de 67,2 % a 69,2 %.

**10 adultos UVA/Padova (otro modelo)** ([`resultados_mpc_practica_uva.md`](../../experimentos_intermedios/resultados_mpc_practica_uva.md)):

| Estrategia | TIR | Bajo 70 | Insulina [U/día] | Carbohidratos extra [g/día] |
|---|---|---|---|---|
| Reglas 500/1800 | 85,3 % | 1,5 % | 25,1 | 42 |
| Calculadora titulada | 89,8 % | 1,7 % | 27,6 | 43 |
| **MPC, límite 4 %** | **93,6 %** | 0,7 % | 42,2 | 154 |
| MPC 4 %, prebolo | 96,2 % | 0,8 % | 43,8 | 153 |

- Con personas de otro modelo, **el MPC gana**: +3,8 puntos de TIR [+0,8; +8,2] y menos hipoglicemia que la titulada;
  cumple el criterio completo en 7 de 10 adultos.
- **El precio** en ambos casos: más insulina y **2 a 4 veces más carbohidratos extra**. Es lo primero que hay que
  conversar con el médico, y es lo que atacaron los presupuestos de R1.
- **[PENDIENTE]** El ajuste actual (R1) frente a niños, adolescentes y adultos UVA/Padova.

---

## 9. Respuestas a las críticas del profesor (Modelamiento)

| Pregunta del profesor | Respuesta con datos | Dónde |
|---|---|---|
| ¿Resultados de la calibración del gemelo? ¿Qué tan bien reproduce y predice? | Reproduce el código original (< 0,1 mg/dL). Ajuste de un día: 9,8 (niños) y 13,8 mg/dL (HUPA). Día siguiente «como el artículo»: 22,2 y 20,0. A ciegas: 35 (piso de los registros ~34). Pronóstico a horas: gana a la persistencia en todos los horizontes | Secc. 4, 5.2 |
| ¿Basta un día para estimar parámetros? | **No**: $p_3$ con 30 % de error; 3 días + resorte, 10 %; para predecir, 14 días (D11) | Secc. 5.2 |
| ¿Estabilidad de los parámetros y sensibilidad a errores de calibración? | $G_b$ estable (121–132 con D11). Con gemelo ajustado vs exacto el MPC pierde solo 2 puntos de TIR. $p_3$ para dosificar sigue siendo el punto débil | Secc. 5.2, 8.4 |
| ¿Probabilidad de hipoglicemia vs < 4 % del tiempo bajo 70? | No son equivalentes (ε = 5 % ≈ 0,1 eventos/día; 4 % ≈ 2 eventos de 30 min). Cambiamos a restringir el **tiempo esperado bajo 70**, y además el límite nominal hay que titularlo | Secc. 6.3, 8.2, 8.4 |
| ¿Costo computacional de miles de simulaciones? | Medido: mediana 0,1–0,15 s por decisión, p95 < 0,8 s, en un núcleo | Secc. 8.2 |
| ¿Qué pasa si ninguna acción cumple? | Rondas crecientes de certificación; si nada certifica, la acción más segura con aviso. El escudo nunca bloquea el bolo de comida ni los rescates | Secc. 6.3 |
| ¿Independencia del entorno de validación? | Mundo de prueba con efectos desconocidos para el MPC; personas con gemelo ajustado solo del historial; personas de **otro modelo** (UVA/Padova) | Secc. 7, 8.4 |
| ¿Y el RL? | Queda **condicionado**: priorizamos verificar el gemelo y el MPC, como sugirió. El simulador ya soporta el RL (1.000 pacientes × 1 día en 0,24 s) | Secc. 10 |

---

## 10. Próximos pasos

::: decir
**Sí o sí hay que decir**

- **MPC:** dejar de «parchar» y **unificar los presupuestos** (TBR, rescates, inyecciones, ingestas) en un **MDP con
  restricciones** con un multiplicador por recurso; anticipar comidas típicas; elegir los límites en días de ajuste.
- **Modelo de Deichmann:** una **sensibilidad a la insulina confiable para dosificar**; probar **glucagón** (contrarregulación)
  en el gemelo; basal de **glargina**; ruido del sensor del **Libre 2**; validar **alta intensidad** con sesiones reales.
- **Datos:** el **Paciente 1** (comidas mejor registradas, peso real, ejercicio con FC) y más pacientes HUPA-UCM.
:::

**Por qué «unificar presupuestos» no es un parche más.** Casi todo lo que agregamos es lo mismo visto de varias formas: un
**presupuesto diario de algo escaso** (tiempo bajo 70, rescates, inyecciones, colaciones). Eso tiene una formulación limpia
(Altman, 1999):

$$\min\; \mathbb{E}[\text{tiempo sobre 180}] \quad \text{s.a.}\quad \mathbb{E}[\text{bajo 70}] \le b_1,\;
\mathbb{E}[\text{rescates}] \le b_2,\; \text{inyecciones} \le b_3,\; \text{ingestas} \le b_4 \;(\text{por día}),$$

que se resuelve con un **precio (multiplicador de Lagrange) por recurso**, calibrado en días de ajuste para que en lazo
cerrado se cumpla cada presupuesto. Los páncreas artificiales comerciales también se diseñaron así, en capas iterativas.

| Frente | Paso | Por qué (dato) |
|---|---|---|
| MPC | Unificar presupuestos con multiplicadores calibrados | Hoy son reglas separadas; R1 aún hace ~9 ingestas al día |
| MPC | Anticipar comidas típicas del historial (adelantar la comida en vez de una colación) | Muchas colaciones se dan con glucosa alta |
| MPC | Contar el **episodio** de hipoglicemia, no cada repetición; rescate según peso (~0,3 g/kg) | Un episodio contaba como 3–4 rescates |
| MPC | Frontera TIR–rescates (presupuestos 2 a 4) en días largos, elegida con el médico | El punto final es una decisión clínica |
| MPC | Validar R1 «como en la práctica» y con UVA/Padova **[PENDIENTE: corriendo]** | Los resultados prácticos son del MPC por defecto |
| Gemelo | Filtro de Kalman ajustado a cada paciente **[PENDIENTE: corriendo]** | Con lecturas cada 15 min la mejor configuración cambia (M19) |
| Gemelo | $p_3$ para dosificar: escenarios que cubran el de D11 y el de comidas libres | D11 achica $p_3$ por atenuación |
| Gemelo | Contrarregulación aproximada (glucagón) en el gemelo | El gemelo exagera el riesgo (límite 4 % → 0,5 % real); de a una, «gemelo con glucagón» dio solo +0,3 puntos: probarlo con cuidado |
| Gemelo | Glargina, ruido del Libre 2, alta intensidad y anaeróbico | Limitaciones conocidas de los ajustes |
| Datos | Paciente 1 anonimizado; más pacientes HUPA con FC | Hoy solo HUPA-0027 (sin ejercicio) es real |
| RL | Solo si el MPC queda validado | Recomendación del profesor |

---

## 11. Preguntas probables y respuestas cortas

- **¿Por qué no usar directamente UVA/Padova?** Es comercial y cerrado; no podemos personalizarlo ni simularlo miles de
  veces. Su versión abierta no tiene ejercicio. Sí lo usamos para validar con «otro modelo».
- **¿Su MPC gana solo porque el paciente se parece al modelo?** Lo probamos tres veces: mundo de prueba con efectos que el
  MPC no conoce, gemelo ajustado solo con historial, y personas de otro modelo (UVA/Padova), donde el MPC gana +3,8 puntos.
- **¿+2,5 puntos de TIR es mucho?** Es ~36 min más en rango al día, con la mitad de la hipoglicemia y menos rescates. STUDIA
  reportó +7 % con asistencia por simulación en un estudio clínico; nosotros estamos en simulación y frente a una
  calculadora calibrada (una línea base fuerte).
- **¿Por qué no llegan a RMSD < 25 al predecir un día entero?** Porque con estos registros el piso es ~34 mg/dL (ni una
  regresión flexible baja de ahí). Lo que el MPC necesita es el pronóstico a horas desde la lectura actual, que sí gana a la
  persistencia.
- **¿No es peligroso recomendar más insulina?** El escudo es independiente del modelo, la restricción de hipoglicemia se
  certifica con 200 escenarios y en todos los experimentos el MPC tuvo menos hipoglicemia que la calculadora. Los umbrales
  se acuerdan con el médico.
- **¿Qué es el «gemelo digital» exactamente?** El modelo de Deichmann con nuestros ajustes, personalizado con los datos del
  paciente y corregido en línea por el filtro de Kalman.

---

## 12. Dónde profundizar

| Tema | Documento (en `docs/`) | Qué leer |
|---|---|---|
| Orden de lectura del repo | `guia_de_lectura.md` | Todo (es corto) |
| El modelo y sus ajustes, fase por fase | `simulador_explicado.md` (y su PDF) | Secc. 1 (cinco bloques), 3 (fidelidad), 8 (personalización: Hallazgos 1–4), 11 (mundo de prueba) |
| El artículo original | `referencias/Deichmann2023_anotado.pdf` | Fig. 1 (esquema), ecs. 1–10, Tabla 1 |
| Decisiones del simulador | `plan_implementacion_simulador.md` | Tabla de decisiones D1–D11 |
| El MPC completo | `mpc_explicado.md` (y su PDF) | Secc. 5 (Kalman), 6–8 (escenarios, rollout, Clopper–Pearson), 9–10 (evaluaciones) |
| Ajuste actual del MPC | `informe_experimentos_mpc.pdf` | Secc. 3 (oráculo), 5 (resultados), 6–7 (ajuste y «¿parches?») |
| Todas las decisiones del MPC | `plan_mpc.md` | Tabla M1–M30 |
| Mejoras propuestas | `plan_mejoras_mpc.pdf` | Secc. 0–2 (diagnóstico de las acciones del MPC) |
| Números completos | `resultados_mpc.md`, `resultados_mpc_practica*.md`, `resultados_experimentos_mpc.md`, `resultados_plataforma*.md` | Tablas por paciente y por tipo de sesión |
| Lo que propusimos en el informe | `proyecto/Informe_Avance_Oficial.pdf` | Secc. 5 y Anexo A |
| Pendientes | ramas `claude/mpc-stock-oraculo` (`resultados/diseno_mpc/resultados_uva_gemelo.md`) y `claude/wizardly-archimedes-0si619` | Cuando terminen las corridas |

**Bibliografía clave:** Deichmann et al. (2023), *PLoS Comput Biol*; Dalla Man et al. (2014), UVA/Padova; Battelino et
al. (2019), consenso de TIR; Riddell et al. (2017), ejercicio en DT1; Breton y Kovatchev (2008), ruido del CGM; Swain y
Leutholtz (1997), FC y VO₂; Bertsekas, *rollout*; Altman (1999), MDP con restricciones; Builes-Montaño et al. (2025), STUDIA.

---

## Glosario

| Término | Significado |
|---|---|
| **DT1** | Diabetes tipo 1: el páncreas no produce insulina |
| **Basal / bolo** | Insulina lenta de fondo / insulina rápida para comidas y correcciones |
| **CGM** | Monitor continuo de glucosa (mide la intersticial, ~10 min atrasada) |
| **TIR / TBR / TAR** | % del tiempo en 70–180 / bajo 70 (y 54) / sobre 180 mg/dL |
| **ICR / CF / IOB** | Gramos que cubre 1 U / mg/dL que baja 1 U / insulina aún activa |
| **Rescate** | ~15 g de carbohidratos rápidos para salir de una hipoglicemia |
| **Prebolo** | Inyectar el bolo 15–20 min antes de comer |
| **VO₂máx** | Consumo máximo de oxígeno; mide la intensidad relativa del ejercicio |
| **EDO** | Ecuación diferencial ordinaria |
| **RK4** | Runge-Kutta de orden 4, integrador numérico |
| **Gemelo digital** | Simulador personalizado del paciente |
| **MPC** | Control predictivo basado en modelo, con horizonte móvil |
| **UKF** | Filtro de Kalman *unscented*: combina lo simulado con lo medido |
| **Escenario** | Un futuro posible (gramos, absorción, ejercicio, parámetros) |
| **Rollout** | Simular la acción y después dejar decidir a una política base |
| **Clopper–Pearson** | Cota superior de una probabilidad estimada con pocos casos |
| **Perturbación $d$ / residuo** | Ver Anexo A.1 y A.2 |
| **Persistencia** | Pronóstico de referencia «la glucosa seguirá igual que ahora»; un modelo útil debe ganarle |
| **Ablación** | Quitar o cambiar una pieza para medir cuánto aporta |
| **Oráculo** | Darle al controlador información perfecta para aislar la causa de un límite |
| **D11, M12b, M26…** | Identificadores de decisiones en los planes del repositorio |

---

# Anexo A. Preguntas frecuentes

Este anexo no cuenta para los 40 minutos. Responde dudas puntuales con más calma.

## A.1 ¿Qué es la perturbación $d$?

**La idea.** Ningún modelo es perfecto: a veces la glucosa real sube o baja por cosas que el gemelo **no sabe** (una
galleta no anotada, una comida con más carbohidratos de los que se contaron, estrés, una enfermedad). Si el gemelo no
hace nada, sus pronósticos quedan corridos y el MPC decide mal.

**Qué es matemáticamente.** Un término extra en la ecuación de la glucosa en sangre:

$$\frac{dQ_1}{dt} = (\text{todo lo del modelo de Deichmann}) \;+\; d(t).$$

$d$ se mide en mg/kg/min: si $d > 0$ «entra» glucosa que el modelo no explica; si $d < 0$ «sale». Por defecto vale 0, así
que **el modelo de Deichmann queda intacto**; solo el filtro de Kalman la usa. Fue el único cambio que el MPC necesitó en
las ecuaciones.

**Cómo se estima.** $d$ no se mide: es un **estado más** del filtro de Kalman. El filtro compara lo que el gemelo
predijo con lo que marca el CGM. Si el CGM sube sistemáticamente más rápido de lo previsto, el filtro concluye «hay una
entrada de glucosa que no conozco» y aumenta $d$ hasta que la predicción calce.

**Ejemplo.** A las 16:00 el paciente come una fruta y no la anota. El gemelo predice glucosa estable en 120, pero el CGM
marca 125, 132, 140… En pocas lecturas el filtro sube $d$; desde ese momento el gemelo «sabe» que la glucosa está subiendo
y el MPC lo considera al decidir.

**Al pronosticar, $d$ se apaga** con una escala $\tau_d$ (60 min en la configuración por defecto, 15 min en la de datos
reales cada 15 min): $d(t+s) = d(t)\,e^{-s/\tau_d}$. La razón: una comida no anotada no dura para siempre; si $d$ se
mantuviera constante, el gemelo predeciría una subida infinita.

**Su prima, la sensibilidad relativa $s$.** Es otro estado del filtro que **multiplica** a $p_3$. Mientras $d$ explica
glucosa que entra o sale «de la nada», $s$ explica que **la insulina está funcionando más o menos** de lo esperado (por
ejemplo, el paciente está enfermo y responde menos).

## A.2 ¿Qué es el residuo anaeróbico?

**El problema.** El modelo de Deichmann solo describe ejercicio **aeróbico** (trotar, pedalear: esfuerzo continuo
sostenido con oxígeno). En el ejercicio **anaeróbico** (intervalos de alta intensidad, pesas) el cuerpo libera adrenalina
y la glucosa suele **subir** durante la sesión. No existe un modelo fisiológico validado de eso en DT1.

**La solución (caja gris).** En vez de inventar ecuaciones, se agrega una **forma simple** que se ajusta con las sesiones
del propio paciente: un escalón de altura $A$ durante la sesión que se apaga exponencialmente después:

$$r_{an}(t) = A \quad\text{durante la sesión},\qquad r_{an}(t) = A\,e^{-(t - t_{fin})/T}\quad\text{después de terminar } (t > t_{fin}).$$

- $A$ [mg/dL]: cuánto se desvía la glucosa durante la sesión de lo que predice el modelo aeróbico (típicamente positivo).
- $T$ [min]: cuánto tarda en desaparecer ese efecto.

Se llama **residuo** porque es lo que **sobra**: la diferencia entre el CGM real y lo que el modelo predice con la parte
aeróbica de la sesión (que sí entra por la frecuencia cardíaca). Por eso es «caja gris»: mecanismo conocido (ecuaciones)
más un término empírico.

**Cómo se usa.**

- Se ajusta un par $(A, T)$ por sesión y se guardan en una **biblioteca por tipo de sesión** (intervalos, fuerza).
- En los **escenarios del MPC** se sortean pares de esa biblioteca (completos, para conservar la relación entre $A$ y $T$).
- El **mundo de prueba** lo aplica al paciente «real» en los días de intervalos y fuerza.
- **Solo cambia lo que ve el sensor**, no la dinámica del modelo (no cambia la insulina ni la captación de glucosa).

**Limitación.** Todavía no hay sesiones reales de intervalos o fuerza para calibrarlo; hoy los valores son supuestos.

## A.3 ¿Qué es $G_b$?

La **glucosa basal** del paciente [mg/dL]: el nivel donde se queda la glucosa **en reposo, en ayunas y con su insulina
basal**, sin comidas ni ejercicio. En el modelo aparece en el término $(p_1 + X_b)\,Q_{1b}$ con $Q_{1b} = G_b V_g$: la
producción del hígado se calibra para que, en ese reposo, la glucosa se quede exactamente en $G_b$.

Ojo: en el modelo, $G_b$ **es un parámetro** (un rasgo del paciente que se ajusta con el CGM), no una consecuencia de la
dosis basal. Con HUPA-0027 y D11 quedó en 121–132 mg/dL. En los niños del artículo varía mucho de un día a otro (el propio
artículo estimó 168 un día y 30 el otro para el niño 1), por eso en la evaluación se acotó a 100–140.

## A.4 ¿Qué es la persistencia?

El pronóstico de referencia **«la glucosa seguirá igual que ahora»**: $\hat G(t+h) = G_{\text{CGM}}(t)$. No usa modelo.
Un modelo útil tiene que ganarle; el nuestro le gana en todos los horizontes con datos reales (37 contra 48 mg/dL a 4 h).
Ver la secc. 2.

## A.5 ¿Qué son $f$ y $\tau_m$?

Los dos parámetros de **absorción de cada comida**. La glucosa de la comida entra a la sangre como

$$Ra(t) = f \cdot D \cdot \frac{t}{\tau_m^2}\, e^{-t/\tau_m}\quad(\text{con } D \text{ en mg; se divide por el peso en la ecuación}).$$

- **$f$ (fracción absorbida, sin unidad):** qué parte de los carbohidratos anotados llega efectivamente a la sangre. $f = 1$:
  todo lo anotado; $f = 0{,}5$: la mitad; $f > 1$: llegó más de lo anotado (señal de una comida mal registrada; las comidas
  con $f > 2$ se marcan como sospechosas). El área bajo $Ra$ es exactamente $f \cdot D$.
- **$\tau_m$ (minutos):** **cuándo** llega: la curva tiene su máximo en $t = \tau_m$. Un pan blanco tiene $\tau_m$ chico
  (rápido); una comida con grasa o fibra, $\tau_m$ grande (lenta). El valor típico es 45 min.

Se ajustan porque los gramos anotados son imprecisos y cada comida se absorbe distinto. Con D11 (para predecir) se usa un
solo $f$ y un solo $\tau_m$ para todas las comidas.

## A.6 ¿Qué parámetros se ajustan?

| Parámetro | Qué es | Cómo se ajusta |
|---|---|---|
| $p_1$ | Efectividad de la glucosa (cuánto se autocorrige sin insulina extra) | Común a la ventana de días |
| $p_3$ | Sensibilidad a la insulina (junto con $p_2$, que queda fijo) | Común a la ventana de días |
| $G_b$ | Glucosa basal | Por día (D9) o común a la ventana (D11) |
| $f$, $\tau_m$ | Absorción de cada comida | Por comida, con «resorte» hacia 1 y 45 min (D9), o uno común (D11) |

**Todo lo demás queda poblacional** (los valores del artículo): la cinética de la insulina ($k_1$…$k_4$), el intercambio de
glucosa ($p_4$, $p_5$) y **todos los parámetros del ejercicio**. La razón: con solo el CGM no se pueden identificar (no
hay información suficiente en los datos para separarlos), y hay muy pocas sesiones de ejercicio registradas. El peso se
toma del paciente (70 kg si falta). Además, cada ajuste entrega un **intervalo de confianza**, que el MPC usa para sortear
escenarios.

## A.7 ¿Qué es la decisión M12b?

Todas las decisiones de diseño tienen un código: **D1–D11** en el simulador y **M1–M30** en el MPC (con su motivo en
`plan_implementacion_simulador.md` y `plan_mpc.md`). La **M12** fijó la cohorte de evaluación (5 niños + HUPA-0027), y la
**M12b** es un agregado a ella:

> El gemelo de HUPA-0027 que usa el MPC para **dosificar** toma el $p_3$ del ajuste con **comidas libres** (3 días +
> resorte), **no** el de D11.

**Por qué.** D11 (ajustar igual que se predice) da el mejor pronóstico, pero achica $p_3$ entre 3 y 6 veces (queda en la
cota inferior en el 39–62 % de las ventanas). Es un efecto de **atenuación**: como los gramos anotados son imprecisos, el
ajuste aprende que la comida y la insulina «explican poco», y se apoya en el nivel $G_b$. Para pronosticar no importa;
pero si el MPC usara ese $p_3$, creería que la insulina casi no baja la glucosa y **recomendaría dosis demasiado altas**.
En resumen: **D11 para pronosticar, $p_3$ de comidas libres para dosificar**. Lo pendiente es que los escenarios cubran
ambos valores.

## A.8 ¿Qué son las «ventanas»?

La palabra aparece con tres sentidos:

1. **Ventanas de datos (ventana 1 y ventana 2).** Tramos de **90 días seguidos** de HUPA-0027 que no se cruzan. La
   ventana 1 (81 días válidos) se usó para diagnosticar y decidir (D11, configuración del filtro). La **ventana 2 nunca se
   usó para decidir**: es la prueba independiente. Si algo funciona en la 1 pero no en la 2, era sobreajuste. D11 mejoró en
   ambas (53 → 35 y 64 → 44 mg/dL).
2. **Ventana de ajuste.** Cuántos días previos se usan para personalizar el gemelo antes de predecir el siguiente: 1 día
   (como el artículo), 3 días (D9) o **14 días** (D11). Es una ventana **móvil**: cada día se corre un día y se vuelve a
   ajustar (*rolling validation*).
3. **Ventana del objetivo / horizonte.** En el MPC, el tramo de futuro que se simula para evaluar una acción (5 h en
   comidas, hasta las 7:00 al dormir). Una de las variantes probadas medía la hiperglicemia en una ventana de 1 h y la
   hipoglicemia en 5 h.

## A.9 ¿Cómo funciona la calculadora?

Es la **línea base**: lo que hace hoy un paciente bien educado (o su app). En cada comida:

$$\text{bolo} = \underbrace{\frac{CH}{ICR}}_{\text{cubrir la comida}} + \underbrace{\frac{G - 120}{CF}}_{\text{corregir}} - \underbrace{IOB}_{\text{insulina aún activa}},$$

redondeado a la escala del lápiz y nunca negativo.

- **ICR** (*insulin-to-carb ratio*): gramos de carbohidratos que cubre 1 U. Si ICR = 10 g/U, una comida de 60 g pide 6 U.
- **CF** (factor de corrección): cuántos mg/dL baja 1 U. Si CF = 40 y la glucosa es 200, la corrección es $(200-120)/40 = 2$ U.
- **IOB**: insulina de bolos anteriores que todavía está actuando; se resta para no «apilar» dosis. Se calcula con la misma
  cinética del modelo.

**Ejemplo:** 60 g, glucosa 200, ICR 10, CF 40, IOB 1 U → $6 + 2 - 1 = 7$ U.

**Reglas adicionales** (Riddell et al., 2017): reducir el bolo si viene ejercicio en las próximas 3 h (25–75 % según
intensidad y duración); 10–15 g antes del ejercicio si la glucosa está baja; **rescate de 15 g** si el CGM baja de 70
(«regla de los 15»; la versión inteligente no repite si la glucosa ya sube); corrección si pasa de 200 y pasaron 3 h desde
el último bolo; colación al dormir si está bajo 120.

**Versiones que comparamos:**

- **Calibrada:** el mejor par (ICR, CF) para cada paciente, buscado en una grilla amplia en su gemelo, en días distintos de
  los de evaluación (el de más TIR con TBR ≤ 4 %). Es una línea base **fuerte** a propósito.
- **Reglas 500/1800:** ICR = 500/TDD y CF = 1800/TDD (TDD: dosis diaria total de insulina). Lo que mucha gente usa sin
  ajustar.
- **Titulada:** parte de 500/1800 y el equipo clínico la ajusta cada semana mirando el CGM (baja la dosis si hay > 4 % bajo
  70, la sube si hay > 25 % sobre 180).

La calculadora también es la **política base** del rollout del MPC (lo que pasa después de la acción elegida).

## A.10 ¿Qué es $\varepsilon$ (épsilon)?

El **riesgo máximo de hipoglicemia** que el MPC acepta en la versión de la Propuesta. Una acción es admisible solo si

$$\overline P(\text{evento de hipoglicemia en el horizonte}) < \varepsilon,$$

donde un evento son ≥ 15 min seguidos bajo 70 y $\overline P$ es la cota superior al 95 % (Clopper–Pearson) estimada con
200 escenarios.

- **ε = 5 %** (Propuesta): «acepto una acción solo si estoy 95 % seguro de que la probabilidad de hipoglicemia en las
  próximas 5 h es menor que 5 %». Resultó **demasiado estricto**: en la práctica se permitían ≈ 0,1 eventos al día, mucho
  menos que la meta clínica, y el TIR cayó a 55 %.
- **ε = 20 % y 40 %**: más permisivo; el TIR subió a 65 % y 69 %, sin hipoglicemia bajo 54.
- Por eso se pasó a restringir el **tiempo esperado bajo 70** (≤ 4 %), que mide lo mismo que la meta clínica (secc. 6.3).

ε es una perilla que **se titula como una dosis**, y su valor final es una decisión clínica.

## A.11 ¿Qué son las pruebas que se hicieron?

Hay dos tipos de «pruebas», y conviene no confundirlas:

**1. Pruebas automáticas del código** (`pytest`, carpeta `tests/`): **196 pruebas** (contando las parametrizadas) que
corren en ~1 min y verifican que el código hace lo que debe. Si alguien cambia algo y rompe una pieza, una prueba falla.
Ejemplos por fase:

| Archivo | Qué comprueba (ejemplos) |
|---|---|
| `test_phase1_vanilla.py` | Que el modelo reproduce el código original de los autores (13 estudios, Fig. 4, 5 niños) |
| `test_phase2_rk4.py` | Que RK4 difiere < 0,5 mg/dL del original; que simular por lotes = fila por fila; que copiar el estado reproduce la trayectoria |
| `test_phase3_mdi.py` | Que un bolo integra exactamente su dosis; que la basal es un equilibrio; que la IOB coincide con el modelo |
| `test_phase4_sensor.py` | Que el retardo llega al 63 % en $\tau_s$; que la media y desviación del ruido son las teóricas |
| `test_phase5_hr.py` | La conversión FC → AC (ejemplo numérico exacto, ida y vuelta) |
| `test_phase6_fit.py` | Que el ajuste recupera parámetros conocidos en días sintéticos |
| `test_phase7_9.py` | Residuo anaeróbico, `Simulator` y mundo de prueba (glucagón sube el mínimo, etc.) |
| `test_mpc_*.py` | Escudo, calculadora, filtro de Kalman, escenarios, selección, stock y rescates, validación práctica |

**2. Experimentos de evaluación** (scripts en `scripts/`, resultados en `docs/resultados_*.md`): simulan días completos
para **medir** qué tan bien funcionan el gemelo y el MPC. Son las tablas de las secc. 5 y 8: validación del simulador con
datos reales, MPC en el mundo de prueba (60 días), «como en la práctica» (12 personas), UVA/Padova (10 adultos), oráculo,
búsqueda de variantes, confirmación en 60 días nuevos y prueba larga de 300 días. Siempre con **los mismos días para todas
las estrategias** e IC 95 % por *bootstrap* (remuestreando pacientes completos).
