# Resultados de las pruebas finales del MPC (fases 1 y 2)

Conclusión de la validación y la prueba del MPC con las metas y las conclusiones declaradas **antes** de ver los
resultados (`pruebas_finales/METAS.md`, secciones 2, 5, 6 y 7). **Todo es simulado**: ningún número de este documento
viene de personas reales.

Tablas y figuras: `python scripts/resultados_pruebas_finales.py` (solo lee los CSV de
`docs/experimentos/final/fase{1,2}/`; no simula nada). Tablas completas por prueba:
`docs/experimentos/final/todo/analisis.md` (fases 1 + 2) y `docs/experimentos/final/fase2/analisis.md`. Los intervalos
del script remuestrean personas con otra secuencia aleatoria que `analizar.py`: pueden diferir en ±0,1 punto.

## Resumen

- **Veredicto por mundo (orden 1 → 2 → 3).** Cohorte de Deichmann y UVA/Padova: el MPC **cumple el nivel 1
  (seguridad)** y **falla el nivel 2 solo por C4** (noches con algún despertar: 27 % y 18 % con `MPC noche`, meta
  ≤ 10 %), así que el nivel 3 no se juzga. mGIPsim: **falla el nivel 1 por S2** (79 % [74; 84] de las personas
  cumplen S1; el promedio sí cumple S1). Según `METAS.md` (sección 5), corresponde la conclusión **«el MPC no se
  transfiere sin validar el gemelo»**.
- **Seguridad comparada.** En la cohorte y UVA/Padova, el MPC es la estrategia más segura: tiene el menor tiempo bajo
  70 (0,90 y 0,73 %). En mGIPsim no lo es: la habitual con alarmas tiene menos bajo 70 (1,88 contra 2,00 %), más
  personas con S1 (87 contra 79 %) y más TIR (+8,3 puntos). Ninguna calculadora cumple el nivel 1 en ningún mundo,
  incluida la ★ realista (S2 de 66 %, 63 % y 45 %).
- **Eficacia (exploratoria, ignorando C4).** Δ TIR de `MPC noche` contra la ★ realista: cohorte **+7,1 [+5,7; +8,4]**,
  UVA/Padova **−1,8 [−2,5; −1,1]** (no demuestra no inferioridad: la cota queda a 0,5 puntos del margen de −2),
  mGIPsim −5,6 [−6,1; −5,0]. `MPC final` sí es no inferior en UVA/Padova (−0,4 [−0,9; +0,1]). La ganancia de la
  cohorte se debe en parte a que su ★ es débil (Reglas 500/1800, TIR 64,9 %); contra la habitual sin alarmas da
  −2,0 [−2,3; −1,7].
- **C4 mide prevención, no solo carga.** De las noches con despertar del `MPC noche`, el 83 % (cohorte), 61 %
  (UVA/Padova) y 59 % (mGIPsim) son rescates preventivos: la glucosa en sangre nunca bajó de 70 en toda la noche. Las
  calculadoras sin alarmas consiguen 5–25 % porque **su único despertar es una hipoglucemia severa** (≥ 20 min bajo 54)
  y dejan 6,6–10,9 % de la noche bajo 70 (MPC: 0,4–2,6 %). Aun así, el MPC despierta 33–92 veces cada 100 noches:
  la carga es real.
- **R2: la calidad del gemelo no explica quién falla en mGIPsim.** Entre quienes fallan S1 no hay peor ajuste (ρ con
  S1 ≈ 0). Ningún umbral de RMSD deja a las personas restantes en el 95 % (máximo 84 % [78; 88]). 55 de las 62
  personas que fallan con el MPC también fallan con la ★ realista. Además, ninguna estrategia llega a S2 en mGIPsim
  (la mejor, 88 %).
- **Subgrupos.** En la cohorte, los menores de 20 ganan poco (+1,4 [+0,1; +2,8] contra +9,9 de los adultos). En
  mGIPsim, la pérdida de TIR está en los días con ejercicio (aeróbico intenso −16,2); sin ejercicio, −0,4 [−1,1; +0,2].
  La reponderación a Chile no cambia ningún veredicto.
- **Exploratorias (T2–T12).** La mayoría de las diferencias son estadísticamente claras pero menores de 1 punto de TIR.
  Las relevantes: el ejercicio sin anunciar *sube* el TIR en mGIPsim (+9,4; artefacto de su ejercicio, ver R1), una
  sesión anunciada que no ocurre cuesta −4,5 en la cohorte y un sensor peor agrega +17 puntos de noches con despertar.

## Metodología

La configuración se eligió con datos que no cuentan para la prueba: el tope de dosis (×1,0 de la receta) con días de
ajuste de las personas 0–11 de mGIPsim (S0), y la noche (`MPC noche · 0,05 rescates · alarma 70`) con la fase 1 en la
cohorte de Deichmann, el mundo de validación (regla 5 de `METAS.md`, sección 7). La prueba usa **personas nuevas
(k ≥ 30)** en tres mundos: la cohorte de Deichmann (mismo modelo que el gemelo, con efectos ocultos), UVA/Padova (sin
ejercicio) y mGIPsim (con ejercicio): 300 personas por mundo (fases 1 y 2), 30 días de evaluación por persona y las
mismas personas y días para todas las estrategias. La persona es la unidad. Las metas son jerárquicas y se evalúan por
mundo: nivel 1 (seguridad: S1 promedio, S2 ≥ 95 % de las personas con cota de Wilson ≥ 90 %, S3 noches con evento bajo
54), nivel 2 (carga: rescates, bolos, colaciones y **C4 ≤ 10 % de las noches con algún despertar**) y nivel 3
(eficacia: E1 no inferioridad contra la ★ realista con margen −2, E2 personas con TIR > 70 %, E3 contra la política
base). Como la fase 1 eligió la noche, su conclusión debería salir de la fase 2 (200 personas por mundo): se reportan
las dos y coinciden. No hubo cambios del MPC entre fases, así que `MPC final` usa las 300.

## 1. Veredicto por mundo

![TIR contra tiempo bajo 70](figuras/pruebas_finales_tir_bajo70.png)

![Personas que cumplen S1](figuras/pruebas_finales_s2.png)

| Datos | Mundo | Estrategia | Personas | Bajo 70 / bajo 54 (%) | S2 % [IC 95 %] | Noches con evento < 54 (%) | Rescates / bolos / colaciones al día | Noches con despertar (%) | Se detiene en |
|---|---|---|---|---|---|---|---|---|---|
| fases 1 + 2 | Cohorte | MPC final | 300 | 0,99 / 0,05 | 100 [99; 100] | 0,3 | 1,46 / 3,9 / 2,0 | 47 | nivel 2 (solo C4) |
| fases 1 + 2 | Cohorte | **MPC noche** | 300 | 0,90 / 0,04 | 100 [99; 100] | 0,1 | 1,22 / 3,9 / 2,6 | 27 | nivel 2 (solo C4) |
| fases 1 + 2 | UVA/Padova | MPC final | 300 | 1,17 / 0,14 | 96 [93; 98] | 3,6 | 1,15 / 4,5 / 1,7 | 43 | nivel 2 (solo C4) |
| fases 1 + 2 | UVA/Padova | **MPC noche** | 300 | 0,73 / 0,09 | 99 [97; 100] | 1,2 | 0,69 / 4,5 / 2,3 | 18 | nivel 2 (solo C4) |
| fases 1 + 2 | mGIPsim | MPC final | 300 | 2,06 / 0,55 | 78 [73; 83] | 3,8 | 1,96 / 3,9 / 1,9 | 35 | nivel 1 (S2) |
| fases 1 + 2 | mGIPsim | **MPC noche** | 300 | 2,00 / 0,55 | 79 [74; 84] | 3,5 | 1,68 / 3,9 / 2,5 | 25 | nivel 1 (S2) |
| solo fase 2 | Cohorte | **MPC noche** | 200 | 0,90 / 0,04 | 100 [98; 100] | 0,1 | 1,24 / 3,8 / 2,6 | 27 | nivel 2 (solo C4) |
| solo fase 2 | UVA/Padova | **MPC noche** | 200 | 0,71 / 0,08 | 98 [96; 99] | 1,0 | 0,69 / 4,4 / 2,3 | 18 | nivel 2 (solo C4) |
| solo fase 2 | mGIPsim | **MPC noche** | 200 | 2,07 / 0,55 | 78 [71; 83] | 3,6 | 1,75 / 3,9 / 2,5 | 26 | nivel 1 (S2) |

**Conclusión declarada (`METAS.md`, sección 5).** Ninguna fila de la tabla de conclusiones calza con «cumple 1 y 2 en
los tres mundos». Se aplica la tercera: el MPC **no cumple el nivel 1 en un mundo de otro modelo (mGIPsim)** → «El MPC
no se transfiere sin validar el gemelo». Se cruza con R2 (sección 3). **No se retocó el MPC** con estos resultados. En
la cohorte y UVA/Padova, el MPC es seguro, pero **no cumple la carga nocturna declarada (C4)**, así que su eficacia no
se puede afirmar como meta.

**Los comparadores tampoco cumplen la seguridad.** Ninguna calculadora cumple el nivel 1 en ningún mundo:

| Mundo | ★ realista (sin alarmas de noche) | TIR | Bajo 70 | S2 % [IC] | Noches con evento < 54 | Mejor calculadora en S2 |
|---|---|---|---|---|---|---|
| Cohorte | Reglas 500/1800 | 64,9 | 4,08 | 66 [60; 71] | 4,9 % | Habitual / calc. anclada (con alarmas): 74 % |
| UVA/Padova | Habitual (titulada) | 77,5 | 3,26 | 63 [58; 69] | 15,1 % | Habitual (con alarmas): 91 % [87; 94] |
| mGIPsim | Habitual (titulada) | 80,9 | 4,70 | 45 [40; 51] | 16,8 % | Habitual (con alarmas): 87 % [82; 90] |

La ★ realista se elige como en `analizar.py`: entre las tres calculadoras sin alarmas, la de más TIR que cumple S1 en
promedio y C1–C3; si ninguna cumple, la de menos tiempo bajo 70. En la cohorte ninguna cumple y queda la de reglas, que
tiene el TIR más bajo. Por eso el E1 de la cohorte es optimista.

### Nivel 3 si se ignora C4 (exploratorio, no es meta)

Para que el equipo pueda decidir, el nivel 3 que resultaría si C4 no existiera (fases 1 + 2; en mGIPsim solo se
describe, porque falla el nivel 1):

| Mundo | Estrategia | TIR MPC vs ★ | E1 Δ TIR [IC 95 %] | E1 (margen −2) | E2 % con TIR > 70 (Δ [IC]) | E3 Δ vs política base [IC] | E1 reponderado a Chile |
|---|---|---|---|---|---|---|---|
| Cohorte | MPC final | 72,4 vs 64,9 | +7,5 [+6,1; +8,8] | no inferior y mejor | 52 vs 48 (+5 [+1; +8]) | −3,2 [−3,5; −2,9] | +8,8 [+7,2; +10,4] |
| Cohorte | **MPC noche** | 72,0 vs 64,9 | **+7,1 [+5,7; +8,4]** | no inferior y mejor | 51 vs 48 (+4 [+1; +7]) | −3,6 [−4,0; −3,2] | +8,5 [+7,0; +10,0] |
| UVA/Padova | MPC final | 77,2 vs 77,5 | −0,4 [−0,9; +0,1] | no inferior | 75 vs 76 (−2 [−4; +1]) | −2,1 [−2,7; −1,5] | −0,5 [−1,1; +0,1] |
| UVA/Padova | **MPC noche** | 75,8 vs 77,5 | **−1,8 [−2,5; −1,1]** | no demuestra | 71 vs 76 (−6 [−9; −3]) | −3,5 [−4,3; −2,8] | −1,7 [−2,5; −0,9] |
| mGIPsim | MPC final | 76,4 vs 80,9 | −4,5 [−5,1; −4,0] | (no se juzga) | 76 vs 84 (−9 [−12; −6]) | −9,3 [−9,9; −8,6] | — |
| mGIPsim | **MPC noche** | 75,3 vs 80,9 | −5,6 [−6,1; −5,0] | (no se juzga) | 72 vs 84 (−12 [−16; −8]) | −10,3 [−11,0; −9,6] | — |

Con solo la fase 2, `MPC noche` da +6,2 [+4,6; +7,8] en la cohorte y −1,6 [−2,4; −0,9] en UVA/Padova: la misma lectura.

Lectura:
- **Cohorte**: si se ignora C4, el MPC sería no inferior y mejor (≥ +5, clínicamente relevante), con E2 favorable. Pero
  contra calculadoras sin alarmas con más TIR pierde un poco: −2,0 [−2,3; −1,7] contra la habitual y −1,6 [−1,9; −1,2]
  contra la calculadora anclada. Esas dos fallan S1 (5,3 % y 4,7 % bajo 70).
- **UVA/Padova**: `MPC noche` no demuestra no inferioridad y E2 es menor. `MPC final` sí es no inferior. La noche
  cuesta 1,4 puntos de TIR a cambio de 24 puntos menos de noches con despertar (T11).
- **E3 es negativo en los tres mundos**: el tope «nunca más insulina que la receta» deja al MPC con menos TIR que su
  política base, que tiene más hipoglucemia (S2 53 %, 74 % y 35 %). Es el costo declarado del tope
  (`BITACORA.md`, 2026-11-22).

## 2. Despertares nocturnos (C4)

![Noches con despertar por causa](figuras/pruebas_finales_noches.png)

`runs.csv` permite separar cada noche (un día es una noche) en: despertar espontáneo (≥ 20 min bajo 54 en sangre,
`despertares_espontaneos`), alarma de la estrategia con rescate (`rescates_noche` menos los espontáneos), dividida
según si la glucosa en sangre bajó de 70 esa noche (`gmin_noche`), y alarma sin rescate (`alarmas_noche` menos
`rescates_noche`). La colación al dormir (`colacion_dormir`) no despierta: es antes de dormir.

| Mundo | Estrategia | Noches con despertar | Espontáneo | Alarma + rescate, sangre ≥ 70 | Alarma + rescate, sangre < 70 | Alarma sin rescate | Despertares / 100 noches | Noches con evento < 54 | Bajo 70 nocturno (% del tiempo) | Colación al dormir (noches; g) | Personas con ≤ 10 % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Cohorte | ★ Reglas 500/1800 sin alarmas | 5 | 4,7 | 0 | 0 | 0 | 6 | 4,9 | 6,56 | 33 %; 17 g | 85 % |
| Cohorte | Habitual (con alarmas) | 61 | 1,5 | 36,8 | 23,0 | 0 | 115 | 1,9 | 2,25 | 35 %; 17 g | 3 % |
| Cohorte | MPC final | 47 | 0,3 | 39,6 | 7,1 | 0 | 59 | 0,3 | 0,70 | 0 % | 2 % |
| Cohorte | **MPC noche** | 27 | 0,1 | 22,5 | 4,0 | 0,2 | 33 | 0,1 | 0,36 | 61 %; 20 g | 14 % |
| UVA/Padova | ★ Habitual sin alarmas | 15 | 15,0 | 0 | 0 | 0 | 27 | 15,1 | 7,30 | 27 %; 15 g | 64 % |
| UVA/Padova | Habitual (con alarmas) | 43 | 3,3 | 24,8 | 15,2 | 0 | 104 | 3,6 | 2,10 | 27 %; 15 g | 18 % |
| UVA/Padova | MPC final | 43 | 3,4 | 24,7 | 14,3 | 0,2 | 92 | 3,6 | 2,38 | 2 %; 14 g | 18 % |
| UVA/Padova | **MPC noche** | 18 | 1,1 | 10,9 | 5,8 | 0,3 | 34 | 1,2 | 0,94 | 63 %; 22 g | 44 % |
| mGIPsim | ★ Habitual sin alarmas | 17 | 16,7 | 0 | 0 | 0 | 64 | 16,8 | 10,86 | 26 %; 18 g | 54 % |
| mGIPsim | Habitual (con alarmas) | 36 | 2,6 | 24,7 | 9,1 | 0 | 110 | 2,8 | 1,86 | 26 %; 18 g | 8 % |
| mGIPsim | MPC final | 35 | 3,7 | 22,7 | 8,3 | 0 | 119 | 3,8 | 2,85 | 0 % | 11 % |
| mGIPsim | **MPC noche** | 25 | 3,4 | 14,7 | 6,8 | 0,2 | 92 | 3,5 | 2,60 | 58 %; 24 g | 22 % |

Las tres calculadoras sin alarmas quedan en 5–25 % de noches con despertar: 5–9 % en la cohorte, 11–17 % en
UVA/Padova y 17–25 % en mGIPsim.

**¿Problema del MPC o de la definición? Las dos cosas:**

1. **La definición premia no tratar.** En las calculadoras sin alarmas, casi todas las noches con despertar son
   noches con una hipoglucemia de nivel 2 (≥ 20 min bajo 54): el despertar espontáneo coincide con el evento bajo 54
   (4,7 contra 4,9 %; 15,0 contra 15,1 %; 16,7 contra 16,8 %). Sus «pocas noches con despertar» se pagan con 6,6–10,9 %
   de la noche bajo 70 y, en UVA/Padova y mGIPsim, con S3 fallado (15–17 % de noches con evento < 54, meta ≤ 8,5 %). C4
   cuenta igual un rescate preventivo a 75 mg/dL que despertarse por una hipoglucemia severa.
2. **El MPC sí despierta mucho, y casi siempre de forma preventiva.** El 83 % (cohorte), 61 % (UVA/Padova) y 59 %
   (mGIPsim) de sus noches con despertar son alarmas con rescate en las que la glucosa en sangre nunca bajó de 70. Las
   alarmas sin rescate (falsas alarmas puras) son raras (≤ 0,3 %). Es decir, el MPC pide comer «por si acaso»: es el
   costo de su meta de hipoglucemia nocturna, no ruido del sensor. Con el sensor peor (T9), las noches con despertar
   suben 17 puntos más.
3. **La noche elegida redujo el problema a la mitad, sin pagar seguridad.** De `MPC final` a `MPC noche`: −20, −24 y
   −10 puntos de noches con despertar, con 58–63 % de noches con colación al dormir (20–24 g) y −0,4 / −1,4 / −1,1
   puntos de TIR (T11). Con ninguno de los 4 candidatos se llega a 10 % (el mejor en la cohorte: 27 %).
4. **No es solo de algunas personas.** Con `MPC noche`, solo 14 % (cohorte), 44 % (UVA/Padova) y 22 % (mGIPsim) de las
   personas tienen ≤ 10 % de noches con despertar (medianas: 27 %, 13 % y 23 %). En la cohorte aumenta después del
   ejercicio (21 % de las noches sin ejercicio, 44 % después de un aeróbico intenso). En mGIPsim no cambia con el tipo
   de día (22–29 %).

Una medida que no premia la hipoglucemia sin tratar sería **noches con despertar o con evento < 54**. Con ella, la ★
realista queda en 5 / 15 / 17 % y `MPC noche` en 27 / 18 / 25 %: en UVA/Padova quedan casi iguales. No se usa para el
veredicto porque no fue declarada.

## 3. Calidad del gemelo (R2) y ganancia del MPC

![Calidad del gemelo contra ganancia en mGIPsim](figuras/pruebas_finales_gemelo.png)

**Qué hay en `gemelo.csv`.** El RMSD del ajuste del gemelo a los 28 días de historial (solo en UVA/Padova y mGIPsim;
la cohorte no se ajusta), y el ICR y el CF de la calculadora calibrada en el gemelo, divididos por los de la receta
titulada (cerca de 1: el gemelo «entiende» la insulina de la persona). **El pronóstico a 2 h contra la persistencia y
la respuesta a 1 U que pedía `PLAN.md` (R2) no se guardaron**, así que no se pueden cruzar. El RMSD es un error dentro
de la muestra del ajuste, no una validación fuera de muestra.

Correlación de Spearman por persona, con `MPC noche`:

| Mundo | Calidad del gemelo | Mediana | ρ con Δ TIR vs ★ | ρ con Δ TIR vs base | ρ con cumplir S1 | Mediana: fallan S1 / cumplen |
|---|---|---|---|---|---|---|
| Cohorte | ICR gemelo / receta | 0,83 | +0,33 | −0,17 | — (todos cumplen) | — |
| Cohorte | CF gemelo / receta | 1,40 | +0,47 | −0,43 | — | — |
| UVA/Padova | RMSD del ajuste (mg/dL) | 16,3 | **−0,48** | −0,35 | −0,01 | 15,5 / 16,3 |
| UVA/Padova | \|log ICR\| + \|log CF\| | 0,98 | −0,21 | −0,32 | −0,06 | 1,12 / 0,94 |
| mGIPsim | RMSD del ajuste (mg/dL) | 14,9 | +0,22 | −0,11 | −0,08 | 15,3 / 14,8 |
| mGIPsim | ICR gemelo / receta | 0,42 | −0,49 | −0,16 | −0,02 | 0,48 / 0,42 |
| mGIPsim | \|log ICR\| + \|log CF\| | 1,55 | +0,37 | +0,09 | −0,01 | 1,49 / 1,56 |

Por cuartil del RMSD del ajuste:

| Cuartil del RMSD | UVA/Padova: cumplen S1 | UVA/Padova: Δ TIR vs ★ | mGIPsim: cumplen S1 | mGIPsim: Δ TIR vs ★ |
|---|---|---|---|---|
| Q1 (mejor) | 100 % | +1,2 | 79 % | −6,6 |
| Q2 | 97 % | −0,9 | 84 % | −6,1 |
| Q3 | 100 % | −0,6 | 86 % | −5,8 |
| Q4 (peor) | 99 % | **−6,8** | 68 % | −3,7 |

**UVA/Padova.** Con un gemelo peor ajustado, el MPC gana menos TIR (Q4: −6,8 contra +1,2 en Q1), pero sigue seguro.
Es el resultado «honesto y explicable» que buscaba R2: el gemelo malo cuesta eficacia, no seguridad.

**mGIPsim: las personas que fallan S1 no son las de peor gemelo.** La correlación con cumplir S1 es ≈ 0 para las
tres medidas. El mejor cuartil de ajuste falla tanto como el promedio (79 %). En mGIPsim, la habitual con alarmas es más segura
que el MPC (S2 87 %) y tiene 8,3 [7,7; 8,9] puntos más de TIR. En mGIPsim el gemelo cree, en casi
todos, que la insulina pega menos (ICR del gemelo de 0,42 × la receta). Por eso el tope de dosis contra la receta
manda, y la diferencia entre personas la pone la fisiología, no el ajuste:
- 55 de las 62 personas que fallan con `MPC noche` también fallan con la ★ realista, y 26 también con la habitual con
  alarmas. Son personas difíciles para cualquier estrategia.
- El fallo se agrupa por la persona virtual de origen de mGIPsim: 43–67 % cumple S1 en las derivadas de Patient_7, 11,
  19, 4 y 13, contra 95–100 % en Patient_17, 14 y 16.
- **Ninguna estrategia llega a S2 en mGIPsim**: la mejor es `MPC mejor` (88 % [83; 91]), seguida de la habitual con
  alarmas (87 % [82; 90]).

**Regla «MPC solo si el gemelo pasa la validación» (exploratoria; umbral elegido mirando los datos de prueba):**

| Umbral de RMSD del ajuste | Personas que usan el MPC | De ellas cumplen S1 [IC] | Todas, con calculadora anclada para el resto | Todas, con habitual con alarmas para el resto |
|---|---|---|---|---|
| sin regla | 100 % | 79 % [74; 84] | 79 % | 79 % |
| ≤ 16,0 | 79 % | 82 % [76; 86] | 76 % | 82 % |
| ≤ 15,5 | 69 % | **84 % [78; 88]** | 73 % | 85 % |
| ≤ 15,0 | 54 % | 83 % [76; 88] | 67 % | 84 % |
| ≤ 14,0 | 22 % | 79 % [68; 87] | 54 % | 87 % |

Ningún umbral deja a las personas restantes cumpliendo S2 (≥ 95 %). Usar la calculadora anclada como respaldo empeora
el total, porque en mGIPsim cumple S1 en solo 46 %. Con los datos guardados, **la regla propuesta en `METAS.md` no se
puede sostener**: la validación del gemelo que sí tenemos no identifica a quién no le sirve el MPC.

## 4. Subgrupos

![Subgrupos](figuras/pruebas_finales_subgrupos.png)

`MPC noche` contra la ★ realista, por persona:

| Mundo | Subgrupo | Personas | TIR | Bajo 70 / bajo 54 | S2 % [IC] | S2 de la ★ | Noches con despertar | Δ TIR vs ★ [IC] |
|---|---|---|---|---|---|---|---|---|
| Cohorte | menores de 20 | 100 | 63,2 | 1,11 / 0,05 | 100 [96; 100] | 46 % | 32 % | +1,4 [+0,1; +2,8] |
| Cohorte | adultos | 200 | 76,4 | 0,80 / 0,04 | 100 [98; 100] | 76 % | 24 % | +9,9 [+8,2; +11,8] |
| UVA/Padova | menores de 20 | 100 | 68,2 | 0,95 / 0,14 | 98 [93; 99] | 55 % | 17 % | −2,1 [−2,9; −1,2] |
| UVA/Padova | adultos | 200 | 79,5 | 0,63 / 0,06 | 100 [97; 100] | 68 % | 19 % | −1,6 [−2,6; −0,8] |
| Cohorte | perfil sedentario | 99 | 71,3 | 0,66 / 0,01 | 100 [96; 100] | 82 % | 19 % | +8,8 [+6,0; +11,6] |
| Cohorte | perfil moderado | 102 | 73,1 | 0,91 / 0,05 | 100 [96; 100] | 64 % | 28 % | +6,2 [+4,1; +8,4] |
| Cohorte | perfil activo | 99 | 71,6 | 1,13 / 0,07 | 100 [96; 100] | 53 % | 33 % | +6,3 [+4,3; +8,4] |

mGIPsim por tipo de día (promedio de los 6 días de cada tipo por persona; S1 con 6 días es ruidoso):

| Tipo de día | TIR MPC vs ★ | Δ TIR [IC] | Bajo 70 MPC vs ★ | Δ bajo 70 [IC] | % personas con S1 esos días (MPC vs ★) |
|---|---|---|---|---|---|
| sin ejercicio | 83,2 vs 83,7 | −0,4 [−1,1; +0,2] | 2,05 vs 4,62 | −2,57 [−2,97; −2,16] | 77 vs 50 |
| aeróbico suave | 68,9 vs 73,0 | −4,2 [−5,0; −3,4] | 1,52 vs 3,52 | −2,00 [−2,33; −1,68] | 82 vs 61 |
| aeróbico intenso | 64,7 vs 80,9 | **−16,2 [−17,3; −15,1]** | 2,17 vs 5,59 | −3,43 [−3,85; −3,03] | 78 vs 38 |
| intervalos | 79,8 vs 83,0 | −3,2 [−4,0; −2,4] | 2,19 vs 5,06 | −2,87 [−3,32; −2,44] | 75 vs 45 |
| fuerza | 80,0 vs 83,9 | −3,9 [−4,8; −3,0] | 2,04 vs 4,69 | −2,65 [−3,07; −2,26] | 78 vs 54 |

**Reponderado a Chile (83 % adultos, 17 % menores de 20; `METAS.md` sección 6).** Solo aplica a la cohorte y
UVA/Padova (mGIPsim es solo de adultos):

| Mundo | Estrategia | Bajo 70 / bajo 54 (S1) | S2 | E1 Δ TIR vs ★ |
|---|---|---|---|---|
| Cohorte | MPC noche | 0,90 / 0,04 → 0,85 / 0,04 | 100 % → 100 % | +7,1 [+5,7; +8,4] → +8,5 [+7,0; +10,0] |
| UVA/Padova | MPC noche | 0,73 / 0,09 → 0,68 / 0,07 | 99,0 % → 99,2 % | −1,8 [−2,5; −1,1] → −1,7 [−2,5; −0,9] |
| Cohorte | MPC final | 0,99 / 0,05 → 0,94 / 0,04 | 100 % → 100 % | +7,5 [+6,1; +8,8] → +8,8 [+7,2; +10,4] |
| UVA/Padova | MPC final | 1,17 / 0,14 → 1,11 / 0,13 | 96,0 % → 96,0 % | −0,4 [−0,9; +0,1] → −0,5 [−1,1; +0,1] |

Lo notable:
- **Menores de 20 en la cohorte**: seguros (S2 100 %), pero casi sin ganancia (+1,4) y con TIR de 63 %. Es donde el
  MPC aporta menos. Con la reponderación, el E1 de la cohorte sube porque pesan más los adultos.
- **Perfil de ejercicio en la cohorte**: más actividad, más noches con despertar (19 → 33 %) y algo más de bajo 70,
  siempre dentro de S1.
- **mGIPsim**: el MPC tiene menos tiempo bajo 70 que la ★ en todos los tipos de día. La pérdida de TIR está en los días
  con ejercicio, sobre todo el aeróbico intenso. En los días sin ejercicio empata. Sus fallos de S1 no se explican por
  el ejercicio: sin ejercicio, solo 77 % de las personas cumplen S1. El efecto del ejercicio en mGIPsim es poco
  realista (R1, ver Limitaciones), así que esa pérdida es de robustez, no una estimación clínica.

## 5. Pruebas exploratorias (T2–T12)

Δ pareado contra la referencia natural de cada prueba (mismas personas y días; IC 95 % por personas, sin corregir por
Holm). «Clara»: el IC no incluye 0. «Relevante»: |Δ TIR| ≥ 1 punto (≥ 5 es clínicamente importante según
`METAS.md`). T4–T6 usan solo días con ejercicio; T7 y T12 usan 60 personas por mundo. Tablas completas en el script y
en `docs/experimentos/final/todo/analisis.md`.

| Prueba | Pregunta | Resultado (Δ TIR; Δ bajo 70; Δ noches con despertar) | ¿Clara? ¿Relevante? |
|---|---|---|---|
| T2 · `MPC mejor` vs `MPC final` | ¿Más agresivo da más? | Cohorte −1,9; UVA −0,6; mGIPsim −0,1 con −0,58 bajo 70 (S2 88 % contra 78 %). | Claras; solo la cohorte ≥ 1. No mejora el TIR |
| T3 · ≤ 0,1 rescates nocturnos | ¿Limitar rescates de noche cambia algo? | −0,0 a −0,2 TIR; −1 a −2 puntos de noches con despertar. | Clara en 2 mundos; no relevante |
| T4 · anticipación del anuncio del ejercicio | ¿Cuánto antes hay que avisar? | Cohorte: sin anunciar +1,2 TIR pero +1,6 bajo 70 y +8 puntos de noches con despertar; 180 min ≈ al inicio del día. mGIPsim: sin anunciar **+9,4 TIR** (45 min antes +8,4) | Claras. En mGIPsim, relevante pero al revés de lo esperado: anunciar empeora (su ejercicio sube la glucosa, R1) |
| T5 · solo hora y tipo de sesión | ¿Basta con hora y tipo? | Cohorte −0,0; mGIPsim −0,5 | No relevante: basta |
| T6 · sesión que no ocurre / se atrasa | ¿Qué cuesta un anuncio fallido? | Cohorte: no ocurre −4,5 TIR (−0,7 bajo 70); se atrasa −3,4 TIR (+0,8 bajo 70). Calculadora anclada que no ocurre: −2,3. mGIPsim: +0,8 y +0,2 | Claras; relevantes en la cohorte (el MPC baja insulina para un ejercicio que no llega) |
| T7 · límite de bajo 70 por decisión 6 % / 8 % | ¿Aflojar el límite da TIR? | +0,8 a +2,7 TIR con +0,1 a +0,5 bajo 70 y hasta +6 puntos de noches con despertar | Claras; 1–3 puntos, a costa de seguridad |
| T8 · comidas irregulares | ¿Aguanta horarios distintos? | MPC +2,7 (cohorte) y +2,0 (UVA); calculadora +2,6 y +1,6 | Claras; el MPC no pierde frente a la calculadora |
| T9 · sensor peor (cohorte) | ¿Y con más ruido? | MPC −1,4 TIR, +0,8 bajo 70, **+17 puntos de noches con despertar**; calculadora −2,3 y +12. S2 del MPC 98 % | Claras; el nivel 1 se mantiene, la carga nocturna empeora |
| T11 · noche (`MPC noche` vs `MPC final`) | ¿Cuánto cuesta despertar menos? | −0,4 / −1,4 / −1,1 TIR; −20 / −24 / −10 puntos de noches con despertar; algo menos de bajo 70 | Claras; buen intercambio, pero sin llegar a C4 |
| T12 · personalización (vs noche por defecto) | ¿Qué perillas importan? | Tope de rescates de 1 o 2: nada. 1 colación: hasta +1,2 TIR y −3 a −8 puntos de noches con despertar. 3 colaciones: −0,3 a −0,8. 4 comidas: −0,2 a −0,6 bajo 70. Dormir 23:30: +1,0 a +1,4 TIR | Mayoría < 1 punto; ninguna ≥ 5 |

**Contra lo visto con pocos pacientes** (`docs/experimentos_y_objetivos.md`): se confirma que el MPC es más seguro
que las calculadoras y que su TIR depende del gemelo. Con 300 personas por mundo, casi todo es estadísticamente claro:
lo que importa es el tamaño. Salvo T4 en mGIPsim, T6 en la cohorte y la carga nocturna de T9 y T11, las diferencias
son de 0–3 puntos de TIR.

## Limitaciones

- **Todo es simulado**: tres modelos de fisiología, ninguna persona real.
- **mGIPsim tiene un ejercicio poco realista**: en el replay con datos reales, su pronóstico a 2 h en la ventana del
  ejercicio tiene un error de 94 mg/dL, contra 43 de Deichmann y 45 de la persistencia, y además es más fácil y más
  estable que la realidad (`docs/resultados_replay_real.md`, sección 6). Sus resultados de ejercicio (T4–T6, días
  con sesión) son de robustez, no una estimación clínica.
- **UVA/Padova no tiene ejercicio**: es el mundo más parecido a las personas reales en días sin ejercicio, pero no
  dice nada del ejercicio.
- **La cohorte es optimista** (el mismo modelo que el gemelo, con la misma velocidad de la insulina), aunque es más
  variable que la realidad (CV 41 %). Su ★ realista es débil (Reglas 500/1800), lo que infla el E1.
- **R2 incompleto**: no se guardaron el pronóstico a 2 h contra la persistencia ni la respuesta a 1 U. El RMSD es del
  ajuste (dentro de la muestra). Los umbrales de la sección 3 se eligieron mirando los datos de prueba: son
  exploratorios.
- **C4 es una decisión propia** (sin cifra en la literatura) y no distingue un rescate preventivo de una
  hipoglucemia. El despertar espontáneo (20 min bajo 54) es un supuesto del simulador.
- La ★ se elige en los mismos días en que se compara, lo que favorece a la calculadora. La ★ de UVA/Padova se eligió
  con S1 en promedio y C1–C3 (como `analizar.py`), aunque falla S2 y S3.
- Las exploratorias y los subgrupos no se corrigen por comparaciones múltiples. T7 y T12 tienen 60 personas por mundo.
  En mGIPsim, cada tipo de día tiene 6 días por persona.
- La fase 1 se usó para elegir la noche. Con solo la fase 2, las conclusiones son las mismas.

## Qué decidir

1. **Cómo reportar C4.** Lo declarado es que el nivel 2 no se cumple en la cohorte ni en UVA/Padova, y así debe ir en el
   informe. Se propone agregar, como análisis exploratorio, la descomposición de la sección 2 y el nivel 3 sin C4. No
   cambiar la meta retroactivamente. Para trabajo futuro: declarar una meta que cuente solo los despertares con
   glucosa < 70 o los eventos < 54.
2. **Qué versión es la final.** `MPC noche` (elegida por la regla 5) despierta la mitad y es más segura, pero en
   UVA/Padova cuesta 1,4 puntos de TIR y pierde la no inferioridad, que `MPC final` sí tiene. Se propone `MPC noche`
   como versión final y `MPC final` como sensibilidad.
3. **mGIPsim y la regla de uso.** Se concluye lo declarado («no se transfiere sin validar el gemelo»). Hay que decir
   que la validación que guardamos no identifica a quién falla y que ninguna estrategia llega a S2 en ese mundo. Para
   trabajo futuro, una validación por persona más directa: pronóstico fuera de muestra, respuesta a una corrección o un
   período de prueba con el MPC en modo sugerencia que revise el bajo 70 de la persona.
4. **Dominio de validez.** Declarar que en menores de 20 el MPC es seguro, pero casi no mejora el TIR en la cohorte
   (+1,4), y que el resultado de eficacia más creíble es el de UVA/Padova (empate a −2 puntos), no el de la cohorte.

**Archivos grandes:** este análisis lee los tramos directamente. `docs/experimentos/final/todo/runs.csv` (≈ 190 MB) no
es necesario y **no se debe subir** (GitHub rechaza archivos de más de 100 MB). Si se regenera con
`python pruebas_finales/unir.py --carpeta final`, debe quedar fuera del commit.


## Revisión de C4 a 20 % (2026-11-28)

`METAS.md` (última sección) revisó C4 a ≤ 20 % de noches con despertar, después de ver estos resultados.
`scripts/resultados_pruebas_finales.py` ya usa 20 % (la figura de noches marca la meta en 20 %). Cambios en el veredicto
de `MPC noche`:

- **UVA/Padova:** nivel 2 **cumple** (18 %; 70 % de las personas con ≤ 20 %). Nivel 3 **no cumple**: E1 −1,8 [−2,5; −1,1]
  (no demuestra no inferioridad), E2 71 contra 76 %, E3 −3,5. Conclusión de `METAS.md` secc. 5: «seguro y realista, pero
  no mejora el TIR frente a una calculadora en ese tipo de fisiología».
- **Cohorte:** nivel 2 sigue sin cumplir (27 %; 38 % de las personas con ≤ 20 %).
- **mGIPsim:** sin cambio (falla el nivel 1); 25 % de noches con despertar, 49 % de las personas con ≤ 20 %.
