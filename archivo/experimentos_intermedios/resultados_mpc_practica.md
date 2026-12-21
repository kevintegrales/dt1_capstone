# Validación del MPC «como en la práctica»

> Generado por `archivo/scripts/mpc_validacion_practica.py` (84 min). No editar a mano. Todos los datos son simulados; los datos reales aparecen solo como agregados de referencia.

**Protocolo** (decisión M27; detalle en `mpc/practice.py` y en `docs/mpc_explicado.md`, secc. 10):

1. **Personas fijas.** 12 personas, 2 por paciente base: sus p1, p3 y Gb se sortean una vez alrededor de los del paciente base (±25 % y ±10 mg/dL) y no cambian. Tienen los efectos del mundo de prueba (glucagón, sensibilidad intradiaria, absorción acelerada por el ejercicio, residuo anaeróbico, sensor más ruidoso), sensibilidad que cambia de un día a otro (±12 %) y, con probabilidad 30 % al día, una colación de 10–25 g que no anuncian ni cubren con insulina.
2. **Terapia habitual titulada.** Parte de las reglas del 500 y del 1800 con la dosis diaria típica (2 × basal). Cada semana el equipo clínico mira el CGM: si el tiempo bajo 70 pasa de 4 % (o bajo 54 de 1 %) baja la dosis; si no, y el tiempo sobre 180 pasa de 25 %, la sube (×1.3; el paso se achica al cambiar de sentido; a lo más 12 semanas).
3. **Historial.** 28 días con esa terapia. Queda registrado lo que guardaría la plataforma: CGM, bolos, comidas con el error de la foto y la hora aproximada (±10 min), rescates, basal y actividad del reloj; las colaciones no anunciadas, no.
4. **Gemelo ajustado.** p1, p3 y Gb salen solo del historial, con el procedimiento del gemelo de HUPA-0027 (ventanas de 3 días con resorte sobre las comidas; mediana), partiendo de los valores de la población.
5. **Días evaluados.** 15 días nuevos por persona (3 por tipo de sesión), idénticos para todas las estrategias.

**Estrategias.**

- *reglas 500/1800* y *reglas 500/1500*: ICR = 500/TDD y CF = 1800/TDD (o 1500/TDD), con la dosis diaria total del historial; sin reglas de ejercicio. Es la calculadora que muchas personas usan sin titular.
- *habitual (titulada)*: la de la terapia habitual (con reducciones de Riddell). Las variantes «habitual × k» multiplican su dosis por k para trazar su frontera TIR–TBR.
- *calibrada en el gemelo*: ICR y CF elegidos en el gemelo ajustado (máximo TIR con TBR ≤ 4 %), con Riddell.
- *MPC (TBR ≤ x %)*: el MPC con el gemelo ajustado y la restricción en el tiempo esperado bajo 70 (y bajo 54 ≤ x/4 %). x es un límite **nominal**: el gemelo no conoce todo lo que protege a la persona, así que el tiempo bajo 70 que resulta es menor.
- *MPC (TBR ≤ 4 %), gemelo exacto*: referencia no realizable; mide cuánto cuesta el error del ajuste.
- «pre-bolo»: comidas anunciadas 20 min antes de comer.

## 1. ¿Se parecen las personas simuladas a las reales?

Historial simulado (con la terapia habitual titulada; promedio de las personas de cada paciente base) contra los datos reales del paciente base. Niños: los 2 días del artículo (muy pocos para comparar con precisión). HUPA-0027: 81 días válidos de la plataforma.

| Paciente base | Datos | TIR [%] | TBR < 70 [%] | TAR > 180 [%] | CV [%] | Bolo [U/día] | Comidas anotadas [g/día] | g por U de bolo |
|---|---|---|---|---|---|---|---|---|
| niño 1 | simulado | 57 | 3.5 | 39 | 55 | 41 | 301 | 7.3 |
| niño 1 | real | 49 | 26.4 | 25 | 60 | 20 | 222 | 11.4 |
| niño 2 | simulado | 72 | 3.4 | 24 | 43 | 24 | 279 | 11.7 |
| niño 2 | real | 79 | 9.5 | 11 | 37 | 20 | 194 | 9.6 |
| niño 3 | simulado | 73 | 3.7 | 23 | 47 | 20 | 340 | 16.8 |
| niño 3 | real | 92 | 0.7 | 7 | 25 | 25 | 255 | 10.0 |
| niño 4 | simulado | 69 | 2.6 | 29 | 50 | 16 | 276 | 17.3 |
| niño 4 | real | 57 | 1.6 | 42 | 33 | 15 | 204 | 13.8 |
| niño 5 | simulado | 69 | 4.1 | 27 | 52 | 8 | 305 | 37.5 |
| niño 5 | real | 47 | 16.0 | 37 | 50 | 10 | 212 | 20.4 |
| HUPA-0027 | simulado | 77 | 2.0 | 21 | 35 | 40 | 161 | 4.0 |
| HUPA-0027 | real | 87 | 3.7 | 10 | 30 | 33 | 130 | 3.9 |

## 2. Terapia habitual y calculadoras de cada persona

Semanas de titulación, factor final sobre las reglas iniciales, y el ICR [g/U] / CF [mg/dL/U] de cada calculadora. TDD: dosis diaria total del historial (basal + bolos).

| Persona | Semanas | Factor final | Habitual | Reglas 500/1800 | TDD [U/día] | Calibrada en el gemelo | Calibrada en el gemelo exacto |
|---|---|---|---|---|---|---|---|
| niño 1 · A | 12 | 2.14 | 6.3 / 23 | 9.2 / 33 | 55 | 19.0 / 34 | 9.5 / 68 |
| niño 1 · B | 12 | 2.42 | 5.6 / 20 | 7.7 / 28 | 65 | 9.5 / 34 | 9.5 / 49 |
| niño 2 · A | 1 | 1.00 | 8.8 / 31 | 10.1 / 36 | 50 | 6.1 / 88 | 6.1 / 32 |
| niño 2 · B | 3 | 1.14 | 7.7 / 28 | 9.1 / 33 | 55 | 8.7 / 88 | 6.1 / 63 |
| niño 3 · A | 1 | 1.00 | 12.3 / 44 | 12.6 / 45 | 40 | 17.3 / 16 | 8.6 / 44 |
| niño 3 · B | 1 | 1.00 | 12.3 / 44 | 12.1 / 44 | 41 | 12.3 / 89 | 12.3 / 44 |
| niño 4 · A | 2 | 1.30 | 14.6 / 53 | 17.3 / 62 | 29 | 9.5 / 96 | 13.3 / 48 |
| niño 4 · B | 4 | 1.48 | 12.8 / 46 | 17.1 / 62 | 29 | 9.5 / 24 | 9.5 / 68 |
| niño 5 · A | 3 | 0.88 | 25.5 / 92 | 26.0 / 94 | 19 | 31.3 / 226 | 22.4 / 113 |
| niño 5 · B | 3 | 0.88 | 25.5 / 92 | 25.8 / 93 | 19 | 22.4 / 161 | 31.3 / 161 |
| HUPA-0027 · A | 7 | 4.82 | 2.7 / 10 | 7.8 / 28 | 64 | 2.6 / 33 | 2.0 / 17 |
| HUPA-0027 · B | 6 | 3.72 | 3.5 / 13 | 9.3 / 34 | 54 | 3.3 / 17 | 2.6 / 33 |

## 3. ¿Cuánto se equivoca el gemelo ajustado?

| Persona | p1 verdadero | p1 ajustado | p3 verdadero | p3 ajustado (razón) | Gb verdadero | Gb ajustado | RMSD del ajuste [mg/dL] |
|---|---|---|---|---|---|---|---|
| niño 1 · A | 3.7e-11 | 0.0051 | 5.71e-06 | 4.76e-06 (0.83) | 97 | 70 | 16.2 |
| niño 1 · B | 4.4e-11 | 0.0017 | 4.73e-06 | 4.09e-06 (0.86) | 87 | 87 | 18.1 |
| niño 2 · A | 0.00031 | 3.2e-26 | 9.05e-06 | 1.06e-05 (1.17) | 117 | 127 | 14.7 |
| niño 2 · B | 0.00047 | 2.8e-37 | 9.08e-06 | 1.04e-05 (1.14) | 101 | 108 | 12.4 |
| niño 3 · A | 2.6e-08 | 3.1e-13 | 1.53e-05 | 1.43e-05 (0.94) | 136 | 134 | 13.3 |
| niño 3 · B | 6.6e-08 | 3.6e-31 | 1.79e-05 | 1.58e-05 (0.88) | 143 | 159 | 13.3 |
| niño 4 · A | 0.00017 | 0.0022 | 1.49e-05 | 1.01e-05 (0.68) | 152 | 146 | 17.5 |
| niño 4 · B | 0.00016 | 8.2e-35 | 1.62e-05 | 1.36e-05 (0.84) | 149 | 151 | 15.4 |
| niño 5 · A | 5.1e-09 | 7.2e-14 | 2.39e-05 | 2.40e-05 (1.00) | 91 | 92 | 14.1 |
| niño 5 · B | 5.7e-09 | 0.0042 | 2.47e-05 | 2.26e-05 (0.92) | 96 | 100 | 15.9 |
| HUPA-0027 · A | 0.0016 | 6.1e-06 | 3.72e-06 | 5.06e-06 (1.36) | 135 | 159 | 13.9 |
| HUPA-0027 · B | 0.0017 | 1.1e-17 | 5.42e-06 | 6.41e-06 (1.18) | 128 | 135 | 12.9 |

Razón p3 ajustado / verdadero: mediana 0.93 (rango 0.68–1.36). Error de Gb: mediana +3 mg/dL (rango -27 a +25). Un p3 ajustado mayor que el verdadero hace al gemelo más prudente (cree que la insulina baja más la glucosa); un Gb ajustado menor también (cree que la glucosa tiende a bajar sola).

## 4. Resultado por estrategia (promedio de las personas)

| Estrategia | TIR [%] | TBR < 70 [%] (máx. por persona) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | Insulina rápida [U/día] | Carbohidratos extra [g/día] |
|---|---|---|---|---|---|---|---|
| reglas 500/1800 | 65.8 | 2.66 (6.3) | 0.34 | 31.5 | 14.7 | 18.7 | 54 |
| reglas 500/1500 | 66.4 | 2.60 (5.5) | 0.34 | 31.0 | 14.5 | 19.1 | 55 |
| habitual (titulada) | 70.4 | 3.09 (6.1) | 0.42 | 26.5 | 12.4 | 24.6 | 64 |
| calibrada en el gemelo | 69.0 | 3.26 (7.4) | 0.39 | 27.7 | 13.8 | 22.9 | 64 |
| habitual × 0.7 | 66.0 | 2.10 (4.3) | 0.19 | 31.9 | 15.9 | 17.7 | 42 |
| habitual × 0.85 | 68.7 | 2.37 (5.0) | 0.26 | 28.9 | 13.9 | 21.1 | 53 |
| habitual × 1.15 | 71.3 | 3.89 (7.0) | 0.64 | 24.8 | 11.1 | 28.1 | 77 |
| habitual × 1.3 | 71.9 | 4.93 (8.2) | 0.75 | 23.2 | 9.9 | 32.1 | 89 |
| reglas 500/1800, pre-bolo | 68.2 | 2.01 (4.7) | 0.30 | 29.8 | 12.4 | 18.8 | 48 |
| habitual (titulada), pre-bolo | 72.4 | 2.65 (5.7) | 0.30 | 25.0 | 10.1 | 24.9 | 60 |
| MPC (TBR ≤ 2 %) | 62.3 | 0.28 (1.8) | 0.00 | 37.4 | 21.5 | 20.6 | 104 |
| MPC (TBR ≤ 4 %) | 67.2 | 0.53 (1.8) | 0.00 | 32.3 | 18.3 | 25.0 | 118 |
| MPC (TBR ≤ 8 %) | 73.5 | 0.80 (2.0) | 0.02 | 25.7 | 13.4 | 33.4 | 157 |
| MPC (TBR ≤ 12 %) | 76.6 | 1.00 (2.3) | 0.05 | 22.4 | 10.5 | 40.9 | 194 |
| MPC (TBR ≤ 16 %) | 78.3 | 1.27 (2.9) | 0.12 | 20.4 | 9.7 | 42.1 | 189 |
| MPC (TBR ≤ 4 %), pre-bolo | 69.9 | 0.41 (1.1) | 0.00 | 29.7 | 15.6 | 26.5 | 119 |
| MPC (TBR ≤ 4 %), gemelo exacto | 69.2 | 0.38 (1.5) | 0.00 | 30.4 | 16.2 | 26.7 | 122 |

## 5. El MPC contra cada calculadora (diferencias pareadas)

Diferencia por persona (MPC − calculadora) con los mismos días; media e IC 95 % por bootstrap sobre las 12 personas. «Gana» = más TIR y no más tiempo bajo 70.

| MPC | contra | Δ TIR [puntos] | Δ TBR < 70 [puntos] | Δ TAR > 180 [puntos] | Personas en que gana |
|---|---|---|---|---|---|
| MPC (TBR ≤ 4 %) | reglas 500/1800 | +1.4 (-2.3 a +5.2) | -2.1 (-3.0 a -1.3) | +0.7 (-3.8 a +4.9) | 6 de 12 |
| MPC (TBR ≤ 4 %) | reglas 500/1500 | +0.8 (-2.8 a +4.5) | -2.1 (-2.8 a -1.3) | +1.2 (-3.0 a +5.3) | 5 de 12 |
| MPC (TBR ≤ 4 %) | habitual (titulada) | -3.2 (-6.6 a -0.3) | -2.6 (-3.4 a -1.8) | +5.7 (+2.5 a +9.4) | 4 de 12 |
| MPC (TBR ≤ 4 %) | calibrada en el gemelo | -1.9 (-3.5 a -0.1) | -2.7 (-3.8 a -1.8) | +4.6 (+3.0 a +5.9) | 4 de 12 |
| MPC (TBR ≤ 4 %), pre-bolo | reglas 500/1800, pre-bolo | +1.7 (-2.6 a +6.6) | -1.6 (-2.3 a -0.9) | -0.1 (-5.4 a +4.6) | 7 de 12 |
| MPC (TBR ≤ 4 %), pre-bolo | habitual (titulada), pre-bolo | -2.4 (-5.6 a +0.5) | -2.2 (-3.2 a -1.4) | +4.7 (+1.4 a +8.4) | 5 de 12 |
| MPC (TBR ≤ 4 %), gemelo exacto | habitual (titulada) | -1.1 (-3.5 a +1.2) | -2.7 (-3.6 a -1.9) | +3.9 (+1.0 a +6.8) | 7 de 12 |
| MPC (TBR ≤ 8 %) | reglas 500/1800 | +7.7 (+4.6 a +11.6) | -1.9 (-2.8 a -1.1) | -5.9 (-10.3 a -2.2) | 11 de 12 |
| MPC (TBR ≤ 8 %) | habitual (titulada) | +3.1 (+1.8 a +4.6) | -2.3 (-3.1 a -1.6) | -0.9 (-2.4 a +0.6) | 10 de 12 |
| MPC (TBR ≤ 12 %) | habitual (titulada) | +6.3 (+4.7 a +7.9) | -2.1 (-3.0 a -1.3) | -4.2 (-5.8 a -2.6) | 12 de 12 |

## 6. Criterio de éxito del Informe (5.4), por persona

Metas clínicas (TBR < 70 ≤ 4 %, < 54 ≤ 1 %, TAR > 180 ≤ 25 %) y, frente a cada calculadora, más TIR sin más tiempo bajo 70.

| Persona | Metas: reglas | Metas: habitual | Metas: MPC | MPC cumple vs reglas | MPC cumple vs habitual | MPC cumple vs calibrada en el gemelo |
|---|---|---|---|---|---|---|
| niño 1 · A | no | no | no | no | no | no |
| niño 1 · B | no | no | no | no | no | no |
| niño 2 · A | sí | sí | sí | sí | sí | no |
| niño 2 · B | sí | sí | sí | no | no | no |
| niño 3 · A | no | no | no | no | no | no |
| niño 3 · B | no | no | sí | sí | sí | sí |
| niño 4 · A | no | no | no | no | no | no |
| niño 4 · B | no | no | no | no | no | no |
| niño 5 · A | no | no | no | no | no | no |
| niño 5 · B | no | no | no | no | no | no |
| HUPA-0027 · A | no | sí | no | no | no | no |
| HUPA-0027 · B | no | sí | sí | no | no | no |

Metas clínicas: reglas 2 de 12; habitual 4; MPC 4. Criterio completo del MPC: contra las reglas 2 de 12; contra la habitual 2; contra la calibrada en el gemelo 1.

## 7. Frontera TIR–TBR (promedio de las personas)

¿Cuánto TIR da cada estrategia para un mismo tiempo bajo 70? La calculadora habitual se escala (×k en la dosis) y el MPC cambia su límite de TBR.

| Curva | Punto | TBR < 70 [%] | TIR [%] | TIR de la otra curva al mismo TBR [%] |
|---|---|---|---|---|
| calculadora habitual | ×0.7 | 2.10 | 66.0 | fuera de rango |
| calculadora habitual | ×0.85 | 2.37 | 68.7 | fuera de rango |
| calculadora habitual | ×1 | 3.09 | 70.4 | fuera de rango |
| calculadora habitual | ×1.15 | 3.89 | 71.3 | fuera de rango |
| calculadora habitual | ×1.3 | 4.93 | 71.9 | fuera de rango |
| MPC | TBR ≤ 2 % | 0.28 | 62.3 | fuera de rango |
| MPC | TBR ≤ 4 % | 0.53 | 67.2 | fuera de rango |
| MPC | TBR ≤ 8 % | 0.80 | 73.5 | fuera de rango |
| MPC | TBR ≤ 12 % | 1.00 | 76.6 | fuera de rango |
| MPC | TBR ≤ 16 % | 1.27 | 78.3 | fuera de rango |
| punto suelto | reglas 500/1800 | 2.66 | 65.8 | — |
| punto suelto | reglas 500/1500 | 2.60 | 66.4 | — |
| punto suelto | calibrada en el gemelo | 3.26 | 69.0 | — |
| punto suelto | MPC (TBR ≤ 4 %), gemelo exacto | 0.38 | 69.2 | — |
| punto suelto | reglas 500/1800, pre-bolo | 2.01 | 68.2 | — |
| punto suelto | habitual (titulada), pre-bolo | 2.65 | 72.4 | — |
| punto suelto | MPC (TBR ≤ 4 %), pre-bolo | 0.41 | 69.9 | — |

**¿Qué MPC le gana a cada calculadora?** Personas en que el MPC da más TIR sin más tiempo bajo 70, y la diferencia media de TIR y de tiempo bajo 70 (MPC − calculadora), con el mismo límite para todas las personas.

| MPC | reglas 500/1800 | reglas 500/1500 | habitual (titulada) | calibrada en el gemelo |
|---|---|---|---|---|
| MPC (TBR ≤ 2 %) | 5 de 12 (-3.5; -2.4) | 5 de 12 (-4.0; -2.3) | 2 de 12 (-8.0; -2.8) | 1 de 12 (-6.7; -3.0) |
| MPC (TBR ≤ 4 %) | 6 de 12 (+1.4; -2.1) | 5 de 12 (+0.8; -2.1) | 4 de 12 (-3.2; -2.6) | 4 de 12 (-1.9; -2.7) |
| MPC (TBR ≤ 8 %) | 11 de 12 (+7.7; -1.9) | 11 de 12 (+7.2; -1.8) | 10 de 12 (+3.1; -2.3) | 12 de 12 (+4.5; -2.5) |
| MPC (TBR ≤ 12 %) | 11 de 12 (+10.8; -1.7) | 11 de 12 (+10.3; -1.6) | 12 de 12 (+6.3; -2.1) | 12 de 12 (+7.6; -2.3) |
| MPC (TBR ≤ 16 %) | 10 de 12 (+12.5; -1.4) | 10 de 12 (+12.0; -1.3) | 11 de 12 (+8.0; -1.8) | 11 de 12 (+9.3; -2.0) |

![Frontera](figuras/practica_frontera.png)

![Por persona](figuras/practica_personas.png)

## 8. Por persona (estrategias principales)

| Persona | Estrategia | TIR [%] | TBR < 70 [%] | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | CV [%] |
|---|---|---|---|---|---|---|---|
| niño 1 · A | reglas 500/1800 | 53.2 | 3.2 | 0.2 | 43.6 | 26.7 | 62 |
| niño 1 · A | habitual (titulada) | 60.7 | 3.7 | 0.7 | 35.6 | 21.1 | 62 |
| niño 1 · A | calibrada en el gemelo | 48.2 | 1.0 | 0.0 | 50.9 | 36.6 | 62 |
| niño 1 · A | MPC (TBR ≤ 4 %) | 43.0 | 0.2 | 0.0 | 56.8 | 35.9 | 61 |
| niño 1 · A | MPC (TBR ≤ 4 %), gemelo exacto | 53.0 | 0.2 | 0.0 | 46.8 | 28.9 | 62 |
| niño 1 · B | reglas 500/1800 | 54.4 | 3.4 | 0.8 | 42.2 | 26.9 | 65 |
| niño 1 · B | habitual (titulada) | 56.3 | 5.4 | 1.2 | 38.3 | 23.4 | 65 |
| niño 1 · B | calibrada en el gemelo | 51.9 | 2.8 | 0.3 | 45.3 | 30.1 | 66 |
| niño 1 · B | MPC (TBR ≤ 4 %) | 49.1 | 0.4 | 0.0 | 50.5 | 35.0 | 66 |
| niño 1 · B | MPC (TBR ≤ 4 %), gemelo exacto | 48.7 | 0.0 | 0.0 | 51.2 | 33.2 | 59 |
| niño 2 · A | reglas 500/1800 | 74.1 | 1.0 | 0.2 | 24.9 | 10.0 | 44 |
| niño 2 · A | habitual (titulada) | 74.2 | 1.1 | 0.2 | 24.7 | 9.2 | 43 |
| niño 2 · A | calibrada en el gemelo | 76.8 | 3.1 | 0.6 | 20.2 | 6.5 | 42 |
| niño 2 · A | MPC (TBR ≤ 4 %) | 75.5 | 0.1 | 0.0 | 24.4 | 10.9 | 42 |
| niño 2 · A | MPC (TBR ≤ 4 %), gemelo exacto | 75.2 | 0.0 | 0.0 | 24.8 | 10.9 | 40 |
| niño 2 · B | reglas 500/1800 | 77.0 | 2.8 | 0.0 | 20.1 | 5.0 | 40 |
| niño 2 · B | habitual (titulada) | 79.8 | 2.3 | 0.2 | 17.9 | 4.9 | 40 |
| niño 2 · B | calibrada en el gemelo | 79.0 | 2.1 | 0.0 | 18.9 | 5.1 | 40 |
| niño 2 · B | MPC (TBR ≤ 4 %) | 74.9 | 0.1 | 0.0 | 25.0 | 10.6 | 41 |
| niño 2 · B | MPC (TBR ≤ 4 %), gemelo exacto | 75.8 | 0.5 | 0.0 | 23.7 | 9.4 | 38 |
| niño 3 · A | reglas 500/1800 | 72.2 | 2.6 | 0.5 | 25.2 | 12.3 | 49 |
| niño 3 · A | habitual (titulada) | 72.2 | 2.1 | 0.5 | 25.8 | 12.7 | 50 |
| niño 3 · A | calibrada en el gemelo | 70.0 | 1.8 | 0.5 | 28.2 | 15.2 | 53 |
| niño 3 · A | MPC (TBR ≤ 4 %) | 71.9 | 0.5 | 0.0 | 27.6 | 17.8 | 52 |
| niño 3 · A | MPC (TBR ≤ 4 %), gemelo exacto | 72.9 | 0.3 | 0.0 | 26.7 | 14.9 | 47 |
| niño 3 · B | reglas 500/1800 | 73.0 | 4.8 | 0.9 | 22.2 | 11.0 | 51 |
| niño 3 · B | habitual (titulada) | 73.3 | 4.0 | 0.6 | 22.6 | 11.4 | 51 |
| niño 3 · B | calibrada en el gemelo | 72.7 | 3.9 | 0.6 | 23.4 | 12.0 | 52 |
| niño 3 · B | MPC (TBR ≤ 4 %) | 76.4 | 1.8 | 0.0 | 21.9 | 10.2 | 47 |
| niño 3 · B | MPC (TBR ≤ 4 %), gemelo exacto | 77.2 | 1.5 | 0.0 | 21.2 | 9.8 | 45 |
| niño 4 · A | reglas 500/1800 | 63.5 | 2.2 | 0.4 | 34.2 | 20.2 | 57 |
| niño 4 · A | habitual (titulada) | 65.9 | 2.9 | 0.5 | 31.2 | 18.3 | 56 |
| niño 4 · A | calibrada en el gemelo | 69.2 | 5.8 | 0.7 | 25.1 | 13.5 | 56 |
| niño 4 · A | MPC (TBR ≤ 4 %) | 69.4 | 1.2 | 0.0 | 29.4 | 19.5 | 61 |
| niño 4 · A | MPC (TBR ≤ 4 %), gemelo exacto | 71.0 | 0.6 | 0.0 | 28.4 | 16.6 | 57 |
| niño 4 · B | reglas 500/1800 | 67.4 | 2.6 | 0.4 | 30.0 | 18.3 | 59 |
| niño 4 · B | habitual (titulada) | 70.9 | 3.5 | 0.5 | 25.6 | 14.5 | 56 |
| niño 4 · B | calibrada en el gemelo | 69.3 | 7.4 | 1.4 | 23.3 | 12.3 | 57 |
| niño 4 · B | MPC (TBR ≤ 4 %) | 70.4 | 0.8 | 0.0 | 28.8 | 19.3 | 61 |
| niño 4 · B | MPC (TBR ≤ 4 %), gemelo exacto | 71.9 | 0.7 | 0.0 | 27.4 | 16.4 | 53 |
| niño 5 · A | reglas 500/1800 | 66.7 | 3.0 | 0.0 | 30.3 | 13.1 | 51 |
| niño 5 · A | habitual (titulada) | 67.3 | 2.9 | 0.1 | 29.7 | 13.2 | 51 |
| niño 5 · A | calibrada en el gemelo | 64.8 | 2.9 | 0.0 | 32.3 | 15.6 | 53 |
| niño 5 · A | MPC (TBR ≤ 4 %) | 61.3 | 0.1 | 0.0 | 38.6 | 24.3 | 57 |
| niño 5 · A | MPC (TBR ≤ 4 %), gemelo exacto | 61.9 | 0.0 | 0.0 | 38.1 | 23.2 | 53 |
| niño 5 · B | reglas 500/1800 | 66.7 | 6.3 | 0.6 | 27.0 | 13.4 | 55 |
| niño 5 · B | habitual (titulada) | 66.8 | 6.1 | 0.5 | 27.1 | 13.5 | 55 |
| niño 5 · B | calibrada en el gemelo | 68.7 | 6.0 | 0.6 | 25.3 | 12.4 | 54 |
| niño 5 · B | MPC (TBR ≤ 4 %) | 67.1 | 1.1 | 0.0 | 31.8 | 21.0 | 61 |
| niño 5 · B | MPC (TBR ≤ 4 %), gemelo exacto | 63.3 | 0.5 | 0.0 | 36.2 | 21.2 | 59 |
| HUPA-0027 · A | reglas 500/1800 | 55.9 | 0.0 | 0.0 | 44.1 | 13.3 | 35 |
| HUPA-0027 · A | habitual (titulada) | 76.2 | 0.6 | 0.0 | 23.1 | 5.0 | 39 |
| HUPA-0027 · A | calibrada en el gemelo | 75.9 | 0.5 | 0.0 | 23.6 | 4.3 | 39 |
| HUPA-0027 · A | MPC (TBR ≤ 4 %) | 70.3 | 0.0 | 0.0 | 29.7 | 9.5 | 35 |
| HUPA-0027 · A | MPC (TBR ≤ 4 %), gemelo exacto | 76.9 | 0.0 | 0.0 | 23.1 | 6.5 | 31 |
| HUPA-0027 · B | reglas 500/1800 | 65.4 | 0.0 | 0.0 | 34.6 | 6.1 | 30 |
| HUPA-0027 · B | habitual (titulada) | 80.7 | 2.5 | 0.0 | 16.8 | 1.8 | 32 |
| HUPA-0027 · B | calibrada en el gemelo | 82.1 | 1.9 | 0.0 | 15.9 | 1.4 | 32 |
| HUPA-0027 · B | MPC (TBR ≤ 4 %) | 77.0 | 0.0 | 0.0 | 22.9 | 5.3 | 33 |
| HUPA-0027 · B | MPC (TBR ≤ 4 %), gemelo exacto | 82.5 | 0.2 | 0.0 | 17.3 | 3.8 | 29 |

## 9. Por tipo de sesión (todas las personas juntas)

| Tipo de sesión | Estrategia | TIR [%] | TBR < 70 [%] | TBR < 54 [%] | TAR > 180 [%] |
|---|---|---|---|---|---|
| sin ejercicio | reglas 500/1800 | 63.9 | 1.0 | 0.2 | 35.0 |
| sin ejercicio | habitual (titulada) | 70.7 | 1.6 | 0.2 | 27.7 |
| sin ejercicio | calibrada en el gemelo | 68.5 | 1.6 | 0.1 | 29.9 |
| sin ejercicio | MPC (TBR ≤ 4 %) | 67.0 | 0.9 | 0.0 | 32.1 |
| sin ejercicio | MPC (TBR ≤ 4 %), gemelo exacto | 69.6 | 0.6 | 0.0 | 29.8 |
| aeróbico < 80 % | reglas 500/1800 | 65.5 | 3.3 | 0.6 | 31.2 |
| aeróbico < 80 % | habitual (titulada) | 69.1 | 2.5 | 0.4 | 28.5 |
| aeróbico < 80 % | calibrada en el gemelo | 66.9 | 2.8 | 0.3 | 30.4 |
| aeróbico < 80 % | MPC (TBR ≤ 4 %) | 66.2 | 0.3 | 0.0 | 33.5 |
| aeróbico < 80 % | MPC (TBR ≤ 4 %), gemelo exacto | 68.3 | 0.2 | 0.0 | 31.5 |
| aeróbico ≥ 80 % | reglas 500/1800 | 67.9 | 3.9 | 0.8 | 28.2 |
| aeróbico ≥ 80 % | habitual (titulada) | 71.1 | 5.2 | 1.1 | 23.8 |
| aeróbico ≥ 80 % | calibrada en el gemelo | 69.0 | 6.0 | 1.2 | 25.0 |
| aeróbico ≥ 80 % | MPC (TBR ≤ 4 %) | 67.3 | 0.3 | 0.0 | 32.4 |
| aeróbico ≥ 80 % | MPC (TBR ≤ 4 %), gemelo exacto | 68.1 | 0.3 | 0.0 | 31.6 |
| intervalos | reglas 500/1800 | 66.5 | 2.7 | 0.1 | 30.9 |
| intervalos | habitual (titulada) | 71.1 | 3.3 | 0.1 | 25.6 |
| intervalos | calibrada en el gemelo | 70.7 | 3.3 | 0.2 | 26.0 |
| intervalos | MPC (TBR ≤ 4 %) | 67.7 | 0.8 | 0.0 | 31.6 |
| intervalos | MPC (TBR ≤ 4 %), gemelo exacto | 70.4 | 0.4 | 0.0 | 29.2 |
| fuerza | reglas 500/1800 | 65.1 | 2.4 | 0.0 | 32.5 |
| fuerza | habitual (titulada) | 69.9 | 2.9 | 0.3 | 27.2 |
| fuerza | calibrada en el gemelo | 70.2 | 2.6 | 0.1 | 27.2 |
| fuerza | MPC (TBR ≤ 4 %) | 67.8 | 0.4 | 0.0 | 31.9 |
| fuerza | MPC (TBR ≤ 4 %), gemelo exacto | 69.7 | 0.5 | 0.0 | 29.9 |

## 10. Cómo decide el MPC

| Estrategia | Decisiones/día | Certificadas [%] | Tiempo por decisión: mediana / p95 / máx [s] |
|---|---|---|---|
| MPC (TBR ≤ 2 %) | 52 | 80 | 0.12 / 0.48 / 3.86 |
| MPC (TBR ≤ 4 %) | 52 | 82 | 0.12 / 0.42 / 4.99 |
| MPC (TBR ≤ 8 %) | 53 | 86 | 0.11 / 0.38 / 3.39 |
| MPC (TBR ≤ 12 %) | 54 | 89 | 0.11 / 0.36 / 3.50 |
| MPC (TBR ≤ 16 %) | 55 | 91 | 0.11 / 0.36 / 4.88 |
| MPC (TBR ≤ 4 %), pre-bolo | 52 | 82 | 0.12 / 0.44 / 4.01 |
| MPC (TBR ≤ 4 %), gemelo exacto | 52 | 84 | 0.12 / 0.45 / 5.56 |
