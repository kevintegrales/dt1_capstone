# Revisión independiente de las pruebas finales

Rama revisada: `pruebas-finales` (commit `653e885`). Fecha: 2026-11-21. Todo lo que aparece aquí es **simulado**.

Corridas propias, todas con `--semillas ajuste` (≈ 15 min de cómputo en 4 núcleos). Los CSV están en
`archivo/experimentos_intermedios/revision/<mundo>/runs.csv`:

| Mundo | Personas | Pruebas | Días |
|---|---|---|---|
| `cohorte` | paciente 0 | T1 y T10 | 1 |
| `uva` | persona 30, sorteada | T1 | 1 |
| `mgipsim` | personas 0 a 11, las originales | T1 | 1 por tipo, es decir 5 por persona |

## 1. Veredicto

1. **No se puede lanzar tal como está.** S0 no está hecha: T11 y T12 no existen en `battery()`, tampoco `MPC noche`
   ni la calculadora con colación al dormir, y el piloto no se corrió.
2. **El anclaje no arregla el MPC en mGIPsim.** Repetí el criterio del paso 3 de S0 en 12 personas originales:
   `MPC final anclado` deja 16,4 % bajo 70 y 9,1 % bajo 54, con 9,5 rescates al día. En las 4 personas del
   diagnóstico deja 12,5 % bajo 70, y la meta es ≤ 4 %. Solo se ancla la política base; el gemelo sigue creyendo
   que la insulina es débil y el MPC corrige de más.
3. **El reporte final da resultados equivocados.** `select()` se queda solo con los días que tienen **todas** las
   variantes. Al juntar T4–T6, que solo usan días con ejercicio, con T7 y T12, que solo usan 20 personas, el resumen
   se calcularía con alrededor del 8 % de los días.
4. **La métrica de la noche está incompleta.** Faltan bajo 54 nocturno, eventos de hipoglucemia nocturna y TAR
   nocturno. Además, la «calculadora realista» no despierta ni con una hipoglucemia severa.
5. Hay que corregirlo primero (sección 5). Después, el cómputo alcanza de sobra: los tiempos medidos son 5–10 veces
   menores que los que supone el plan.

## 2. Problemas, por gravedad

### Bloqueantes

**B1. Con el anclaje, el MPC sigue con mucha hipoglucemia en mGIPsim.**
- **Evidencia.** Días de ajuste, 12 personas × 5 días, T1:

  | Estrategia | TIR | Bajo 70 (p90 de personas) | Bajo 54 | Rescates/día | Insulina (U/día) | Noches con despertar |
  |---|---|---|---|---|---|---|
  | Habitual (titulada) ★ | 86,0 | 2,2 (4,4) | 0,29 | 3,3 | 14,6 | 30 % |
  | Calculadora inteligente anclada | 89,4 | 5,2 (10,0) | 1,58 | 4,2 | 16,8 | 52 % |
  | **MPC final anclado** | **76,4** | **16,4 (29,6)** | **9,09** | **9,5** | **22,2** | 55 % |
  | Calculadora inteligente, sin anclar | 65,8 | 32,8 | 25,5 | 26,7 | 37,0 | 73 % |

  El MPC queda sobre 4 % en las 12 personas (5,4 a 32,1 %). En 9 de ellas inyecta entre 43 y 124 % más insulina que la habitual.
  Δ TIR contra ★: −9,6 [−16,1; −3,2].
- **Causa.** `mpc/bench.py:488-495` recorta el ICR y el CF de la política base, pero el MPC planifica con el mismo
  `prep.twin`. Según `docs/compatibilidad_mpc_mgipsim.md` §2, en ese gemelo 1 U baja la glucosa entre 3 y 18 veces
  menos que en la persona. Las correcciones de las revisiones pueden llegar a `max_dose = 10` U, y en las comidas a
  la dosis de la calculadora + 3 U (`mpc/config.py:156-157`): el gemelo las considera seguras. La prueba del
  documento de compatibilidad que «funciona en las cuatro» fue con la **calculadora**, no con el MPC.
- **Corrección.** Antes de lanzar, elegir una de estas opciones en mGIPsim con días de ajuste. Es lo que el paso 3
  de S0 ya manda revisar.
  - (a) **Anclar el gemelo**: escalar $p_3$, o la ganancia de la insulina, para que la caída a 4 h por 1 U del gemelo
    calce con la que implica el CF titulado.
  - (b) **Limitar la dosis del MPC según la terapia titulada**: en una comida, a lo más ×1,25 la dosis de la
    calculadora anclada; en una corrección, a lo más $(G-\text{meta})/CF_{\text{anclado}}$.
  - (c) **Validar el gemelo antes de usarlo** (propuesta 2 del documento de compatibilidad y R2): si no le gana a la
    persistencia en días guardados, se vuelve a la calculadora anclada.

  Si nada cumple ≤ 4 %, el resultado honesto es «el MPC no se transfiere a mGIPsim sin validar el gemelo», y conviene
  saberlo antes de gastar 48 h.

**B2. `select()` y `scripts/control_mpc/bench.py --reporte` sobre `final/todo`.**
- **Evidencia.** `mpc/bench.py:800-809` usa la intersección de todas las variantes, y `scripts/control_mpc/bench.py:63` la
  llama sin `names`. Lo probé con datos sintéticos: 100 personas × 5 días, T7 en 20 personas y T4 en 2 días por
  persona. Quedan **40 de 500 días**. El resumen del paso 6.2 saldría con un subconjunto sesgado: solo días con
  ejercicio y las primeras 20 personas de cada tramo.
- **Corrección.** El análisis debe trabajar por prueba: `select(rows, mundo, names=variantes_de_Tk ∪ comparadores)`,
  restringido al subconjunto de días de esa prueba. Agregar a `correr.py` una función `tests_for(world)` que el
  análisis reutilice, y una prueba en `tests/` que verifique que T1 usa todos los días.

**B3. S0 no está hecha.** `--listar` en los tres mundos no muestra T11 ni T12, ni `MPC noche`, ni la «calculadora +
colación al dormir». T10, las calculadoras sin alarmas de noche, sigue en prioridad C y no forma parte de T1. Esto ya
está en el plan; lo marco porque «lanzar ahora» correría la batería vieja.

### Importantes

**I1. ★ excluye a la calculadora anclada y no mira la carga.**
- **Evidencia.** `best_calculator` (`mpc/bench.py:849-863`) acepta solo nombres que son presets (`_is_calc`).
  `_is_calc("Calculadora inteligente anclada")` da `False`, igual que todas las variantes «· sin alarmas de noche».
  Además, ★ se elige solo por las metas de hipoglucemia y el TIR. En mi corrida de mGIPsim con 1 persona, ★ salió
  «Reglas 500/1500», con 4,4 rescates al día y 3 alarmas por noche.
- **Riesgo.** ★ puede quedar como una calculadora con una carga que nadie aceptaría. Y la «★ realista» del plan,
  sin alarmas, no se puede elegir con el código actual.
- **Corrección.** Pasar `candidates` en forma explícita en cada mundo. Para la ★ con alarmas: todas las de T1,
  incluida la anclada. Para la ★ realista: las variantes «· sin alarmas de noche», incluida **Habitual sin alarmas**,
  que hoy no existe y es ★ en UVA/Padova (Fase 5) y en mGIPsim. Regla: el mejor TIR entre las que cumplen metas
  **y** carga. Si ninguna cumple ambas, la de menor bajo 70. Reportar siempre también contra la Habitual.

**I2. Faltan métricas nocturnas para decidir el umbral y para comparar «sin despertar».**
- **Evidencia.** `_night` (`mpc/bench.py:621-630`) solo guarda `tbr70_noche` y `gmin_noche`. No hay bajo 54
  nocturno, aunque el plan 2.2.5 lo usa como criterio, ni TAR nocturno, ni eventos (≥ 15 min seguidos bajo 54).
  `markdown_table` tampoco muestra el TAR > 250.
- **Evidencia de que importa.** En la cohorte, paciente 0, la «Calculadora inteligente · sin alarmas de noche» pasa
  de 5,8 % a **22,8 % bajo 70 nocturno** (bajo 70 del día: 4,0 → 9,3 %), con 0 despertares por construcción
  (`closed_loop.py:307`).
- **Corrección.** Agregar `tbr54_noche`, `tar180_noche`, `evento54_noche` (algún tramo ≥ 15 min < 54) y
  `min_bajo54_noche`. Elegir el umbral nocturno (75/70/65) con «noches con evento < 54» ≤ X %, por noche, y no con un
  promedio de tiempo, que diluye eventos raros.

**I3. La comparación de la noche contra calculadoras «que no despiertan» no es justa, y la meta de 10 % es trivial
para ellas.**
- Una calculadora sin alarmas tiene 0 % de noches con despertar por definición, y deja la hipoglucemia sin tratar
  hasta las 6:00.
- **Corrección.** (1) Para todas las estrategias, agregar un **despertar espontáneo** por hipoglucemia severa: por
  ejemplo, G < 54 durante 20 min → rescate de 15 g, contado como despertar. Muchas personas no despiertan
  (hipoglucemia nocturna inadvertida), así que conviene correr las dos versiones, con y sin despertar espontáneo, como
  sensibilidad. (2) La pregunta principal de la noche debe ser conjunta: noches con despertar **y** noches con
  evento < 54. «Gana» quien mejora una sin empeorar la otra.

**I4. El «peor 10 %» con 3–5 días por persona mide sobre todo ruido.**
- **Evidencia.** Separé la varianza del bajo 70 medio por persona en su parte día a día y su parte entre personas:

  | Datos | Estrategia | Días por persona | Parte de la varianza que es ruido día a día |
  |---|---|---|---|
  | Fase 6 | MPC final | 3 | 74 % |
  | Fase 6 | Calculadora inteligente | 3 | 64 % |
  | Fase 5 | MPC final | 4 | ≈ 100 % |

  El p90 entre personas y el «peor paciente» quedan inflados, y más para la estrategia con más varianza día a día.
- **Corrección.** Más días por persona (≥ 10; el cómputo alcanza, ver I8). Reportar el p90 con un modelo de efectos
  aleatorios, o al menos con la corrección de varianza dentro/entre, además del crudo. Para Δ TIR medio no hace falta
  más: con N = 200 y 5 días, el IC 95 % ya es ±0,53 puntos (con 10 días, ±0,44).

**I5. La restricción por decisión no garantiza la meta por día, y a menudo no se cumple.**
- **Evidencia.**
  - Fase 6 (cohorte): solo **69 %** de las decisiones del MPC quedan certificadas. Las demás caen al «más seguro»
    (`mpc/controller.py:160-170`), y **10 %** de los días pasan 4 % bajo 70.
  - Fase 5 (UVA/Padova): 77 % de decisiones certificadas, 17 % de los días sobre 4 % y 10 % de los días sobre 1 %
    bajo 54.
  - La cota de t de Student sobre 200 escenarios solo cubre el error de muestreo **del gemelo**. B1 muestra que la
    incertidumbre que domina es la del modelo.
- **Corrección.** No cambiar el MPC ahora. Sí reportar por mundo: % de decisiones certificadas, por tipo de evento,
  y % de días sobre 4 %. En el informe, describir la restricción como «tiempo esperado bajo 70 ≤ 4 % según el gemelo,
  cuando es factible», y no como una garantía.

**I6. El anclaje en UVA/Padova no está validado y rompe el vínculo con la Fase 5.**
- El anclaje se diseñó para mGIPsim. En UVA/Padova, el resultado positivo de la Fase 5 (+6,8 [+3,3; +11,1]) fue
  **sin anclar**, y T1 de `uva` ya no tiene `MPC final` sin anclar.
- En mi único día con la persona 30, el MPC anclado dejó 7,1 % bajo 70 y 4,5 % bajo 54. Es un solo día, sin valor
  estadístico, pero muestra que no se puede dar el anclaje por inocuo.
- **Corrección.** Agregar `MPC final` sin anclar a T1 en `uva`. Cuesta 1 estrategia.

**I7. `unir.py` no detecta varias cosas.**
- Un día que falla se descarta en silencio (`mpc/bench.py:776-778`). `select()` lo saca también a las demás
  estrategias, y si las fallas se concentran en días difíciles, eso es sesgo.
- Ningún tramo guarda la versión del código ni de la batería. Las sesiones S1–S6 parten de `origin/pruebas-finales`
  en momentos distintos, y S0 sigue cambiando código.
- No revisa que cada tramo tenga todas las variantes × días esperados, ni que todas las filas sean de `evaluacion`.
- Si una sesión relanza mientras el proceso viejo sigue vivo, se escriben filas duplicadas. Me pasó en `uva`: dos
  procesos escribieron el mismo CSV. `unir.py` las detecta como «día repetido» y aborta todo.
- **Corrección.**
  - Cada tramo escribe un `meta.json` con el commit, el hash de la batería, el mundo, el tramo y los días.
    `unir.py` exige que todos coincidan.
  - `correr.py` escribe `errores.csv` con (variante, persona, semilla, excepción). `unir.py` informa los días
    esperados contra los obtenidos, por variante.
  - Un archivo de bloqueo por tramo (`flock`) en `correr_tramo.sh`.
  - Dato a favor: los duplicados de mi corrida eran idénticos en todas las métricas, aunque cada proceso preparó la
    persona por su cuenta. Las simulaciones son deterministas entre procesos, así que repartir en sesiones no cambia
    los resultados.

**I8. Los costos del plan parecen sobrestimados unas 5–10 veces. Hay que confirmarlo en el piloto.**
- Medido aquí (4 núcleos), en mGIPsim:
  - preparar una persona: ≈ 2,1 núcleo·min;
  - calibrar una calculadora: ≈ 0,1 núcleo·min, no 13;
  - un día: ≈ 0,6 núcleo·s en promedio entre las 7 estrategias de T1.
- En Deichmann, un día del MPC con escenarios completos (1120 a 6720 simulaciones por decisión) tomó ≈ 11 s, contando
  la compilación. En la Fase 6, la mediana fue 0,9 s por decisión, ≈ 35 s por día.
- **Consecuencia.** Si el piloto lo confirma, conviene usar el cómputo en **más días por persona** (I4) y en las
  variantes de I6, I3 y la sección 4, más que en subir N.

### Menores

**M1. Semillas que se repiten entre conjuntos** (`mpc/bench.py:392-395, 529, 581`; `mpc/practice.py:60-62`).
- `uva`, evaluación de la persona k + 30 = ajuste de la persona k. Además, la persona k + 30 se sortea alrededor de
  la k, así que vive casi los mismos días que su base: hay 60 semillas compartidas en el rango de la prueba.
- `mgipsim`, evaluación de la persona k + 30 = ajuste de la persona k.
- Historial de UVA/Padova de la persona j + 10 = días de evaluación de la persona j. Titulación de la persona j + 20
  = evaluación de la persona j.
- No hay fuga real: no se eligió nada con días de ajuste de UVA/Padova, y nunca es la misma persona. Pero sí hay
  correlación entre conjuntos que deberían ser independientes.
- **Corrección.** Mover las bases de **ajuste** fuera del rango, por ejemplo `uva` 9 760 000 y `mgipsim`
  9 860 000. No afecta los resultados de evaluación ni las cachés anteriores.

**M2. T1 de mGIPsim incluye calculadoras que ya se sabe que fallan.** «Calculadora calibrada + stock» e «inteligente» sin anclar
llegan a 25–37 % bajo 54 y 27–41 rescates al día (mi corrida). Sirven como contraste del problema del gemelo, pero
deben salir de la ★ y del texto principal. Son baratas, así que no hace falta quitarlas de la batería.

**M3. La noche termina a las 6:00, pero `wake_tod` es 7:00.** La hora de 6:00 a 7:00 no se mide como noche
(`_night`; `n_minutes = 1440` desde las 6:00). Cuando 2.3 agregue la hora de despertar personalizable, la noche
medida debe ir hasta la hora de despertar.

**M4. Paso de titulación.** ×1,3 por visita ya está declarado como limitación. Está bien que no se cambie.

**M5. El peso de cada paciente varía.** En la cohorte, con el filtro de días con ejercicio, cada paciente aporta un
número distinto de días. `paired()` promedia los días juntos, y los pacientes activos pesan más en T4–T6. Reportar
también el promedio de las medias por paciente.

## 3. Qué decisiones respaldan las pruebas

**Bien respaldadas**
- **El orden de las metas** (hipoglucemia → carga → TIR) y su aplicación con datos pareados en los mismos días. Lo
  verifiqué: las semillas dependen solo de la persona y del día, no de la estrategia.
- **Bootstrap por paciente completo.** Es correcto. La ★ elegida en los mismos días favorece a la calculadora, que es
  el lado prudente (salvo lo de I1).
- **Rescate fijo de 15 g y alarma con 3 lecturas.** Se sostienen en Deichmann y en UVA/Padova.
- **Descarte del límite de 6 %.** Bien fundado en UVA/Padova, y T7 lo deja como sensibilidad.
- **Unidades e insumos de las métricas.** Las métricas se calculan con la glucosa **en sangre** en los tres mundos
  (`closed_loop.py:236-243`, `uva_padova.py:203`, `mgipsim.py:294`). mGIPsim convierte mmol/L × 18, y el CGM solo se
  usa para decidir. Es coherente.
- **Batería.** Siempre hay noche tranquila; el anclaje solo aparece en `uva` y `mgipsim`; las variantes de ejercicio
  solo corren en días con ejercicio y en los mundos con ejercicio; T7 corre solo en `SMALL_N = 20`.
- **Repartir entre sesiones.** Las simulaciones son deterministas entre procesos, y la calibración de la cohorte va a
  un archivo por tramo.

**No bien respaldadas**
- **Anclaje ×[0,8; 1,25] como corrección del MPC** (B1). Funciona para la calculadora, no para el MPC.
- **Anclaje en UVA/Padova** (I6): no hay evidencia a favor.
- **«≤ 4 % por decisión» como sustituto de la meta diaria y del peor 10 %** (I5, I4).
- **La comparación nocturna contra calculadoras sin alarma** (I3): tal como está, mide algo distinto en cada lado.
- **«Validar en Deichmann, probar en otros»** es correcto en principio. Pero B1 indica que la elección hecha en
  Deichmann no se transfiere a mGIPsim. Conviene declarar de antemano qué se concluye si falla.

## 4. Pruebas adicionales propuestas

Costos estimados con los tiempos de I8, para 200 personas por mundo. Hay que confirmarlos con el piloto.

| Prioridad | Prueba | Por qué | Costo (núcleo·h) |
|---|---|---|---|
| A | Corrección del MPC en mGIPsim (B1 a/b/c), con días de ajuste, en 20 personas originales | sin esto, mGIPsim no es una prueba | 2–4 |
| A | `MPC final` sin anclar en `uva` (T1) | conecta con la Fase 5 (I6) | 1–3 |
| A | Habitual y calculadora anclada sin alarmas de noche, más el despertar espontáneo por < 54 (I3) | comparador realista | < 1 |
| A | Más días por persona: 10 en vez de 5/3/5 | peor 10 % creíble (I4) | ×2 lo de T1–T4 |
| B | **Error de conteo de carbohidratos**: sesgo −30 % / +30 % y error al azar de 20 % | robustez principal de una persona real | 2–5 |
| B | **Bolo olvidado** (10 % de las comidas) y **bolo doble** (2 %) | es el error de seguridad más común con lápices | 2–5 |
| B | **Sensor que falla**: 2 h sin datos y compresión nocturna (lecturas falsas bajas) | la noche y la alarma dependen del sensor | 1–3 |
| B | **Basal mal titulada**: ±20 % | la terapia de base de la vida real no es perfecta | 1–3 |
| C | Análisis por subgrupo del peor caso (niños en UVA/Padova; activos en la cohorte) con el mismo N | ya está en 6.4; asegurar los días | 0 (análisis) |
| C | Calidad del gemelo (R2) cruzada con la ganancia del MPC | explica B1 y da una regla de uso | ≈ 0 (en la preparación) |

**Qué recortar si falta tiempo**, sin perder la pregunta principal: T9 (sensor peor, ya probado con 6 sensores), T5,
la mitad de T6 («se atrasa») y T12. Nunca T1, T11 ni las correcciones de B1 e I3.

## 5. Cambios recomendados al PLAN.md antes de lanzar

1. **Pregunta principal declarada de antemano**, por mundo y con orden jerárquico (*gatekeeping*), sin corrección
   adicional:
   - (i) MPC final contra ★ realista: no inferioridad en bajo 70 y bajo 54;
   - (ii) carga y noches con despertar;
   - (iii) Δ TIR con margen de no inferioridad de −2 puntos.

   Todo lo demás (T2–T12 y subgrupos) es exploratorio y se reporta con Holm, o como «sensibilidad».
2. **S0, paso 3**: si `MPC final anclado` no cumple, no basta con detenerse. Probar las opciones B1 a/b/c con días de
   ajuste, elegir una y congelarla. Escribir antes qué se concluye si ninguna cumple.
3. **Métricas nocturnas y de eventos** (I2), despertar espontáneo (I3), ★ con `candidates` explícitos y carga (I1), y
   Habitual sin alarmas.
4. **Análisis por prueba**, no con `select()` global (B2). Agregar `meta.json` y `errores.csv`, y que `unir.py`
   revise lo que falta (I7). Bloqueo por tramo.
5. **Días por persona**: si el piloto confirma I8, 10 días, y p90 con corrección de ruido. Bases de semillas de
   ajuste fuera del rango (M1). `MPC final` sin anclar en `uva` (I6). Noche medida hasta la hora de despertar (M3).
