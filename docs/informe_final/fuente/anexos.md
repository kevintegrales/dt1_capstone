## **Anexo A. Detalles del gemelo digital y del MPC**

### **A.1 Ajustes al modelo de Deichmann**

El modelo de Deichmann et al. (2023) recibe la actividad física como cuentas de acelerómetro por minuto, que se relacionan linealmente con la intensidad relativa del ejercicio (%VO₂máx). Como el artículo señala que acelerometría, %VO₂máx y frecuencia cardíaca son linealmente dependientes, el modelo se alimenta con la frecuencia cardíaca del paciente, convirtiéndola a esa escala con la relación de Swain y Leutholtz (1997) e invirtiendo la recta del artículo. El sensor CGM se modela como un retardo de primer orden de 10 minutos más ruido, siguiendo los modelos de error de sensor de Breton y Kovatchev (2008), con muestreo cada 5 o 15 minutos y recorte a 40–400 mg/dL. La insulina basal de acción prolongada se aproxima como una tasa constante y cada bolo como un pulso de 1 minuto. El ejercicio anaeróbico (intervalos y fuerza), que el modelo no cubre, se representa como un residuo empírico: un escalón de altura $A$ que se apaga con escala $T$, ajustado por mínimos cuadrados a las sesiones de la persona.

Las ecuaciones del modelo no se cambiaron. Lo único nuevo es un término $d(t)$ en la ecuación de la glucosa en plasma, que vale cero salvo que el filtro lo use, y la sensibilidad relativa $s$, que multiplica a $p_3$ (vale 1 por defecto):

$$\frac{dQ_1}{dt} = (\text{ecuación original de Deichmann et al., 2023}) + d(t).$$

Otros efectos que el modelo omite, como la contrarregulación por glucagón (Dalla Man et al., 2014), la variación diaria de la sensibilidad a la insulina (Visentin et al., 2018) y el efecto del ejercicio sobre la absorción de la insulina (Frank et al., 2018), no se incluyeron en el modelo con que el MPC decide, sino solo en el mundo de diseño (Sección 5.7), para comprobar que funciona aunque su modelo no los conozca.

**Parámetros que se ajustan.** Se estiman la efectividad de la glucosa $p_1$, la sensibilidad a la insulina $p_3$, la glucosa basal $G_b$ y, por comida, la fracción absorbida $f$ y el tiempo de máxima aparición $\tau_m$, por mínimos cuadrados contra las lecturas del sensor (considerando su retardo). Un «resorte» tira a $f$ y $\tau_m$ hacia valores de referencia para que el ajuste no explique toda subida con la comida. Los parámetros del ejercicio y de la cinética de la insulina quedan en sus valores poblacionales, porque el CGM por sí solo no permite determinarlos.

### **A.2 Filtro de Kalman *unscented***

El filtro estima $z = (X, Q_1, Q_2, G_{\text{cgm}}, d, s)$; los 11 estados de la insulina y del ejercicio se reconstruyen simulando con lo registrado. En el lazo cerrado supone que cada lectura trae un error típico de 10 mg/dL ($R = 10^2$) y que el modelo suma a la glucosa unos 2 mg/dL de incertidumbre cada 5 minutos. Mientras la predicción sea más precisa que la lectura, la ganancia para la glucosa es menor que 1/2: una lectura aislada que salta 20 mg/dL la mueve menos de 10. Lo que el filtro sí sigue es un desvío que se repite, porque $d$ lo explica en pocas lecturas. Con datos reales, leídos cada 15 minutos, se le cree más a la lectura, a propósito ($R = 4^2$, decisión M19). La versión *unscented* elige 13 estados de prueba (puntos sigma) repartidos según la incertidumbre actual, los simula con el gemelo completo y con esos resultados calcula la nueva estimación y su incertidumbre. Si las lecturas contradicen al filtro de forma extrema tres veces seguidas, este se reinicia.

### **A.3 Ciclo y formulación del MPC**

![](fig/ciclo.png){width=6.5in}

**Figura A.1.** Funcionamiento del MPC en producción: ante cada evento, el gemelo estima el estado y simula las opciones seguras, y la aplicación muestra la mejor; la decisión final es del paciente.

**Escenarios.** Cada escenario $\omega$ sortea, con números aleatorios comunes a todas las acciones: el error de la foto de la comida (factor log-normal con $\sigma = 0{,}25$); la absorción ($f$ y $\tau_m$ log-normales con $\sigma = 0{,}2$ y $0{,}25$); el ejercicio real (intensidad y duración multiplicadas por $e^{\mathcal{N}(0,\,0{,}15)}$); los parámetros ($p_1$ y $G_b$ de su intervalo y $p_3 s$ de la estimación del filtro); el estado actual (de la covarianza del filtro); y el residuo anaeróbico. El escenario 0 es el nominal.

**Política base.** Después de la acción, cada escenario sigue con la calculadora de la persona: bolos de las comidas anunciadas con las reducciones de Riddell et al. (2017), carbohidratos antes del ejercicio, colación al dormir si el CGM está bajo 120 mg/dL y la regla de rescate de 15 g si el CGM baja de 70 mg/dL. Las correcciones quedan apagadas.

**Selección y certificación.** Todas las acciones se evalúan en $N = 20$ escenarios, filtrando por la media; las mejores se certifican con $N = 200$ escenarios nuevos, en rondas crecientes de 5, 10, 20 y 40 candidatas. Si nada certifica, se recomienda la acción más segura y se marca como no certificada. La restricción original del Informe de Avance usaba en cambio la probabilidad de un evento (al menos 15 minutos seguidos bajo 70) con la cota de Clopper–Pearson al 95 % sobre $k$ escenarios con evento de $n$, $P = \sup\{p : \Pr[\text{Bin}(n,p) \le k] \ge 0{,}05\}$, que con $k = 0$ es cercana a $3/n$; se descartó por demasiado prudente (Tabla 5.2).

**Escudo de seguridad.** No corregir si el CGM está bajo 90 mg/dL o la pendiente es menor que −1 mg/dL/min; corregir solo sobre 150 mg/dL; 120 minutos desde el último bolo para corregir; insulina activa de corrección ≤ 0,7 veces la basal diaria; ≤ 6 bolos al día, reservando inyecciones para las comidas que faltan; ≤ 2 colaciones al día sin contar rescates; y ningún bloqueo del bolo de una comida ni de un rescate.

**Presupuesto de rescates.** Con $R = 1{,}5$ rescates por día, $r(t)$ los ya comidos, $T_{\text{rest}}(t)$ los minutos que quedan del día y $H$ el horizonte, el tope de rescates esperados en el horizonte reparte lo que queda en proporción al tiempo, con una holgura $g = 2$:

$$\rho(t) = \operatorname{clip}\!\left(g \cdot \max\{R - r(t),\,0\}\cdot\frac{H}{\max\{T_{\text{rest}}(t),\,60\}},\; 0{,}2,\; 2\right).$$

La certificación exige que la cota superior al 95 % de los rescates esperados no supere $\rho(t)$; en la decisión de la hora de dormir el tope es $\min\{\rho(t),\,0{,}05\}$.

**Anclaje y tope de dosis.** La política base usa $\text{ICR} \leftarrow \operatorname{clip}(\text{ICR},\,0{,}8\,\text{ICR}_{\text{tit}},\,1{,}25\,\text{ICR}_{\text{tit}})$, y lo mismo para el CF, donde «tit» es la terapia titulada. En una comida de $g$ gramos la dosis máxima es $\lceil b_{\text{tit}}(g, G, \text{IOB}) \rceil$, con $b_{\text{tit}}$ el bolo que daría la receta titulada con sus reducciones por ejercicio; en una revisión o al dormir, $\lfloor \max\{0,\,(G - G_{\text{obj}})/\text{CF}_{\text{tit}} - \text{IOB}\} \rfloor$.

**Insulina activa.** El asistente calcula la IOB con la curva del propio gemelo: tras un bolo queda la fracción que sigue bajo la piel, con los parámetros de absorción de la persona; con los valores por defecto queda 28 % a las 3 horas y 10 % a las 5 horas. Solo cuenta los bolos registrados, no la basal.

## **Anexo B. Variante con aprendizaje reforzado**

En el aprendizaje reforzado (RL), un **agente** aprende una **política**: una red neuronal que, dada la situación del paciente, elige qué recomendar. Se formuló como un proceso de decisión por eventos (semi-Markov): cada paso del ambiente es una decisión y, entre decisiones, el simulador avanza solo. Cada episodio es un día (6:00 a 6:00) de un paciente, con aleatorización del paciente, del tipo de día (sin ejercicio, aeróbico suave o intenso, intervalos, fuerza), de las comidas (hora, tamaño, absorción, error de la foto), del ejercicio real, de los parámetros alrededor del gemelo y del ruido del sensor. El paciente de entrenamiento usa el modelo con que planifica el MPC: los efectos ocultos quedan solo para evaluar, igual que para el MPC.

**Observación.** Solo lo registrado, nunca el estado interno del modelo: CGM de las últimas 3 horas y su pendiente, insulina y carbohidratos activos expresados en mg/dL equivalentes (con el CF y el ICR del paciente), tipo de evento, comida anunciada y bolo de la calculadora, ejercicio planificado y reciente, hora del día, tiempo desde el último bolo, lo usado del stock del día y los parámetros de la calculadora.

**Acción.** Una acción discreta que codifica la dosis como ajuste residual sobre la calculadora, $\text{dosis} = \text{base} + \Delta$ con $\Delta \in \{-3,\dots,+3\}$ U; los carbohidratos extra, $\{0, 10, 15, 20, 30, 45\}$ g; y, en las comidas, el instante del bolo, $\{0, 15, 30\}$ min. Son $7 \times 6 \times 3 = 126$ acciones. La máscara deja solo las que tienen sentido en el evento y las que permite el escudo de seguridad del MPC (MaskablePPO).

**Recompensa.** En horas,

$$r_k = -h_{>180} - \lambda_1 h_{<70} - \lambda_2 h_{<54} - \lambda_3 \cdot \text{rescate} + \gamma\,\Phi(o_{k+1}) - \Phi(o_k),$$

con $\Phi = -c\cdot$(riesgo de Kovatchev del CGM), un término de *shaping* basado en potencial que no cambia la política óptima (Ng et al., 1999). Los multiplicadores $\lambda$ los ajusta el entrenamiento (PPO-Lagrangiano) para cumplir las metas de tiempo bajo 70, bajo 54 y rescates al día.

**Entrenamiento y versiones.** Se partió imitando a la calculadora (60 000 decisiones) y se siguió con PPO-Lagrangiano y un currículo que ensancha la variedad de parámetros. La v1 se entrenó con los 6 pacientes de diseño (500 000 decisiones); la v2 y la v4 agregaron 100 pacientes de una población amplia (la v2 con un error de normalización que la v4 corrige); la v3 usó multiplicadores por paciente; los *presets* son cinco políticas, una por tipo de paciente según $p_1$ y $p_3$; y la v1-K es igual a la v1, pero con el riesgo de Kovatchev como recompensa. Todo corrió en 4 núcleos de CPU, sin GPU, en unas 5,5 horas (unas 3 horas y 20 minutos de entrenamientos). La evaluación se hizo en los mismos días y con la misma función de simulación que el MPC, en mundos que el RL no vio al entrenar (Sección 6.7).
