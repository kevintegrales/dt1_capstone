# Bitácora de las pruebas finales

Una entrada por evento, con fecha y hora: máquina y entorno (paso 4), piloto y N elegido (paso 5), decisiones,
errores y relanzamientos, avance cada 2 horas. Ver `PLAN.md`.

## 2026-11-21 19:12 UTC · preparación

- Rama `pruebas-finales`: fusionadas main, mGIPsim y ejercicio sin conflictos; pytest en verde.
- Implementados anclaje, cohorte de UVA/Padova, opciones de ejercicio en mundos externos, `night_alarms`, corredor por tramos, unión y pruebas.
- El piloto de mGIPsim se lanzó y se detuvo a los pocos minutos, sin resultados: lo corre S0.

## 2026-11-22 01:20 UTC · población amplia, fases y Modal (revisión)

- Revisión independiente en `archivo/planes_y_bitacoras/pruebas_finales/REVISION.md`. Pendiente para S0: arreglo de B1 (dosis del MPC en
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
- **Efecto del anclaje en UVA/Padova** (12 personas amplias × 10 días de ajuste, `archivo/experimentos_intermedios/revision/anclaje_uva`):
  TIR 87,4 → 87,7 % (Δ +0,3 [0,0; +0,8]); bajo 70 2,4 → 2,5 % (Δ +0,1 [−0,1; +0,5]). En 9 de 12 personas no cambia
  nada; el peor caso (un adolescente) +1,9 puntos bajo 70. No empeora de forma relevante.
- **B1, tope de dosis** (mGIPsim, personas amplias 0–11 × 30 días de ajuste, `archivo/experimentos_intermedios/s0/tope`):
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

Rama `pruebas-finales` lista para las fases (`archivo/planes_y_bitacoras/pruebas_finales/INSTRUCCIONES.md`). Población amplia, 30 días por
persona, MPC con tope de dosis contra la receta (×1,0), anclaje en todos los mundos, despertar espontáneo, T11 con 4
candidatos de la noche (los elige la fase 1) y T12. Metas y reglas: `pruebas_finales/METAS.md`.

## 2026-11-22 · decisión sobre el tope de dosis

Se mantiene el tope «nunca más insulina que la receta» (×1,0) en los tres mundos. Costo conocido: donde el gemelo es
bueno, el MPC se parece a la habitual (cohorte, c0005: TIR 86,5 → 83,0 %; `archivo/experimentos_intermedios/revision/`). Se declara
en el informe; el tope según la calidad del gemelo queda como trabajo futuro.

## 2026-11-23 21:06 UTC · preparación del computador (Vicente)

- Linux, Python 3.14.4, `pip install -e ".[dev]" modal` (modal 1.6.4). `pytest tests/test_poblacion.py
  tests/test_pruebas_finales.py`: 7 pasan. Modal ya conectado (workspace propio); crédito usado en el mes: 5,99 USD.
- **Error** al crear la rama de resultados:
  - Comando: `git checkout -b pruebas-finales/resultados`
  - Error: `fatal: cannot lock ref 'refs/heads/pruebas-finales/resultados': 'refs/heads/pruebas-finales' exists;
    cannot create 'refs/heads/pruebas-finales/resultados'`
  - Causa: git no permite una rama `pruebas-finales/...` si existe la rama `pruebas-finales` (local y en origin), así
    que el `git push` también fallaría. No afecta código ni simulaciones. Detenido a la espera de qué nombre usar.
  - Resuelto: la rama de resultados se llama **`resultados-vicenciomf`** (decisión de Vicente).

## 2026-11-23 · fase 0 · error al construir la imagen (Vicente)

- Comando: `modal run pruebas_finales/modal_app.py --fase 0 2>&1 | tee pruebas_finales/logs/fase0.log`
- Error: `ExecutionError('.../pruebas_finales/logs/fase0.log was modified during build process.')` — se detuvo
  mientras se construía la imagen, antes de simular a ninguna persona.
- Causa: `add_local_dir` de `modal_app.py` copia el repositorio y su lista `ignore` no excluye
  `pruebas_finales/logs/`; `tee` escribe en esa carpeta durante la copia. Relanzar el mismo comando falla igual.
  No se cambió código. Detenido a la espera de decisión.
- Resuelto (decisión de Vicente): los registros se guardan **fuera del repositorio** (`../logs/fase<N>.log`). El
  comando de Modal no cambia.

## 2026-11-23 22:32 UTC · fase 0 · piloto TERMINADO (Vicente)

- Comando: `modal run pruebas_finales/modal_app.py --fase 0 2>&1 | tee ../logs/fase0.log` (21:46–22:31 UTC).
- 9 personas (0–2 de cada mundo), días de ajuste: 7146 días, **0 errores** (ningún `errores.csv`).
  `unir.py --carpeta final_ajuste/fase0`: 3 carpetas, 9 personas, 0 días con error.
- Tiempo: 0,75 h en Modal (las 9 en paralelo; la más lenta, mgipsim a0000, 44,8 min).
- CPU por persona (núcleo·h): cohorte 0,24 / 0,24 / 0,42; UVA/Padova 0,35 / 0,36 / 0,61; mGIPsim 0,47 / 0,54 / 0,73.
  Promedio 0,44, bajo el umbral de aviso (≈ 0,8). La persona 0 de cada mundo (k % 5 == 0, con T7 y T12) es la más cara.
- Costo estimado por el programa: 0,27 USD. **Costo real** (`modal billing summary`, Ephemeral Apps): 0,27 USD.
  Crédito usado en el mes: 6,26 de 30 USD.
- Estimado para la fase 1 con estos tiempos (80 % personas normales, 20 % con T7/T12): ≈ 120 núcleo·h ≈ 8–9 USD.

## 2026-11-24 02:50 UTC · fase 1 · exploración TERMINADA (Vicente)

- Antes de lanzar: `origin/pruebas-finales` en `2e92e72`, con «S0 TERMINADA»; `git merge` sin cambios.
- Comando: `modal run pruebas_finales/modal_app.py --fase 1 --limite-usd 22 2>&1 | tee ../logs/fase1.log`
  (2026-11-23 22:34 → 2026-11-24 02:46 UTC, **4,2 h**). Termina con `FIN FASE 1`.
- `fases.py --listar`: 100 de 100 en cohorte, uva y mgipsim. `unir.py --carpeta final/fase1`: 3 carpetas,
  **300 personas, 241 558 días, 0 días con error** (ningún `errores.csv`; ninguna persona «falló entera»).
- CPU por persona (núcleo·h, promedio / máx.): cohorte 0,43 / 0,99; UVA/Padova 0,42 / 0,97; mGIPsim 0,48 / 0,92.
  Total 133,9 núcleo·h.
- Costo estimado por el programa: 9,20 USD. **Costo real** (`modal billing summary`, Ephemeral Apps menos la
  fase 0): ≈ 9,01 USD. Crédito usado en el mes: 15,27 de 30 USD.
- Para Kevin:
  - **31 preemptions** de Modal: el contenedor se reinicia solo y la persona se repite desde cero. Alargan la
    fase (cada tanda de 100 espera a su última persona) pero no cambian resultados. Junto a algunas aparece en el
    registro «Exception ignored in garbage collection» con un traceback en `mpc/uva_padova.py:72` (`model`) y
    `:119` (`_rhs`), cortado por Modal («exceeded output rate limit»). Aparece solo justo después de una
    preemption: parece ruido del apagado, no un error de simulación.
  - `final/fase1/todo/runs.csv` pesa 63 MB (GitHub avisa > 50 MB). En la fase 2, `final/fase2/todo/runs.csv`
    pesaría ≈ 125 MB y **GitHub rechaza archivos > 100 MB**: hay que decidir antes cómo subirlo (Git LFS, no subir
    `todo/` o comprimirlo).
- Análisis preliminar: `python pruebas_finales/analizar.py --carpeta final/fase1` →
  `resultados/prueba_final/fase1/analisis.md`. Elección de la noche (regla 5): **MPC noche · 0,05 rescates · alarma
  70** (ningún candidato cumple el nivel 2 en la cohorte; es el de menos noches con despertar, 26 %). Ninguna regla
  de detención se activa: bajo 54 del MPC final ≤ 0,56 % en los tres mundos; personas fuera de S1: cohorte 0 %,
  UVA/Padova 4 %, **mGIPsim 18 %** (cerca del umbral de 20 %). Pendiente: revisión de Kevin antes de la fase 2.

## 2026-11-24 03:40 UTC · fase 2 · decisión de dividirla por crédito (Vicente)

- Kevin revisó el análisis preliminar de la fase 1 y aprobó seguir con la fase 2.
- Crédito restante del mes ≈ 14,7 USD; la fase 2 completa (≈ 18–20 USD) no cabe. Se divide **por mundo** (cada mundo
  escribe en su propia carpeta, sin cambiar código ni semillas):
  - **Parte A (ahora):** `modal run pruebas_finales/modal_app.py --fase 2 --mundos cohorte,uva --limite-usd 11`
    (400 personas, ≈ 12 USD).
  - **Parte B (desde el 1 de diciembre, con el crédito nuevo):**
    `modal run pruebas_finales/modal_app.py --fase 2 --mundos mgipsim --limite-usd 15` (200 personas, ≈ 7 USD).
- `origin/pruebas-finales` sigue en `2e92e72` (mismo código que la fase 1).

## 2026-11-24 04:20 UTC · fase 2 · nuevo reparto: Kevin corre UVA/Padova y mGIPsim (Vicente)

- Cambia el plan anterior: **Vicente corre solo la cohorte** (200 personas, cuenta de Modal de Vicente) y **Kevin
  corre UVA/Padova y mGIPsim** (400 personas, su cuenta de Modal).
- La corrida `--mundos cohorte,uva` de Vicente se detiene con Ctrl-C apenas termina la persona 200 de la cohorte,
  antes de que termine ninguna persona de UVA/Padova (las tareas van en orden: primero las 200 de la cohorte).
  `fase2/uva_130-330/` quedó solo con un `meta.json` que **no se sube**: la máquina de Kevin empieza UVA desde cero.
- Comando de Kevin: `modal run pruebas_finales/modal_app.py --fase 2 --mundos uva,mgipsim --limite-usd 16 2>&1 |
  tee ../logs/fase2_kevin.log`. Resultados de la cohorte: rama `resultados-vicenciomf`.

## 2026-11-24 06:05 UTC · fase 2 · cohorte TERMINADA (Vicente)

- Comando: `modal run pruebas_finales/modal_app.py --fase 2 --mundos cohorte,uva --limite-usd 11 2>&1 | tee
  ../logs/fase2a.log` (03:41 → 06:03 UTC, **2,4 h**). Detenido con Ctrl-C (SIGINT) justo después de la persona 200
  de la cohorte, como estaba acordado: «keyboard interrupt received… App aborted». **0 personas de UVA/Padova
  terminadas**; `fase2/uva_130-330/` tiene solo `meta.json` (no se sube).
- `fases.py --listar`: cohorte 200 de 200. `unir.py --carpeta final/fase2`: 1 carpeta, **200 personas, 174 928 días,
  0 días con error** (ningún `errores.csv`; ninguna persona «falló entera»).
- CPU por persona: 0,42 núcleo·h promedio, 0,96 máximo; total 83,0 núcleo·h. 8 preemptions (sin efecto en
  resultados).
- Costo estimado: ≈ 5,7 USD. **Costo real** (`modal billing summary`): ≈ 5,47 USD. Crédito usado en el mes:
  20,74 de 30 USD.
- Resultados solo en el PC de Vicente (sin commit, por decisión de Vicente): `resultados/prueba_final/fase2/
  cohorte_130-330/` (43 MB). Pendiente: Kevin corre UVA/Padova y mGIPsim (`continuar_fase2_tercios2y3.zip`).

## 2026-11-24 06:45 UTC · fase 2 · UVA/Padova y mGIPsim: corrida cortada a las 191 de 400 (Vicente, segundo PC)

- Cuenta de Modal: `agendavmf` (0 USD gastados en el mes antes de lanzar). Rama local `resultados-kevin` desde
  `origin/resultados-vicenciomf` (`00f3ae8`); `origin/pruebas-finales` sigue en `2e92e72`. 7 de 7 tests pasan.
- Comando: `modal run pruebas_finales/modal_app.py --fase 2 --mundos uva,mgipsim --limite-usd 29 2>&1 | tee
  ../logs/fase2_kevin.log` (desde ≈ 04:45 UTC).
- **Se cortó a las ≈ 06:40 UTC (1,94 h)**: no fue un error de la simulación; Claude Code mató el proceso local
  (`modal run`, lanzado como tarea de fondo) porque el PC quedó sin memoria (2,6 de 15,6 GB libres). Sin cliente
  local, las personas en curso en Modal no se guardan.
- Guardadas: **UVA/Padova 191 de 200**, mGIPsim 0 de 200. Hasta ahí: 0 días con error, ninguna persona «falló
  entera», 14 preemptions (ruido conocido). CPU 83,7 núcleo·h ≈ 4,60 USD (estimado del programa).
- Siguiente paso: relanzar el mismo comando (corre solo las 209 que faltan), fuera de las tareas de fondo de
  Claude Code. Registro de esta primera parte: `../logs/fase2_kevin_parte1.log` (no se sube).

## 2026-11-24 15:40 UTC · fase 2 · UVA/Padova y mGIPsim TERMINADAS (Vicente, segundo PC)

- Relanzado el mismo comando (sin `--forzar`) a las 12:11 UTC, esta vez en una terminal propia (Git Bash) y no
  como tarea de fondo de Claude Code: `modal run pruebas_finales/modal_app.py --fase 2 --mundos uva,mgipsim
  --limite-usd 29 2>&1 | tee ../logs/fase2_kevin.log`. Corrió solo las 209 que faltaban (9 de UVA y 200 de
  mGIPsim) y terminó con `FIN FASE 2` a las 15:39 UTC (3,47 h). No se alcanzó el tope.
- `fases.py --listar`: fase 2 **UVA 200 de 200, mGIPsim 200 de 200** (cohorte 0 de 200 en este PC: la corre
  Vicente). `unir.py --carpeta final/fase2`: 2 carpetas, **400 personas, 307 200 días, 0 días con error**
  (ningún `errores.csv`; ninguna persona «falló entera» en ninguna de las dos partes).
- Días: UVA/Padova 128 400, mGIPsim 178 800.
- CPU por persona (núcleo·h, promedio / máx.): UVA/Padova 0,45 / 0,99; mGIPsim 0,47 / 0,93. Total 183,7 núcleo·h.
- Tiempo en Modal: 1,94 h (primera parte, cortada) + 3,47 h (relanzamiento) = 5,4 h.
- **38 preemptions** (14 + 24), con el «Exception ignored in garbage collection» de siempre: ruido conocido.
- Costo estimado por el programa ≈ 12,6 USD (≈ 5,75 de la primera parte + 6,88 del relanzamiento). **Costo real**
  (`modal billing summary`, cuenta `agendavmf`, todo el mes): **12,94 USD**, pagado con crédito (0 USD cobrados).
  Incluye las ≈ 8 personas que estaban en curso cuando se cortó la primera parte y se perdieron.
- `final/fase2/todo/runs.csv` (solo UVA + mGIPsim) pesa 81 MB; con la cohorte pasará de 100 MB. **No se sube
  todavía**: se decide al juntar con la cohorte (se regenera con `unir.py`).
- Commit solo local en `resultados-kevin` (sin push). Para juntar: copiar `cohorte_130-330/` de Vicente a
  `resultados/prueba_final/fase2/` y volver a correr `fases.py --listar` y `unir.py --carpeta final/fase2`.

## 2026-11-24 13:50 UTC · fase 2 · TERMINADA: los tres mundos juntos (Vicente)

- **Corrección:** las dos entradas anteriores decían «(Kevin)», pero UVA/Padova y mGIPsim no los corrió Kevin. Los
  corrió Vicente en su segundo PC, con la cuenta de Modal `agendavmf`; el reparto del 04:20 no se usó. El commit
  `912650f` (rama local `resultados-kevin`) entró por fast-forward a `resultados-vicenciomf`.
- Revisión antes de juntar: `fases.pendientes("2")` da 0 en los tres mundos. 200 de 200 personas por mundo (k 130–329,
  sin faltantes). 0 filas mal formadas y 0 días repetidos. Ningún `errores.csv`. `gemelo.csv` con 200 filas por mundo,
  sin errores. Batería igual a la de la fase 1: cohorte `0a841326db4f`, uva `e0627125dc34`, mgipsim `2dd273b0655f`.
  El `uva_130-330/meta.json` sin resultados de la corrida `cohorte,uva` se apartó fuera del repo.
- `unir.py --carpeta final/fase2`: 3 carpetas, **600 personas, 482 128 días, 0 días con error**. `unir.py --carpeta
  final` (fases 1 y 2): 6 carpetas, 900 personas, 723 686 días, 0 días con error.
- Tiempo en Modal: 2,4 h (cohorte) + 5,4 h (UVA/Padova y mGIPsim, en dos partes). Costo real: 5,47 USD (cuenta
  principal) + 12,94 USD (`agendavmf`) = **18,41 USD**; el programa estimaba ≈ 18,3.
- Análisis: `final/fase2/analisis.md` (solo la fase 2; de aquí sale la noche, `METAS.md` 7.5) y `final/todo/analisis.md`
  (fases 1 + 2, 300 por mundo; el resultado principal, `METAS.md` 7.3). La noche elegida en la fase 1 (**MPC noche ·
  0,05 rescates · alarma 70**) sigue siendo la de menos despertares en la fase 2, en los tres mundos.
- **No se suben** `final/fase2/todo/runs.csv` (125 MB) ni `final/todo/runs.csv` (189 MB): pasan el límite de 100 MB de
  GitHub. Se regeneran con `unir.py`.
- Resumen para el equipo, con metas por mundo, hallazgos y qué decidir:
  https://claude.ai/artifact/TS6jPu2CRskeeuhtpihVn9 (página en Claude; hay que compartirla desde su menú Share).

## 2026-11-26 · SR · replay con datos reales (R1) TERMINADO (Kevin)

- Rama `ultimas-simulaciones-kevintegrales`, desde `resultados-vicenciomf` (fases 1 y 2) más el cambio del PLAN R1 de
  `claude/kind-einstein-bj6nor` (UVA/Padova solo con días sin ejercicio ni los dos siguientes a una sesión).
- Personas: las 6 autorizadas para IA en la plataforma (HUPA-0017, 0023, 0026, 0027 y 0028, y P001). Glucosa,
  comidas e insulina, de la plataforma.
- **FC de HUPA-UCM**: no está en la plataforma (0 actividades y 0 filas de `ejercicio_5min` para las 5 personas). Primer
  intento de descarga bloqueado por la red de la sesión. Kevin agregó `data.mendeley.com` y los dos dominios de S3 de
  Mendeley. Se bajaron los 25 `HUPA00NNP.csv` a `datos_locales/` (sha256 verificado) y se usó **solo la FC**.
  Comprobación con las 5 personas: en los minutos comunes la glucosa coincide (|Δ| mediana 0) y comidas y bolos
  difieren ≈ 5 min (la grilla del CSV), sin desfase de zona horaria.
- Nuevo: `mpc/replay_real.py` (UVA/Padova y mGIPsim con 4 parámetros: s_ins, Gb, s_vel y s_cho; RK4 compilado de
  UVA/Padova, < 0,001 mg/dL del original), `scripts/gemelo/replay_real.py`, `scripts/gemelo/replay_real_distribuciones.py` y
  `tests/test_replay_real.py` (13 pruebas).
- Primera corrida (198 días de prueba, 24 min con 4 núcleos, 0 errores), descartada por dos problemas:
  (1) UVA/Padova sin equilibrio para HUPA-0023 → `Ib` = insulina de la basal real, como en simglucose;
  (2) escalas pegadas a la cota → cotas más anchas. Además, Deichmann **diverge** (glucosa > 10⁵ mg/dL) en días de
  HUPA-0027 con FC del Fitbit cercana al máximo: los días en que algún modelo pasa de 600 mg/dL se cuentan aparte y
  salen de las tablas (Deichmann 2 días, filtro del MPC 2 días).
- Corrida final: 200 días de prueba, 0 errores. Resultado: `resultados/gemelo_datos_reales/resultados_replay_real.md`. Sin ejercicio, los tres
  modelos son parecidos (2 h: UVA/Padova 37,8, Deichmann 39,1, mGIPsim 40,8, persistencia 44,8 mg/dL). Con ejercicio,
  mGIPsim se aleja (2 h en la ventana del ejercicio: 94 contra 43 de Deichmann y 45 de la persistencia). Los tres
  predicen demasiado bajo después de una corrección (sesgo de −18 a −29 mg/dL).
- A git, solo agregados por persona (`resultados/gemelo_datos_reales/replay_real/`). Los resultados por día y los datos quedan en
  `datos_locales/`.


## 2026-11-28 · SF · análisis final, presentación y paper (sin simulaciones nuevas)

- `main` actualizada con `ultimas-simulaciones-kevintegrales` (fases 1–2 y R1), `claude/awesome-ramanujan-6tbnzw`
  (sensibilidad del gemelo y oráculo) y `claude/friendly-hypatia-n63967` (avances). Sin conflictos; pytest 290 en verde.
- `resultados/prueba_final/resultados_pruebas_finales.md` (`pruebas_finales/resultados_pruebas_finales.py`, solo lee los tramos): veredicto por
  mundo según `METAS.md`, despertares por causa (C4), R2 cruzado con la ganancia del MPC, subgrupos y exploratorias.
  Cohorte y UVA/Padova cumplen el nivel 1 y fallan el 2 solo por C4; mGIPsim falla S2 (79 %). La calidad del gemelo
  guardada no explica quién falla en mGIPsim.
- Presentación: `archivo/presentaciones/resultados_pruebas_finales/diapositivas.pdf`. Paper: `archivo/documentos_previos/paper/paper.pdf`.
- No se subió `resultados/prueba_final/todo/runs.csv` (> 100 MB).
