# Avances desde la Presentación 3

Capstone IMT2116 · Asistente digital para la dosificación de insulina en DT1 · estado al 21 de noviembre de 2026.

**Punto de partida.** Los dos documentos entregados:

- **Informe de Avance** (16 de octubre de 2026): fija el objetivo, el modelo (Deichmann + cuatro ajustes), el MPC
  como estrategia principal, el RL como extensión, el criterio de validación y el plan de noviembre.
- **Presentación 3** (diapositivas 1–36 de *P3 - Capstone Grupo 7*; las siguientes son respaldo y plantillas): datos
  de P001, gemelo, MPC y resultados preliminares, con el **MPC realista** como resultado principal (+3,2 puntos de TIR
  contra la calculadora inteligente en el mundo de Deichmann) y los próximos pasos de la diapo 30. Su material de
  apoyo en el repositorio es `docs/resumen_p3/`.

Este documento cuenta lo que se hizo **después de la P3** (1–2 de noviembre), ordenado en fases según la fecha de los
commits. Al final se revisa, punto por punto, en qué quedó cada **próximo paso de la diapo 30** y cada **compromiso
del Informe de Avance**.

Todos los resultados de control son **simulados**. Lo único medido con datos reales es qué tan bien **pronostica** el
gemelo.

Abreviaturas: TIR = tiempo en rango 70–180 mg/dL; «bajo 70» = tiempo bajo 70 mg/dL (entre paréntesis, el del peor
paciente); Δ TIR = diferencia pareada contra la mejor calculadora, con IC 95 % que remuestrea pacientes completos.

---

## Resumen en una página

| | En la P3 (1 nov) | Hoy (21 nov) |
|---|---|---|
| **Versión del MPC** | «MPC realista» (R1 con topes de la literatura). Ajuste por defecto sin decidir | **MPC final** congelado en `mpc/presets.py` (= `CURRENT_MPC`), con un test que verifica que coincidan |
| **Resultado en Deichmann** | +3,2 puntos de TIR contra la calculadora con las mismas reglas (300 días) | Empate en TIR con la calculadora inteligente (−0,5 [−2,1; +1,2]), con **menos de la mitad de hipoglicemia**: 1,4 % (2,7) contra 3,6 % (5,4). Ahora en días de evaluación separados de los de ajuste y con noche tranquila |
| **Resultado en UVA/Padova** | La conservadora realista ganaba +4,6 a las reglas | **+6,8 [+3,3; +11,1]** contra la terapia habitual titulada (15 personas) |
| **Pacientes probados** | 6 (Deichmann) + 15 (UVA/Padova) | + cohorte de **96 pacientes virtuales** en 3 perfiles de ejercicio; + mGIPsim como tercer simulador (en integración) |
| **Datos reales** | 1 persona de HUPA-UCM (HUPA-0027) y P001 en una rama | **10 personas de HUPA-UCM**: a 4 h el gemelo le gana a la persistencia en las 10 |
| **Ejercicio** | Se anunciaba al inicio del día; no se sabía si hacía falta | Medido: el anuncio es **lo que hace seguro al MPC** (2,4 % contra 11,3 % bajo 70 en la ventana del ejercicio), basta con hora y tipo |
| **RL** | Condicionado a validar el MPC | Hecho: **no le gana al MPC de forma robusta** |
| **La noche** | No se medía | Medida: se despierta en ~la mitad de las noches. Es el principal pendiente |
| **Objetivo del Informe** (< 4 % bajo 70 y < 25 % sobre 180) | No se evaluaba explícitamente | Bajo 70: se cumple. **Sobre 180: no en Deichmann** (~29 %); sí en UVA/Padova (11 %) |
| **Siguiente paso** | Diapo 30: horizontes por franja, ajuste por defecto, ejercicio, robustez a registros, Kalman por paciente, 30 personas de UVA/Padova, prebolo, aviso del ejercicio, detector de registros faltantes | **Pruebas finales** con cientos de pacientes en tres mundos, repartidas en 8 sesiones (plan listo, sin correr) |

### Línea de tiempo

| Fecha | Fase | Qué se hizo |
|---|---|---|
| 1 nov (tarde) | 1 | Criterios unificados y grilla del MPC (M33): nace el «MPC mejor» |
| 13 nov | 2 | Aprendizaje reforzado (RL) como alternativa al MPC |
| 14 nov | 3 | Resúmenes del estado, prioridades para la presentación final y guía para sumar personas de HUPA-UCM |
| 14–16 nov | 4 | Datos reales: pronóstico en 10 personas de HUPA-UCM, imputación de comidas y ventanas de futuro |
| 16–17 nov | 5 | Campaña de experimentos del MPC (fases 3 a 6 del repositorio), versión final e informe final |
| 17 nov | 6 | La noche: despertares y planificación nocturna |
| 21 nov | 7 | Ejercicio: qué anunciar, cuándo, a qué hora y qué pasa si no se cumple |
| 21 nov | 8 | mGIPsim como tercer mundo: integración, problemas de compatibilidad, anclaje y rangos de la literatura |
| 21 nov | 9 | Plan de pruebas finales, documento explicativo, preguntas al doctor y tareas pendientes |

> Ojo con los nombres: en el repositorio, «Fase 3» a «Fase 6» son nombres de **experimentos** (mundo de prueba,
> alarma, UVA/Padova, cohorte). Las fases de este documento son **etapas de trabajo** y van numeradas aparte.

---

## Fase 1 · Criterios unificados del MPC (decisión M33) — 1 de noviembre

**Problema que resolvía.** En la P3 había varias versiones del MPC (R1, R1 realista, conservadora realista), cada una
evaluada con criterios algo distintos, y la mejor en Deichmann (R1) dejaba demasiada hipoglicemia en UVA/Padova. Era
el primer próximo paso de la P3: *elegir el ajuste por defecto y unificar los presupuestos*.

**Qué se hizo.**
- Las estrategias pasaron a tener **nombre y configuración** en `mpc/presets.py`.
- Se fijaron **los mismos criterios en los dos mundos**:
  - Metas clínicas: bajo 70 ≤ 4 % (en promedio **y en el peor paciente**) y bajo 54 ≤ 1 %.
  - **Carga realista** = lo que hace en promedio una persona con DT1, + 1: ≤ 2 rescates (Hill et al. 2023), ≤ 6 bolos
    (Hellman et al. 2024; Adolfsson et al. 2022) y ≤ 3 colaciones al día (Øverby et al. 2008).
  - Recién con eso cumplido, TIR contra las calculadoras.
- Una **grilla** cruzó el presupuesto diario de hipoglicemia, el de rescates y el número de colaciones, y se confirmó
  en 300 días (Deichmann) y con 15 personas (UVA/Padova).

**Resultado: el «MPC mejor».** Sin presupuesto diario (siempre ≤ 4 % bajo 70 por decisión), ≤ 1,5 rescates esperados
y ≤ 2 colaciones al día.

| Mundo | Estrategia | TIR | Bajo 70 (peor) | Rescates/día |
|---|---|---|---|---|
| Deichmann, 300 días | Reglas 500/1800 | 66,4 % | 3,1 % (7,4) | 3,8 |
| | MPC R1 (sin topes realistas) | 73,7 % | 2,7 % (3,5) | 3,6 |
| | **MPC mejor** | 66,6 % | **1,4 % (2,4)** | **1,6** |
| UVA/Padova, 15 personas | Reglas 500/1800 | 79,6 % | 1,5 % (4,5) | 2,2 |
| | MPC R1 | 84,9 % | 3,9 % (6,7) | 4,1 |
| | **MPC mejor** | **84,8 %** | 2,6 % (5,8) | **1,8** |

**Lecciones.**
- Solo las combinaciones **sin presupuesto diario** cumplieron la carga realista en ambos mundos. El presupuesto da
  ~2,5 puntos de TIR, pero sube a ~2,3 rescates al día.
- Hay una **frontera TIR–carga**: cada rescate menos cuesta algo de TIR. Elegir el punto es una decisión clínica.

Documentos: `docs/informe_mpc_final.md`, `docs/resultados_mpc_final.md`.

---

## Fase 2 · Aprendizaje reforzado (RL) frente al MPC — 13 de noviembre

**Pregunta.** En la P3 dijimos que el RL quedaba condicionado a validar el MPC. Con el MPC ya validado, ¿una política
aprendida le gana?

**Cómo se hizo** (`rl/`, `docs/rl_explicado.md`).
- **Semi-MDP por eventos**: decide en los mismos momentos que el MPC (~55 decisiones al día).
- **Acción residual** sobre la calculadora: dosis = calculadora + Δ (−3 a +3 U), carbohidratos extra y momento del
  bolo. Con Δ = 0 reproduce la calculadora.
- **Seguridad**: el mismo escudo del MPC como máscara de acciones (MaskablePPO) y metas de hipoglicemia y rescates con
  **multiplicadores de Lagrange** (PPO-Lagrangiano).
- Flujo: imitación de la calculadora → v1 (6 pacientes) → v2/v4 (+100 pacientes de una población) → v3 (λ por
  paciente). Además, una **biblioteca de 5 presets** por tipo de paciente y una ablación con la recompensa de riesgo de
  Kovatchev.
- Evaluación en mundos que el RL no vio: la cohorte del MPC, 60 pacientes nuevos en dos versiones de Deichmann y 5
  personas de UVA/Padova. ~5,5 h de cómputo en CPU.

**Resultados.**

| | Mejor MPC | RL v1 | RL v4 |
|---|---|---|---|
| Cohorte del MPC: TIR / bajo 70 (peor) | 66,6 % / 1,4 % (2,4) | **73,1 %** / 2,9 % (**5,9**) | 68,4 % / 2,3 % (4,0) |
| 60 pacientes nuevos: pacientes con bajo 70 ≤ 4 % | **98 %** | 60 % | 72 % |
| UVA/Padova (5 personas): TIR | **85,5 %** | 83,9 % | 78,5 % |

- **No le gana de forma robusta.** La v1 sube el TIR (+6,5 en la cohorte), pero con más hipoglicemia y sin cumplir la
  meta en el peor paciente. Cuando se le exige la meta (v4), la ventaja deja de ser significativa.
- Gana en **niños**; pierde en adultos con alta efectividad de la glucosa ($p_1$) y alta respuesta al ejercicio, que no
  estaban en el entrenamiento: **no generaliza fuera de su distribución**, mientras que el MPC planifica con el gemelo
  de cada persona.
- La recompensa de Kovatchev da el mismo TIR con casi el doble de hipoglicemia: para ese índice, 60 mg/dL cuesta lo
  mismo que 200–220 mg/dL.

Documentos: `docs/resumen_rl.md`, `docs/resultados_rl.md`.

---

## Fase 3 · Estado del proyecto y prioridades para la entrega final — 14 de noviembre

**Qué se hizo.**
- Un **resumen del estado** en LaTeX, en versión corta y detallada (`docs/resumen_estado/`), con la evolución del
  gemelo (9 versiones) y del MPC (12 versiones) en tablas, y cada decisión etiquetada como *literatura*, *nuestra* o
  *a conversar con el médico*.
- Se fijaron **cuatro prioridades para la presentación final**:
  1. Validar con **muchos pacientes virtuales** en tres perfiles de ejercicio (sedentario, moderado, activo).
  2. Usar **más personas de HUPA-UCM** (el conjunto tiene 25; hasta ahí solo se usaba HUPA-0027).
  3. **Imputar las comidas obvias** no anotadas (en HUPA-0027, el 27 % de los bolos de 3 U o más no tenía comida cerca).
  4. Una **alarma de registros faltantes**.
- Una **guía para sumar personas de HUPA-UCM** a la plataforma: descarga, criterios de selección y carbohidratos
  anotados en raciones (`docs/resumen_estado/guia_datos_hupa.pdf`).
- Se detectaron **cabos sueltos**: tres «versiones finales» distintas según el documento y ramas útiles sin fusionar.
  Se resolvieron en la Fase 5.

---

## Fase 4 · Validación del gemelo con datos reales — 14 al 16 de noviembre

### 4.1 Pronóstico en 10 personas de HUPA-UCM

El gemelo se ajusta con hasta 14 días previos, se corrige con el filtro de Kalman del MPC y pronostica desde la
lectura actual. El día de prueba no entra en el ajuste, y el filtro se eligió con HUPA-0027 sin reajustarlo.

| Horizonte | Personas en que el gemelo le gana a la persistencia |
|---|---|
| 30 min | 7 de 10 |
| 60 min | 8 de 10 |
| 120 min | 9 de 10 |
| **240 min** | **10 de 10** |

Las otras 15 personas no tenían días suficientes: comidas sin cantidades, anotadas en raciones o sin comidas.

Documento: `docs/experimentos/hupa_ucm/pronostico.md`.

### 4.2 Imputar comidas no registradas

Se marca como candidato un bolo ≥ 3 U sin comida en ±90 min, y se imputa la comida solo si después la glucosa sube
≥ 30 mg/dL (una corrección la haría bajar). Los gramos salen de la razón gramos/unidad de la persona.

- En HUPA-0027, la mayoría de esos bolos eran **correcciones reales** (glucosa mediana de 196 al inyectar): solo se
  imputó el 14 %. En P001, el 42 %.
- **No mejora el pronóstico** en ninguna de las 4 ventanas (dos personas, dos ventanas de 90 días): diferencias de
  décimas de mg/dL. **Queda fuera.**

Documento: `docs/resultados_imputacion.md`.

### 4.3 Ventanas de futuro (30 min a 6 h)

La ventaja del gemelo sobre la persistencia **crece con el horizonte** (en HUPA-0027: 14 contra 16 mg/dL a 30 min;
36 contra 45 a 3 h). Agregar las comidas habituales aún no registradas no cambia el pronóstico.

Documento: `docs/resultados_ventanas.md`.

---

## Fase 5 · Campaña de experimentos y MPC final — 16 y 17 de noviembre

Desde aquí, **toda prueba usa «noche tranquila»**: después de las 22:30 nadie revisa nada y solo actúa la alarma del
sensor. Las ideas se eligen en días de **ajuste** y se confirman en días de **evaluación** con otras semillas.

### 5.1 Mundo de prueba de Deichmann (fase 3 del repositorio)

| Experimento | Pregunta | Resultado |
|---|---|---|
| MPC contra 4 calculadoras (300 días) | ¿Le gana a la mejor calculadora con carga realista? | Pierde 3,4 puntos de TIR contra la calculadora inteligente, pero es **el único que cumple las metas en el peor paciente** |
| Calculadora de referencia | ¿El comparador es débil? | No: la **calculadora inteligente** (calibrada, stock realista, rescate con 3 lecturas) supera a las reglas 500/1800 |
| Comidas habituales anticipadas | ¿Planificar con el patrón de comidas ayuda? | No aporta |
| Comidas corridas u omitidas | ¿Aguanta que la persona no coma como siempre? | Sí: mantiene las metas |
| Tope de 0 a 3 rescates | ¿Depende de los rescates? | Casi nada (66,8–67,6 %); la calculadora sí |
| Horizonte de 3, 4, 5 y 7 h | ¿Qué horizonte conviene? | **5 h**: con menos sube la hipoglicemia; con más no mejora |
| 6 sensores con otro retardo y ruido | ¿Vale para otra marca de sensor? | El MPC cumple las metas con todos; las calculadoras las pierden con sensores peores |
| Límite de 4 a 10 % por decisión | ¿Soltar la restricción recupera TIR? | Con 6 %, +1,7 puntos; se confirma en evaluación, pero ver UVA/Padova |
| Sin revisiones de noche | ¿El resultado dependía de pedir cosas de noche? | No (≤ 0,2 puntos de TIR) |
| **Rescate fijo de 15 g en la alarma** | ¿Quitarle al MPC la elección de la cantidad ayuda? | **Sí: +2,3 puntos de TIR sin más hipoglicemia** |

### 5.2 Alarma de registro faltante (fase 4 del repositorio)

Era otro próximo paso de la P3. El aviso salta cuando la perturbación $d$ del filtro de Kalman se mantiene alta sin
comida registrada cerca: $d \ge 4$ mg/kg/min en 3 lecturas, sin comida en 120 min y con CGM ≥ 180.

- **Detecta 38–45 %** de las comidas no registradas, con 0,28 falsas alarmas al día.
- **No mejora el control**: TIR +0,2 [−0,2; +0,7] sin bolo y −0,5 [−0,9; −0,1] con bolo. **Queda fuera.**

### 5.3 UVA/Padova (fase 5 del repositorio)

15 personas; gemelo y calculadoras ajustados solo con 28 días de historial.

- **MPC final: TIR 86,9 %, bajo 70 2,0 % (5,1), Δ TIR +6,8 [+3,3; +11,1]** contra la habitual titulada.
- El **rescate fijo se sostiene**. El **límite de 6 %** sube la hipoglicemia (2,8 %, peor persona 7,4) y los
  rescates: **queda fuera**.
- En la peor persona **ninguna estrategia** cumple la meta (5,1 %).

### 5.4 Cohorte de 96 pacientes virtuales (fase 6 del repositorio)

Pacientes sorteados alrededor de los 6 del mundo de prueba, 3 días cada uno, en tres perfiles de ejercicio. Son 96 y no
miles porque calibrar las calculadoras cuesta ~13 min de cómputo por paciente.

| Perfil | MPC final: TIR / bajo 70 | Calculadora inteligente: TIR / bajo 70 | Δ TIR |
|---|---|---|---|
| Toda la cohorte | 69,7 % / 1,1 % | 69,7 % / 2,2 % | +0,1 [−0,8; +0,9] |
| Sedentario | 71,4 % / 0,9 % | 69,8 % / 1,3 % | **+1,6 [+0,3; +2,9]** |
| Moderado | 68,7 % / 1,2 % | 69,3 % / 2,2 % | −0,6 [−2,1; +1,0] |
| Activo | 68,7 % / 1,3 % | 69,8 % / 3,3 % (y 2,6 rescates/día) | −1,1 [−2,8; +0,7] |

El MPC empata en TIR con **la mitad de hipoglicemia**, y donde más la reduce es justo en las personas activas.

### 5.5 La versión final

**MPC final** = MPC mejor + rescate fijo de 15 g en la alarma:

$$
\min_a \ \mathbb{E}\big[J(a)\big] \quad \text{s.a.} \quad \widehat{\text{TBR}}_{70}(a) + t_{0{,}95}\,
\frac{\hat\sigma(a)}{\sqrt{N}} \le 4\,\%, \qquad \mathbb{E}[\text{rescates}(a)] \le 1{,}5,
$$

con alarma en CGM < 75 en 3 lecturas, ≤ 6 bolos y ≤ 2 colaciones al día. Primero se filtra con 20 escenarios y las
acciones que sobreviven se certifican con 200.

| Mundo | Mejor calculadora: TIR, bajo 70 (peor) | MPC final: TIR, bajo 70 (peor) | Δ TIR |
|---|---|---|---|
| Deichmann, 6 pacientes, 180 días de evaluación | 69,8 %, 3,6 % (5,4) | 69,3 %, 1,4 % (2,7) | −0,5 [−2,1; +1,2] |
| UVA/Padova, 15 personas, 60 días | 80,2 %, 1,7 % (5,1) | 86,9 %, 2,0 % (5,1) | **+6,8 [+3,3; +11,1]** |
| Cohorte virtual, 96 pacientes, 288 días | 69,7 %, 2,2 % (10,7) | 69,7 %, 1,1 % (10,3) | +0,1 [−0,8; +0,9] |

**Quedaron fuera**: comidas anticipadas, imputación de comidas, alarma de registro faltante y el límite de 6 %.

**Por qué el mensaje cambió respecto de la P3.** En la P3 el MPC realista ganaba +3,2 puntos en Deichmann. Ahora
empata, por tres razones: (1) el comparador es más fuerte (calculadora inteligente con regla de rescate de 3 lecturas);
(2) el MPC es más conservador para cumplir la carga realista también en UVA/Padova; y (3) se evalúa en días distintos
de los de ajuste y con noche tranquila. A cambio, el resultado es más honesto y se sostiene en tres mundos.

Documentos: `docs/informe_final.md` (y PDF), `docs/experimentos_y_objetivos.md`, `docs/resultados_fase3.md` a
`docs/resultados_fase6.md`.

---

## Fase 6 · La noche — 17 de noviembre

**Pregunta.** ¿Cuántas noches despierta a la persona el asistente? Un «despertar» es cualquier alarma después de las
22:30 (casi todas terminan en rescate).

**Qué se probó.** Que el MPC sepa que a las 22:30 toma su última decisión: un escudo más permisivo solo en esa
decisión, y un tope de 0,3 o 0,1 rescates nocturnos esperados.

| Estrategia (90 noches de ajuste) | Despertares por 100 noches | Noches con algún despertar | Bajo 70 de noche |
|---|---|---|---|
| Calculadora inteligente | 74 | 58 % | 2,8 % |
| MPC final | 67 | 56 % | 1,0 % |
| MPC final · ≤ 0,1 rescates nocturnos | 63 | 52 % | 0,8 % |

- El TIR no cambia, pero **las decisiones sí**: con el tope de 0,1, en 7 % de las noches pone menos bolo al dormir.
- En días de evaluación el efecto se confirma, pero es menor (61 → 59 despertares por 100 noches [−5; 0]).
- El efecto es chico porque el rollout desde las 22:30 **ya simulaba la noche sin correcciones**. Los despertares que
  quedan vienen de lo que el gemelo no anticipa.
- **Conclusión:** con ~la mitad de las noches con algún despertar (MPC 51 %, calculadora 49 % en evaluación), **la
  noche es el principal pendiente**. El tope de 0,1 no cuesta nada y queda como punto de partida.

---

## Fase 7 · Ejercicio: qué anunciar, cuándo y qué pasa si no se cumple — 21 de noviembre

Era el tercer próximo paso de la P3 (*cuándo avisar*). Se simularon el MPC final y la calculadora inteligente en 120
días con ejercicio (6 pacientes × 4 tipos de sesión × 5 días), **2520 simulaciones** en total. La «ventana del
ejercicio» va desde el inicio de la sesión hasta 4 h después de que termina.

### 7.1 Cuándo anunciar

| Anuncio | MPC: bajo 70 en la ventana |
|---|---|
| Al inicio del día (6:00) | **2,4 %** |
| Sin anuncio | 11,3 % (calculadora: 10,3 %) |
| 45 min antes | Igual que sin anuncio |

- **El anuncio es lo que hace seguro al MPC.** Con él, **baja el bolo de la comida previa** (3,7 U menos en las 2,5 h
  antes de la sesión) y llega con menos insulina activa.
- Avisar 45 min antes no sirve, porque a esa hora el bolo de la comida ya se puso.

### 7.2 Qué anunciar

**Basta con la hora y el tipo** de sesión (ni siquiera hace falta distinguir aeróbico suave de intenso). Duplicar la
incertidumbre en duración e intensidad no cambia la seguridad y cuesta 0,5–0,6 puntos de TIR.

**Paradoja de la calculadora:** si no sabe que el aeróbico es intenso, supone 70 % de VO₂máx y reduce el bolo, y así
**mejora** (de 19 % a 8 % bajo 70). Queda como pregunta para el doctor.

### 7.3 Mañana, tarde o noche

- Con anuncio, el MPC queda en **1–4 % bajo 70 en las tres franjas**, contra 7–16 % de la calculadora.
- La **tarde** es la más difícil (en el mundo de prueba la sensibilidad es máxima cerca de las 18:00).
- **Ejercicio de noche sin anunciar arruina la noche**: el MPC pasa de 0,6 a 1,7 despertares por noche.

### 7.4 Si la sesión no se cumple (sin avisar)

| Desvío | Qué pasa |
|---|---|
| **No ocurre** | Casi sin bajas, pero **52 % de la ventana sobre 180** y −6 puntos de TIR en el día |
| **Se atrasa 1–2 h** | **El caso peligroso**: 7–8 % bajo 70 y ~2 % bajo 54. El MPC deja de esperar el ejercicio, corrige (~1,9 U) y el ejercicio encuentra esa insulina activa |
| **Se adelanta** | Sin problema (1 % bajo 70) |

En todos los casos, **anunciar sigue siendo mejor que no anunciar**.

**Propuestas que salen de aquí:** que la persona pueda decir «ya no voy» o «lo cambio para las 17:00»; que el
asistente pregunte «¿vas a hacer el ejercicio?» si el reloj no ve actividad a la hora anunciada; y que el MPC sea
prudente con las correcciones mientras la sesión no empieza.

Documentos: `docs/ejercicio_resumen.md` (reúne `ejercicio_anuncio.md`, `ejercicio_hora_tipo.md` y
`ejercicio_desvios.md`).

---

## Fase 8 · mGIPsim como tercer mundo — 21 de noviembre

**Por qué.** UVA/Padova no tiene ejercicio ni glucagón. **py-mgipsim** (Hovorka extendido) es otra fisiología **con
ejercicio por frecuencia cardíaca**.

### 8.1 Integración

- `mpc/mgipsim.py` copia el modelo: 16 estados y 35 parámetros, idénticos al original (coincide hasta $10^{-15}$).
  Los 20 pacientes y la licencia GPL-3.0 son idénticos byte a byte. 30 tests nuevos.
- Se corrigió la **cohorte sorteada**, que daba basales imposibles (de 0,55 a 102 U/día): ahora se vuelve a sortear si
  la basal sale de 8–60 U/día.

### 8.2 Problema de compatibilidad encontrado

Con personas de mGIPsim, la calculadora calibrada en el gemelo y el MPC **recomendaban dosis varias veces mayores** que
las necesarias (en una persona, ICR de 3,2 g/U contra 15,5 titulado: 68 % bajo 70).

- **No es un error del código**: el gemelo de Deichmann ajustado al historial **no logra imitar** a estas personas.
- Causas: (1) en mGIPsim la insulina actúa con **otro ritmo** (máximo a las 4–6 h; en Deichmann ~3 h) y el gemelo no
  ajusta la cinética ($k_1$–$k_4$ fijos); (2) mGIPsim casi no baja la glucosa por sí solo; (3) con solo el historial no
  se separa «comida grande + insulina fuerte» de «comida chica + insulina débil», y el ajuste elige la segunda;
  (4) nadie revisaba al gemelo antes de usarlo.
- Esto conecta con el segundo próximo paso de la P3 (*corregir el efecto de la insulina en el gemelo*): el problema ya
  se veía en UVA/Padova (el gemelo subestima ~1,7 veces el efecto de la insulina).

### 8.3 Qué funcionó y qué no

| Intento | Resultado |
|---|---|
| Ajustar con $p_1$ fijo o con más resorte sobre las comidas | No lo resuelve de forma pareja |
| **Resorte sobre $p_3$ informado por la literatura** | **No ayuda**: con ~4.000 lecturas los datos dominan el prior |
| **Anclaje**: ICR y CF dentro de × [0,8; 1,25] de la terapia titulada | **Funciona en las 4 personas revisadas**: TIR 84–93 % (antes 16–86 %). Dos aún pasan el 4 % bajo 70 |

### 8.4 Replays del gemelo por perfil de ejercicio

Con 9 personas de mGIPsim, el pronóstico del gemelo **le gana a la persistencia por poco**: empata a 30 min y gana
5 %, 10 % y 15 % a 60, 120 y 240 min (en el perfil activo la ventaja casi desaparece). Contra personas de Deichmann
(control) gana 30–45 %. Hallazgo lateral: mGIPsim se parece más a un CGM real que nuestra cohorte de Deichmann, cuyos
picos de comida son demasiado rápidos.

### 8.5 Rangos de la literatura (26 fuentes)

Tabla de valores por defecto y rangos permitidos para los parámetros personalizables (rescate, colaciones, alarmas,
ICR, CF, dosis diaria, duración de la insulina, etc.). Lo principal:
- Los supuestos actuales (rescate de 15 g, colación al dormir bajo 120, dormir a las 22:30) **caen dentro de las
  guías**.
- La alarma nocturna en **70 mg/dL** es defendible (valor de fábrica de los CGM y umbral de nivel 1); bajo 65 no hay
  respaldo.
- El anclaje × [0,8; 1,25] equivale a **1–2 pasos clínicos de titulación** (10–20 % cada uno).
- La literatura **no justifica** hacer más lenta la insulina del gemelo: habría que estimarlo con el historial.

Documentos: `docs/compatibilidad_mpc_mgipsim.md`, `docs/replay_perfiles_mgipsim.md`, `docs/rangos_parametros.md`,
`docs/simuladores_externos.md`.

---

## Fase 9 · Pruebas finales y documentos de apoyo — 21 de noviembre (en curso)

### 9.1 Plan de pruebas finales (`pruebas_finales/PLAN.md`)

Responde la primera prioridad de la Fase 3: repetir las pruebas con **cientos de pacientes en tres mundos**.

- **Metodología:** el MPC siempre planifica con el gemelo de Deichmann. Se **valida** (se elige todo) en Deichmann con
  efectos ocultos y días de ajuste, y se **prueba** en mGIPsim y UVA/Padova con días de evaluación y **personas
  sorteadas nuevas**, porque las originales ya influyeron en decisiones (el límite de 6 % y el anclaje).
- **Nueva meta:** a lo más **10 % de las noches con algún despertar** (el doctor dijo que despertar «solo a veces
  ocurre»; el equipo fijó 10 %).
- **Comparador nocturno justo:** calculadoras **sin alarmas de noche**, como la mayoría de la gente, y una variante con
  colación al dormir si la glucosa está bajo 120.
- **Por implementar (sesión S0):** que el MPC minimice los **despertares esperados**, una colación reservada para la
  hora de dormir, umbral nocturno 75/70/65 y parámetros personalizables (rescates, colaciones, comidas, hora de
  dormir). Se congelaría un preset **«MPC noche»**.
- **Fases de replay:** R1, los tres modelos contra datos reales de la plataforma dm1lab.cl; R2, el gemelo sobre
  UVA/Padova y mGIPsim, para cruzar la calidad del gemelo con la ganancia del MPC.
- **Reparto:** 8 sesiones en la nube de 4 núcleos, 48 h de cómputo. Kevin: S0 (implementación y piloto), S1–S3 y el
  replay; Vicente: S4–S6. Cada mundo se divide en dos tramos de pacientes.

**Hecho en la rama `pruebas-finales`:** fusión de mGIPsim y ejercicio, anclaje, cohorte de UVA/Padova, opciones de
ejercicio en los mundos externos, calculadora sin alarmas de noche, corredor por tramos (`correr.py`,
`correr_tramo.sh`, `unir.py`) y sus tests.
**Pendiente:** el piloto y todas las corridas (la bitácora registra solo la preparación).

### 9.2 Documentos de apoyo

- **Documento explicativo** (`docs/explicacion/explicacion_gemelo_mpc.pdf`): cómo se ajusta Deichmann a una persona
  (mínimos cuadrados con resorte, identificabilidad), cómo funciona el filtro de Kalman, la conversión de frecuencia
  cardíaca a ejercicio, cómo se generan los escenarios y qué es la persistencia.
- **Preguntas para el doctor** (`docs/preguntas_doctor.md`): sobre la noche (porcentaje aceptable de despertares,
  alarmas, colación al dormir, basal), la carga diaria, las comidas y el ejercicio, cada una con por qué importa y qué
  haríamos según la respuesta.
- **Tareas pendientes** (`docs/tareas_pendientes.md`): lista viva para el equipo.

---

## Estado de los próximos pasos de la P3 (diapo 30)

| Próximo paso | Estado | Dónde |
|---|---|---|
| **MPC** · Usar distintos horizontes según la franja horaria | ⚠️ Parcial. Se probó un horizonte único de 3, 4, 5 y 7 h (gana 5 h); a la hora de dormir mira hasta las 7:00 y antes del ejercicio hasta 4 h después de la sesión. No se probó un horizonte distinto por franja | Fases 1 y 5 |
| **MPC** · Elegir el ajuste por defecto y un presupuesto por persona | ✅ Ajuste por defecto: MPC mejor (M33) y luego **MPC final**. ❌ Presupuesto por persona: aún no; está en la personalización de las pruebas finales | Fases 1, 5 y 9 |
| **MPC** · Analizar el funcionamiento con ejercicio | ✅ Hecho: anuncio, hora y tipo, franja del día y desvíos (2520 simulaciones), y cohorte de 96 pacientes en tres perfiles de ejercicio | Fases 5 y 7 |
| **MPC** · Herramientas de robustez frente a registros erróneos | ⚠️ Parcial. El MPC aguanta comidas corridas u omitidas y 6 sensores distintos; el detector de registros faltantes no mejoró el control. Inyecciones no registradas: sin probar | Fase 5 |
| **Gemelo** · Afinar el filtro de Kalman a cada paciente | ✅ Hecho justo antes de la P3 (31 oct, M29) y usado después en los pronósticos de P001 y HUPA-UCM | Fase 4 |
| **Gemelo** · Repetir con las 30 personas de UVA/Padova | ⚠️ En el plan. El MPC final se probó con 15 personas; el RL, con 5. Las pruebas finales usan las 30 originales más una cohorte sorteada | Fases 2, 5 y 9 |
| **Gemelo** · Afinar la simulación con distintas intensidades de ejercicio | ⚠️ Parcial. Se probó el MPC con más incertidumbre en duración e intensidad (no cambia la seguridad). Falta validar la conversión FC → ejercicio con glucosa real | Fase 7 |
| **Datos** · Revisar con los pacientes los registros faltantes | ❌ No con los pacientes. Se analizaron los bolos sin comida en HUPA-0027 y P001 (imputación), y las preguntas quedaron en `preguntas_doctor.md` | Fases 4 y 9 |
| **Cuándo avisar** · Prebolo (comida 15–20 min antes) | ❌ No se repitió con la versión final (antes de la P3, anunciar 20 min antes subía todas las estrategias 3–4 puntos). Anticipar las comidas habituales no aporta | Fase 5 |
| **Cuándo avisar** · Ejercicio: ¿al inicio del día, 45 min antes o no avisar? | ✅ Respondido: al inicio del día (o al menos antes del bolo de la comida previa); 45 min antes equivale a no avisar | Fase 7 |
| **Propuesta** · Detector de falta de registro ($d$ grande → «¿comiste o te inyectaste?») | ✅ Probado: detecta 38–45 % con 0,28 falsas alarmas al día, pero no mejora el control; queda fuera | Fase 5 |
| Lo que faltaba por ver (diapo 29): falta de registros de insulina y carbohidratos | ⚠️ Ver las dos filas anteriores | Fases 4 y 5 |

## Estado de los compromisos del Informe de Avance (16 oct)

| Compromiso | Estado hoy |
|---|---|
| **Objetivo**: en al menos 5 pacientes simulados, **< 4 % bajo 70** y **< 25 % sobre 180** | ✅ Bajo 70: el MPC final cumple también en el peor paciente del mundo de Deichmann (1,4 %, peor 2,7 %). En UVA/Padova (peor 5,1 %) y en la cohorte (peor 10,3 %) cumple solo en promedio. ❌ **Sobre 180: no se cumple en el mundo de Deichmann** (29,4 % en días de evaluación; 29,1 % en la cohorte). Sí en UVA/Padova (11,0 %). Ninguna calculadora baja de 25 % en Deichmann con carga realista |
| Criterio de éxito: más TIR que la calculadora y sin más hipoglicemia | UVA/Padova: ✅ (+6,8 puntos). Deichmann y cohorte: empate en TIR, con la mitad de hipoglicemia |
| Validar el simulador con **RMSD < 25 mg/dL** y MARD < 10 % al predecir el día siguiente | ❌ Con datos reales el día siguiente queda en ~35 mg/dL (el piso de esos registros es ~34). Se cambió el criterio a **ganarle a la persistencia**, que se cumple en las 10 personas de HUPA-UCM a 4 h |
| Personalizar con 1 día y repetir el ajuste cada 24 h | Cambiado antes de la P3: 1 día da 30 % de error en la sensibilidad; se usan 14 días con absorción común (D11) |
| Probabilidad de hipoglicemia con cota de Clopper–Pearson como restricción | Cambiado antes de la P3: era demasiado estricta; hoy se restringe el **tiempo bajo 70 ≤ 4 %** con cota t de Student |
| Mundo de prueba distinto del gemelo (glucagón, sensibilidad que cambia en el día, otro sensor) | ✅ Hecho, y ampliado a UVA/Padova, a una cohorte de 96 pacientes y, en curso, a mGIPsim |
| Comparar con la calculadora estándar + Riddell y con la práctica actual | ✅ Reglas 500/1800 y 500/1500, titulada (habitual), calibrada e inteligente |
| Métricas: TIR, TBR 70/54, TAR 180/250, LBGI/HBGI, CV, **por tipo de sesión** | ⚠️ Se reportan TIR, bajo 70/54, sobre 180, rescates, colaciones y bolos; por perfil de ejercicio y por tipo de sesión en los experimentos de ejercicio. LBGI/HBGI están implementados en `t1dsim/metrics.py`, pero no se reportan en los informes |
| RL como extensión, con **3 recompensas** (binaria, binaria + aviso de Kovatchev, solo Kovatchev) | ✅ Las tres: binaria con multiplicadores de Lagrange, con *shaping* de Kovatchev (v1 a v4) y solo Kovatchev (v1-K). Además, una biblioteca de presets. No le gana al MPC de forma robusta |
| «Modelo 3» alternativo | ❌ No se desarrolló un tercer enfoque. Lo más cercano son los presets de RL por tipo de paciente |
| Pacientes: gemelos de P001 y de personas de HUPA-UCM | ⚠️ El mundo de Deichmann tiene a HUPA-0027 y 5 niños del artículo. P001 se usa solo para pronóstico. 10 personas de HUPA-UCM, solo para pronóstico |
| Reclutar pacientes con la plataforma web | ❌ Solo HUPA-0027 y P001 en la plataforma. Hay una guía para sumar personas de HUPA-UCM |
| Noviembre: comparar los modelos, seleccionar la metodología final y validar con la contraparte | ✅ Comparación MPC vs RL y metodología final (MPC final). ⏳ Reunión de validación con el doctor: preguntas listas, reunión pendiente |
| Entregables: repositorio documentado, informe de validación e informe final | ⚠️ Repositorio con código, tests y documentos; `informe_final.md` como borrador del informe de validación. Falta el informe final del curso y la presentación final |

## Lo que sigue abierto

1. **El objetivo de hiperglicemia** (< 25 % sobre 180) no se cumple en el mundo de Deichmann (~29 %).
2. **La noche**: llevar las noches con despertar de ~50 % a ≤ 10 %.
3. **Correr las pruebas finales** (S0 → S1–S6 → unir y analizar) y el replay con datos reales.
4. **Validar la conversión FC → ejercicio** con glucosa real (HUPA-UCM con Fitbit, P001).
5. **El peor paciente de UVA/Padova**: ninguna estrategia cumple la meta de hipoglicemia.
6. **Personalización por persona** de horarios, tipo de insulina, rescates y topes, con sus riesgos documentados.
7. **Reuniones con el doctor**: esta semana y la última semana de clases.
8. **Entrega**: presentación final e informe.
