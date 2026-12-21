# Replay con datos reales: Deichmann, UVA/Padova y mGIPsim (R1)

Generado por `scripts/gemelo/replay_real.py` (`archivo/planes_y_bitacoras/pruebas_finales/PLAN.md`, sección R1) con las personas autorizadas para uso con IA en la plataforma dm1lab.cl. Todo es error de **predicción**: cada día de prueba se predice con parámetros ajustados solo con los 14 días anteriores. Error típico en mg/dL (RMSD; menor es mejor). Solo resultados agregados: ninguna serie de ninguna persona.

## Cómo se comparan los modelos

- **Deichmann** (el gemelo del MPC): p1, p3, Gb y una absorción común a la ventana (`fit_days`, como `scripts/gemelo/hupa_pronostico.py`).
- **UVA/Padova** (simglucose 2008) y **mGIPsim** (Hovorka extendido): desde la persona virtual adulta con la basal diaria más parecida se ajustan 4 parámetros comunes a la ventana: escala de la sensibilidad a la insulina, glucosa de reposo (la producción de glucosa se fija para que la basal real la mantenga), velocidad de absorción y cantidad efectiva de las comidas (`mpc/replay_real.py`). Mismo optimizador (`least_squares`, `trf`), 3 partidas.
- **Replay**: el día completo desde el equilibrio con la primera lectura, sin volver a mirar el CGM.
- **Pronóstico**: desde una lectura cada 30 min, corrigiendo solo el nivel con esa lectura (igual en los tres modelos), contra la **persistencia** («la glucosa sigue igual») en los mismos orígenes. Como referencia, el pronóstico del MPC (Deichmann + filtro de Kalman, D11), que además corrige la tendencia.
- **UVA/Padova no tiene ejercicio**: solo se ajusta y se evalúa en días sin sesión y sin sesión en los dos días anteriores. La comparación de los tres modelos es en esos días (tabla 2).

## Personas

Días de prueba ya sin los días en que algún modelo diverge (ver abajo).

| Persona | Días válidos | Días de prueba | sin ejercicio | con sesión | Días que divergen | FC | Virtual UVA/Padova | Virtual mGIPsim |
|---|---|---|---|---|---|---|---|---|
| HUPA-0017 | 12 | 4 | 3 | 0 | Deichmann + filtro (MPC, ref.): 1 (0 con sesión) | conjunto público HUPA-UCM (FC del Fitbit) unida en 12 días; 0 días fuera por cambio de hora | adult#004 | Patient_8 |
| HUPA-0023 | 13 | 6 | 3 | 1 | 0 | conjunto público HUPA-UCM (FC del Fitbit) unida en 14 días; 0 días fuera por cambio de hora | adult#004 | Patient_16 |
| HUPA-0026 | 32 | 25 | 25 | 0 | 0 | conjunto público HUPA-UCM (FC del Fitbit) unida en 141 días; 0 días fuera por cambio de hora | adult#004 | Patient_6 |
| HUPA-0027 | 528 | 68 | 26 | 33 | Deichmann: 2 (2 con sesión), Deichmann + filtro (MPC, ref.): 1 (1 con sesión) | conjunto público HUPA-UCM (FC del Fitbit) unida en 572 días; 0 días fuera por cambio de hora | adult#004 | Patient_5 |
| HUPA-0028 | 34 | 27 | 23 | 1 | 0 | conjunto público HUPA-UCM (FC del Fitbit) unida en 66 días; 0 días fuera por cambio de hora | adult#004 | Patient_14 |
| P001 | 311 | 67 | 32 | 31 | 0 | plataforma (actividades con FC) | adult#004 | Patient_14 |

**Divergencias.** Un día «diverge» si la glucosa de un modelo (replay o pronóstico) pasa de 600 mg/dL, algo físicamente imposible. Esos días se cuentan arriba y salen de todas las tablas (para todos los modelos, así la comparación sigue pareada).

## 1. Todos los días de prueba: Deichmann y mGIPsim

Días con y sin ejercicio. UVA/Padova no entra (no tiene ejercicio). «Todas»: error juntando las lecturas de todas las personas.

| Persona | Modelo | Replay del día | 30 min | 60 min | 120 min | 240 min |
|---|---|---|---|---|---|---|
| HUPA-0017 | Deichmann | 66.4 | 24.9 | 38.9 | 54.5 | 65.6 |
| HUPA-0017 | mGIPsim | 63.5 | 23.3 | 37.1 | 56.4 | 71.9 |
| HUPA-0017 | persistencia | — | 23.4 | 37.6 | 56.8 | 73.5 |
| HUPA-0017 | Deichmann + filtro (MPC, ref.) | — | 22.0 | 36.2 | 54.6 | 67.6 |
| HUPA-0023 | Deichmann | 41.1 | 19.9 | 30.4 | 38.8 | 42.4 |
| HUPA-0023 | mGIPsim | 41.6 | 18.0 | 28.2 | 36.9 | 44.1 |
| HUPA-0023 | persistencia | — | 16.2 | 24.9 | 33.9 | 47.8 |
| HUPA-0023 | Deichmann + filtro (MPC, ref.) | — | 16.1 | 28.1 | 38.3 | 42.2 |
| HUPA-0026 | Deichmann | 58.9 | 23.8 | 37.3 | 49.9 | 58.8 |
| HUPA-0026 | mGIPsim | 54.9 | 22.4 | 35.6 | 48.3 | 54.2 |
| HUPA-0026 | persistencia | — | 23.7 | 38.9 | 55.9 | 68.5 |
| HUPA-0026 | Deichmann + filtro (MPC, ref.) | — | 21.4 | 35.2 | 49.6 | 59.2 |
| HUPA-0027 | Deichmann | 48.7 | 22.5 | 34.1 | 43.0 | 47.0 |
| HUPA-0027 | mGIPsim | 54.0 | 29.5 | 43.3 | 51.6 | 60.9 |
| HUPA-0027 | persistencia | — | 18.1 | 29.7 | 42.9 | 54.5 |
| HUPA-0027 | Deichmann + filtro (MPC, ref.) | — | 17.8 | 30.8 | 41.9 | 46.9 |
| HUPA-0028 | Deichmann | 32.8 | 19.9 | 29.3 | 33.6 | 34.9 |
| HUPA-0028 | mGIPsim | 42.6 | 18.3 | 28.8 | 35.9 | 39.3 |
| HUPA-0028 | persistencia | — | 18.5 | 29.6 | 38.0 | 42.9 |
| HUPA-0028 | Deichmann + filtro (MPC, ref.) | — | 16.6 | 28.2 | 34.3 | 35.3 |
| P001 | Deichmann | 30.3 | 19.4 | 25.9 | 29.5 | 30.4 |
| P001 | mGIPsim | 36.2 | 22.0 | 32.3 | 41.3 | 41.7 |
| P001 | persistencia | — | 18.6 | 27.2 | 36.0 | 40.9 |
| P001 | Deichmann + filtro (MPC, ref.) | — | 18.2 | 25.5 | 29.9 | 30.7 |
| **todas** | **Deichmann** | **41.5** | **21.3** | **31.4** | **39.1** | **43.3** |
| **todas** | **mGIPsim** | **45.8** | **24.4** | **36.5** | **45.8** | **51.5** |
| **todas** | **persistencia** | **—** | **19.2** | **30.3** | **42.3** | **51.8** |
| **todas** | **Deichmann + filtro (MPC, ref.)** | **—** | **18.3** | **29.5** | **38.8** | **43.5** |

Personas en que el modelo le gana a la persistencia (pronóstico): Deichmann: 0/6 a 30 min, 3/6 a 60 min, 4/6 a 120 min, 6/6 a 240 min; mGIPsim: 3/6 a 30 min, 3/6 a 60 min, 3/6 a 120 min, 4/6 a 240 min; Deichmann + filtro (MPC, ref.): 6/6 a 30 min, 4/6 a 60 min, 5/6 a 120 min, 6/6 a 240 min.

## 2. Días sin ejercicio: los tres modelos

Días de prueba sin sesión ni sesión en los dos días anteriores.

| Persona | Modelo | Replay del día | 30 min | 60 min | 120 min | 240 min |
|---|---|---|---|---|---|---|
| HUPA-0017 | Deichmann | 65.7 | 26.1 | 40.3 | 55.8 | 68.0 |
| HUPA-0017 | UVA/Padova | 63.1 | 24.1 | 37.2 | 52.4 | 63.8 |
| HUPA-0017 | mGIPsim | 61.5 | 24.6 | 39.1 | 58.5 | 72.3 |
| HUPA-0017 | persistencia | — | 25.0 | 40.4 | 60.8 | 77.9 |
| HUPA-0023 | Deichmann | 38.9 | 18.3 | 28.2 | 36.1 | 41.8 |
| HUPA-0023 | UVA/Padova | 38.5 | 15.7 | 23.8 | 31.6 | 40.9 |
| HUPA-0023 | mGIPsim | 41.5 | 17.2 | 28.2 | 39.0 | 51.1 |
| HUPA-0023 | persistencia | — | 15.0 | 23.8 | 33.4 | 48.4 |
| HUPA-0026 | Deichmann | 58.9 | 23.8 | 37.3 | 49.9 | 58.8 |
| HUPA-0026 | UVA/Padova | 57.8 | 22.2 | 34.8 | 47.3 | 56.1 |
| HUPA-0026 | mGIPsim | 54.9 | 22.4 | 35.6 | 48.3 | 54.2 |
| HUPA-0026 | persistencia | — | 23.7 | 38.9 | 55.9 | 68.5 |
| HUPA-0027 | Deichmann | 44.4 | 19.5 | 30.1 | 39.2 | 42.5 |
| HUPA-0027 | UVA/Padova | 43.2 | 17.6 | 27.8 | 38.1 | 43.0 |
| HUPA-0027 | mGIPsim | 53.1 | 17.8 | 28.8 | 41.0 | 49.2 |
| HUPA-0027 | persistencia | — | 18.2 | 30.0 | 44.0 | 54.3 |
| HUPA-0028 | Deichmann | 33.0 | 20.1 | 29.5 | 34.0 | 35.3 |
| HUPA-0028 | UVA/Padova | 34.1 | 17.7 | 27.1 | 32.7 | 34.8 |
| HUPA-0028 | mGIPsim | 44.0 | 18.3 | 29.0 | 36.9 | 40.7 |
| HUPA-0028 | persistencia | — | 18.5 | 29.8 | 39.0 | 44.5 |
| P001 | Deichmann | 29.9 | 18.2 | 24.8 | 28.6 | 29.5 |
| P001 | UVA/Padova | 29.9 | 17.6 | 24.3 | 29.2 | 30.3 |
| P001 | mGIPsim | 35.3 | 18.1 | 26.1 | 33.6 | 37.6 |
| P001 | persistencia | — | 18.7 | 27.8 | 37.0 | 41.8 |
| **todas** | **Deichmann** | **42.3** | **20.5** | **30.8** | **39.1** | **44.3** |
| **todas** | **UVA/Padova** | **41.9** | **18.9** | **28.8** | **37.8** | **43.4** |
| **todas** | **mGIPsim** | **46.4** | **19.3** | **30.1** | **40.8** | **47.2** |
| **todas** | **persistencia** | **—** | **19.9** | **31.8** | **44.8** | **54.5** |

Personas en que el modelo le gana a la persistencia (pronóstico): Deichmann: 1/6 a 30 min, 4/6 a 60 min, 5/6 a 120 min, 6/6 a 240 min; UVA/Padova: 5/6 a 30 min, 5/6 a 60 min, 6/6 a 120 min, 6/6 a 240 min; mGIPsim: 5/6 a 30 min, 5/6 a 60 min, 5/6 a 120 min, 5/6 a 240 min.

## 3. Días con sesión de ejercicio: Deichmann y mGIPsim

El día completo de los días con sesión.

| Persona | Modelo | Replay del día | 30 min | 60 min | 120 min | 240 min |
|---|---|---|---|---|---|---|
| HUPA-0023 | Deichmann | 45.5 | 25.2 | 36.7 | 43.1 | 37.4 |
| HUPA-0023 | mGIPsim | 43.3 | 24.0 | 36.9 | 43.7 | 36.4 |
| HUPA-0023 | persistencia | — | 19.9 | 30.1 | 36.0 | 38.5 |
| HUPA-0027 | Deichmann | 53.4 | 24.3 | 37.0 | 46.4 | 51.4 |
| HUPA-0027 | mGIPsim | 55.4 | 38.5 | 55.3 | 61.7 | 71.8 |
| HUPA-0027 | persistencia | — | 18.3 | 30.0 | 42.8 | 55.4 |
| HUPA-0028 | Deichmann | 20.9 | 18.7 | 26.7 | 23.9 | 22.1 |
| HUPA-0028 | mGIPsim | 32.3 | 20.6 | 30.1 | 29.2 | 26.6 |
| HUPA-0028 | persistencia | — | 19.0 | 27.8 | 27.3 | 28.5 |
| P001 | Deichmann | 30.0 | 20.0 | 26.2 | 29.5 | 30.6 |
| P001 | mGIPsim | 36.7 | 25.4 | 37.7 | 47.9 | 44.8 |
| P001 | persistencia | — | 18.3 | 26.2 | 34.5 | 38.9 |
| **todas** | **Deichmann** | **40.7** | **22.3** | **32.2** | **38.9** | **41.9** |
| **todas** | **mGIPsim** | **44.8** | **32.5** | **47.1** | **54.9** | **59.0** |
| **todas** | **persistencia** | **—** | **18.3** | **28.3** | **38.8** | **47.4** |

Personas en que el modelo le gana a la persistencia (pronóstico): Deichmann: 1/4 a 30 min, 2/4 a 60 min, 2/4 a 120 min, 4/4 a 240 min; mGIPsim: 0/4 a 30 min, 0/4 a 60 min, 0/4 a 120 min, 2/4 a 240 min.

## 4. Por tramo del día

Juntando todas las personas. Replay: error y sesgo (modelo − CGM; negativo = el modelo predice más bajo). Pronóstico a 2 h por la hora del objetivo. Comida: 0–3 h después; corrección: 0–3 h después de un bolo sin comida a menos de 1 h; noche: 0–6 h sin comida en las 4 h previas; ejercicio: desde el inicio de la sesión hasta 4 h después del final. Lecturas (n) del replay de Deichmann entre paréntesis.

| Días | Tramo | Deichmann: replay / sesgo / 2 h | UVA/Padova: replay / sesgo / 2 h | mGIPsim: replay / sesgo / 2 h | Persistencia 2 h |
|---|---|---|---|---|---|
| sin ejercicio | todo (12331) | 42.3 / -1 / 39.1 | 41.9 / 0 / 37.8 | 46.4 / 0 / 40.8 | 44.8 |
| sin ejercicio | comida (5430) | 43.1 / -1 / 42.2 | 44.0 / -1 / 43.1 | 47.3 / -2 / 47.9 | 52.0 |
| sin ejercicio | correccion (933) | 55.0 / -29 / 48.9 | 53.0 / -25 / 48.0 | 54.5 / -18 / 52.8 | 61.5 |
| sin ejercicio | noche (2722) | 34.8 / 3 / 29.8 | 32.8 / 4 / 24.7 | 38.8 / 7 / 25.8 | 27.4 |
| sin ejercicio | ejercicio (0) | — / — / — | — / — / — | — / — / — | — |
| todos | todo (23927) | 41.5 / -1 / 39.1 | — | 45.8 / -1 / 45.8 | 42.3 |
| todos | comida (10472) | 43.1 / -0 / 41.2 | — | 47.2 / -1 / 53.0 | 48.4 |
| todos | correccion (2105) | 54.6 / -29 / 52.5 | — | 58.0 / -19 / 62.6 | 58.8 |
| todos | noche (5249) | 32.0 / 3 / 30.1 | — | 35.5 / 5 / 24.6 | 25.7 |
| todos | ejercicio (2300) | 40.2 / -8 / 43.3 | — | 53.4 / -9 / 94.3 | 44.6 |

## 5. Parámetros ajustados (mediana de los días de prueba)

| Persona | Deichmann: RMSD ajuste · p3 (×10⁻⁶) · Gb · f · tau | UVA/Padova: RMSD ajuste · s_ins · Gb · s_vel · s_cho | mGIPsim: RMSD ajuste · s_ins · Gb · s_vel · s_cho |
|---|---|---|---|
| HUPA-0017 | 63.9 · 7.10 · 214 · 0.62 · 150 | 65.8 · 0.15 · 213 · 0.15 · 0.35 | 67.6 · 0.19 · 229 · 0.41 · 0.15 |
| HUPA-0023 | 42.8 · 9.88 · 130 · 0.42 · 70 | 44.3 · 0.20 · 127 · 1.29 · 0.21 | 47.2 · 0.70 · 65 · 1.44 · 0.48 |
| HUPA-0026 | 52.4 · 1.68 · 130 · 0.27 · 22 | 52.7 · 0.08 · 144 · 0.67 · 0.45 | 52.8 · 0.30 · 164 · 0.10 · 0.97 |
| HUPA-0027 | 41.1 · 1.03 · 128 · 0.16 · 150 | 38.9 · 0.03 · 137 · 0.10 · 0.23 | 47.4 · 0.11 · 118 · 0.41 · 0.16 |
| HUPA-0028 | 27.3 · 1.19 · 113 · 0.34 · 54 | 29.5 · 0.05 · 117 · 0.61 · 0.27 | 33.7 · 0.15 · 77 · 1.51 · 0.29 |
| P001 | 28.0 · 4.18 · 104 · 0.21 · 54 | 28.1 · 0.05 · 102 · 2.95 · 0.13 | 34.2 · 0.14 · 79 · 5.00 · 0.11 |

Una escala en el borde de su cota (0,03–5 en s_ins; 0,1–5 en s_vel; 0,1–3 en s_cho) indica que el modelo necesita más de lo que esos parámetros permiten.

## 6. Conclusión

**En una frase:** en días sin ejercicio los tres modelos se parecen a las personas reales casi por igual, con
UVA/Padova y Deichmann apenas mejores que mGIPsim. Con ejercicio, mGIPsim se aleja claramente de los datos y
Deichmann no, salvo en sesiones muy intensas, donde puede divergir.

1. **Días sin ejercicio (tabla 2, los tres modelos).** Replay del día: UVA/Padova 41,9, Deichmann 42,3 y mGIPsim
   46,4 mg/dL. Pronóstico a 2 h: 37,8, 39,1 y 40,8, contra 44,8 de la persistencia. Los tres le ganan a la
   persistencia desde 1 h en 5 o 6 de las 6 personas. La diferencia entre UVA/Padova y Deichmann (1–2 mg/dL) no es
   concluyente con 6 personas. mGIPsim queda 4–5 mg/dL peor en el replay, sobre todo en HUPA-0027, HUPA-0028 y P001.
2. **Ejercicio (tablas 3 y 4).** En la ventana que va del inicio de la sesión a 4 h después, el pronóstico a 2 h de
   mGIPsim tiene un error de 94 mg/dL, contra 43 de Deichmann y 45 de la persistencia. En los días con sesión,
   mGIPsim le pierde a la persistencia en las 4 personas hasta 2 h. **Su respuesta al ejercicio medido por FC no se
   parece a la de estas personas.** Deichmann se acerca a la persistencia, pero en 2 de los 35 días con sesión de
   HUPA-0027 su glucosa diverge: FC del Fitbit cercana al máximo (≈ 85 % del VO2máx), donde el efecto de alta
   intensidad sube la glucosa sin freno. Esos días están fuera de las tablas.
3. **Insulina de corrección (tabla 4).** Los tres modelos predicen demasiado bajo después de un bolo sin comida
   (sesgo de −18 a −29 mg/dL): en estas personas la insulina de corrección baja menos de lo que dicen los modelos.
4. **Noche.** A 2 h, la persistencia ya es difícil de superar (26–27 mg/dL). UVA/Padova y mGIPsim la igualan o
   mejoran un poco (25), mientras que Deichmann queda peor (30).
5. **Escalas ajustadas (tabla 5).** Con las dosis y los gramos registrados, las personas virtuales responden mucho
   más que las reales. La sensibilidad a la insulina queda en 0,03–0,2 × la virtual en UVA/Padova y 0,1–0,7 × en
   mGIPsim. Los gramos efectivos quedan casi siempre en 0,1–0,5 × lo registrado (Deichmann también: f = 0,16–0,62). Varias
   escalas quedan en el borde de su cota (UVA/Padova s_ins = 0,03 en HUPA-0027; mGIPsim s_vel = 5 en P001), así que
   un modelo con más libertad podría acercarse más.
6. **Control diario sin ajuste** (`resultados/gemelo_datos_reales/replay_real/distribuciones.md`). Las personas reales tienen
   un TIR mediano de 81 % y un CV de 28 %. UVA/Padova con terapia habitual es el más parecido (TIR 83 %, CV 25 %).
   mGIPsim es más fácil y más estable que la realidad (TIR 92 %, CV 20 %, casi sin hipoglucemia). La cohorte de
   Deichmann es más variable (CV 41 %, 7 % del tiempo sobre 250).

**Qué peso darle a cada mundo en las pruebas finales:**

- **UVA/Padova** reproduce a estas personas tan bien como el propio gemelo en días sin ejercicio, y su control
  diario es el más parecido. Sus resultados (sin ejercicio) pesan al menos tanto como los de la cohorte.
- **Cohorte de Deichmann**: el gemelo reproduce bien a las personas reales, incluido el ejercicio moderado, pero la
  cohorte simulada es más variable que la realidad. Sus resultados de hipoglucemia y TIR pueden ser pesimistas, y
  su ventaja de «mismo modelo que el gemelo» sigue siendo optimista.
- **mGIPsim** es el único mundo externo con ejercicio, pero su respuesta al ejercicio no se parece a la de estas
  personas, y su control diario es más fácil que el real. Sus resultados de ejercicio (T4 a T6) son de **robustez
  frente a otra fisiología**, no una estimación realista. Hay que declararlo como limitación.
- Ningún mundo explica bien la insulina de corrección. Si el MPC corrige con el modelo, en personas reales puede
  bajar menos de lo planeado. Esto va en la dirección segura (menos hipoglucemia), pero puede dejar más tiempo
  sobre rango.

## Limitaciones

- Pocas personas: las autorizadas en la plataforma (5 de HUPA-UCM y P001). Tres de HUPA tienen solo unas dos semanas de datos y aportan pocos días de prueba.
- UVA/Padova solo se evalúa en días sin ejercicio: no se puede decir si reproduce la respuesta al ejercicio.
- En HUPA-UCM el ejercicio sale de la FC del Fitbit (sesiones de FC de reserva ≥ 50 % por ≥ 20 min), sin tipo de deporte: todas se tratan como aeróbicas. En P001, de las actividades registradas en la plataforma.
- El peso no está en la plataforma: Deichmann usa 70 kg, y la persona virtual se elige solo por la basal.
- Cotas de las escalas: s_ins 0,03–5; s_vel 0,1–5; s_cho 0,1–3 (en Deichmann, f 0–3 y tau 10–150 min).
- UVA/Padova y mGIPsim ajustan 4 parámetros desde una persona virtual: un ajuste más rico podría acercarlos. Deichmann tiene la ventaja de haberse diseñado y afinado (D11) con datos de la plataforma.
- El pronóstico corrige solo el nivel; el filtro del MPC (referencia) corrige también la tendencia.

