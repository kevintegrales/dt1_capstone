---
title: "Formulación del MPC entregado"
subtitle: "Problema de optimización que se resuelve en cada evento"
lang: es
---

Este documento resume el problema de optimización que resuelve el MPC entregado ("MPC" en los resultados; preset `MPC noche` con los valores de la noche elegidos en la fase 1). Las referencias al código están entre corchetes.

# 1. Cuándo se resuelve

El problema se resuelve una vez en cada **evento** $e$, que ocurre en el instante $t_0$. Hay cinco tipos de evento: anuncio de comida, antes de un ejercicio, revisión cada 30 min, alarma de glucosa baja y hora de dormir. Solo se aplica la acción de ahora. En el evento siguiente se vuelve a resolver con datos nuevos (horizonte móvil). El tiempo $t$ se mide en minutos desde $t_0$.

# 2. Notación

| Símbolo | Significado |
|:--|:--|
| $a=(u,c,\delta)$ | Acción: dosis de insulina rápida $u$ [U], carbohidratos extra $c$ [g] e instante del bolo $\delta$ [min] |
| $\mathcal{A}(e)$ | Acciones posibles del evento $e$ (enumeradas en una grilla) |
| $\mathcal{A}_{\text{esc}}(e)\subseteq\mathcal{A}(e)$ | Las que deja pasar el escudo de seguridad |
| $H$ | Horizonte [min]: 300 en comidas y revisiones, 180 en alarmas, fin de la sesión + 240 antes del ejercicio, hasta las 7:00 al dormir (máx. 660) |
| $x(t)\in\mathbb{R}^{14}$ | Estado del gemelo de Deichmann (insulina, glucosa, ejercicio, sensor) |
| $\hat z,\;P$ | Estimación del filtro de Kalman de $z=(X,Q_1,Q_2,G_{\text{cgm}},d,s)$ y su covarianza |
| $\omega=1,\dots,n$ | Escenario: un sorteo de lo incierto. $n=N=20$ en la etapa 1 y $n=M=200$ en la etapa 2 |
| $\theta_\omega$ | Lo sorteado en el escenario $\omega$: $p_1,p_3,G_b$; error de los gramos anunciados; absorción $f,\tau_m$ de cada comida; intensidad y duración del ejercicio; estado inicial $z_\omega\sim\mathcal N(\hat z,P)$ |
| $\pi_{\text{base}}$ | Política base: decide **dentro** del horizonte lo que viene después de $a$ |
| $G_\omega(t;a)$ | Glucosa en sangre simulada [mg/dL] en el escenario $\omega$ si se elige $a$ |
| $G_0(t;a)$ | La misma, en el escenario nominal (sin sorteo) |
| $R_\omega(a)$ | Número de rescates que da $\pi_{\text{base}}$ en el escenario $\omega$ |
| $\text{ICR}^\star,\ \text{CF}^\star$ | Receta titulada por el equipo clínico (g/U y mg/dL por U) |
| $\text{IOB}$ | Insulina activa al momento del evento [U] |
| $t_{0{,}95,\,n-1}$ | Cuantil 95 % de la $t$ de Student con $n-1$ grados de libertad |

# 3. Las acciones

$$\mathcal A(e)=\{(u,c,\delta):\ u\in\{0,1,\dots,u_{\max}(e)\},\ c\in\{0,10,15,20,30,45\},\ \delta\in\Delta(e)\},$$

con $\Delta(e)=\{0,15,30\}$ en las comidas y $\{0\}$ en el resto. En una **alarma** solo hay dos acciones: esperar, $(0,0,0)$, o rescatar, $(0,15,0)$.

**Tope de dosis.** El MPC nunca pone más insulina que la receta titulada:

$$u_{\max}(e)=\begin{cases}\left\lceil u^\star_{\text{comida}}\right\rceil & \text{comida: el bolo que da la receta}\ (\text{ICR}^\star,\text{CF}^\star\text{, Riddell}) \text{ para esos gramos}\\[4pt] \left\lfloor \max\!\left(\dfrac{G_{\text{cgm}}-120}{\text{CF}^\star}-\text{IOB},\,0\right)\right\rfloor & \text{otros eventos: la corrección de la receta}\end{cases}$$

**Anclaje.** La calculadora interna que usa $\pi_{\text{base}}$ tiene $\text{ICR}\in[0{,}8;\,1{,}25]\cdot\text{ICR}^\star$ y $\text{CF}\in[0{,}8;\,1{,}25]\cdot\text{CF}^\star$.

# 4. El modelo dentro de la optimización

Para cada acción $a$ y escenario $\omega$, la glucosa sale de simular el gemelo (es una restricción de igualdad):

$$\dot x(t)=f\big(x(t),\,w_\omega(t;a);\,\theta_\omega\big),\qquad x(0)=x_\omega \ \ (\text{a partir de } z_\omega),\qquad G_\omega(t;a)=Q_1(t)/V_G,$$

con $f$ el modelo de Deichmann (RK4, paso 1 min). Las entradas $w_\omega(t;a)$ suman:

- la acción $a$: bolo $u$ en $t=\delta$ y carbohidratos $c$ en $t=0$;
- la basal constante y las comidas y ejercicios ya anunciados (con lo sorteado en $\theta_\omega$);
- lo que decide $\pi_{\text{base}}$ después de $a$: el bolo de las comidas futuras con la calculadora y las reducciones de Riddell, la colación antes del ejercicio y la **regla de rescate**.

**La regla de rescate dentro de la simulación** [`mpc/rollout.py`]. Cada 15 min simulados ($t_k=15,30,\dots$), con el sensor simulado $G^{\text{cgm}}_\omega$:

$$\text{rescate en }t_k \iff G^{\text{cgm}}_\omega(t_k)<70\ \ \text{(3 lecturas, o una bajo 55)},\ \ \text{no viene subiendo},\ \ t_k-t_{\text{último}}\ge 15.$$

Si se cumple, se agregan 15 g de absorción rápida ($\tau=20$ min) y $R_\omega(a)\leftarrow R_\omega(a)+1$.

# 5. El problema de optimización

**Promedios y desviaciones entre escenarios.** Para cada acción $a$,

$$T^{70}_\omega(a)=\frac1H\sum_{t=1}^{H}\mathbb 1\{G_\omega(t;a)<70\},\qquad \bar T^{70}(a)=\frac1n\sum_{\omega=1}^n T^{70}_\omega(a),$$

y su desviación estándar muestral $\hat\sigma_{70}(a)$. Lo mismo para el tiempo bajo 54 ($\bar T^{54},\hat\sigma_{54}$) y para los rescates ($\bar R,\hat\sigma_R$). La cota superior al 95 % de una media es

$$\operatorname{CS}(\bar y,\hat\sigma)=\bar y+t_{0{,}95,\,n-1}\,\frac{\hat\sigma}{\sqrt n}.$$

**Problema** (con $n=M=200$ escenarios nuevos):

$$\boxed{\;\min_{a\,\in\,\mathcal A_{\text{esc}}(e)}\ \ J(a)=\frac1n\sum_{\omega=1}^{n}\ \sum_{t=1}^{H}\mathbb 1\{G_\omega(t;a)>180\}\;}$$

sujeto a

$$
\begin{aligned}
&\text{(R1) hipoglicemia:} && \operatorname{CS}\big(\bar T^{70}(a),\hat\sigma_{70}(a)\big)\le 4\,\%\\
&\text{(R2) hipoglicemia severa:} && \operatorname{CS}\big(\bar T^{54}(a),\hat\sigma_{54}(a)\big)\le 1\,\%\\
&\text{(R3) piso nominal:} && \min_{t\le H} G_0(t;a)\ \ge\ 54\ \text{mg/dL}\\
&\text{(R4) rescates:} && \operatorname{CS}\big(\bar R(a),\hat\sigma_R(a)\big)\le L(e)\\
&\text{(R5) modelo:} && G_\omega(\cdot;a)\ \text{sale de la Sección 4 para cada }\omega
\end{aligned}
$$

$J$ se mide en **minutos sobre 180 mg/dL** (promedio entre escenarios). Minimizarlo con la hipoglicemia como restricción equivale a maximizar el tiempo en rango entre las acciones seguras. Los empates se rompen con el riesgo de Kovatchev y luego con la menor dosis.

**Tope de rescates esperados** $L(e)$ [`mpc/strategies.py`]. Sale de un presupuesto de 1,5 rescates al día (el día empieza a las 6:00), descontando los ya usados:

$$L(e)=\operatorname{clip}\!\left(2\cdot\big(1{,}5-\text{rescates usados hoy}\big)\cdot\frac{H}{\max(\text{min que quedan del día},\,60)},\ \ 0{,}2,\ \ 2\right).$$

En la decisión de la **hora de dormir**, $L(e)\leftarrow\min\big(L(e),\,0{,}05\big)$: un rescate de noche despierta a la persona.

# 6. El escudo de seguridad (define $\mathcal A_{\text{esc}}$)

Son reglas fijas que se aplican **antes** de simular [`mpc/shield.py`, `SafetyConfig`]. Nunca bloquean el bolo de una comida ni un rescate.

- No corregir si $G_{\text{cgm}}<90$ mg/dL o si baja más de 1 mg/dL/min (pendiente en 30 min). Solo corregir sobre 150 mg/dL.
- Al menos 120 min desde el último bolo para corregir.
- Insulina activa más la corrección $\le 0{,}7\times$ la basal diaria.
- **Stock diario:** $\le 6$ bolos (comidas + correcciones, reservando los de las comidas que faltan) y $\le 2$ colaciones (más 1 reservada para dormir). Los rescates van por su propio presupuesto (R4).
- Hasta 3 h después de fuerza o intervalos: corregir solo sobre 250 mg/dL y con a lo más la mitad de la corrección.

# 7. Cómo se resuelve

No hay solver: $\mathcal A_{\text{esc}}$ es finito (≈ 200 acciones), así que se **enumera** [`mpc/controller.py`].

1. **Etapa 1 (filtro, $N=20$).** Se simulan todas las acciones. Pasan las que cumplen (R3) y las versiones **sin cota** de (R1), (R2) y (R4): $\bar T^{70}\le 4\,\%$, $\bar T^{54}\le 1\,\%$, $\bar R\le L(e)$. Se ordenan por $J$.
2. **Etapa 2 (certificado, $M=200$ escenarios nuevos).** Se toman las 5 mejores y se revisan (R1)–(R4) **con cota**. Si ninguna certifica, se prueban 10, 20 y 40 más (hasta 4 rondas). Se elige la certificada de menor $J$.
3. **Si ninguna certifica**, se recomienda la más segura (menor cota de $T^{70}$) y se marca como **no certificada**.

# 8. Valores usados

| Parámetro | Valor |
|:--|:--|
| Escenarios | $N=20$ (filtro), $M=200$ (certificado); confianza 95 % |
| Metas por horizonte | $T^{70}\le 4\,\%$, $T^{54}\le 1\,\%$, nominal $\ge 54$ mg/dL |
| Rescates | 1,5 al día (ganancia 2, límites $[0{,}2;\,2]$); al dormir $\le 0{,}05$ esperados |
| Alarma | CGM bajo 75 mg/dL (70 de noche) y pronóstico bajo 70 en los próximos 30 min, en 3 lecturas seguidas |
| Revisiones | Cada 30 min; esperar es una acción más |
| Tope y anclaje | $u\le$ receta titulada ($\times1{,}0$); ICR y CF en $[0{,}8;\,1{,}25]\times$ titulados |
| Escenarios (desv. log) | Gramos 0,25; $f$ 0,2; $\tau_m$ 0,25; ejercicio 0,15; $p_1,p_3$ 0,25 |
