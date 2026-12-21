# Ajuste actual del MPC: oráculo, stock y rescates

<style>body { font-size: 9.6pt; line-height: 1.38; } table { font-size: 8.4pt; } h2 { margin-top: 12pt; } img { max-width: 88%; }</style>

Resumen de las decisiones M29 y M30 del [plan del MPC](../planes_y_bitacoras/plan_mpc.md) (M27 y M28 son la validación «como en la
práctica»). **Deja fijado el ajuste de hiperparámetros con que nos quedamos por ahora para el MPC** (sección 6).
Los números salen de
`scripts/control_mpc/mpc_experiments.py` y de su informe completo, [`resultados_experimentos_mpc.md`](../../resultados/diseno_mpc/resultados_experimentos_mpc.md).
Todos los resultados son **en simulación**, en el mundo de prueba del proyecto. Son 6 pacientes virtuales (5 niños
y HUPA-0027) y 5 tipos de día (sin ejercicio, aeróbico suave, aeróbico intenso, intervalos y fuerza).

## 1. Qué se hizo

1. **Experimento del gemelo oráculo.** Se le dio al MPC el modelo exacto del paciente, después la información
   exacta del día y, al final, se le quitó la incertidumbre. Sirve para saber si el MPC perdía contra la
   calculadora por el modelo (Deichmann) o por el controlador.
2. **Modificaciones al MPC** que pidió el equipo (horizontes cortos, umbral de 65, stock de inyecciones e
   ingestas) y las del plan anterior (nivel de la restricción, objetivo, escenarios…). Todas son opciones
   apagadas por defecto, con pruebas automáticas (187 en total).
3. **Tres mejoras para los rescates:** el presupuesto de rescates, la regla de los 15 inteligente y una alarma
   menos sensible.
4. **Evaluación en tres pasos para no engañarnos:**
   - una **búsqueda** en días de ajuste (30 días, uno por paciente y tipo de sesión);
   - **combinaciones** de lo que funcionó;
   - una **confirmación** en 60 días nuevos, nunca usados para elegir.

   Todas las estrategias ven los mismos días, así que las diferencias son **pareadas**. El intervalo de confianza
   (IC 95 %) remuestrea pacientes completos. En total fueron unos 45 min de cómputo en 4 núcleos.

## 2. Cómo decidía el MPC (antes de este trabajo)

| Pieza | Qué hace | Para qué |
|---|---|---|
| Eventos | Decide en cada comida, revisión (cada 30 min), antes del ejercicio, alarma y hora de dormir | Recomendar solo cuando hace falta |
| Filtro de Kalman | Estima el estado oculto y la sensibilidad a la insulina desde el CGM | El CGM mide 1 de los 14 estados |
| Acciones | Dosis de 0–10 U × carbohidratos de 0–45 g × instante del bolo | Algo concreto, posible con un lápiz |
| Escudo | Reglas duras: no corregir bajo 150, 2 h entre correcciones, tope de insulina activa… | Descartar lo peligroso sin depender del modelo |
| Escenarios | 20 y luego 200 futuros posibles: foto, absorción, ejercicio, parámetros y estado | Decidir robusto, no para el caso promedio |
| Rollout | Después de la acción, decide la calculadora (rescates, bolos de comidas futuras) | Saber que podrá corregir después |
| Objetivo y restricción | Menos tiempo sobre 180, con el tiempo esperado bajo 70 ≤ 4 % por horizonte (cota al 95 %) | Hiperglicemia mínima con la hipoglicemia acotada |
| Línea base | Calculadora con ICR y CF calibrados por paciente | Compararse contra algo fuerte |

**Resultado anterior:** casi sin hipoglicemia, pero con el mismo TIR que la calculadora o menos. El MPC era
demasiado prudente.

## 3. El gemelo oráculo: ¿modelo o controlador?

30 días; cada nivel agrega una cosa al anterior. La calculadora se calibró también en el paciente real de
cada día (calc-O1), y el MPC oráculo usa esa misma calculadora.

| Estrategia | TIR | Bajo 70 | Bajo 54 |
|---|---|---|---|
| Calculadora en el gemelo (calc-O0) | 72,8 % | 4,1 % | 0,7 % |
| Calculadora en el paciente real (calc-O1) | 73,3 % | 3,7 % | 0,9 % |
| MPC actual (O0) | 72,1 % | 0,7 % | 0 % |
| O1: el gemelo **es** el paciente real | 71,9 % | 0,4 % | 0 % |
| O2: además conoce las comidas y el ejercicio reales | 73,5 % | 0,8 % | 0 % |
| O3: además, sin incertidumbre | 73,7 % | 0,5 % | 0 % |

**Conclusión:** el modelo perfecto no le sube el TIR al MPC. **El límite estaba en el controlador** (lo prudente de
la restricción y el objetivo), no en el modelo de Deichmann. Cambiarlo por otro modelo (p. ej. simglucose) no
arreglaría esto, aunque sigue sirviendo para validar contra un paciente de otro modelo.

## 4. Las modificaciones y qué buscaba cada una

| Modificación | Qué hace | Problema que ataca |
|---|---|---|
| **Stock de inyecciones** | ≤ 8 bolos al día contando los de comida; una corrección solo si quedan inyecciones para las comidas típicas que faltan. El bolo de una comida nunca se bloquea | Carga de inyecciones (se usan 3–5 al día) |
| **Stock de ingestas** | ≤ 4 ingestas extra al día, una guardada para un rescate; los rescates nunca se bloquean | Que el MPC no "arregle" todo comiendo |
| **Precio sombra** | Cada corrección o colación "cuesta" en el objetivo, más cuanto menos stock queda | Repartir el stock en el día |
| **Horizonte de 1 h (3–5 h de noche)** | Lo que propuso el equipo | Decisiones más reactivas |
| **Objetivo en ventana corta** | La hiperglicemia se mide en 1 h y la hipoglicemia en 5 h | Lo mismo, sin perder de vista la caída posterior |
| **Umbral de 65** | La restricción usa 65 en vez de 70 | Relajar la prudencia (validar con el médico) |
| **Nivel del TBR (8 y 12 %) y presupuesto diario** | Tope más laxo; o un tope que sale de lo que queda del 3 % diario | El MPC usaba 0,7 % bajo 70 de un 4 % permitido |
| Objetivo por exceso, cola proyectada, escenarios × 0,6, dosis de 0,5 U, gemelo con glucagón, política base que corrige, 3 h entre bolos | Ajustes finos | Otras fuentes posibles de prudencia |
| **Regla de los 15 inteligente** (M30) | No repetir el rescate si la glucosa ya sube | Un episodio contaba como 3–4 rescates |
| **Alarma menos sensible** (M30) | La alarma predictiva exige CGM < 80, bajando, y 2 lecturas seguidas | Rescates por ruido del sensor |
| **Presupuesto de rescates** (M30) | Los rescates esperados en el horizonte, con cota al 95 %, bajo lo que queda de un presupuesto diario | Que el MPC no "compre" TIR con rescates |

## 5. Resultados

**De a una** (30 días de ajuste; ΔTIR pareado contra la calculadora con stock, que tuvo 72,6 % de TIR y 4,2 % bajo 70):

| Variante | ΔTIR | Bajo 70 | Rescates al día |
|---|---|---|---|
| MPC de referencia + stock | −1,1 | 0,4 % | 3,1 |
| Presupuesto diario | **+5,6** | 1,3 % | 6,5 |
| Umbral de 65 / TBR ≤ 12 % / TBR ≤ 8 % | +4,6 / +4,4 / +2,9 | 1,1 / 1,4 / 0,9 % | 5,6 / 6,5 / 4,9 |
| Horizonte de 1 h (3 o 5 h de noche) | +4,1 | 0,7–0,8 % | **9,2** |
| Gemelo con glucagón / política base que corrige | +0,3 / −0,3 | ≈ 0,4 % | 3,3 |
| Precio sombra | −1,3 | 0,2 % | 3,0 (3,5 bolos al día) |
| Objetivo en ventana corta, por exceso, escenarios × 0,6, 0,5 U, 3 h entre bolos | −0,9 a −2,2 | ≈ 0,3 % | ≈ 3 |
| Cola proyectada | −11,5 | 0,1 % | 1,7 |

![Estrategias confirmadas](../experimentos_intermedios/figuras/mpc_experimentos.png)

**Confirmación** (60 días nuevos, contra la calculadora con stock):

| Estrategia | TIR | ΔTIR [IC 95 %] | Bajo 70 (máx. paciente) | Bajo 54 | Rescates al día | Insulina [U/día] | Cumplen* |
|---|---|---|---|---|---|---|---|
| Calculadora + stock | 71,6 % | — | 4,6 % (7,2) | 0,75 % | 4,9 | 23 | 0/6 |
| MPC de referencia + stock | 71,9 % | +0,3 [−2,2; +2,7] | 0,6 % (1,7) | 0 % | 2,7 | 20 | 1/6 |
| Presupuesto diario | 78,5 % | +6,8 [+4,0; +9,1] | 1,8 % (2,6) | 0,11 % | 6,4 | 34 | 5/6 |
| Presupuesto + 65 + 1 h + glucagón | **84,0 %** | +12,4 [+10,1; +14,6] | 1,6 % (2,3) | 0,09 % | **9,8** | 44 | 5/6 |

**Con las mejoras de rescates** (60 días nuevos, contra la calculadora con stock y la misma regla inteligente:
71,8 % de TIR, 4,6 % bajo 70, 4,7 rescates al día). Todas las variantes del MPC usan además la alarma menos sensible:

| Estrategia | TIR | ΔTIR [IC 95 %] | Bajo 70 (máx.) | Bajo 54 | Rescates al día (días > 4) | Insulina | Cumplen* |
|---|---|---|---|---|---|---|---|
| R0: MPC de referencia | 71,5 % | −0,3 [−2,7; +1,8] | 1,1 % (2,1) | 0,02 % | **2,3** (3 %) | 20 | 1/6 |
| R0 + rescates ≤ 2 | 71,2 % | −0,6 [−2,9; +1,5] | 1,0 % (1,9) | 0,02 % | **2,2** (2 %) | 20 | 0/6 |
| R2: presupuesto + 65 + rescates ≤ 2 | 73,4 % | +1,6 [−1,4; +5,1] | 1,6 % (1,9) | 0,19 % | 3,0 (8 %) | 24 | 2/6 |
| **R1: presupuesto + rescates ≤ 3** | **75,0 %** | **+3,2 [+0,2; +6,2]** | 2,3 % (3,5) | 0,26 % | 3,5 (15 %) | 28 | 2/6 |

**Prueba larga de R1 + rescates ≤ 3** (300 días: 10 por paciente y tipo de sesión, contra la calculadora con stock y la regla):

| | TIR | ΔTIR [IC 95 %] | Bajo 70 (máx.) | Bajo 54 | Rescates al día (días > 4) | Cumplen* |
|---|---|---|---|---|---|---|
| Calculadora + stock + regla | 71,2 % | — | 4,6 % (7,6) | 0,58 % | 5,0 (47 %) | 0/6 |
| **R1 + rescates ≤ 3** | **73,7 %** | **+2,5 [+0,5; +4,7]** | **2,7 % (3,5)** | 0,18 % | **3,6** (18 %) | **3/6** |
| R0: MPC de referencia | 70,7 % | −0,4 [−1,6; +0,9] | 1,1 % (1,8) | 0,02 % | 2,4 (6 %) | 1/6 |
| Reglas 500/1800 (las de uso común; sin stock ni reglas de ejercicio) | 66,4 % | R1: +7,3 [+1,4; +14,8] | 3,1 % (7,4) | 0,48 % | 3,8 | — |
| Reglas 500/1500 | 66,5 % | R1: +7,1 [+1,4; +14,3] | 3,2 % (7,4) | 0,50 % | 3,8 | — |

Las reglas 500/1800 y 500/1500 son las calculadoras que usa mucha gente hoy: ICR = 500/TDD y CF = 1800/TDD (o
1500/TDD), con la dosis diaria típica (TDD = 2 × basal) y sin titular. Frente a ellas, R1 gana **+7 puntos de TIR**
con menos hipoglicemia (gana en el 71 % de los días). Las reglas dejan más tiempo sobre 180 (30 %) porque dan poca
insulina.

La ventaja se sostiene: +3,2 puntos en los 60 días de antes y +2,3 en los 240 nuevos. R1 gana en el 64 % de los
días y tiene más TIR en 5 de 6 pacientes. En el niño 2 pierde 1,6 puntos de TIR, pero baja su hipoglicemia de
7,6 % a 3,5 %. Gana en todos los tipos de sesión, aunque con aeróbico intenso apenas (+0,4 puntos de TIR); ahí
la hipoglicemia baja de 7,1 % a 2,8 %.

\*Criterio del Informe 5.4 por paciente: bajo 70 ≤ 4 %, bajo 54 ≤ 1 %, sobre 180 ≤ 25 % y más TIR que la
calculadora sin más hipoglicemia. El stock de inyecciones se cumplió siempre (máximo 8 en un día).

**Lo que muestran:**

- **El TIR se gana relajando la prudencia, y se paga con rescates y comida.** Las variantes con más TIR recetan
  casi el doble de insulina y la compensan con 6–10 rescates y ~250 g extra al día. Es una pelea entre insulina
  y comida, inaceptable para el paciente.
- **El horizonte de 1 h gana TIR solo porque cuenta con los rescates**: no ve la caída de 2 a 4 h y la arregla
  comiendo. Con el presupuesto de rescates no logra cumplirlo (~6 al día). La versión segura (objetivo en 1 h,
  seguridad en 5 h) no mejora nada.
- **El presupuesto de rescates sí funciona.** Con R1 + rescates ≤ 3 el MPC gana **+3,2 puntos de TIR** con la
  mitad de la hipoglicemia de la calculadora y **3,5 rescates al día**, contra 4,7. Es el mejor equilibrio que
  encontramos.
- **La alarma menos sensible tiene un costo:** con menos rescates predictivos, el tiempo bajo 70 sube (R2 pasó de
  1,6 % a 4 % en la búsqueda) hasta que el presupuesto de TBR lo vuelve a frenar.
- **Las ingestas totales siguen altas.** Incluso R1 + rescates ≤ 3 hace ~6 ingestas extra al día (3,5 rescates y
  ~3 colaciones): con las 3 comidas son ~9, más que las 7 pedidas. La calculadora hace ~5 extra (~8 en total).

## 6. ¿Qué tan bien andamos frente a la calculadora?

- **En hipoglicemia, mucho mejor:** todas las versiones del MPC quedan entre 1 y 2,3 % bajo 70 y ~0–0,3 % bajo
  54, contra 4,6 % y 0,75 % de la calculadora. Ningún paciente pasa el 4 % (la calculadora lo pasa en 4 de 6).
- **En TIR, depende de cuánto se acepte en rescates:**
  - con ≤ 2–3 rescates al día: igual a la calculadora (R0) o +1,6 puntos (R2, sin significancia);
  - con ~3,5 rescates (menos que la calculadora): **+2,5 puntos** (R1, significativo en 300 días; +3,2 en los primeros 60);
  - sin límite de rescates: hasta +12 puntos, pero no es aceptable.
- **En carga para el paciente:** ≤ 8 inyecciones siempre (~4,5 al día contra 3,4 de la calculadora). Hay menos
  rescates que con la calculadora, pero no menos ingestas totales.
- **Ajuste con que nos quedamos por ahora: R1 + rescates ≤ 3.** Queda en el código como `CURRENT_MPC`,
  `CURRENT_SAFETY` y `CURRENT_CALC` (`mpc/config.py`). Los valores por defecto no cambian, así que las evaluaciones
  anteriores se pueden repetir igual. Como versión conservadora, para conversar con el médico, queda **R0**: el MPC
  de referencia con la regla y la alarma nuevas.

| Hiperparámetro | Valor | Qué hace |
|---|---|---|
| `constraint` | `"tbr"` | Restringe el tiempo esperado bajo 70 (y bajo 54 ≤ 1 %), con una cota al 95 % (M26) |
| `tbr_daily_budget`, `tbr_daily_target`, `tbr_budget_gain`, `tbr_budget_bounds` | sí, 3 %, 3, 1–15 % | Tope por horizonte = 3 × lo que queda del 3 % diario bajo 70 / lo que queda del día |
| `rescue_budget`, `rescue_budget_gain`, `rescue_budget_bounds` | 3 al día, 2, 0,2–2 | Rescates esperados en el horizonte ≤ 2 × los que quedan × H / lo que queda del día |
| `alarm_cgm_max`, `alarm_confirm` | 80 mg/dL, 2 | Alarma predictiva solo con CGM < 80, bajando, y 2 lecturas seguidas con pronóstico < 70 |
| `rescue_smart` (calculadora) | sí | No repetir el rescate si la glucosa ya sube (en los 30 min siguientes) |
| `stock`, `max_injections_stock`, `max_snacks_per_day` | sí, 8, 4 | ≤ 8 bolos al día con reserva para las comidas que faltan; ≤ 4 ingestas extra (una para un rescate) |
| Resto (`hypo` = 70, horizontes de 5 h, 20/200 escenarios, ε, escudo) | por defecto | Sin cambios: el umbral de 65 y el horizonte de 1 h no entraron |

```python
from dataclasses import replace
from mpc import CURRENT_CALC, CURRENT_MPC, CURRENT_SAFETY, MPCStrategy
mpc = MPCStrategy(p.with_calc(replace(p.calc, **CURRENT_CALC)), cfg=CURRENT_MPC, safety=CURRENT_SAFETY)
```

## 7. ¿Estamos poniendo parches?

En parte, y es normal. El diseño de controladores es iterativo: se plantea el problema, se mide, aparece una
falla (aquí, los rescates) y se agrega una restricción. Así se diseñaron también los páncreas artificiales
comerciales, con capas de seguridad sobre un MPC.

Lo que **no** conviene es que cada arreglo quede como una regla suelta. Casi todo lo que agregamos es lo mismo
visto de distintas formas: **un presupuesto diario de algo escaso**. Son el tiempo bajo 70, los rescates, las
inyecciones y las colaciones. Eso tiene una formulación limpia, el **MDP con restricciones** (Altman, 1999):

$$\min\; \mathbb{E}[\text{tiempo sobre 180}] \quad \text{s.a.}\quad \mathbb{E}[\text{bajo 70}] \le b_1,\;
\mathbb{E}[\text{rescates}] \le b_2,\; \text{inyecciones} \le b_3,\; \text{ingestas} \le b_4 \text{ (por día)},$$

que se resuelve con un **multiplicador (precio) por recurso**, ajustado para que en lazo cerrado se cumpla cada
presupuesto. El precio sombra, el presupuesto de TBR y el de rescates ya son versiones de esto. El paso siguiente
es unificarlos y calibrar los multiplicadores en vez de agregar reglas.

## 8. Próximas mejoras

1. **Unificar los presupuestos** en una sola formulación con multiplicadores calibrados en días de ajuste
   (sección 7), incluido el de ingestas totales (≤ 7).
2. **Anticipar las comidas típicas** con el historial: si la glucosa va a bajar y la persona suele comer pronto,
   sugerir adelantar la comida en vez de una colación.
3. **Contar el episodio de hipoglicemia, no cada repetición**, y usar un rescate según el peso (ISPAD: ~0,3 g/kg)
   para resolverlo con una sola ingesta.
4. **Frontera TIR–rescates**: R1 ya se confirmó en 300 días. Falta recorrer presupuestos de rescates de 2 a 4
   (y de TBR) en días largos para elegir el punto con el médico.
5. **Validar el ajuste actual «como en la práctica»** (M27–M28: gemelo ajustado con un historial, personas
   UVA/Padova, `archivo/scripts/mpc_validacion_practica.py`). Esos resultados son del MPC por defecto, no de este ajuste.
   Después, validar con el médico: el umbral de 65, los presupuestos y el escudo son decisiones clínicas.

**Fuentes de los límites** (verificadas con búsquedas bibliográficas, sin acceso al texto completo):

- Bolos al día: Hellman et al. 2024, *Diabetes Obes Metab* 26:301 (4,8 bolos al día; 6–8 considerados óptimos)
  y MacLeod et al. 2024, *Diabetes Technol Ther* 26:33 (≥ 3 dosis al día).
- Carga de las inyecciones: Peyrot et al. 2010, *Diabetes Care* 33:240.
- Colaciones: Delahanty y Halford 1993, *Diabetes Care* 16:1453; ensayo NCT05147324 (3–4 comidas + 1–2
  colaciones).
- Precio sombra: Talluri y van Ryzin 2004.
