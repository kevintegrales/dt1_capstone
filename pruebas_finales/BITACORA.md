# Bitácora de las pruebas finales

Una entrada por evento, con fecha y hora: máquina y entorno (paso 4), piloto y N elegido (paso 5), decisiones,
errores y relanzamientos, avance cada 2 horas. Ver `PLAN.md`.

## 2026-11-21 19:12 UTC · preparación

- Rama `pruebas-finales`: fusionadas main, mGIPsim y ejercicio sin conflictos; pytest en verde.
- Implementados anclaje, cohorte de UVA/Padova, opciones de ejercicio en mundos externos, `night_alarms`, corredor por tramos, unión y pruebas.
- El piloto de mGIPsim se lanzó y se detuvo a los pocos minutos, sin resultados: lo corre S0.

## 2026-11-22 01:20 UTC · población amplia, fases y Modal (revisión)

- Revisión independiente en `pruebas_finales/REVISION.md`. Pendiente para S0: arreglo de B1 (dosis del MPC en
  mGIPsim), anclaje en todos los mundos, `MPC noche`, métricas nocturnas, ★ con carga y sin alarmas, T11 y T12.
- Metas fijadas en `pruebas_finales/METAS.md`: 30 días por persona y una regla para los resultados preliminares de
  las fases.
- Población amplia (`mpc/poblacion.py`, `pruebas_finales/POBLACION.md`): covariables según datos de Chile (Grassi et
  al. 2019, IDF Atlas 2025, ENS 2016-17), con más dispersión para explorar perfiles. Semillas propias (evaluación
  20 M, ajuste 40 M).
- Ejecución por fases (`pruebas_finales/fases.py`, `modal_app.py`, `INSTRUCCIONES.md`). Costo medido con la batería
  actual: 0,28 / 0,20 / 0,41 núcleo·h por persona (cohorte / UVA/Padova / mGIPsim). Prueba de punta a punta con
  1 persona y 1 día: sin errores.

## 2026-11-22 02:40 UTC · S0 · implementación y validación

- **Anclaje en todos los mundos.** La cohorte amplia ahora tiene receta titulada (`CohortWorld.habitual`, misma
  titulación que en UVA/Padova y mGIPsim), así que el MPC y la calculadora inteligente se anclan igual en los tres.
- **Efecto del anclaje en UVA/Padova** (12 personas amplias × 10 días de ajuste, `docs/experimentos/revision/anclaje_uva`):
  TIR 87,4 → 87,7 % (Δ +0,3 [0,0; +0,8]); bajo 70 2,4 → 2,5 % (Δ +0,1 [−0,1; +0,5]). En 9 de 12 personas no cambia
  nada; el peor caso (un adolescente) +1,9 puntos bajo 70. No empeora de forma relevante.
- **B1, tope de dosis** (mGIPsim, personas amplias 0–11 × 30 días de ajuste, `docs/experimentos/s0/tope`):
  sin tope, bajo 70 15,4 % y bajo 54 8,7 %. Tope contra la política base ×1,25: 7,5 % / 3,5 %; ×1,0: 4,0 % / 1,5 %.
  Tope contra la **receta titulada** ×1,1: 3,2 % / 1,1 %; **×1,0: 1,95 % / 0,56 %, 92 % de las personas cumplen S1,
  1,8 rescates al día**. Es la única que cumple la seguridad → **elegido: el MPC nunca pone más insulina que la
  receta** (`DOSE_CAP = 1.0`, `MPCConfig.dose_cap_factor`, medido contra la receta). Costo: TIR 81,8 % frente a
  89,0 % de la habitual (Δ −7,2 [−9,7; −4,9]); con un gemelo mal especificado, el MPC queda seguro pero no mejor.
  Declarado: mGIPsim influyó en este diseño; las fases de prueba empiezan en la persona 30.
- **Despertar espontáneo**: con 20 min bajo 54 mg/dL la persona despierta y come su rescate, en todas las
  estrategias (comprobado con una calculadora con sobredosis: bajo 54 nocturno 34 % → 12 %).
- **La noche no se valida en S0** (decisión de Kevin, para no demorar el lanzamiento). T11 lleva 4 candidatos de
  `MPC noche` y la fase 1 elige uno con la regla 5 de `METAS.md`, sección 7; la conclusión sobre la noche sale de la
  fase 2. T12 usa los valores por defecto (0,1 rescates, alarma 70).
- Prueba rápida de la batería final (1 persona por mundo, 1–3 días de ajuste): sin errores en los tres mundos;
  `gemelo.csv` y `pruebas_finales/analizar.py` funcionan. Costo con la batería final: 0,47 / 0,35 / 0,63 núcleo·h
  por persona (cohorte / UVA/Padova / mGIPsim).
- Las fases de prueba empiezan en la persona 30 (0–29 quedan para elegir; ninguna entra a la prueba).

## 2026-11-22 03:10 UTC · S0 TERMINADA

Rama `pruebas-finales` lista para las fases (`pruebas_finales/INSTRUCCIONES.md`). Población amplia, 30 días por
persona, MPC con tope de dosis contra la receta (×1,0), anclaje en todos los mundos, despertar espontáneo, T11 con 4
candidatos de la noche (los elige la fase 1) y T12. Metas y reglas: `pruebas_finales/METAS.md`.

## 2026-11-22 · decisión sobre el tope de dosis

Se mantiene el tope «nunca más insulina que la receta» (×1,0) en los tres mundos. Costo conocido: donde el gemelo es
bueno, el MPC se parece a la habitual (cohorte, c0005: TIR 86,5 → 83,0 %; `docs/experimentos/revision/`). Se declara
en el informe; el tope según la calidad del gemelo queda como trabajo futuro.
