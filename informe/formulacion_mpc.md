# Formulación del MPC y del ajuste del gemelo

*Parte I: el problema que resuelve el MPC en cada evento. Parte II: cómo se ajustan los parámetros del gemelo.*

Este documento resume, en la Parte I, el problema de optimización que resuelve el MPC entregado ("MPC" en los resultados; preset `MPC noche` con los valores de la noche elegidos en la fase 1). Las referencias al código están entre corchetes.

# Parte I. El MPC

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
| $\hat z$ y $P$ | Estimación del filtro de Kalman de $z=(X,Q_1,Q_2,G_{\text{cgm}},d,s)$ y su covarianza |
| $\omega=1,\dots,n$ | Escenario: un sorteo de lo incierto. $n=N=20$ en la etapa 1 y $n=M=200$ en la etapa 2 |
| $\theta_\omega$ | Lo sorteado en el escenario $\omega$: $p_1,p_3,G_b$; error de los gramos anunciados; absorción $f,\tau_m$ de cada comida; intensidad y duración del ejercicio; estado inicial $z_\omega\sim\mathcal N(\hat z,P)$ |
| $\pi_{\text{base}}$ | Política base: decide **dentro** del horizonte lo que viene después de $a$ |
| $G_\omega(t;a)$ | Glucosa en sangre simulada [mg/dL] en el escenario $\omega$ si se elige $a$ |
| $G_0(t;a)$ | La misma, en el escenario nominal (sin sorteo) |
| $R_\omega(a)$ | Número de rescates que da $\pi_{\text{base}}$ en el escenario $\omega$ |
| $\text{ICR}^\star$, $\text{CF}^\star$ | Receta titulada por el equipo clínico (g/U y mg/dL por U) |
| $\text{IOB}$ | Insulina activa al momento del evento [U] |
| $t_{n-1}$ | Cuantil 95 % de la $t$ de Student con $n-1$ grados de libertad |

# 3. Las acciones

$$
\mathcal A(e)=\{(u,c,\delta):\ u\in\{0,1,\dots,u_{\max}(e)\},\ c\in\{0,10,15,20,30,45\},\ \delta\in\Delta(e)\},
$$

con $\Delta(e)$ igual a 0, 15 o 30 min en las comidas, y solo 0 en el resto. En una **alarma** solo hay dos acciones: esperar, $(0,0,0)$, o rescatar, $(0,15,0)$.

**Tope de dosis.** El MPC nunca pone más insulina que la receta titulada:

- En una **comida**, el bolo que da la receta para esos gramos (con $\text{ICR}^\star$, $\text{CF}^\star$ y las reducciones de Riddell), redondeado hacia arriba:

$$
u_{\max}(e)=\left\lceil u^\star_{\text{comida}}\right\rceil .
$$

- En **los demás eventos**, la corrección de la receta, redondeada hacia abajo:

$$
u_{\max}(e)=\left\lfloor \max\left(\frac{G_{\text{cgm}}-120}{\text{CF}^\star}-\text{IOB},\ 0\right)\right\rfloor .
$$

**Anclaje.** La calculadora interna que usa $\pi_{\text{base}}$ puede mover el ICR y el CF entre 0,8 y 1,25 veces los de la receta titulada.

# 4. El modelo dentro de la optimización

Para cada acción $a$ y escenario $\omega$, la glucosa sale de simular el gemelo (es una restricción de igualdad):

$$
\dot x(t)=f\big(x(t),\ w_\omega(t;a);\ \theta_\omega\big),\qquad
x(0)=x_\omega\ \ (\text{a partir de } z_\omega),\qquad
G_\omega(t;a)=Q_1(t)/V_G,
$$

con $f$ el modelo de Deichmann (RK4, paso 1 min). Las entradas $w_\omega(t;a)$ suman:

- la acción $a$: bolo $u$ en $t=\delta$ y carbohidratos $c$ en $t=0$;
- la basal constante y las comidas y ejercicios ya anunciados (con lo sorteado en $\theta_\omega$);
- lo que decide $\pi_{\text{base}}$ después de $a$: el bolo de las comidas futuras con la calculadora y las reducciones de Riddell, la colación antes del ejercicio y la **regla de rescate**.

**La regla de rescate dentro de la simulación** [`mpc/rollout.py`]. Cada 15 min simulados ($t_k=15,30,\dots$), con el sensor simulado $G^{\text{cgm}}_\omega$:

$$
\text{rescate en }t_k
\iff
G^{\text{cgm}}_\omega(t_k)<70\ \ \text{(3 lecturas, o una bajo 55)},
$$

$$
\text{no viene subiendo},\qquad t_k-t_{\text{último}}\ge 15.
$$

Si se cumple, se agregan 15 g de absorción rápida ($\tau=20$ min) y $R_\omega(a)\leftarrow R_\omega(a)+1$.

# 5. El problema de optimización

**Promedios y desviaciones entre escenarios.** Para cada acción $a$,

$$
T^{70}_\omega(a)=\frac1H\sum_{t=1}^{H}\mathbb 1\{G_\omega(t;a)<70\},
\qquad
\bar T^{70}(a)=\frac1n\sum_{\omega=1}^n T^{70}_\omega(a),
$$

y su desviación estándar muestral $\hat\sigma_{70}(a)$. Lo mismo para el tiempo bajo 54 ($\bar T^{54}$, $\hat\sigma_{54}$) y para los rescates ($\bar R$, $\hat\sigma_R$). La cota superior al 95 % de una media es

$$
\mathrm{CS}(\bar y,\hat\sigma)=\bar y+t_{n-1}\,\frac{\hat\sigma}{\sqrt n}.
$$

**Problema** (con $n=M=200$ escenarios nuevos):

$$
\boxed{\ \min_{a\,\in\,\mathcal A_{\text{esc}}(e)}\ \
J(a)=\frac1n\sum_{\omega=1}^{n}\ \sum_{t=1}^{H}\mathbb 1\{G_\omega(t;a)>180\}\ }
$$

sujeto a

$$
\begin{aligned}
&\text{(R1) hipoglicemia:} && \mathrm{CS}\big(\bar T^{70}(a),\hat\sigma_{70}(a)\big)\le 4\,\%\\
&\text{(R2) hipoglicemia severa:} && \mathrm{CS}\big(\bar T^{54}(a),\hat\sigma_{54}(a)\big)\le 1\,\%\\
&\text{(R3) piso nominal:} && \min_{t\le H} G_0(t;a)\ \ge\ 54\ \text{mg/dL}\\
&\text{(R4) rescates:} && \mathrm{CS}\big(\bar R(a),\hat\sigma_R(a)\big)\le L(e)\\
&\text{(R5) modelo:} && G_\omega(\cdot;a)\ \text{sale de la Sección 4 para cada }\omega
\end{aligned}
$$

$J$ se mide en **minutos sobre 180 mg/dL** (promedio entre escenarios). Minimizarlo con la hipoglicemia como restricción equivale a maximizar el tiempo en rango entre las acciones seguras. Los empates se rompen con el riesgo de Kovatchev y luego con la menor dosis.

**Tope de rescates esperados** $L(e)$ [`mpc/strategies.py`]. Sale de un presupuesto de 1,5 rescates al día (el día empieza a las 6:00), descontando los ya usados:

$$
L(e)=\mathrm{clip}\!\left(
2\cdot\big(\text{1,5}-\text{rescates usados hoy}\big)\cdot
\frac{H}{\max(\text{min que quedan del día},\ 60)},
\ \ \text{0,2},\ \ 2\right).
$$

En la decisión de la **hora de dormir**, $L(e)$ baja a 0,05 rescates esperados: un rescate de noche despierta a la persona.

# 6. El escudo de seguridad (define $\mathcal A_{\text{esc}}$)

Son reglas fijas que se aplican **antes** de simular [`mpc/shield.py`, `SafetyConfig`]. Nunca bloquean el bolo de una comida ni un rescate.

- No corregir si $G_{\text{cgm}}$ está bajo 90 mg/dL o si baja más de 1 mg/dL/min (pendiente en 30 min). Solo corregir sobre 150 mg/dL.
- Al menos 120 min desde el último bolo para corregir.
- La insulina activa más la corrección no supera 0,7 veces la basal diaria.
- **Stock diario:** hasta 6 bolos (comidas + correcciones, reservando los de las comidas que faltan) y hasta 2 colaciones (más 1 reservada para dormir). Los rescates van por su propio presupuesto (R4).
- Hasta 3 h después de fuerza o intervalos: corregir solo sobre 250 mg/dL y con a lo más la mitad de la corrección.

# 7. Cómo se resuelve

No hay solver: $\mathcal A_{\text{esc}}$ es finito (≈ 200 acciones), así que se **enumera** [`mpc/controller.py`].

1. **Etapa 1 (filtro, $N=20$).** Se simulan todas las acciones. Pasan las que cumplen (R3) y las versiones **sin cota** de (R1), (R2) y (R4): $\bar T^{70}$ bajo 4 %, $\bar T^{54}$ bajo 1 % y $\bar R$ bajo $L(e)$. Se ordenan por $J$.
2. **Etapa 2 (certificado, $M=200$ escenarios nuevos).** Se toman las 5 mejores y se revisan (R1)–(R4) **con cota**. Si ninguna certifica, se prueban 10, 20 y 40 más (hasta 4 rondas). Se elige la certificada de menor $J$.
3. **Si ninguna certifica**, se recomienda la más segura (menor cota de $T^{70}$) y se marca como **no certificada**.

# 8. Valores usados

| Parámetro | Valor |
|:--|:--|
| Escenarios | $N=20$ (filtro), $M=200$ (certificado); confianza 95 % |
| Metas por horizonte | $T^{70}$ ≤ 4 %, $T^{54}$ ≤ 1 %, nominal ≥ 54 mg/dL |
| Rescates | 1,5 al día (ganancia 2, límites 0,2 y 2); al dormir, 0,05 esperados |
| Alarma | CGM bajo 75 mg/dL (70 de noche) y pronóstico bajo 70 en los próximos 30 min, en 3 lecturas seguidas |
| Revisiones | Cada 30 min; esperar es una acción más |
| Tope y anclaje | La dosis no supera la receta titulada (×1,0); ICR y CF entre 0,8 y 1,25 veces los titulados |
| Escenarios (desv. log) | Gramos 0,25; $f$ 0,2; $\tau_m$ 0,25; ejercicio 0,15; $p_1,p_3$ 0,25 |

# Parte II. El ajuste de los parámetros del gemelo

# 9. Qué se ajusta y qué queda fijo

El gemelo de Deichmann tiene unos 40 parámetros, pero el CGM solo permite determinar unos pocos. Se ajustan por mínimos cuadrados contra las lecturas del sensor [`t1dsim/fit.py`]:

| Símbolo | Significado | Cotas |
|:--|:--|:--|
| $p_1$ | Efectividad de la glucosa [1/min] | 0 a 0,05 |
| $p_3$ | Sensibilidad a la insulina [mL/(μU·min²)] | $10^{-6}$ a $10^{-4}$ |
| $G_b$ | Glucosa basal [mg/dL] | 30 a 250 |
| $f_j$ | Fracción absorbida de la comida $j$ | 0 a 3 |
| $\tau_j$ | Tiempo de máxima aparición de la comida $j$ [min] | 10 a 150 |

**Queda fijo:**

- **En sus valores poblacionales:** los parámetros del ejercicio y de la cinética de la insulina.
- **Según lo que se conoce de la persona:** el peso, la basal (y con ella la insulina basal $I_b$, desde el equilibrio), y las dosis, los gramos anotados y la actividad del reloj (estos tres son entradas registradas).

Cada comida $j$, anotada con $D_j$ gramos en el minuto $t_j$, entra al modelo como

$$
R_a(t)=\sum_j f_j\,D_j\,\frac{t-t_j}{\tau_j^{2}}\,e^{-(t-t_j)/\tau_j}\qquad (t\ge t_j).
$$

Por eso $f_j$ corrige un error en los gramos anotados ($f_j>1$: comió más de lo anotado) y $\tau_j$ corrige una absorción más rápida o más lenta.

# 10. El problema de ajuste de una ventana

**Notación.**

| Símbolo | Significado |
|:--|:--|
| $d=1,\dots,w$ | Días de la ventana ($w=3$ para el gemelo dosificador) |
| $y_{dk}$ | Lectura $k$ del CGM el día $d$ (solo las medidas, sin interpolar) |
| $\hat y_{dk}(\theta)$ | La glucosa del sensor simulada en ese minuto ($G_{\text{cgm}}$, con el retardo del sensor) |
| $\theta$ | Todo lo que se ajusta: $(p_1,p_3)$ comunes a la ventana; $G_{b,d}$ de cada día; $(f_{dj},\tau_{dj})$ de cada comida |
| $\sigma=12$ mg/dL | Escala del error del sensor |
| $f_{\text{ref}}=1$, $\tau_{\text{ref}}=45$ min | Comida «típica» hacia la que tira el resorte |
| $\sigma_f$ = 0,3 y $\sigma_\tau$ = 0,4 | Fuerza del resorte (desviación de $f$ y de $\ln\tau$) |

**Problema** (gemelo dosificador, decisión M12b):

$$
\boxed{\ \min_{\theta}\ \
\underbrace{\sum_{d=1}^{w}\sum_{k}\big(\hat y_{dk}(\theta)-y_{dk}\big)^2}_{\text{error contra el CGM}}
\ +\
\underbrace{\sigma^2\sum_{d,j}\left[
\Big(\frac{f_{dj}-f_{\text{ref}}}{\sigma_f}\Big)^{2}
+\Big(\frac{\ln\tau_{dj}-\ln\tau_{\text{ref}}}{\sigma_\tau}\Big)^{2}
\right]}_{\text{resorte sobre las comidas}}\ }
$$

sujeto a las cotas de la Sección 9 y a que $\hat y_{dk}(\theta)$ sale de simular el gemelo con las entradas registradas de cada día.

- **Por qué varios días.** Una subida de glucosa se explica igual con más comida ($f$ grande) o con menos sensibilidad ($p_3$ chico). Si $p_1$ y $p_3$ son comunes a 3 días, deben explicar todas las comidas a la vez, y el error típico de $p_3$ baja de 30 % (1 día) a 10 %.
- **Por qué el resorte.** Sin él, cada comida puede «absorber» lo que no explica $p_3$. El resorte cobra por alejarse de la comida típica. Dividir todo por $\sigma^2$ muestra que es un ajuste de máximo a posteriori: el error del CGM se mide en unidades de $\sigma$ y cada $f$ y $\ln\tau$ tiene una distribución previa normal.

**Cómo se resuelve.**

- **Método:** `scipy.optimize.least_squares`, de región de confianza con cotas (`trf`), desde 3 puntos de partida: la población ($p_1,p_3$ poblacionales, $G_b=120$) y 2 al azar. Se queda el de menor costo.
- **Escala:** $p_3$ se ajusta en escala logarítmica, $\ln(p_3/10^{-5})$, y los demás se escalan para que sean números de orden 1.
- **Jacobiano:** se calcula por diferencias finitas, con todas las perturbaciones simuladas en un solo lote.
- **Incertidumbre:** la covarianza aproximada es $\hat s^{2}\frac{1+\rho}{1-\rho}(J^\top J)^{+}$, con $\hat s^2$ la varianza de los residuos y $\rho$ su autocorrelación (las lecturas seguidas no son independientes).
- **Comidas sospechosas:** se marcan las de $f_j>2$ o en una cota, y no se usan para la absorción de referencia.

# 11. Dos gemelos: uno pronostica, otro dosifica

| | Gemelo **pronosticador** (D11) | Gemelo **dosificador** (M12b) |
|:--|:--|:--|
| Para qué | Predecir la glucosa del día siguiente (validación contra la persistencia) | Decidir dosis en el MPC |
| Datos | 1 ventana de 14 días | 28 días de historial: 9 ventanas de 3 días (días 1–3, 4–6, …, 25–27) |
| Comidas | Un solo $f$ y un solo $\tau$ para todas (no se conocen las comidas futuras) | Cada comida con su $f_j,\tau_j$, con resorte |
| $G_b$ | Uno para los 14 días | Uno por día |
| Resultado | Los valores ajustados | La **mediana** de las 9 ventanas para $p_1$, $p_3$ y $G_b$; $f$ y $\tau$ de referencia = mediana de las comidas no sospechosas |

**Por qué dos.** Con gramos anotados imprecisos y un solo $f$, el ajuste concluye que la comida y la insulina explican poco, y $p_3$ se achica (**atenuación**). En HUPA-0027, $p_3$ vale 1,7·10⁻⁶ con D11 y entre 5·10⁻⁶ y 7·10⁻⁶ con comidas libres. Ese $p_3$ chico sirve para pronosticar, pero un gemelo con él cree que la insulina casi no baja la glucosa y pediría dosis mayores.

**Qué se hace con el gemelo dosificador.** Se ajusta **una vez** y no se reajusta durante la evaluación. Durante el día, lo que cambia lo sigue el filtro de Kalman con $d$ (perturbación) y $s$ (sensibilidad relativa: el producto $p_3 s$). Con el gemelo se calibra la **calculadora del gemelo**: se busca en una grilla de $\text{ICR}=500/\text{TDD}$ multiplicado por factores de 0,15 a 2, y luego de $\text{CF}=1800/\text{TDD}$ por factores de 0,35 a 2,8, en 4 días de calibración (sin ejercicio, aeróbico suave, aeróbico intenso e intervalos), la de más TIR con tiempo bajo 70 menor que 4 % [`mpc/calibration.py`]. Esa calculadora, anclada entre 0,8 y 1,25 veces la receta titulada, es la política base del MPC.

**La receta titulada** [`mpc/practice.py: titrate`]. Simula al equipo clínico. Parte de $\text{ICR}=500/\text{TDD}$ y $\text{CF}=1800/\text{TDD}$, con $\text{TDD}=2\times$ basal. Cada semana mira el CGM:

- Si el tiempo bajo 70 supera 4 % o el tiempo bajo 54 supera 1 %, baja la dosis (paso ×1,3).
- Si no, y el tiempo sobre 180 supera 25 %, la sube.
- Si cumple todo, la deja y termina.

El paso se achica ($\sqrt{\cdot}$) cuando cambia de sentido, y hay a lo más 12 visitas.

# 12. Cómo se hizo en cada mundo de la prueba final

En los tres mundos cada persona sigue el mismo orden [`mpc/practice.py: prepare`]: el equipo titula la receta, la persona vive 28 días de historial con esa receta, se ajusta el gemelo dosificador y se calibran las calculadoras. Lo que cambia es de dónde sale la persona y qué se ajusta.

**Lo que queda registrado de cada día del historial** (como en la plataforma real):

- Las lecturas del CGM de la persona.
- Los gramos anunciados, con el error de la foto, a una hora aproximada ($\pm10$ min).
- Los bolos inyectados, y los rescates y colaciones recomendados, exactos.
- El peso, la basal y la actividad del reloj.
- Lo que **no** queda registrado: en un 30 % de los días hay una colación de 10–25 g sin anunciar ni bolo.

**UVA/Padova (simglucose).** La persona es un paciente del modelo UVA/Padova, sorteado alrededor de los pacientes virtuales publicados (población amplia), y sin ejercicio. Su fisiología es **otra** que la del gemelo, así que no existen «parámetros verdaderos» de Deichmann que recuperar. El gemelo dosificador se ajusta con las 9 ventanas de 3 días de su historial, partiendo de los valores poblacionales. Como no hay ejercicio, la actividad es cero y los parámetros del ejercicio no influyen. La calidad del gemelo se mide comparando el ICR y el CF de la calculadora calibrada en el gemelo con los de la receta titulada.

**mGIPsim (Hovorka extendido).** El procedimiento es el mismo, pero la persona es un adulto del modelo de Hovorka de py-mgipsim, también sorteado alrededor de sus pacientes publicados, y el historial incluye días de los 5 tipos de sesión. La frecuencia cardíaca de mGIPsim entra al gemelo por la conversión FC → %VO₂máx → cuentas (modificación 1), y los parámetros del ejercicio del gemelo quedan en sus valores poblacionales: la diferencia de fisiología del ejercicio no se corrige con el ajuste, y por eso mGIPsim es la prueba más dura. El residuo anaeróbico no se ajusta a mGIPsim: el MPC recibe una biblioteca de sesiones previas sorteada ($A$ y $T$ en rangos fijos).

**Deichmann (cohorte).** Aquí **no hay ajuste**. El gemelo del MPC son los parámetros nominales de la persona en el mismo modelo de Deichmann. La persona «real» de cada día parte de ellos con:

- $p_1$ y $p_3$ multiplicados por una lognormal de desviación 0,25, y $G_b$ más un ruido normal de desviación 10 mg/dL;
- los efectos ocultos que el gemelo no conoce: contrarregulación por glucagón, sensibilidad que cambia en el día, absorción de insulina acelerada por el ejercicio y un sensor más ruidoso.

La receta titulada se obtiene igual que en los otros mundos (12 semanas como máximo) y las calculadoras se calibran en el gemelo. Como el MPC conoce la estructura del modelo y el centro de los parámetros, este mundo es **optimista**: se reporta aparte y no cuenta para concluir.

| Mundo | Persona | ¿Se ajusta el gemelo? | Con qué |
|:--|:--|:--|:--|
| UVA/Padova | Otro modelo, sin ejercicio | Sí (dosificador, M12b) | 28 días de historial, 9 ventanas de 3 días, mediana |
| mGIPsim | Otro modelo, con ejercicio | Sí (dosificador, M12b) | Igual; el ejercicio queda con valores poblacionales |
| Deichmann | Mismo modelo + efectos ocultos | No | Parámetros nominales de la persona |
