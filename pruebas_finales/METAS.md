# Metas de las pruebas finales

Este documento fija, **antes de lanzar**, qué tiene que cumplir el MPC, cómo se mide y qué se concluye en cada caso.
Las mismas metas se usan en las dos etapas de `PLAN.md`:

- **Validación**: elegir con días de ajuste en Deichmann.
- **Prueba**: confirmar con días de evaluación en la cohorte, UVA/Padova y mGIPsim, con personas nuevas.

Todo lo que se mide es **simulado**. Las fuentes con número entre corchetes, como [5], son las de
`docs/rangos_parametros.md`. Las que llevan letra, como [A], están al final.

## 1. Cómo se mide

| Qué | Regla | Respaldo |
|---|---|---|
| Unidad de evaluación | la **persona**: sus métricas son el promedio de sus días | el consenso de CGM define las metas por persona [5] |
| Días por persona | **30**. En mGIPsim, 6 por cada tipo de día. T4–T6 usan solo los días con ejercicio | el consenso pide ≥ 14 días de CGM para que las métricas de una persona sean confiables [5]. Con 3–5 días, el 64–100 % de la variación entre personas era ruido (`REVISION.md`, I4) |
| Glucosa | en sangre, por minuto, la misma en los tres mundos | `REVISION.md`, sección 3 |
| Día y noche | el día va de 6:00 a 6:00. La noche va de la hora de dormir a la de despertar | `PLAN.md` 2.3 |
| Evento de hipoglucemia de nivel 2 | ≥ 15 min seguidos bajo 54 mg/dL | nivel 2, clínicamente importante [A]. Duración mínima del consenso [5] |
| Despertar | cualquier alarma después de la hora de dormir, termine o no en rescate | `PLAN.md` 2.2 |
| Comparación | pareada: mismas personas y mismos días. Los intervalos de 95 % remuestrean personas completas | `mpc/bench.py: paired` |
| Proporción de personas | intervalo de Wilson al 95 % | intervalo estándar para proporciones |

## 2. Las metas, en orden

Se evalúan **en este orden y por mundo**. Una meta de un nivel solo se juzga si se cumplió el nivel anterior: es el
orden jerárquico, o *gatekeeping*, que se usa para varias metas sin inflar los falsos positivos [D].

### Nivel 1 · Seguridad (absoluta: se cumple o no)

| Id | Meta | Respaldo |
|---|---|---|
| S1 | En promedio: **bajo 70 ≤ 4 %** y **bajo 54 ≤ 1 %** del tiempo | metas del consenso internacional de tiempo en rango [5] y de la ADA [1] |
| S2 | **≥ 95 % de las personas** cumplen S1 en sus 30 días, con la **cota inferior del intervalo ≥ 90 %** | el consenso fija las metas por persona [5]. No exigimos el 100 % porque ninguna terapia lo logra en todas las personas. Exigimos la cota inferior para que el 95 % no sea suerte de la muestra (con 300 personas, ±2,5 puntos) |
| S3 | **Noches con algún evento de nivel 2 ≤ 8,5 %**, y no más que con la ★ realista (margen de +2 puntos porcentuales) | personas reales con CGM tienen bajas ≤ 60 mg/dL en ≈ 8,5 % de las noches [13]. Nuestro umbral, 54, es más estricto. El nivel 2 es clínicamente importante [A] |

### Nivel 2 · Carga realista (que una persona lo pueda seguir)

| Id | Meta | Respaldo |
|---|---|---|
| C1 | **≤ 2 rescates al día** en promedio | más de 1 rescate al día sostenido indica una terapia demasiado agresiva. Tope de 2, con 3 como máximo tolerable [1], [3]–[5] |
| C2 | **≤ 6 bolos al día** | 3 comidas con bolo más hasta 3 correcciones con lápiz [6], [7] |
| C3 | **≤ 3 colaciones al día**, sin contar rescates | con MDI no se exigen colaciones fijas; se usan antes del ejercicio o por hambre [6], [7] |
| C4 | **≤ 10 % de las noches con algún despertar** | decisión del equipo con el doctor, que dijo que despertar «solo a veces ocurre». No hay una cifra en la literatura; la fatiga de alarmas sí está documentada [12]. Se declara como decisión propia |

### Nivel 3 · Eficacia (relativa: que el MPC aporte algo)

| Id | Meta | Respaldo |
|---|---|---|
| E1 (**pregunta principal**) | Δ TIR del MPC contra la **★ realista** con **cota inferior del IC 95 % > −2 puntos** (no inferioridad). Si además la cota inferior es > 0, el MPC es mejor. Si la diferencia es ≥ +5 puntos, la mejora es clínicamente relevante | cada 5 puntos de TIR (≈ 1 h al día) se asocian a beneficios clínicos [5]. El margen de −2 puntos (≈ 30 min al día) es menos de la mitad de eso. Es una decisión propia |
| E2 | La proporción de personas con **TIR > 70 %** no es menor que con la ★ realista | meta de TIR por persona del consenso [5] |
| E3 | Δ TIR contra su **propia política base anclada**: cuánto agrega el MPC sobre la receta titulada | si solo la empata, el MPC no aporta (`PLAN.md`, metodología) |

**Se reportan sin ser metas:** TAR > 180 (consenso < 25 %) y > 250 (< 5 %) [5]; CV (≤ 36 %) [B]; insulina y
carbohidratos al día; % de decisiones certificadas; % de días sobre 4 % bajo 70.

## 3. Contra quién se compara

| Comparador | Qué es | Para qué |
|---|---|---|
| **★ realista** | la calculadora con más TIR entre las que **no despiertan de noche** y cumplen los niveles 1 y 2. Si ninguna cumple, la de menos tiempo bajo 70. Candidatas: reglas, calculadora inteligente anclada y habitual, todas sin alarmas de noche | lo que hace la mayoría de la gente; pregunta principal (E1) |
| ★ con alarmas | lo mismo entre las calculadoras con alarmas de noche | referencia, como en las fases anteriores |
| Política base anclada | la calculadora interna del MPC, con la receta titulada | valor agregado (E3) |

Las calculadoras sin alarma también tienen un **despertar espontáneo**: con 20 min bajo 54, la persona despierta, come
15 g y cuenta como despertar. Así, ninguna estrategia gana noches sin despertar dejando una hipoglucemia severa sin
tratar (`REVISION.md`, I3).

## 4. Cómo se usan en cada etapa

**Validación.** Dos elecciones, cada una con datos que no cuentan para la prueba: el tope de dosis (B1) se eligió en S0 con días de ajuste de las personas 0–11 de mGIPsim; la noche (`MPC noche`) se elige con la fase 1 (sección 7). Entre las configuraciones candidatas, se
descartan las que no cumplen los niveles 1 y 2 en el promedio y por persona. De las que quedan, se elige la de mayor
TIR. Si ninguna cumple, se elige la que menos se aleja de los niveles 1 y 2, y queda anotado. Con 30 pacientes no se
exige la cota inferior de S2: eso es para la prueba.

**Prueba** (fases 1 y 2, días de evaluación, 300 personas nuevas por mundo; las fases opcionales agregan más). Se aplica el orden 1 → 2 → 3 en cada mundo
por separado. No se juntan los mundos, porque son fisiologías distintas.

**Pruebas exploratorias** (T2–T12 y los subgrupos): tablas con sus intervalos. Si se quiere afirmar una diferencia, se
corrige con Holm [D]. T7 y T12 son sensibilidad en el 20 % de las personas (las de `k % 5 == 0`, 60 por mundo con las fases 1 y 2): no se juzgan con S2.

## 5. Qué se concluye en cada caso (declarado antes de ver los resultados)

| Resultado | Conclusión |
|---|---|
| Cumple los tres niveles en los tres mundos | `MPC noche` (o `MPC final`) es la versión final. Se reporta cuánto agrega sobre la receta (E3) |
| Cumple 1 y 2 en los tres mundos, pero no E1 en alguno | «El MPC es seguro y realista, pero no mejora el TIR frente a una calculadora en ese tipo de fisiología» |
| No cumple el nivel 1 en un mundo de otro modelo | «El MPC no se transfiere sin validar el gemelo». Se cruza con la calidad del gemelo (R2) para ver si fallan las personas con mal gemelo. Si es así, la regla de uso propuesta es «MPC solo si el gemelo pasa la validación; si no, calculadora anclada». **No se retoca el MPC** con esos resultados |
| No cumple el nivel 1 en la cohorte | el diseño falla incluso en su propio modelo. Se reporta como resultado negativo |

## 6. A quién representan los resultados

La población de las pruebas finales es la **población amplia** (`pruebas_finales/POBLACION.md`): covariables
parecidas a las de las personas con DT1 en Chile, pero más dispersas, para explorar muchos perfiles. Un tercio de
las personas de la cohorte y de UVA/Padova son menores de 20; mGIPsim solo tiene adultos. En total, 22 % son menores
de 20, frente a ≈ 17 % en Chile (42 558 personas con DT1, 7 309 menores de 20 [C]).

Por eso:
- Se reporta todo **por grupo de edad** (menores de 20 / adultos).
- Se agrega un **resultado reponderado a la composición de Chile** (83 % adultos, 17 % menores de 20) en S1, S2 y E1.
  Es una postestratificación: no cambia ninguna simulación.
- Se declara el **dominio de validez**: lo que la población cubre y lo que no (`POBLACION.md`, última sección).

Referencia de adultos chilenos con DT1: edad 33 ± 13 años, IMC 25,0 ± 3,4, HbA1c 8,01 ± 1,67 % y 29 % con
HbA1c ≤ 7 % (205 adultos, centro terciario) [E].

## 7. Fases y resultados preliminares

Las simulaciones corren por fases (`pruebas_finales/INSTRUCCIONES.md`). Cada fase es un bloque nuevo de personas
y, por cómo se arma la población, una muestra equilibrada de todos los perfiles. La fase 1 (100 por mundo) da un
resultado preliminar; la fase 2 (200 más) lo completa; las fases 3 a 5 son opcionales.

Reglas, fijadas antes de ver la fase 1:
1. **Con la fase 1 solo se puede detener**, y solo por:
   - un error del código (días que fallan, columnas imposibles);
   - un problema de seguridad grave: bajo 54 promedio > 3 % o más de 20 % de las personas fuera de S1 en algún
     mundo.

   No se elige ni se afina nada con la fase 1.
2. **Si se detiene y se cambia el MPC,** la fase 1 pasa a ser validación y se declara así. La conclusión sale solo de
   la fase 2 en adelante, con personas que el cambio no vio. La fase 2 sola (200 por mundo) basta para las metas.
3. **Si no se cambia nada,** todas las fases se juntan y el análisis usa todas las personas.
4. **Las fases opcionales no cambian la pregunta ni las metas:** solo agregan personas del mismo tipo. Se reporta
   cuántas fases se corrieron.
5. **La noche se elige con la fase 1.** T11 trae 4 candidatos de `MPC noche`. Con los resultados de la fase 1 en la
   **cohorte** (el mundo de validación), se elige uno con este orden: (a) cumplir el nivel 1; (b) cumplir el nivel 2,
   incluidas las noches con algún despertar ≤ 10 %; (c) el mayor TIR. Si ninguno cumple (b), se elige el de menos
   noches con despertar entre los que cumplen (a). `pruebas_finales/analizar.py` aplica la regla. Para la noche, la
   fase 1 cuenta como validación y la conclusión sale de la fase 2 en adelante, en los tres mundos.
6. **No se agregan personas «donde falla».** Eso cambiaría la población y sesgaría el 95 % de S2. Si se quiere
   estudiar dónde falla, se hace con un grupo aparte, reportado por separado.

## Fuentes adicionales

- **[A]** International Hypoglycaemia Study Group. *Glucose concentrations of less than 3.0 mmol/L (54 mg/dL) should be
  reported in clinical trials.* Diabetes Care 2017;40:155-157.
- **[B]** Danne T et al. *International consensus on use of continuous glucose monitoring.* Diabetes Care
  2017;40:1631-1640 (CV ≤ 36 % como límite de glucosa estable).
- **[C]** International Diabetes Federation. *IDF Diabetes Atlas*, 11.ª ed. (2025), y Ogle GD et al. *Global type 1
  diabetes prevalence, incidence, and mortality estimates 2025* (T1D Index 3.0). Diabetes Res Clin Pract 2025.
  https://www.diabetesresearchclinicalpractice.com/article/S0168-8227(25)00291-8/fulltext · Chile:
  https://diabetesatlas.org/data-by-location/country/chile/ (estimaciones de modelo, no conteos de registro).
- **[D]** U.S. FDA. *Multiple Endpoints in Clinical Trials: Guidance for Industry* (2022): orden jerárquico
  (*gatekeeping*) y Holm.
- **[E]** *Características clínicas, esquemas de tratamiento, grado de control y variables asociadas a este en una
  cohorte de adultos con diabetes mellitus tipo 1 en un centro terciario.* Rev Med Chile 2019;147(4):451.
  https://www.scielo.cl/scielo.php?script=sci_arttext&pid=S0034-98872019000400451 (cifras tomadas del resumen; el
  texto completo no se pudo abrir desde la sesión).


## Revisión posterior (2026-11-28): C4 a 20 %

Después de ver los resultados de las fases 1 y 2, el equipo revisó C4 de **≤ 10 %** a **≤ 20 % de las noches con algún
despertar** (a lo más una noche de cada cinco), por considerarla más realista para una persona que usa alarmas de CGM.
Es una revisión **posterior** y se declara como tal en el informe. Con ella, UVA/Padova (`MPC noche`, 18 %) cumple el
nivel 2 y se juzga el nivel 3: no demuestra no inferioridad (E1 −1,8 [−2,5; −1,1]). La cohorte (27 %) sigue sin cumplir
C4 y mGIPsim sigue sin cumplir el nivel 1. Con la meta original, ningún mundo cumplía el nivel 2.
