El modelo desarrollado es un **asesor de dosificación**: ante cada **evento** (anuncio de una comida, ejercicio planificado, revisión periódica cada 30 minutos, alarma de glucosa baja u hora de dormir) recomienda una dosis de insulina rápida, una porción de carbohidratos o ninguna de las dos, e indica cuándo aplicarla. Su objetivo es, primero, **evitar la hipoglicemia** (a lo más 4 % del tiempo bajo 70 mg/dL y 1 % bajo 54 mg/dL) y, cumplido eso, **maximizar el tiempo en rango** (TIR, 70–180 mg/dL), según el consenso internacional de tiempo en rango (Battelino et al., 2019). Se supuso que el paciente decide si aplica cada recomendación (humano en el lazo), que inyecta la insulina rápida con lápiz en dosis discretas, que su insulina basal es fija, que las sesiones de ejercicio son planificadas y que los parámetros del ejercicio, no estimables solo con CGM, quedan en valores poblacionales. Todos los resultados de control de este informe son simulados: el asistente nunca dosificó insulina a una persona, y con datos reales solo se evaluó el pronóstico de la glucosa.

La herramienta con que se compara es la **calculadora de bolo**, la regla que usan hoy los pacientes:

$$\text{bolo} = \frac{\text{carbohidratos}}{\text{ICR}} + \frac{G - G_{\text{obj}}}{\text{CF}} - \text{IOB},$$

donde el ICR indica cuántos gramos cubre una unidad, el CF cuánto baja la glucosa una unidad y la IOB es la insulina de bolos anteriores que aún actúa. Cuando no hay una titulación clínica, el ICR y el CF se estiman con las reglas empíricas $\text{ICR} = 500/\text{TDD}$ y $\text{CF} = 1800/\text{TDD}$ (o $1500/\text{TDD}$), con TDD la dosis diaria total. Es simple y transparente, pero no mira hacia adelante: no sabe que en dos horas viene una sesión de ejercicio ni que una corrección antes de dormir puede terminar en una hipoglicemia nocturna.

## **5.1 Enfoque y estrategia de solución**

Las decisiones se toman en base a un **gemelo digital**: un simulador fisiológico de la glicemia, personalizado con los datos del paciente, que permite probar una acción en el computador antes de aplicarla en el cuerpo. La estrategia principal es un **control predictivo basado en modelo** (MPC), que en cada evento simula en el gemelo las acciones posibles bajo cientos de futuros inciertos y recomienda la mejor entre las seguras. Como alternativa, se implementó una política de **aprendizaje reforzado** (RL) entrenada sobre el mismo simulador (Sección 5.6 y Anexo B). La Figura 5.1 resume la estrategia de solución en notación BPMN; sus cinco pasos se describen a continuación.

![](fig/bpmn.png){width=6.9in}

**Figura 5.1.** Estrategia de solución en BPMN. «×»: decisión; «+»: tareas en paralelo.

**(1)** El paciente registra comidas, insulina y ejercicio en la plataforma web del equipo, junto con su CGM y Strava (Sección 3). **(2)** Se limpian los datos y se excluyen los días con huecos, que harían al simulador atribuir mal las variaciones de glucosa. **(3)** Se calibra el gemelo y, si no predice bien la glicemia (raíz del error cuadrático medio, RMSD, de 25 mg/dL o más; umbral usado por Deichmann et al., 2023), se corrige; con el gemelo válido se construyen en paralelo la calculadora de bolo (la línea base clínica), el MPC y la política de RL. **(4)** Todas se validan en los mismos escenarios (Sección 5.7): si alguna supera a la calculadora, se recomienda; si no, se revisan los supuestos y se reporta como hallazgo. **(5)** Se entrega la estrategia y un reporte final.

Se eligió el MPC como estrategia principal porque no necesita entrenamiento ni muchos datos (funciona con un solo paciente), usa directamente el modelo personalizado, es explicable (cada sugerencia trae su trayectoria prevista) y el espacio de acciones permite una búsqueda exhaustiva. La analogía es la de un jugador de ajedrez que, antes de mover una pieza, imagina varias respuestas del rival y descarta las jugadas que pierden en alguna. El asistente tiene tres piezas: **(i)** el gemelo digital, que describe cómo la glucosa de esta persona responde a la insulina, a la comida y al ejercicio; **(ii)** un filtro que, con cada lectura del sensor, corrige lo que el gemelo cree sobre el estado actual de la persona; y **(iii)** el planificador MPC. La Figura 5.2 muestra una de sus decisiones.

![](fig/decision.png){width=5.6in}

**Figura 5.2.** Una decisión del MPC ante una comida de 45 g. Cada banda es el 80 % de los escenarios simulados. La calculadora calibrada en el gemelo habría puesto 18 U; el MPC elige 9 U porque la cola baja de los escenarios con 18 U se acerca a la hipoglicemia. Es un ejemplo de la etapa de diseño, antes del tope de dosis (Sección 5.4), en una persona virtual con los parámetros ajustados de HUPA-0027; las dosis no son clínicamente representativas.

## **5.2 Gemelo digital: modelo de Deichmann**

Se utilizó el modelo de Deichmann et al. (2023): un sistema de ecuaciones diferenciales ordinarias con 14 estados que extiende el modelo mínimo de dos compartimentos de Cobelli et al. (1999). Recibe las dosis de insulina, los carbohidratos y la actividad física, y entrega la glucosa en sangre minuto a minuto. Además de la cinética de la insulina subcutánea y la absorción de carbohidratos, captura los efectos del ejercicio que importan al dosificar: el aumento agudo del consumo y la producción de glucosa; el aumento de la sensibilidad a la insulina por horas después de la sesión, causa de la hipoglicemia tardía; y el agotamiento del glucógeno en sesiones intensas y largas. Se prefirió a UVA/Padova (comercial; Dalla Man et al., 2014) y a simglucose (sin ejercicio; Xie, 2018) porque es el único modelo abierto y validado que incluye el ejercicio, y sus autores ya lo personalizaron con datos reales de pacientes con DT1.

Primero se reprodujo tal cual: se tomó el código oficial de los autores y se verificó que la implementación propia entrega lo mismo, con una diferencia máxima de $10^{-5}$ mg/dL con el integrador de referencia y de 0,09 mg/dL con el integrador rápido. Así, si algo falla después, se sabe que no está en la base. Luego se hicieron las modificaciones de la Tabla 5.1. Las cuatro primeras son los ajustes planeados en el Informe de Avance, la quinta estaba en su Anexo A.1 y las dos últimas surgieron del trabajo. Las ecuaciones del modelo de Deichmann no se cambiaron: lo único nuevo dentro de ellas es una perturbación $d(t)$, que vale cero salvo que el filtro la use (Anexo A).

**Tabla 5.1.** Modificaciones al modelo de Deichmann.

| # | Modificación | Motivo |
|:--|:--|:--|
| 1 | Ejercicio desde la frecuencia cardíaca: FC → %VO₂máx (Swain y Leutholtz, 1997) → cuentas de acelerómetro, invirtiendo la recta del artículo | El modelo se calibró con acelerometría y los datos disponibles traen FC |
| 2 | Sensor CGM: retardo de primer orden de 10 min, ruido de Breton y Kovatchev (2008), muestreo cada 5 o 15 min y recorte a 40–400 mg/dL | El modelo entrega glucosa en sangre; el sensor mide la intersticial, atrasada y con ruido |
| 3 | Lápiz y basal constante: bolo como pulso de 1 min; basal de acción lenta como tasa fija | Los usuarios no usan bomba |
| 4 | Integrador Runge-Kutta de orden 4, paso fijo de 1 min, vectorizado y compilado | El MPC necesita miles de simulaciones por decisión |
| 5 | Residuo anaeróbico: un escalón de altura $A$ que se apaga con escala $T$, ajustado a las sesiones de la persona | El modelo no cubre intervalos ni fuerza |
| 6 | Perturbación $d(t)$ en la ecuación de la glucosa y sensibilidad relativa $s$ que multiplica a $p_3$ (valen 0 y 1 por defecto) | Para que el filtro absorba comidas no registradas y cambios de sensibilidad durante el día |
| 7 | Personalización en ventanas de varios días con un «resorte» sobre las comidas, y una versión para pronosticar (D11) | Con un solo día, $p_3$ queda mal determinada |

Con esto el simulador es rápido: probar 198 acciones en 20 escenarios a 6 horas toma 0,45 s en 4 núcleos, y en un núcleo la mediana es de 0,1–0,15 s por decisión.

## **5.3 Personalización del gemelo y filtro de Kalman**

**Qué se ajusta.** De unos 40 parámetros del modelo, el CGM solo permite determinar unos pocos. Como en el artículo de Deichmann, se estiman por mínimos cuadrados contra las lecturas del sensor la efectividad de la glucosa ($p_1$), la sensibilidad a la insulina ($p_3$), la glucosa basal ($G_b$) y la absorción de cada comida (fracción absorbida $f$ y tiempo de máxima aparición $\tau_m$). Los parámetros del ejercicio y de la cinética de la insulina quedan en sus valores poblacionales (Anexo A). Tres hallazgos cambiaron lo planeado en el Informe de Avance, que proponía ajustar con un día y reajustar cada 24 horas:

- **Un día no alcanza.** Una subida de glucosa se explica igual con más comida o con menos sensibilidad. Con un día, el error típico de $p_3$ es 30 %; con 3 días juntos y un resorte que tira las comidas hacia lo típico, baja a 10 %.
- **Para pronosticar, el ajuste debe parecerse al pronóstico (decisión D11).** Al pronosticar el día siguiente no se sabe cuánto absorberá cada comida, así que D11 ajusta 14 días juntos con $p_1$, $p_3$ y un solo $G_b$, $f$ y $\tau_m$ para toda la ventana. En HUPA-0027 el error al predecir el día siguiente bajó de 52,8 a 35,4 mg/dL.
- **El $p_3$ que mejor pronostica no sirve para dosificar (decisión M12b).** Como los gramos anotados son imprecisos, con un solo $f$ el ajuste concluye que la comida (y también la insulina) explican poco: $p_3$ se atenúa. En HUPA-0027 vale $1{,}7\cdot10^{-6}$ con D11 y $5$–$7\cdot10^{-6}$ con comidas libres. Un gemelo con el $p_3$ atenuado cree que la insulina casi no baja la glucosa y pediría dosis mayores. Por eso hay dos juegos de parámetros: el de D11 pronostica y el de comidas libres (ventanas de 3 días, cada comida con su $f$ y $\tau_m$ sujetos al resorte, y la mediana de las ventanas) dosifica.

**Qué se actualiza y cada cuánto.** El MPC no se «titula»: lo que se titula es la receta. En la prueba final cada pieza tiene su ritmo. La **receta titulada** (ICR y CF de la terapia habitual) la decide el equipo clínico: en la simulación parte de las reglas 500/1800 y se ajusta en hasta 12 visitas semanales mirando el tiempo bajo 70 y sobre 180; después queda fija, y el MPC la usa como ancla y tope de dosis (Sección 5.4). La **basal** es fija e igual en todas las estrategias. El **gemelo** se ajusta una sola vez con los 28 días de historial vividos con la receta titulada (9 ventanas de 3 días y la mediana). El **filtro de Kalman** se actualiza con cada lectura del CGM. Las **decisiones del MPC** se toman en cada evento. En la práctica el orden sería el mismo: el equipo titula la receta, el gemelo se ajusta con las últimas semanas de registros, y el filtro y el MPC corren en línea.

**El filtro de Kalman.** El CGM no mide directamente el estado interno del modelo. Para estimarlo se usa un filtro de Kalman *unscented*. La idea se entiende con un auto: para saber dónde va hay dos fuentes imperfectas, la física (si iba a 60 km/h hacia el norte, un minuto después debería estar 1 km más al norte) y un GPS con algunos metros de error. El filtro predice con la física, compara con el GPS y corrige la predicción solo una parte de la diferencia; además infiere la velocidad, que no se mide. En el asistente, la física es el gemelo y el GPS es el CGM. Los 11 estados de la insulina y del ejercicio dependen solo de lo registrado (dosis, basal, FC), así que se reconstruyen simulando. El filtro estima seis cantidades, $z = (X, Q_1, Q_2, G_{\text{cgm}}, d, s)$: la acción de la insulina ya puesta ($X$), la glucosa en plasma y en tejidos ($Q_1$, $Q_2$), la glucosa que ve el sensor con su retardo ($G_{\text{cgm}}$), una perturbación que absorbe lo que el registro no explica, como una colación no anotada ($d$), y la sensibilidad relativa a la insulina del día ($s$, con $p_3 s$ en lugar de $p_3$). Cada 5 minutos predice con el gemelo y, al llegar la lectura, mueve su estimación una fracción $K$ de la sorpresa (la ganancia de Kalman):

$$K \approx \frac{\text{incertidumbre de la predicción}}{\text{incertidumbre de la predicción} + \text{ruido de la lectura}}.$$

La sorpresa se reparte entre las seis cantidades según cuánto se relaciona cada una con la lectura: si la glucosa sube más de lo previsto durante varias lecturas, una parte va a $d$ («algo entró») y otra a $s$ («la insulina hace menos efecto»). Así el MPC aprende durante el día que puede dosificar más o menos. La versión *unscented* se usa porque el gemelo no es lineal: en vez de aproximarlo por una recta, el filtro simula 13 estados de prueba (puntos sigma) repartidos según la incertidumbre actual. Si las lecturas lo contradicen de forma extrema tres veces seguidas, se reinicia (Anexo A).

## **5.4 Estrategia principal: MPC sobre el gemelo**

El MPC, en cada evento, simula en el gemelo la glucosa bajo cada acción posible y recomienda la mejor entre las seguras; solo se aplica esa y, en el evento siguiente, el ciclo se repite con datos nuevos (Figura A.1, en el Anexo A). Decide en cinco tipos de evento: al anunciar una comida (con los gramos estimados por foto), antes del ejercicio, en una revisión cada 30 minutos (donde «esperar» es una acción más), ante una alarma de glucosa baja y a la hora de dormir. En cada uno:

- **Enumera las acciones** $a = (\text{dosis}, \text{carbohidratos}, \delta)$: dosis en pasos de 1 U desde 0 hasta el tope de dosis, carbohidratos de 0, 10, 15, 20, 30 o 45 g y, en las comidas, el instante del bolo $\delta$ (ahora, en 15 o en 30 minutos). En una alarma solo hay dos acciones: esperar o un rescate de 15 g.
- **Descarta con el escudo de seguridad** las que violan reglas fijas: no corregir con el CGM bajo 90 mg/dL o bajando, corregir solo sobre 150 mg/dL, 2 horas entre correcciones, y topes de insulina activa, de inyecciones y de colaciones diarias. El escudo nunca bloquea el bolo de una comida ni un rescate.
- **Simula cada acción en $N$ escenarios** que sortean el error de la foto, la absorción, el ejercicio real, los parámetros de la persona y su estado actual (desde la incertidumbre del filtro), en un horizonte $H$ de 5 horas (hasta la mañana si es la hora de dormir). Después de la acción, las decisiones futuras dentro del horizonte las toma una **política base**: la calculadora con las reducciones por ejercicio de Riddell et al. (2017) y la regla de rescate. Así cada acción se evalúa en un día realista y no como si después no se hiciera nada; solo se decide la acción de ahora.
- **Elige la acción** que resuelve

$$\min_{a \in \mathcal{A}_{\text{escudo}}} \; J(a) = \frac{1}{N}\sum_{\omega=1}^{N} \int_0^H \mathbb{1}\{G_\omega(t;a) > 180\}\,dt$$

$$\text{s.a.}\quad \bar{x}_{70}(a) + t_{0{,}95,\,N-1}\,\frac{\hat{\sigma}_{70}(a)}{\sqrt{N}} \le 4\,\%, \qquad \mathbb{E}[\text{TBR}_{54}(a)] \le 1\,\%, \qquad G_0(t;a) \ge 54,$$

donde $G_\omega(t;a)$ es la glucosa simulada en el escenario $\omega$, $\bar{x}_{70}$ y $\hat{\sigma}_{70}$ son la media y la desviación del tiempo bajo 70 mg/dL entre escenarios, $G_0$ es el escenario nominal y $\text{TBR}_{54}$ es el tiempo bajo 54 mg/dL. Además se limita el número esperado de rescates (Anexo A). La hipoglicemia entra como **restricción** y no como un peso arbitrario: primero se asegura la meta y, entre las acciones seguras, se elige la que deja menos tiempo sobre 180 mg/dL, lo que maximiza el tiempo en rango. Todas las acciones se filtran con 20 escenarios y las mejores se **certifican** con 200 escenarios nuevos. Si ninguna certifica, el MPC recomienda la más segura y la marca como no certificada.

**Salvaguardas: anclaje y tope de dosis.** El MPC planifica con un gemelo que nunca es exacto. Si el gemelo cree que la insulina actúa menos de lo que actúa, puede considerar segura una dosis demasiado grande. Para que eso no ocurra se agregaron dos salvaguardas en la etapa final. El **anclaje** impide que la calculadora interna del MPC se aleje de la receta titulada (su ICR y CF quedan entre 0,8 y 1,25 veces los titulados). El **tope de dosis** es la regla principal: el MPC nunca pone más insulina que la receta titulada de la persona (en una comida, la dosis que daría la receta para esos gramos; en una corrección, la que daría su CF). Puede poner menos insulina, adelantarla, retrasarla o recomendar comer, pero no superar lo que el equipo clínico ya probó en esa persona. Su costo es conocido: el MPC no puede ganar tiempo en rango poniendo más insulina que la receta.

**Reglas de la noche.** La versión entregada agrega tres reglas para no despertar a la persona sin necesidad: en la decisión de la hora de dormir exige a lo más 0,05 rescates esperados durante la noche, de noche la alarma suena bajo 70 mg/dL (de día, bajo 75) y hay una colación de 0–20 g reservada para dormir.

## **5.5 Evolución del MPC: de la propuesta a la versión entregada**

La versión entregada no salió de una vez: fue cambiando a lo largo de 34 decisiones numeradas (M1–M34) y de la etapa S0 de las pruebas finales, cada una en respuesta a un problema medido. La Tabla 5.2 resume las más importantes y la Tabla 5.3 da nombre a las versiones que se citan en los resultados.

**Tabla 5.2.** Principales modificaciones del MPC, en orden. Todos los resultados citados son simulados.

| Etapa | Qué cambió | Qué problema resolvía | Evidencia |
|:--|:--|:--|:--|
| Propuesta (M16, M24) | Restricción de probabilidad de un evento de hipoglicemia < 5 %, certificada con Clopper–Pearson | — | TIR 55,2 % contra 72,5 % de la calculadora calibrada: demasiado prudente |
| M26 | Restricción en el tiempo esperado bajo 70 ≤ 4 % y bajo 54 ≤ 1 %, con cota t de Student | La meta clínica es de tiempo, no de eventos | TIR 71,2 %, bajo 70 0,7 % |
| M19, M22, M34 | Filtro que estima la sensibilidad $s$; ajustado con datos reales (HUPA-0027, P001) | El MPC no aprendía que podía dosificar más | El filtro ajustado a personas reales predice mejor |
| M27, M28 | Validación «como en la práctica»: personas fijas, terapia titulada, 28 días de historial y otro simulador | Evaluar en el mismo modelo con que se planifica infla los resultados | Contra la titulada: −3,2 puntos en Deichmann, +3,8 en UVA/Padova |
| M29 | Stock de inyecciones e ingestas del día; experimento del gemelo oráculo | ¿El MPC perdía por el modelo o por el controlador? | Sección 6.6 |
| M30–M33 | Presupuesto de ≤ 1,5 rescates esperados, ≤ 6 bolos y ≤ 2 colaciones al día; regla de rescate que no repite si la glucosa sube; alarma confirmada con 3 lecturas | Las variantes con más TIR pedían 6–10 rescates al día | Carga de rescates realista |
| Fase 3 | Rescate fijo de 15 g en la alarma (el MPC solo elige esperar o rescatar) | El MPC subestimaba el rescate necesario | +2,3 puntos de TIR sin más hipoglicemia |
| S0 | Anclaje a la receta (ICR y CF entre ×0,8 y ×1,25 de la titulada) | En mGIPsim el gemelo creía la insulina varias veces más débil, y su calculadora pedía dosis mucho mayores que la receta | Diagnóstico con personas originales y reservadas de mGIPsim y UVA/Padova |
| S0 | Tope de dosis ×1,0 contra la receta | Con el anclaje solo, el MPC seguía dando dosis mayores que la receta, con mucha hipoglicemia en esas personas | Personas reservadas de mGIPsim, días de ajuste |
| S0 | Reglas de la noche | La persona despertaba en la mitad de las noches | Sección 6.3 |

**Tabla 5.3.** Versiones del MPC según la etapa del proyecto.

| Nombre | Qué es y dónde se usó |
|:--|:--|
| MPC de la propuesta | Restricción de probabilidad de un evento de hipoglicemia (Informe de Avance). Descartado por demasiado prudente |
| MPC v1 | Restricción de tiempo bajo 70 ≤ 4 %, filtro que estima $s$, stock y presupuesto de rescates |
| MPC v2 | MPC v1 con rescate fijo de 15 g y alarma confirmada con 3 lecturas. Estudios con pocos pacientes (fases 3 a 6) |
| MPC v3 | MPC v2 con anclaje y tope de dosis. Comparación y pruebas de robustez de la prueba final |
| **MPC (versión entregada)** | MPC v3 más las reglas de la noche. Resultados principales de la prueba final |

Además se probaron y descartaron: anticipar las comidas habituales, imputar comidas no registradas, una alarma de registro faltante (detecta 38–45 % de los casos pero no mejora el control) y subir el límite de hipoglicemia por decisión a 6 % (mejora el mundo de Deichmann, pero en las personas originales de UVA/Padova la peor llegó a 7,4 % bajo 70).

## **5.6 Alternativa: aprendizaje reforzado**

Como se propuso en el Informe de Avance, se entrenó una **política** de aprendizaje reforzado sobre el mismo simulador, para comparar y explorar una alternativa que pudiera escalar a muchos pacientes. El **ambiente** es el modelo de Deichmann con las modificaciones de la Tabla 5.1, y cada episodio es un día de un paciente. La política decide en los mismos eventos que el MPC (unas 55 decisiones al día) y observa solo lo registrado: el CGM de las últimas 3 horas, la insulina y los carbohidratos activos, la comida anunciada, el ejercicio planificado, la hora y la receta del paciente. Su **acción es un ajuste residual sobre la calculadora**: dosis = calculadora + $\Delta$, con $\Delta \in \{-3,\dots,+3\}$ U, más carbohidratos extra (0–45 g) y el instante del bolo (0, 15 o 30 min); con $\Delta = 0$ reproduce exactamente la calculadora. El **escudo de seguridad del MPC** se usa como máscara de acciones, de modo que la política solo aprende dentro de lo permitido.

La **recompensa** penaliza las horas sobre 180 mg/dL y, con multiplicadores de Lagrange $\lambda$ que el propio entrenamiento ajusta, las horas bajo 70 y bajo 54 mg/dL y los rescates, de modo que las metas de hipoglicemia actúan como restricciones (PPO-Lagrangiano), con una señal temprana basada en el riesgo de Kovatchev et al. (1997). El entrenamiento parte imitando a la calculadora y sigue con PPO y un currículo que ensancha poco a poco la variedad de pacientes. Se entrenaron cuatro versiones (v1 con los 6 pacientes de diseño; v2 y v4 con 100 pacientes más de una población amplia; v3 con multiplicadores por paciente), una biblioteca de cinco políticas por tipo de paciente (*presets*) y una variante que usa solo el riesgo de Kovatchev como recompensa (v1-K), que corresponde a la tercera recompensa propuesta en el avance. El detalle está en el Anexo B.

## **5.7 Validación y evaluación**

Se validaron por separado el gemelo y la estrategia, porque evaluar una estrategia en el mismo modelo con que planifica infla los resultados. Respecto de lo planeado en el Informe de Avance, la evaluación creció en escala: la crítica fue que cinco pacientes no permiten afirmar nada sobre una población, así que la prueba final se hizo con **600 personas virtuales nuevas** (300 en cada uno de dos simuladores con otra fisiología), 30 días por persona, más una cohorte de 300 personas del modelo de Deichmann que se reporta aparte.

**Validación del gemelo con datos reales.** El pronóstico es la mitad del asistente que se puede probar sin riesgo. Con 10 personas de la base pública HUPA-UCM se comparó el gemelo con su filtro contra la persistencia («la glucosa seguirá igual») a distintos horizontes. Además, con las seis personas autorizadas en la plataforma (cinco de HUPA-UCM y P001) se ajustó cada uno de los tres modelos con 14 días y se predijo el día siguiente (replay R1), para saber cuál se parece más a las personas reales, en días con y sin ejercicio.

**Dónde se diseñó y dónde se probó.** El diseño (fases 3 a 6 y la etapa S0) se hizo en el **mundo de diseño**: el modelo de Deichmann con **efectos ocultos** que el gemelo no conoce (contrarregulación por glucagón, sensibilidad que cambia durante el día, absorción de insulina acelerada por el ejercicio y un sensor más ruidoso; Figura 5.3). La **prueba final**, de la que salen las conclusiones, se hizo en dos simuladores con otra fisiología, con personas nuevas y el gemelo ajustado solo con el historial de cada una, como se haría en la práctica (Tabla 5.4).

![](fig/mundo.png){width=5in}

**Figura 5.3.** El mismo día en el modelo con que decide el MPC (azul) y en el mundo de diseño, Deichmann con efectos ocultos (naranjo). Los efectos ocultos cambian los picos y los valles.

**Tabla 5.4.** El mundo de diseño y los dos simuladores de prueba.

| Mundo | Persona simulada | Ejercicio | Qué aporta |
|:--|:--|:--|:--|
| Mundo de diseño y cohorte (Deichmann con efectos ocultos) | El modelo del gemelo, con glucagón, sensibilidad que cambia en el día, absorción acelerada por el ejercicio y un sensor más ruidoso | 100, 50 o 15 % de días sin ejercicio según el perfil | Diseño. En la prueba final, referencia aparte (optimista) y evidencia complementaria del ejercicio |
| UVA/Padova (simglucose) | Otra fisiología: otra absorción, otra acción de la insulina, producción hepática | No: todos los días sin ejercicio | Prueba final: días sin ejercicio y personas sedentarias |
| mGIPsim (Hovorka extendido) | Otra fisiología, con ejercicio por FC | 6 días de cada uno de 5 tipos | Prueba final: días con ejercicio, como robustez |

**Quiénes son las personas simuladas.** Hasta la fase 6, cada persona simulada era una variación de ±30 % de un paciente publicado. Para la prueba final se construyó una **población amplia**: la edad, el peso, los carbohidratos del día y la dosis diaria se sortean en torno a datos de personas con DT1 en Chile (edad e IMC de adultos chilenos con DT1, proporción de menores) y de guías clínicas, con más dispersión para explorar perfiles, y la fisiología se sortea alrededor de los pacientes virtuales publicados de cada simulador, rechazando las combinaciones que no podrían existir. Los menores de 20 años se sobremuestrean (uno de cada tres; en Chile son cerca del 17 %), y los resultados se reponderan a la composición chilena. La población no cubre el fenómeno del alba, la gastroparesia, el embarazo, los mayores de 75 años ni la obesidad severa, y mGIPsim solo tiene adultos.

**Validación y prueba, separadas.** Se siguió una regla del aprendizaje automático: lo que se usa para elegir no se usa para concluir. Las decisiones para mejorar el MPC se tomaron en el mundo de diseño y en días de ajuste; la prueba usa días de evaluación con otras semillas y personas nuevas (desde la persona 30), distintas de todas las que se miraron durante el diseño. La separación no es absoluta: algunas personas originales y reservadas de UVA/Padova y mGIPsim influyeron en el diseño (por ejemplo, motivaron el anclaje y el tope de dosis), y eso favorece al MPC en la prueba.

**La comparación justa.** Todas las estrategias viven exactamente los mismos días: mismas comidas, mismo ejercicio y mismo ruido del sensor. En UVA/Padova y mGIPsim el gemelo y las calculadoras se ajustan solo con 28 días de historial con la terapia habitual. Los comparadores son las calculadoras que se usan de verdad: las reglas 500/1800 y 500/1500, la **habitual titulada** (reglas 500/1800 que el equipo clínico ajusta cada semana), la calculadora calibrada en el gemelo y la **calculadora inteligente** (calibrada, con stock realista y rescate confirmado con 3 lecturas). El comparador principal es la **calculadora realista**: entre las calculadoras sin alarmas de noche (lo que hace la mayoría de la gente: si nada suena, duerme), la de más TIR entre las que cumplen en promedio la meta de hipoglicemia y la carga diaria; si ninguna cumple, la de menos tiempo bajo 70. Para que dormir no sea una ventaja injusta, todas las estrategias tienen un despertar espontáneo: con 20 minutos bajo 54 mg/dL la persona despierta y come 15 g.

**Métricas.** Se calculan con la glucosa en sangre por minuto, de 6:00 a 6:00: tiempo en rango (TIR, 70–180 mg/dL), tiempo bajo 70 y 54 mg/dL (TBR), tiempo sobre 180 y 250 mg/dL (TAR), rescates, bolos y colaciones al día, noches con algún despertar y eventos de nivel 2 (15 minutos seguidos bajo 54 mg/dL). La diferencia de TIR es **pareada** y su intervalo de confianza de 95 % se obtiene remuestreando personas completas (*bootstrap*, 4 000 réplicas), no días sueltos, porque los días de una misma persona se parecen. La proporción de personas que cumple la meta usa el intervalo de Wilson.

**Las metas, fijadas antes de mirar.** Las metas de la prueba final se escribieron antes de lanzarla y son la forma medible del objetivo del proyecto (Tabla 5.5). Se juzgan por mundo y en orden: un nivel solo se mira si se cumplió el anterior (orden jerárquico o *gatekeeping*, usado en ensayos clínicos con varias metas para no inflar los falsos positivos). También quedó escrito qué se concluiría: si el MPC no cumple la seguridad en un mundo de otro modelo, la conclusión es «el MPC no se transfiere sin validar el gemelo», y no se retoca el MPC con esos resultados.

**Tabla 5.5.** Metas de la prueba final.

| Nivel | Id | Meta |
|:--|:--|:--|
| 1 · Seguridad | S1 | En promedio, bajo 70 ≤ 4 % y bajo 54 ≤ 1 % |
|  | S2 | ≥ 95 % de las personas cumplen S1 en sus 30 días, con la cota inferior del intervalo ≥ 90 % |
|  | S3 | Noches con algún evento bajo 54 (≥ 15 min) ≤ 8,5 %, y no más que la calculadora realista + 2 puntos |
| 2 · Carga | C1–C3 | ≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día |
|  | C4 | ≤ 10 % de las noches con algún despertar (decisión del equipo con el médico) |
| 3 · Eficacia | E1 | Δ TIR contra la calculadora realista con cota inferior > −2 puntos (no inferioridad) |
|  | E2 | La proporción de personas con TIR > 70 % no es menor que con la calculadora realista |
|  | E3 | Cuánto agrega el MPC sobre su propia política base anclada |

## **5.8 Herramientas y software**

Todo el modelamiento se implementó en **Python** (3.11 o superior), en el repositorio del proyecto. El simulador propio (paquete `t1dsim`) usa **NumPy** para la vectorización, **Numba** para compilar el integrador Runge-Kutta y **SciPy** (`least_squares`) para la personalización por mínimos cuadrados; los datos se manejan con **pandas** y las figuras con **Matplotlib**. El MPC, el filtro de Kalman, el escudo y las calculadoras están en el paquete `mpc`, y los simuladores de prueba son **simglucose** (implementación abierta de UVA/Padova; Xie, 2018) y **py-mgipsim** (Hovorka extendido). El aprendizaje reforzado (paquete `rl`) usa **Gymnasium** para el ambiente, **Stable-Baselines3** y **sb3-contrib** (MaskablePPO) para el entrenamiento y **PyTorch** para la red neuronal. Las pruebas automáticas del código usan **pytest**. Los estudios de diseño corrieron en un computador de 4 núcleos, sin GPU; la prueba final (900 personas y 723 686 días simulados entre todas las estrategias, sin días con error) corrió en la nube con **Modal**, en dos tandas, por unos 27 USD de cómputo. Las herramientas de captura de datos se describen en la Sección 3.
