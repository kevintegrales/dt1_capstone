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
