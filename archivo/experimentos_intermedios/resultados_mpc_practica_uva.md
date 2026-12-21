# Validación del MPC «como en la práctica»: personas del modelo UVA/Padova

> Generado por `archivo/scripts/mpc_validacion_practica.py --uva` (27 min). No editar a mano. Todos los datos son simulados; los datos reales aparecen solo como agregados de referencia.

**Protocolo** (decisión M27; detalle en `mpc/practice.py` y en `docs/mpc_explicado.md`, secc. 10):

1. **Personas de otro modelo.** Los 10 adultos del simulador UVA/Padova (versión abierta *simglucose*, `mpc/uva_padova.py`): el gemelo del MPC sigue siendo el modelo de Deichmann, así que el planificador no conoce las ecuaciones de la persona. Sin ejercicio (ese modelo no lo tiene). Su sensibilidad cambia de un día a otro (±12 %) y, con probabilidad 30 % al día, comen una colación de 10–25 g que no anuncian ni cubren con insulina. El CGM es el sensor del mundo de prueba.
2. **Terapia habitual titulada.** Parte de las reglas del 500 y del 1800 con la dosis diaria típica (2 × basal). Cada semana el equipo clínico mira el CGM: si el tiempo bajo 70 pasa de 4 % (o bajo 54 de 1 %) baja la dosis; si no, y el tiempo sobre 180 pasa de 25 %, la sube (×1.3; el paso se achica al cambiar de sentido; a lo más 12 semanas).
3. **Historial.** 28 días con esa terapia. Queda registrado lo que guardaría la plataforma: CGM, bolos, comidas con el error de la foto y la hora aproximada (±10 min), rescates, basal y actividad del reloj; las colaciones no anunciadas, no.
4. **Gemelo ajustado.** p1, p3 y Gb salen solo del historial, con el procedimiento del gemelo de HUPA-0027 (ventanas de 3 días con resorte sobre las comidas; mediana), partiendo de los valores de la población.
5. **Días evaluados.** 10 días nuevos por persona (sin ejercicio), idénticos para todas las estrategias.

**Estrategias.**

- *reglas 500/1800* y *reglas 500/1500*: ICR = 500/TDD y CF = 1800/TDD (o 1500/TDD), con la dosis diaria total del historial; sin reglas de ejercicio. Es la calculadora que muchas personas usan sin titular.
- *habitual (titulada)*: la de la terapia habitual (con reducciones de Riddell). Las variantes «habitual × k» multiplican su dosis por k para trazar su frontera TIR–TBR.
- *calibrada en el gemelo*: ICR y CF elegidos en el gemelo ajustado (máximo TIR con TBR ≤ 4 %), con Riddell.
- *MPC (TBR ≤ x %)*: el MPC con el gemelo ajustado y la restricción en el tiempo esperado bajo 70 (y bajo 54 ≤ x/4 %). x es un límite **nominal**: el gemelo no conoce todo lo que protege a la persona, así que el tiempo bajo 70 que resulta es menor.
- «pre-bolo»: comidas anunciadas 20 min antes de comer.

## 1. ¿Se parecen a sus valores clínicos de referencia?

Historial simulado con la terapia habitual titulada, contra la tabla clínica de cada adulto en simglucose (CR, CF y dosis diaria total, TDI).

| Persona | TIR [%] | TBR < 70 [%] | TAR > 180 [%] | CV [%] | TDD [U/día] | TDI de la tabla | ICR titulado | CR de la tabla | CF titulado | CF de la tabla |
|---|---|---|---|---|---|---|---|---|---|---|
| adulto 1 (UVA/Padova) | 89 | 2.5 | 9 | 27 | 56 | 50 | 8.2 | 10 | 30 | 9 |
| adulto 2 (UVA/Padova) | 94 | 2.3 | 4 | 25 | 60 | 58 | 7.6 | 8 | 27 | 9 |
| adulto 3 (UVA/Padova) | 93 | 2.0 | 5 | 25 | 65 | 56 | 7.3 | 9 | 26 | 18 |
| adulto 4 (UVA/Padova) | 89 | 2.9 | 8 | 28 | 40 | 34 | 11.7 | 16 | 42 | 43 |
| adulto 5 (UVA/Padova) | 73 | 0.0 | 27 | 20 | 55 | 68 | 8.8 | 5 | 32 | 8 |
| adulto 6 (UVA/Padova) | 82 | 3.2 | 14 | 31 | 68 | 61 | 7.8 | 10 | 28 | 18 |
| adulto 7 (UVA/Padova) | 93 | 4.7 | 2 | 26 | 49 | 42 | 12.8 | 22 | 46 | 26 |
| adulto 8 (UVA/Padova) | 94 | 3.2 | 2 | 27 | 50 | 43 | 9.1 | 13 | 33 | 12 |
| adulto 9 (UVA/Padova) | 84 | 1.5 | 14 | 25 | 68 | 67 | 5.4 | 5 | 20 | 8 |
| adulto 10 (UVA/Padova) | 79 | 1.3 | 19 | 27 | 68 | 64 | 4.7 | 5 | 17 | 11 |

## 2. Terapia habitual y calculadoras de cada persona

Semanas de titulación, factor final sobre las reglas iniciales, y el ICR [g/U] / CF [mg/dL/U] de cada calculadora. TDD: dosis diaria total del historial (basal + bolos).

| Persona | Semanas | Factor final | Habitual | Reglas 500/1800 | TDD [U/día] | Calibrada en el gemelo |
|---|---|---|---|---|---|---|
| adulto 1 (UVA/Padova) | 1 | 1.00 | 8.2 / 30 | 8.9 / 32 | 56 | 8.2 / 30 |
| adulto 2 (UVA/Padova) | 1 | 1.00 | 7.6 / 27 | 8.4 / 30 | 60 | 7.6 / 77 |
| adulto 3 (UVA/Padova) | 1 | 1.00 | 7.3 / 26 | 7.7 / 28 | 65 | 7.3 / 18 |
| adulto 4 (UVA/Padova) | 1 | 1.00 | 11.7 / 42 | 12.4 / 44 | 40 | 11.7 / 21 |
| adulto 5 (UVA/Padova) | 1 | 1.00 | 8.8 / 32 | 9.0 / 32 | 55 | 6.2 / 64 |
| adulto 6 (UVA/Padova) | 2 | 0.77 | 7.8 / 28 | 7.4 / 27 | 68 | 8.5 / 44 |
| adulto 7 (UVA/Padova) | 3 | 0.59 | 12.8 / 46 | 10.2 / 37 | 49 | 10.6 / 55 |
| adulto 8 (UVA/Padova) | 1 | 1.00 | 9.1 / 33 | 10.0 / 36 | 50 | 9.1 / 92 |
| adulto 9 (UVA/Padova) | 3 | 1.69 | 5.4 / 20 | 7.4 / 27 | 68 | 6.4 / 16 |
| adulto 10 (UVA/Padova) | 4 | 2.20 | 4.7 / 17 | 7.4 / 27 | 68 | 3.6 / 103 |

## 3. El gemelo ajustado

La persona no es del modelo de Deichmann: no hay p1, p3 ni Gb «verdaderos». Se muestran los ajustados y la glucosa basal del adulto en su modelo como referencia.

| Persona | p1 ajustado | p3 ajustado | Gb ajustado | Glucosa basal UVA/Padova | RMSD del ajuste [mg/dL] |
|---|---|---|---|---|---|
| adulto 1 (UVA/Padova) | 1.4e-36 | 9.92e-06 | 102 | 139 | 16.1 |
| adulto 2 (UVA/Padova) | 1.9e-25 | 8.55e-06 | 75 | 136 | 14.0 |
| adulto 3 (UVA/Padova) | 0.0014 | 1.84e-05 | 154 | 147 | 14.8 |
| adulto 4 (UVA/Padova) | 6.2e-17 | 2.74e-05 | 146 | 151 | 14.0 |
| adulto 5 (UVA/Padova) | 2.4e-16 | 1.09e-05 | 135 | 143 | 15.6 |
| adulto 6 (UVA/Padova) | 1.4e-19 | 4.42e-06 | 70 | 136 | 14.1 |
| adulto 7 (UVA/Padova) | 4.2e-45 | 1.56e-05 | 107 | 135 | 12.2 |
| adulto 8 (UVA/Padova) | 2.9e-41 | 1.58e-05 | 121 | 143 | 15.3 |
| adulto 9 (UVA/Padova) | 1.2e-21 | 7.60e-06 | 101 | 145 | 19.7 |
| adulto 10 (UVA/Padova) | 5.9e-14 | 6.30e-06 | 144 | 153 | 15.5 |

## 4. Resultado por estrategia (promedio de las personas)

| Estrategia | TIR [%] | TBR < 70 [%] (máx. por persona) | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | Insulina rápida [U/día] | Carbohidratos extra [g/día] |
|---|---|---|---|---|---|---|---|
| reglas 500/1800 | 85.3 | 1.51 (7.1) | 0.11 | 13.1 | 0.3 | 25.1 | 42 |
| reglas 500/1500 | 85.9 | 1.74 (8.3) | 0.15 | 12.4 | 0.3 | 25.5 | 44 |
| habitual (titulada) | 89.8 | 1.67 (3.5) | 0.19 | 8.5 | 0.3 | 27.6 | 43 |
| calibrada en el gemelo | 90.2 | 2.16 (7.0) | 0.16 | 7.7 | 0.4 | 29.8 | 53 |
| habitual × 0.7 | 82.1 | 0.08 (0.5) | 0.00 | 17.8 | 0.7 | 20.5 | 15 |
| habitual × 0.85 | 86.7 | 0.66 (1.5) | 0.00 | 12.7 | 0.4 | 24.1 | 29 |
| habitual × 1.15 | 90.0 | 2.69 (6.7) | 0.27 | 7.3 | 0.1 | 31.3 | 61 |
| habitual × 1.3 | 91.2 | 3.51 (8.6) | 0.33 | 5.3 | 0.1 | 35.2 | 79 |
| reglas 500/1800, pre-bolo | 88.0 | 1.28 (5.2) | 0.06 | 10.7 | 0.4 | 25.5 | 36 |
| habitual (titulada), pre-bolo | 92.8 | 1.09 (2.4) | 0.09 | 6.1 | 0.2 | 28.0 | 37 |
| MPC (TBR ≤ 2 %) | 90.5 | 0.28 (0.9) | 0.00 | 9.3 | 0.7 | 37.9 | 137 |
| MPC (TBR ≤ 4 %) | 93.6 | 0.72 (2.9) | 0.07 | 5.7 | 0.3 | 42.2 | 154 |
| MPC (TBR ≤ 8 %) | 94.4 | 1.55 (6.0) | 0.17 | 4.0 | 0.1 | 47.7 | 181 |
| MPC (TBR ≤ 12 %) | 94.2 | 1.78 (8.7) | 0.24 | 4.0 | 0.2 | 50.7 | 204 |
| MPC (TBR ≤ 16 %) | 93.6 | 2.15 (10.5) | 0.34 | 4.2 | 0.3 | 51.6 | 210 |
| MPC (TBR ≤ 4 %), pre-bolo | 96.2 | 0.80 (2.4) | 0.00 | 3.0 | 0.0 | 43.8 | 153 |

## 5. El MPC contra cada calculadora (diferencias pareadas)

Diferencia por persona (MPC − calculadora) con los mismos días; media e IC 95 % por bootstrap sobre las 10 personas. «Gana» = más TIR y no más tiempo bajo 70.

| MPC | contra | Δ TIR [puntos] | Δ TBR < 70 [puntos] | Δ TAR > 180 [puntos] | Personas en que gana |
|---|---|---|---|---|---|
| MPC (TBR ≤ 4 %) | reglas 500/1800 | +8.3 (+2.5 a +14.6) | -0.8 (-1.8 a -0.1) | -7.5 (-14.3 a -1.3) | 6 de 10 |
| MPC (TBR ≤ 4 %) | reglas 500/1500 | +7.7 (+2.5 a +13.4) | -1.0 (-2.3 a -0.2) | -6.7 (-12.8 a -1.1) | 6 de 10 |
| MPC (TBR ≤ 4 %) | habitual (titulada) | +3.8 (+0.8 a +8.2) | -0.9 (-1.6 a -0.4) | -2.8 (-7.6 a +0.6) | 7 de 10 |
| MPC (TBR ≤ 4 %) | calibrada en el gemelo | +3.4 (+1.6 a +5.2) | -1.4 (-2.5 a -0.5) | -2.0 (-4.3 a +0.3) | 6 de 10 |
| MPC (TBR ≤ 4 %), pre-bolo | reglas 500/1800, pre-bolo | +8.2 (+2.5 a +14.6) | -0.5 (-1.1 a +0.1) | -7.7 (-14.4 a -1.7) | 6 de 10 |
| MPC (TBR ≤ 4 %), pre-bolo | habitual (titulada), pre-bolo | +3.4 (+0.1 a +7.9) | -0.3 (-1.0 a +0.4) | -3.2 (-7.7 a +0.3) | 4 de 10 |
| MPC (TBR ≤ 8 %) | reglas 500/1800 | +9.1 (+3.1 a +15.9) | +0.0 (-1.1 a +1.0) | -9.1 (-16.0 a -2.8) | 3 de 10 |
| MPC (TBR ≤ 8 %) | habitual (titulada) | +4.6 (+1.5 a +8.8) | -0.1 (-0.9 a +0.8) | -4.5 (-9.0 a -1.1) | 6 de 10 |
| MPC (TBR ≤ 12 %) | habitual (titulada) | +4.4 (+1.5 a +8.6) | +0.1 (-0.9 a +1.6) | -4.5 (-9.1 a -1.2) | 6 de 10 |

## 6. Criterio de éxito del Informe (5.4), por persona

Metas clínicas (TBR < 70 ≤ 4 %, < 54 ≤ 1 %, TAR > 180 ≤ 25 %) y, frente a cada calculadora, más TIR sin más tiempo bajo 70.

| Persona | Metas: reglas | Metas: habitual | Metas: MPC | MPC cumple vs reglas | MPC cumple vs habitual | MPC cumple vs calibrada en el gemelo |
|---|---|---|---|---|---|---|
| adulto 1 (UVA/Padova) | sí | sí | sí | no | no | no |
| adulto 2 (UVA/Padova) | sí | sí | sí | no | no | no |
| adulto 3 (UVA/Padova) | sí | sí | sí | sí | sí | sí |
| adulto 4 (UVA/Padova) | sí | sí | sí | sí | sí | sí |
| adulto 5 (UVA/Padova) | no | no | sí | no | no | no |
| adulto 6 (UVA/Padova) | sí | sí | sí | sí | sí | no |
| adulto 7 (UVA/Padova) | no | sí | sí | sí | sí | sí |
| adulto 8 (UVA/Padova) | sí | sí | sí | sí | sí | sí |
| adulto 9 (UVA/Padova) | no | sí | sí | sí | sí | sí |
| adulto 10 (UVA/Padova) | no | sí | sí | no | sí | sí |

Metas clínicas: reglas 6 de 10; habitual 9; MPC 10. Criterio completo del MPC: contra las reglas 6 de 10; contra la habitual 7; contra la calibrada en el gemelo 6.

## 7. Frontera TIR–TBR (promedio de las personas)

¿Cuánto TIR da cada estrategia para un mismo tiempo bajo 70? La calculadora habitual se escala (×k en la dosis) y el MPC cambia su límite de TBR.

| Curva | Punto | TBR < 70 [%] | TIR [%] | TIR de la otra curva al mismo TBR [%] |
|---|---|---|---|---|
| calculadora habitual | ×0.7 | 0.08 | 82.1 | fuera de rango |
| calculadora habitual | ×0.85 | 0.66 | 86.7 | 93.2 |
| calculadora habitual | ×1 | 1.67 | 89.8 | 94.3 |
| calculadora habitual | ×1.15 | 2.69 | 90.0 | fuera de rango |
| calculadora habitual | ×1.3 | 3.51 | 91.2 | fuera de rango |
| MPC | TBR ≤ 2 % | 0.28 | 90.5 | 83.7 |
| MPC | TBR ≤ 4 % | 0.72 | 93.6 | 86.8 |
| MPC | TBR ≤ 8 % | 1.55 | 94.4 | 89.4 |
| MPC | TBR ≤ 12 % | 1.78 | 94.2 | 89.8 |
| MPC | TBR ≤ 16 % | 2.15 | 93.6 | 89.9 |
| punto suelto | reglas 500/1800 | 1.51 | 85.3 | — |
| punto suelto | reglas 500/1500 | 1.74 | 85.9 | — |
| punto suelto | calibrada en el gemelo | 2.16 | 90.2 | — |
| punto suelto | reglas 500/1800, pre-bolo | 1.28 | 88.0 | — |
| punto suelto | habitual (titulada), pre-bolo | 1.09 | 92.8 | — |
| punto suelto | MPC (TBR ≤ 4 %), pre-bolo | 0.80 | 96.2 | — |

**¿Qué MPC le gana a cada calculadora?** Personas en que el MPC da más TIR sin más tiempo bajo 70, y la diferencia media de TIR y de tiempo bajo 70 (MPC − calculadora), con el mismo límite para todas las personas.

| MPC | reglas 500/1800 | reglas 500/1500 | habitual (titulada) | calibrada en el gemelo |
|---|---|---|---|---|
| MPC (TBR ≤ 2 %) | 5 de 10 (+5.1; -1.2) | 5 de 10 (+4.6; -1.5) | 5 de 10 (+0.7; -1.4) | 5 de 10 (+0.3; -1.9) |
| MPC (TBR ≤ 4 %) | 6 de 10 (+8.3; -0.8) | 6 de 10 (+7.7; -1.0) | 7 de 10 (+3.8; -0.9) | 6 de 10 (+3.4; -1.4) |
| MPC (TBR ≤ 8 %) | 3 de 10 (+9.1; +0.0) | 3 de 10 (+8.5; -0.2) | 6 de 10 (+4.6; -0.1) | 7 de 10 (+4.3; -0.6) |
| MPC (TBR ≤ 12 %) | 4 de 10 (+8.9; +0.3) | 4 de 10 (+8.3; +0.0) | 6 de 10 (+4.4; +0.1) | 7 de 10 (+4.1; -0.4) |
| MPC (TBR ≤ 16 %) | 4 de 10 (+8.3; +0.6) | 4 de 10 (+7.7; +0.4) | 6 de 10 (+3.8; +0.5) | 7 de 10 (+3.4; -0.0) |

![Frontera](figuras/practica_uva_frontera.png)

![Por persona](figuras/practica_uva_personas.png)

## 8. Por persona (estrategias principales)

| Persona | Estrategia | TIR [%] | TBR < 70 [%] | TBR < 54 [%] | TAR > 180 [%] | TAR > 250 [%] | CV [%] |
|---|---|---|---|---|---|---|---|
| adulto 1 (UVA/Padova) | reglas 500/1800 | 92.5 | 1.9 | 0.0 | 5.6 | 0.0 | 24 |
| adulto 1 (UVA/Padova) | habitual (titulada) | 91.8 | 3.5 | 0.4 | 4.8 | 0.0 | 24 |
| adulto 1 (UVA/Padova) | calibrada en el gemelo | 91.8 | 3.5 | 0.4 | 4.8 | 0.0 | 25 |
| adulto 1 (UVA/Padova) | MPC (TBR ≤ 4 %) | 90.3 | 0.4 | 0.0 | 9.3 | 0.3 | 24 |
| adulto 2 (UVA/Padova) | reglas 500/1800 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 16 |
| adulto 2 (UVA/Padova) | habitual (titulada) | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 16 |
| adulto 2 (UVA/Padova) | calibrada en el gemelo | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 17 |
| adulto 2 (UVA/Padova) | MPC (TBR ≤ 4 %) | 99.6 | 0.0 | 0.0 | 0.4 | 0.0 | 15 |
| adulto 3 (UVA/Padova) | reglas 500/1800 | 93.9 | 1.7 | 0.2 | 4.4 | 0.0 | 21 |
| adulto 3 (UVA/Padova) | habitual (titulada) | 94.0 | 1.9 | 0.5 | 4.1 | 0.0 | 21 |
| adulto 3 (UVA/Padova) | calibrada en el gemelo | 93.8 | 2.1 | 0.6 | 4.1 | 0.0 | 22 |
| adulto 3 (UVA/Padova) | MPC (TBR ≤ 4 %) | 96.2 | 1.0 | 0.0 | 2.8 | 0.0 | 20 |
| adulto 4 (UVA/Padova) | reglas 500/1800 | 86.5 | 0.9 | 0.4 | 12.6 | 0.6 | 27 |
| adulto 4 (UVA/Padova) | habitual (titulada) | 86.8 | 0.9 | 0.4 | 12.2 | 0.4 | 27 |
| adulto 4 (UVA/Padova) | calibrada en el gemelo | 85.0 | 2.0 | 0.6 | 13.1 | 1.2 | 32 |
| adulto 4 (UVA/Padova) | MPC (TBR ≤ 4 %) | 90.0 | 0.0 | 0.0 | 10.0 | 0.7 | 26 |
| adulto 5 (UVA/Padova) | reglas 500/1800 | 71.9 | 0.0 | 0.0 | 28.1 | 0.0 | 16 |
| adulto 5 (UVA/Padova) | habitual (titulada) | 74.1 | 0.0 | 0.0 | 25.9 | 0.0 | 16 |
| adulto 5 (UVA/Padova) | calibrada en el gemelo | 88.3 | 0.0 | 0.0 | 11.7 | 0.0 | 18 |
| adulto 5 (UVA/Padova) | MPC (TBR ≤ 4 %) | 95.7 | 0.2 | 0.0 | 4.0 | 0.0 | 20 |
| adulto 6 (UVA/Padova) | reglas 500/1800 | 86.0 | 3.0 | 0.6 | 11.0 | 0.0 | 29 |
| adulto 6 (UVA/Padova) | habitual (titulada) | 85.8 | 3.1 | 0.0 | 11.2 | 1.4 | 32 |
| adulto 6 (UVA/Padova) | calibrada en el gemelo | 85.1 | 2.1 | 0.0 | 12.8 | 2.2 | 31 |
| adulto 6 (UVA/Padova) | MPC (TBR ≤ 4 %) | 91.8 | 2.9 | 0.7 | 5.3 | 0.0 | 24 |
| adulto 7 (UVA/Padova) | reglas 500/1800 | 91.7 | 7.1 | 0.0 | 1.2 | 0.0 | 25 |
| adulto 7 (UVA/Padova) | habitual (titulada) | 94.9 | 3.4 | 0.0 | 1.7 | 0.0 | 25 |
| adulto 7 (UVA/Padova) | calibrada en el gemelo | 91.8 | 7.0 | 0.0 | 1.2 | 0.0 | 25 |
| adulto 7 (UVA/Padova) | MPC (TBR ≤ 4 %) | 96.3 | 2.2 | 0.0 | 1.5 | 0.0 | 23 |
| adulto 8 (UVA/Padova) | reglas 500/1800 | 99.5 | 0.5 | 0.0 | 0.0 | 0.0 | 20 |
| adulto 8 (UVA/Padova) | habitual (titulada) | 98.5 | 1.5 | 0.0 | 0.0 | 0.0 | 21 |
| adulto 8 (UVA/Padova) | calibrada en el gemelo | 98.4 | 1.6 | 0.0 | 0.0 | 0.0 | 22 |
| adulto 8 (UVA/Padova) | MPC (TBR ≤ 4 %) | 99.6 | 0.1 | 0.0 | 0.3 | 0.0 | 17 |
| adulto 9 (UVA/Padova) | reglas 500/1800 | 62.5 | 0.0 | 0.0 | 37.5 | 1.5 | 21 |
| adulto 9 (UVA/Padova) | habitual (titulada) | 84.0 | 2.0 | 0.6 | 14.0 | 0.7 | 23 |
| adulto 9 (UVA/Padova) | calibrada en el gemelo | 77.4 | 1.6 | 0.0 | 21.0 | 1.0 | 22 |
| adulto 9 (UVA/Padova) | MPC (TBR ≤ 4 %) | 84.0 | 0.0 | 0.0 | 16.0 | 1.4 | 21 |
| adulto 10 (UVA/Padova) | reglas 500/1800 | 68.9 | 0.0 | 0.0 | 31.1 | 0.7 | 21 |
| adulto 10 (UVA/Padova) | habitual (titulada) | 88.1 | 0.5 | 0.0 | 11.4 | 0.0 | 24 |
| adulto 10 (UVA/Padova) | calibrada en el gemelo | 90.1 | 1.7 | 0.0 | 8.1 | 0.0 | 26 |
| adulto 10 (UVA/Padova) | MPC (TBR ≤ 4 %) | 92.4 | 0.3 | 0.0 | 7.2 | 0.4 | 23 |

## 9. Por tipo de sesión (todas las personas juntas)

| Tipo de sesión | Estrategia | TIR [%] | TBR < 70 [%] | TBR < 54 [%] | TAR > 180 [%] |
|---|---|---|---|---|---|
| sin ejercicio | reglas 500/1800 | 85.3 | 1.5 | 0.1 | 13.1 |
| sin ejercicio | habitual (titulada) | 89.8 | 1.7 | 0.2 | 8.5 |
| sin ejercicio | calibrada en el gemelo | 90.2 | 2.2 | 0.2 | 7.7 |
| sin ejercicio | MPC (TBR ≤ 4 %) | 93.6 | 0.7 | 0.1 | 5.7 |

## 10. Cómo decide el MPC

| Estrategia | Decisiones/día | Certificadas [%] | Tiempo por decisión: mediana / p95 / máx [s] |
|---|---|---|---|
| MPC (TBR ≤ 2 %) | 51 | 86 | 0.11 / 0.27 / 2.01 |
| MPC (TBR ≤ 4 %) | 52 | 90 | 0.10 / 0.25 / 2.26 |
| MPC (TBR ≤ 8 %) | 53 | 95 | 0.09 / 0.23 / 2.47 |
| MPC (TBR ≤ 12 %) | 54 | 97 | 0.09 / 0.23 / 2.30 |
| MPC (TBR ≤ 16 %) | 55 | 98 | 0.09 / 0.23 / 2.47 |
| MPC (TBR ≤ 4 %), pre-bolo | 52 | 91 | 0.11 / 0.25 / 2.51 |
