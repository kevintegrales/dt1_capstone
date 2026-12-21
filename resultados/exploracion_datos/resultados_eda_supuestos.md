# Análisis exploratorio: datos que respaldan los supuestos del gemelo y del MPC

> Generado por `scripts/datos/eda_supuestos.py` el 2026-11-30 (1 min). No editar a mano. Solo resultados agregados: ningún dato crudo de los pacientes está en el repositorio.

**Datos.** Plataforma del equipo (servidor MCP «Gemelo P7»), solo pacientes autorizados para uso con IA. P001 es un paciente real de la plataforma (Chile, FreeStyle Libre vía LibreView). Los HUPA son del conjunto público HUPA-UCM: Hidalgo, J. I., Alvarado, J., Botella, M., Aramendi, A., Velasco, J. M., & Garnica, O. (2024). *HUPA-UCM Diabetes Dataset* (V1). Mendeley Data. https://doi.org/10.17632/3hbcscwz44.1 (CC BY 4.0). Solo se usan lecturas medidas del CGM (`observado = True`), nunca las interpoladas.

## 0. Inventario

| Paciente | Origen | Zona | Período | Días | Lecturas CGM | Comidas | Bolos | Basal | Media [mg/dL] | CV [%] | TIR [%] | TBR<70 [%] | TAR>180 [%] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HUPA-0017 | importado | Europe/Madrid | 2019-03-27 a 2019-04-10 | 15 | 1.312 | 40 | 44 | 14 | 198 | 35 | 36 | 2.9 | 61 |
| HUPA-0023 | importado | Europe/Madrid | 2020-01-16 a 2020-01-30 | 15 | 1.449 | 65 | 42 | 13 | 131 | 34 | 78 | 5.8 | 16 |
| HUPA-0026 | importado | Europe/Madrid | 2020-05-16 a 2020-11-04 | 173 | 14.984 | 144 | 433 | 122 | 157 | 43 | 57 | 8.7 | 35 |
| HUPA-0027 | importado | Europe/Madrid | 2019-11-27 a 2022-01-22 | 788 | 79.345 | 2327 | 2723 | 521 | 132 | 35 | 79 | 6.1 | 15 |
| HUPA-0028 | importado | Europe/Madrid | 2020-09-08 a 2022-04-24 | 594 | 55.487 | 176 | 180 | 32 | 121 | 28 | 90 | 4.7 | 5 |
| P001 | real | America/Santiago | 2025-01-11 a 2026-11-28 | 687 | 88.194 | 1943 | 1190 | 534 | 110 | 28 | 92 | 5.1 | 3 |

El análisis se centra en **P001** y **HUPA-0027**, los dos historiales largos (≈ 2 años cada uno) que usa el proyecto para personalizar el gemelo. Los otros cuatro HUPA son cortos o tienen pocos registros de comidas y sirven de contraste.

## Figuras clave

Cuatro figuras, cada una con un resultado (título) y la hipótesis que respalda (pie). El detalle está en las secciones 1 y 2.

| Figura | Resultado que muestra | Hipótesis que valida |
|---|---|---|
| [1](figuras/eda_clave_1_duracion_noche.png) | De noche los episodios < 70 mg/dL duran más que de día (5 pacientes; sin HUPA-0017, que no tiene episodios nocturnos) | H1 · Proteger la noche al dormir, sin contar con rescates nocturnos |
| [2](figuras/eda_clave_2_rescates_noche.png) | De noche casi ningún episodio tiene una ingesta anotada (5 pacientes) | H1 · Proteger la noche al dormir, sin contar con rescates nocturnos |
| [3](figuras/eda_clave_3_respuesta_rescate.png) | El CGM tarda 12–28 min en subir 10 mg/dL tras un rescate (P001 y HUPA-0023, 0026, 0027 y 0028) | H2 · El gemelo necesita un estado de retardo del sensor |
| [4](figuras/eda_clave_4_retardo_tau.png) | Con las mismas demoras de la figura 3, el gemelo las reproduce con τs ≈ 7–19 min en P001 y HUPA-0027 (0–19 min con todos; HUPA-0026 responde sin retardo), con un rescate de 15 g; sin retardo el gemelo respondería a los 12 min | H2 · τs es un hiperparámetro acotado por los datos (10 min, dentro del rango) |

![eda_clave_1_duracion_noche](figuras/eda_clave_1_duracion_noche.png)

![eda_clave_2_rescates_noche](figuras/eda_clave_2_rescates_noche.png)

![eda_clave_3_respuesta_rescate](figuras/eda_clave_3_respuesta_rescate.png)

![eda_clave_4_retardo_tau](figuras/eda_clave_4_retardo_tau.png)

## 1. H1 · La hipoglicemia nocturna es más frecuente, dura más y no se rescata

**Supuesto del modelo.** En la decisión de la hora de dormir el MPC limita los rescates esperados durante la noche (`rescue_limit_night`, «MPC noche») y usa un horizonte largo: despertar a la persona para comer cuesta más que un rescate de día, así que la noche se protege antes de dormir y no con rescates.

![Hipoglicemia nocturna](figuras/eda_noche.png)

*A: tiempo bajo 70 mg/dL por hora local (sombreado: 00–06 h, la noche del consenso internacional). B: duración de los episodios < 70 mg/dL (≥ 15 min). C: episodios con una ingesta anotada entre 15 min antes del inicio y el fin del episodio.*

| Paciente | TBR<70 noche | TBR<70 día | TBR<54 noche | TBR<54 día | Episodios noche / día | Duración mediana noche / día [min] | Con ingesta noche / día | Noches con ≥ 1 episodio |
|---|---|---|---|---|---|---|---|---|
| P001 | 8.6 % | 4.0 % | 0.46 % | 0.15 % | 279 / 595 | 40 / 30 | 3 % / 27 % | 26 % de 664 |
| HUPA-0027 | 6.5 % | 6.0 % | 1.05 % | 0.70 % | 146 / 772 | 90 / 35 | 21 % / 46 % | 16 % de 739 |
| HUPA-0026 | 11.3 % | 8.0 % | 5.72 % | 3.41 % | 40 / 139 | 218 / 45 | 5 % / 15 % | 24 % de 132 |
| HUPA-0028 | 4.9 % | 4.7 % | 0.81 % | 0.70 % | 132 / 403 | 50 / 30 | 0 % / 1 % | 18 % de 489 |

**Lectura.**

- En **P001** el tiempo bajo 70 es **2.1 veces** mayor de noche (8.6 %) que de día (4.0 %), con un máximo entre la 1 y las 4 de la mañana. La noche sola ya supera la meta de TBR < 4 % del Informe.
- En **HUPA-0027** el TBR nocturno (6.5 %) es parecido al diurno (6.0 %); su peak está en la tarde (14–17 h). La concentración nocturna **no es universal**: es fuerte en P001 y en HUPA-0026, débil en HUPA-0027 y HUPA-0028. Por eso el tope nocturno es un parámetro del MPC y no una regla fija.
- Lo que sí se repite en los dos pacientes es **cómo terminan los episodios**: de noche la mediana dura 40 min en P001 y 90 min en HUPA-0027, contra 30 y 35 min de día, y solo el 3 % y el 21 % tienen una ingesta anotada (de día, 27 % y 46 %). Mientras la persona duerme, la hipoglicemia se resuelve sola, lento, o no se resuelve.
- **Los otros HUPA (panel C) siguen el mismo patrón:** en HUPA-0023 y HUPA-0026 la fracción de episodios con ingesta anotada también cae de noche (50 → 33 % y 15 → 5 %). HUPA-0017 no tiene episodios nocturnos y HUPA-0023 solo 3, así que no permiten concluir. HUPA-0028 casi no anota ingestas (176 comidas en 594 días), por lo que su 1 % / 0 % refleja falta de registro más que falta de rescates.
- **Veredicto: H1 se valida.** Un plan que cuente con rescates nocturnos no se cumple en la práctica, así que el riesgo de la noche debe cubrirse en la decisión de la hora de dormir. Esto respalda el tope de rescates esperados al dormir y la alarma nocturna más baja del «MPC noche».
- *Limitación:* una ingesta no anotada no aparece; el porcentaje de rescates es una cota inferior. Algunos episodios nocturnos cortos pueden ser artefactos por compresión del sensor (ver H2), lo que refuerza no reaccionar a una sola lectura nocturna.

## 2. H2 · El CGM va atrasado y su error es lento: retardo del sensor como hiperparámetro

**Supuesto del modelo.** El gemelo no compara el CGM con la glucosa en sangre $G$ sino con un estado intersticial que la sigue con retardo,

$$\frac{dG_{CGM}}{dt} = \frac{G - G_{CGM}}{\tau_s}, \qquad \tau_s = 10 \text{ min (fijo, no se ajusta)},$$

y el ruido del sensor es autocorrelado (Breton y Kovatchev 2008: $e_k = 0.7\,(e_{k-1} + w_k)$, transformado con una Johnson SU). El planificador usa una escala de error del CGM de $\sigma = 12$ mg/dL.

**Cómo se midió sin glucemias de referencia.** La plataforma no tiene glucemias capilares, así que el error del CGM no se puede medir contra la sangre. Se usaron tres pruebas indirectas: (i) la demora con que el CGM responde a una ingesta tipo rescate, comparada con la que predice el gemelo para cada $\tau_s$; (ii) el perfil del error de ajuste del gemelo según $\tau_s$; (iii) el ruido de alta frecuencia del CGM (segunda diferencia de tríos de lecturas, $e_k = y_k - (y_{k-1} + y_{k+1})/2$, cuya varianza es $1.5\,\sigma^2$ si el ruido es blanco) frente al error total del gemelo ajustado.

![Sensor](figuras/eda_sensor.png)

*A: CGM alrededor de una ingesta tipo rescate (≤ 30 g, CGM < 80 mg/dL y bajando en los 20 min previos), relativo al valor en la ingesta. B: minutos hasta que la glucosa sube 10 mg/dL tras la ingesta: observado (mediana de cada paciente) y en el gemelo (rescate de 15 o 20 g con absorción de 20 min, decisión M11) para cada τs; la línea punteada es la glucosa en sangre del gemelo, sin sensor. C: RMSD mediano del ajuste del gemelo a días válidos (p1, p3, Gb y comidas con resorte) según τs, relativo a τs = 10 min. D: ruido blanco del CGM (lecturas cada 15 min, estimador robusto) contra el error del gemelo ajustado (desviación estándar de los residuos y autocorrelación entre lecturas seguidas, ρ₁).*

| Paciente | Ingestas tipo rescate | Gramos (mediana) | Minutos hasta +10 mg/dL (mediana, p25–p75) |
|---|---|---|---|
| P001 | 96 | 20 g | 20 (10–30) |
| HUPA-0027 | 400 | 20 g | 25 (15–45) |

| Gemelo (rescate de 15 g) | Sangre | τs = 1 | τs = 5 | τs = 10 | τs = 15 | τs = 20 | τs = 30 |
|---|---|---|---|---|---|---|---|
| Minutos hasta +10 mg/dL | 12 | 13 | 17 | 21 | 25 | 29 | 35 |

| Paciente | Días ajustados | τs = 1 min | τs = 5 min | τs = 10 min | τs = 15 min | τs = 20 min | τs = 30 min |
|---|---|---|---|---|---|---|---|
| P001 | 25 de 279 válidos | 14.67 | 14.59 | 14.50 | 14.48 | 14.50 | 15.02 |
| HUPA-0027 | 25 de 528 válidos | 16.45 | 16.61 | 16.44 | 16.35 | 16.70 | 16.66 |

*RMSD mediano del ajuste [mg/dL].*

![Calidad del sensor](figuras/eda_sensor_calidad.png)

*A: fracción de días de cada mes de P001 cuyo intervalo del sensor es 15 min (historial del FreeStyle Libre) o 5 min. B: distribución de los huecos sin lecturas de más de 30 min.*

| Paciente | Días cada 15 / 5 min | Huecos > 2 h al mes | Lecturas en el piso (≤ 40) | Ruido blanco σ (15 min) | Ruido blanco σ (5 min) |
|---|---|---|---|---|---|
| HUPA-0017 | 100 % / 0 % | 3.0 | 0.00 % | 3.6 mg/dL | — (sin tramos de 5 min) |
| HUPA-0023 | 100 % / 0 % | 0.0 | 0.76 % | 2.4 mg/dL | — (sin tramos de 5 min) |
| HUPA-0026 | 100 % / 0 % | 5.7 | 1.84 % | 2.4 mg/dL | 4.2 mg/dL (n = 51) |
| HUPA-0027 | 100 % / 0 % | 2.1 | 0.13 % | 2.1 mg/dL | 3.6 mg/dL (n = 470) |
| HUPA-0028 | 100 % / 0 % | 7.9 | 0.05 % | 1.8 mg/dL | 3.3 mg/dL (n = 642) |
| P001 | 86 % / 14 % | 5.3 | 0.01 % | 2.4 mg/dL | 3.0 mg/dL (n = 26283) |

**Lectura.**

- **El CGM llega tarde.** Tras una ingesta tipo rescate el CGM deja de bajar, pero tarda una mediana de 20 min (P001) y 25 min (HUPA-0027) en subir 10 mg/dL. En el gemelo, la glucosa **en sangre** sube 10 mg/dL a los 12 min de un rescate de 15 g: sin retardo del sensor, el gemelo respondería un 47 % antes de lo observado. La demora real se reproduce con τs ≈ 9–22 min según el paciente y los gramos del rescate (15 o 20 g; P001: 9–13 min, HUPA-0027: 15–22 min; panel B). El τs = 10 min del gemelo está en el extremo bajo de ese rango, que coincide con los 5–15 min de la literatura para el FreeStyle Libre más el suavizado del historial. El riesgo de quedarse corto está medido: en la fase 3, con el mundo de prueba con τs = 15 y 20 min y el gemelo con 10, el MPC sigue cumpliendo las metas (bajo 70 de 1,9 % y 2,6 %; `archivo/experimentos_intermedios/resultados_fase3.md`).
- **El error no es ruido blanco.** El ruido de alta frecuencia del CGM es de solo ≈ 2 mg/dL: el historial del Libre viene suavizado. Pero el error entre el gemelo ajustado y el CGM es de 14–16 mg/dL con autocorrelación ρ₁ ≈ 0.86: lento y persistente. Un suavizado así también agrega atraso. Ambas cosas respaldan modelar el sensor con un estado de retardo y ruido autocorrelado (AR(1)), no con ruido blanco, y que el σ = 12 mg/dL del planificador quede entre el ruido puro del sensor y el error total del modelo.
- **τs no se identifica con el ajuste de un día.** Entre τs = 5 y 20 min el RMSD del ajuste cambia menos de 2 % (panel C): el tiempo de absorción de cada comida ($\tau_m$) compensa el retardo. Por eso τs no se ajusta por paciente: queda como **hiperparámetro** fijo, calibrado con la respuesta a rescates (panel B), y su sensibilidad se evalúa aparte (`archivo/scripts/fase3.py`: τs = 5, 15 y 20 min).
- **El sensor de Chile no es el de la literatura.** P001 (FreeStyle Libre vía LibreView) tiene 86 % de días con lecturas cada 15 min y 14 % cada 5 min, según el mes (panel A de la segunda figura), y 5.3 huecos de más de 2 h al mes (cambios de sensor, teléfono lejos). Los sensores de la literatura (Dexcom, Guardian) miden cada 5 min. Esto respalda inferir el intervalo del sensor día por día (`day_sensor_interval`), pedir cobertura mínima a los días con que se ajusta el gemelo y usar un retardo en el modelo: con lecturas cada 15 min, el MPC ve tarde una caída.
- **Veredicto: H2 se valida.** Los datos muestran atraso, error autocorrelado y un muestreo irregular, y la demora observada tras un rescate solo se reproduce con un retardo de 9–22 min: sin retardo el gemelo respondería demasiado rápido. τs es un hiperparámetro con sustento, no un valor medido con precisión. *Limitación:* sin glucemias capilares el retardo se separa de la absorción solo a través del gemelo (absorción de rescate de 20 min); la hora anotada de la ingesta puede estar corrida algunos minutos.

## 3. H3 · Comidas y bolos diarios estables y acotados: stock diario

**Supuesto del modelo.** El MPC administra un stock por día, que empieza a las 6:00: como máximo 8 bolos contando los de comida, con inyecciones reservadas para las comidas que faltan, y 4 ingestas extra (colaciones, pre-ejercicio, rescates), una guardada para un rescate. (Topes de la configuración de esa fecha; la versión entregada usa 6 bolos y 2 colaciones.)

![Stock diario](figuras/eda_stock.png)

*Días del stock (6:00 a 6:00) con registro: CGM con ≥ 70 % de cobertura y al menos una comida y un bolo anotados. Ingesta sin bolo: comida o rescate sin bolo rápido a ±30 min. C: media móvil de 28 días de los carbohidratos diarios (banda: p25–p75 de la ventana).*

| Paciente | Días | Bolos/día media (p50, p95, máx) | Ingestas/día media (p50, p95) | Sin bolo/día media (p95) | Días dentro del tope de bolos / ingestas extra | Carbohidratos [g/día] mediana (CV entre días) | Insulina rápida [U/día] mediana (CV) |
|---|---|---|---|---|---|---|---|
| P001 | 379 | 2.7 (3, 4, 5) | 4.3 (4, 7) | 1.9 (5) | 100 % / 94 % | 205 (28 %) | 10.0 (58 %) |
| HUPA-0027 | 645 | 3.9 (4, 6, 8) | 3.5 (3, 6) | 2.0 (5) | 100 % / 94 % | 125 (44 %) | 28.0 (34 %) |
| HUPA-0017 | 12 | 3.0 (3, 4, 4) | 2.8 (3, 3) | 0.1 (0) | 100 % / 100 % | 128 (21 %) | 18.0 (29 %) |
| HUPA-0023 | 13 | 3.1 (3, 4, 4) | 4.7 (5, 5) | 1.6 (2) | 100 % / 100 % | 270 (18 %) | 11.0 (28 %) |
| HUPA-0026 | 43 | 3.4 (3, 4, 5) | 3.3 (4, 5) | 1.0 (2) | 100 % / 100 % | 170 (49 %) | 24.0 (16 %) |
| HUPA-0028 | 44 | 3.9 (4, 5, 5) | 3.9 (4, 5) | 0.7 (3) | 100 % / 100 % | 120 (23 %) | 13.5 (20 %) |

**Lectura.**

- Las personas reales usan pocas inyecciones: 2.7 bolos al día en P001 y 3.9 en HUPA-0027 (máximo 5 y 8), y el tope de 8 cubre el 100 % de los días de P001 y el 100 % de los de HUPA-0027. El stock no restringe a la persona: impide que el MPC recomiende más inyecciones de las que alguien con lápiz acepta en la práctica.
- **Los otros HUPA confirman el rango** (paneles A y B; 112 días con registro en total): 3.0–3.9 bolos al día, máximo 5, y 0.1–1.6 ingestas sin bolo; todos sus días quedan dentro de ambos topes. Son historiales cortos (12 a 44 días con registro), así que pesan menos que P001 y HUPA-0027.
- Las ingestas sin bolo son frecuentes en P001 (1.9 al día) y el tope de 4 cubre el 94 % de sus días (94 % en HUPA-0027): es un recurso que se gasta y conviene repartirlo en el día, la idea del stock.
- Los totales diarios varían bastante entre días (CV de los carbohidratos 28 % en P001 y 44 % en HUPA-0027) y poco se parecen al día anterior (correlación entre días seguidos 0.14 y 0.07), pero su media de 28 días se mueve lento: 159–247 g/día en P001 y 38–160 g/día en HUPA-0027 a lo largo de meses (panel C). El día es la escala natural para un presupuesto: lo que se gasta en la mañana no vuelve hasta el día siguiente, con reservas para las comidas que faltan. Como el nivel cambia en meses, el patrón de comidas y los topes se reaprenden de una ventana reciente y no se fijan una vez.
- **Veredicto: H3 se valida.** Los topes del stock están por sobre el uso real en casi todos los días, así que no deforman la conducta, y hacen explícita una restricción de capacidad que el MPC sin stock ignoraba.

## 4. Datos generados: los días del mundo de prueba frente a los reales

**Diseño.** El MPC se evalúa en lazo cerrado con días generados por `mpc.closed_loop.make_day_plan`: tres comidas en ventanas de una hora (7–8, 13–14 y 19:30–20:30 h) que se llevan el 25, 40 y 35 % de los carbohidratos del día, con una variación log-normal de σ = 0,2 por comida y un error de conteo de σ = 0,25. Para comparar se generaron 2000 días con los carbohidratos diarios medianos de cada paciente.

![Datos generados](figuras/eda_generacion.png)

| Paciente | Carbohidratos/día real p10–p90 | Generado p10–p90 | Ingestas/día real (media) | Generado | Ingestas reales fuera de las tres ventanas |
|---|---|---|---|---|---|
| P001 | 135–270 g | 179–241 g | 4.3 | 3 | 78 % |
| HUPA-0027 | 40–180 g | 109–147 g | 3.5 | 3 | 81 % |

**Lectura.**

- **Coherente:** la cantidad diaria generada está centrada en la mediana real y los picos de almuerzo y cena caen en horas parecidas (13–14 h y 20–21 h). Para comparar estrategias de dosificación en igualdad de condiciones, el diseño cumple su objetivo.
- **Refutado en parte: el desayuno.** El de HUPA-0027 se concentra entre 9 y 10 h, no entre 7 y 8, y en ambos pacientes hay ingestas repartidas durante toda la tarde. El patrón de comidas que usa el MPC con datos reales se aprende del historial (`mpc/meal_pattern.py`), no de estas ventanas fijas.
- **Más regular que la realidad:** los días reales tienen más dispersión en los gramos diarios, de 2 a 6 ingestas y la mayoría de las comidas fuera de las ventanas de una hora (comidas corridas, colaciones). El mundo de prueba subestima esa variabilidad. Por eso el proyecto agrega variantes (`irregular_meals`: comidas corridas y omitidas; `add_afternoon_meal`; colaciones ocultas y comidas sin registrar) y valida además con replay de los días reales (`resultados/gemelo_datos_reales/resultados_replay_real.md`).

## 5. Resumen

| Supuesto | Evidencia | Veredicto | Dónde está en el modelo |
|---|---|---|---|
| H1 · Evitar rescates nocturnos: proteger la noche al dormir | P001: TBR nocturno 8.6 % contra 4.0 % de día; en ambos pacientes los episodios nocturnos duran más y menos de 21 % tiene una ingesta anotada | Validado (la concentración nocturna depende del paciente) | `rescue_limit_night`, `alarm_cgm_max_night` (`mpc/presets.py`, «MPC noche») |
| H2 · Retardo del CGM como hiperparámetro | El CGM tarda 20–25 min en responder a un rescate (la sangre del gemelo, 12 min); error autocorrelado (ρ₁ ≈ 0.86); el ajuste no identifica τs entre 5 y 20 min | Validado: τs ≈ 9–22 min; 10 min es el extremo bajo, con sensibilidad evaluada | `tau_s` (`t1dsim/params.py`), `SensorModel` (`t1dsim/sensor.py`) |
| H3 · Stock diario | 2.7 y 3.9 bolos al día; el tope de 8 cubre el 100 % de los días; media de 28 días que cambia en meses, no entre días seguidos | Validado | `SafetyConfig(stock=True)`, `max_snacks_per_day` (`mpc/config.py`) |
| Días generados | Centrados en la cantidad diaria real; menos variables en horas y número de ingestas | Coherente, con sesgo conocido y mitigado | `make_day_plan`, `irregular_meals` (`mpc/closed_loop.py`) |

