# El gemelo de Deichmann frente a personas UVA/Padova

> Generado por `scripts/control_mpc/uva_gemelo.py` (10 min en esta corrida). No editar a mano. Todos los datos son simulados.

Personas: 15 pacientes del simulador UVA/Padova 2008 (versión abierta *simglucose*): 5 niños, 5 adolescentes, 5 adultos. Sin ejercicio (ese modelo no lo tiene). Protocolo de la validación «como en la práctica» (M27–M28): terapia titulada, historial de 28 días y gemelo ajustado solo con ese historial.

## 1. El gemelo ajustado

p1: efectividad de la glucosa (cuánto baja la glucosa sola, sin insulina extra); p3: sensibilidad a la insulina; Gb: glucosa basal. RMSD del ajuste: error típico [mg/dL] del modelo contra el CGM del historial.

| Persona | Peso [kg] | TIR del historial [%] | p1 libre | p3 libre | Gb libre | RMSD libre | p3 con p1 fijo | Gb con p1 fijo | RMSD con p1 fijo |
|---|---|---|---|---|---|---|---|---|---|
| niño 1 (UVA/Padova) | 35 | 79 | 1.1e-02 | 4.44e-05 | 144 | 15.8 | 4.68e-05 | 146 | 16.1 |
| niño 2 (UVA/Padova) | 29 | 79 | 1.9e-35 | 6.50e-06 | 75 | 15.6 | 3.99e-06 | 97 | 16.8 |
| niño 3 (UVA/Padova) | 41 | 72 | 1.2e-34 | 3.98e-05 | 124 | 22.6 | 3.56e-05 | 121 | 23.7 |
| niño 4 (UVA/Padova) | 36 | 77 | 1.1e-17 | 3.13e-05 | 122 | 14.4 | 2.74e-05 | 116 | 15.2 |
| niño 5 (UVA/Padova) | 38 | 83 | 2.2e-03 | 4.08e-06 | 50 | 18.6 | 2.02e-06 | 90 | 19.0 |
| adolescente 1 (UVA/Padova) | 69 | 96 | 7.2e-22 | 8.58e-06 | 118 | 13.1 | 6.45e-06 | 122 | 14.0 |
| adolescente 2 (UVA/Padova) | 51 | 58 | 3.3e-29 | 4.82e-06 | 98 | 24.0 | 3.75e-06 | 107 | 24.8 |
| adolescente 3 (UVA/Padova) | 45 | 79 | 1.4e-27 | 1.57e-05 | 129 | 15.2 | 1.63e-05 | 120 | 15.7 |
| adolescente 4 (UVA/Padova) | 50 | 75 | 2.9e-22 | 7.56e-06 | 100 | 14.8 | 4.07e-06 | 105 | 16.2 |
| adolescente 5 (UVA/Padova) | 47 | 67 | 7.8e-16 | 7.51e-06 | 110 | 14.0 | 5.35e-06 | 100 | 15.2 |
| adulto 1 (UVA/Padova) | 102 | 89 | 1.4e-36 | 9.92e-06 | 102 | 16.1 | 1.07e-05 | 110 | 17.4 |
| adulto 2 (UVA/Padova) | 111 | 94 | 1.9e-25 | 8.55e-06 | 75 | 14.0 | 4.31e-06 | 94 | 14.9 |
| adulto 3 (UVA/Padova) | 82 | 93 | 1.4e-03 | 1.84e-05 | 154 | 14.8 | 1.81e-05 | 148 | 15.0 |
| adulto 4 (UVA/Padova) | 63 | 89 | 6.2e-17 | 2.74e-05 | 146 | 14.0 | 2.65e-05 | 135 | 14.2 |
| adulto 5 (UVA/Padova) | 94 | 73 | 2.4e-16 | 1.09e-05 | 135 | 15.6 | 8.92e-06 | 141 | 15.9 |

p1 < 10⁻⁴ (prácticamente 0) en 12 de 15 personas. El valor de la población es 1.26e-02.

## 2. ¿Cuánto se equivoca al predecir? (RMSD [mg/dL], promedio de las personas)

7 días nuevos por persona con la terapia habitual; un pronóstico cada 30 min. «Modelo solo»: el gemelo parte de la lectura de CGM y simula con lo registrado. «Con el filtro del MPC»: el filtro de Kalman corrige el estado (y la perturbación) con cada lectura, como lo usa el MPC.

**Niños**

| Pronóstico | 30 min | 60 min | 120 min | 240 min |
|---|---|---|---|---|
| Persistencia («seguirá igual») | 32.5 | 51.2 | 68.7 | 77.4 |
| Deichmann original, población (sin ajustar) — modelo solo | 45.8 | 63.6 | 70.8 | 69.5 |
| Deichmann original, ajustado (gemelo del MPC) — modelo solo | 28.5 | 39.1 | 46.1 | 48.5 |
| Ajustado con p1 fijo (población) — modelo solo | 29.4 | 40.5 | 48.0 | 50.5 |
| Deichmann original, población (sin ajustar) — con el filtro del MPC | 45.4 | 61.4 | 73.2 | 71.4 |
| Deichmann original, ajustado (gemelo del MPC) — con el filtro del MPC | 29.6 | 40.7 | 49.2 | 50.5 |
| Ajustado con p1 fijo (población) — con el filtro del MPC | 29.7 | 40.3 | 49.2 | 51.9 |
| Deichmann modificado: ajustado + glucagón — con el filtro del MPC | 29.5 | 40.6 | 49.1 | 50.5 |

**Adolescentes**

| Pronóstico | 30 min | 60 min | 120 min | 240 min |
|---|---|---|---|---|
| Persistencia («seguirá igual») | 28.6 | 45.4 | 66.1 | 80.1 |
| Deichmann original, población (sin ajustar) — modelo solo | 46.9 | 61.7 | 67.5 | 68.9 |
| Deichmann original, ajustado (gemelo del MPC) — modelo solo | 21.2 | 28.8 | 34.9 | 36.9 |
| Ajustado con p1 fijo (población) — modelo solo | 22.0 | 30.4 | 37.2 | 39.5 |
| Deichmann original, población (sin ajustar) — con el filtro del MPC | 30.2 | 43.6 | 56.0 | 58.1 |
| Deichmann original, ajustado (gemelo del MPC) — con el filtro del MPC | 23.4 | 31.4 | 38.0 | 40.6 |
| Ajustado con p1 fijo (población) — con el filtro del MPC | 22.8 | 29.9 | 36.1 | 39.1 |
| Deichmann modificado: ajustado + glucagón — con el filtro del MPC | 23.3 | 31.2 | 37.9 | 40.4 |

**Adultos**

| Pronóstico | 30 min | 60 min | 120 min | 240 min |
|---|---|---|---|---|
| Persistencia («seguirá igual») | 23.1 | 33.5 | 43.5 | 48.8 |
| Deichmann original, población (sin ajustar) — modelo solo | 30.5 | 42.0 | 48.3 | 50.6 |
| Deichmann original, ajustado (gemelo del MPC) — modelo solo | 21.5 | 28.6 | 33.7 | 36.3 |
| Ajustado con p1 fijo (población) — modelo solo | 21.6 | 28.9 | 34.3 | 36.8 |
| Deichmann original, población (sin ajustar) — con el filtro del MPC | 23.8 | 32.4 | 42.1 | 48.7 |
| Deichmann original, ajustado (gemelo del MPC) — con el filtro del MPC | 22.0 | 28.2 | 33.0 | 35.3 |
| Ajustado con p1 fijo (población) — con el filtro del MPC | 21.3 | 26.9 | 31.7 | 34.7 |
| Deichmann modificado: ajustado + glucagón — con el filtro del MPC | 21.9 | 28.2 | 32.9 | 35.1 |

**Todas las personas**

| Pronóstico | 30 min | 60 min | 120 min | 240 min |
|---|---|---|---|---|
| Persistencia («seguirá igual») | 28.1 | 43.4 | 59.4 | 68.8 |
| Deichmann original, población (sin ajustar) — modelo solo | 41.0 | 55.7 | 62.2 | 63.0 |
| Deichmann original, ajustado (gemelo del MPC) — modelo solo | 23.7 | 32.2 | 38.2 | 40.6 |
| Ajustado con p1 fijo (población) — modelo solo | 24.4 | 33.3 | 39.9 | 42.3 |
| Deichmann original, población (sin ajustar) — con el filtro del MPC | 33.1 | 45.8 | 57.1 | 59.4 |
| Deichmann original, ajustado (gemelo del MPC) — con el filtro del MPC | 25.0 | 33.4 | 40.1 | 42.2 |
| Ajustado con p1 fijo (población) — con el filtro del MPC | 24.6 | 32.4 | 39.0 | 41.9 |
| Deichmann modificado: ajustado + glucagón — con el filtro del MPC | 24.9 | 33.3 | 40.0 | 42.0 |

## 3. Respuesta a una comida y a un bolo (mediana de las personas)

Desde el equilibrio con la basal: una comida de 50 g sin bolo, o un bolo de 0,05 U/kg en ayunas. Cambio máximo de la glucosa [mg/dL] y minuto en que ocurre.

| Versión | Comida: subida máx. | min | Bolo: bajada máx. | min |
|---|---|---|---|---|
| Persona UVA/Padova | +142 | 229 | -69 | 214 |
| Deichmann original, población (sin ajustar) | +123 | 81 | -41 | 175 |
| Deichmann original, ajustado (gemelo del MPC) | +143 | 153 | -40 | 256 |
| Ajustado con p1 fijo (población) | +107 | 120 | -26 | 207 |
| Deichmann modificado: ajustado + glucagón | +144 | 153 | -39 | 197 |

![Respuestas](figuras/uva_respuestas.png)

## 4. Lazo cerrado: el ajuste actual del MPC con personas UVA/Padova

15 personas, 150 días en total (los mismos para todas las estrategias). «Rescates»: carbohidratos de una alarma de glucosa baja. «Ingestas extra»: colaciones, pre-ejercicio y rescates.

| Estrategia | TIR [%] | Bajo 70 [%] (peor persona) | Bajo 54 [%] | Sobre 180 [%] | Sobre 250 [%] | Insulina [U/día] | Rescates/día (p90) | Ingestas extra/día | Inyecciones/día (máx.) |
|---|---|---|---|---|---|---|---|---|---|
| reglas 500/1800 | 79.6 | 1.48 (4.5) | 0.12 | 18.9 | 3.6 | 17.6 | 2.2 (6) | 2.5 | 3.8 (6) |
| reglas 500/1500 | 79.4 | 1.69 (4.3) | 0.20 | 18.9 | 3.9 | 18.1 | 2.5 (6) | 2.7 | 3.8 (7) |
| habitual (titulada) | 80.8 | 1.87 (5.9) | 0.30 | 17.4 | 2.8 | 19.7 | 2.6 (6) | 2.8 | 3.6 (7) |
| calibrada en el gemelo | 80.6 | 4.31 (8.9) | 0.88 | 15.1 | 3.5 | 24.4 | 4.9 (11) | 5.3 | 3.5 (6) |
| calibrada + stock + regla | 81.3 | 4.53 (10.1) | 0.86 | 14.2 | 3.3 | 24.8 | 5.1 (11) | 5.2 | 3.4 (6) |
| MPC (TBR ≤ 4 %) | 86.2 | 0.92 (3.2) | 0.07 | 12.9 | 3.0 | 30.3 | 2.6 (5) | 10.0 | 5.8 (11) |
| MPC ajuste actual | 84.9 | 3.91 (6.7) | 0.61 | 11.2 | 2.6 | 32.2 | 4.1 (6) | 6.8 | 5.4 (8) |
| MPC (TBR ≤ 4 %) + stock | 86.7 | 1.83 (3.9) | 0.31 | 11.5 | 2.5 | 28.2 | 4.1 (7) | 6.9 | 5.3 (8) |
| MPC (TBR ≤ 4 %) + stock + rescates ≤ 3 | 86.6 | 1.65 (3.9) | 0.22 | 11.8 | 2.6 | 27.7 | 3.9 (7) | 6.7 | 5.3 (8) |
| calc inteligente (3 lecturas) | 75.9 | 1.39 (10.1) | 0.16 | 22.7 | 5.3 | 15.4 | 1.0 (3) | 1.2 | 3.6 (6) |
| MPC R1 realista (3 lecturas) | 81.0 | 3.65 (7.1) | 0.63 | 15.4 | 4.5 | 27.9 | 2.2 (4) | 5.2 | 5.2 (6) |
| MPC conservadora realista (3 lecturas) | 84.1 | 2.37 (6.6) | 0.34 | 13.5 | 3.3 | 23.9 | 1.5 (3) | 4.5 | 5.1 (6) |
| MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 2 | 84.8 | 2.56 (5.8) | 0.34 | 12.7 | 2.9 | 24.1 | 1.8 (4) | 3.8 | 5.0 (6) |
| MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 3 | 84.1 | 2.40 (6.6) | 0.34 | 13.5 | 3.3 | 23.9 | 1.5 (3) | 4.5 | 5.1 (6) |
| MPC realista · sin presupuesto TBR · rescates ≤ 2 · colaciones ≤ 3 | 84.1 | 2.37 (6.6) | 0.34 | 13.5 | 3.3 | 23.9 | 1.5 (3) | 4.5 | 5.1 (6) |

**MPC ajuste actual contra cada estrategia** (diferencia por persona, mismos días; media e IC 95 % por bootstrap sobre las personas):

| Contra | Δ TIR [puntos] | Δ bajo 70 [puntos] | Δ rescates/día | Personas con más TIR |
|---|---|---|---|---|
| reglas 500/1800 | +5.3 (+2.2 a +8.9) | +2.4 (+1.6 a +3.3) | +1.9 (+1.1 a +2.6) | 10 de 15 |
| reglas 500/1500 | +5.5 (+2.4 a +9.0) | +2.2 (+1.4 a +3.0) | +1.6 (+0.9 a +2.4) | 11 de 15 |
| habitual (titulada) | +4.1 (+1.0 a +7.7) | +2.0 (+1.1 a +3.0) | +1.5 (+0.8 a +2.3) | 11 de 15 |
| calibrada en el gemelo | +4.3 (+0.8 a +8.8) | -0.4 (-1.6 a +0.9) | -0.8 (-2.1 a +0.4) | 10 de 15 |
| calibrada + stock + regla | +3.7 (+0.1 a +8.4) | -0.6 (-2.1 a +0.8) | -1.0 (-2.3 a +0.3) | 10 de 15 |
| MPC (TBR ≤ 4 %) | -1.3 (-3.1 a +0.5) | +3.0 (+2.2 a +3.8) | +1.5 (+0.9 a +2.0) | 4 de 15 |
| MPC (TBR ≤ 4 %) + stock | -1.8 (-3.1 a -0.4) | +2.1 (+1.5 a +2.7) | +0.0 (-0.5 a +0.5) | 4 de 15 |
| MPC (TBR ≤ 4 %) + stock + rescates ≤ 3 | -1.6 (-3.0 a -0.3) | +2.3 (+1.7 a +2.9) | +0.2 (-0.2 a +0.6) | 4 de 15 |
| calc inteligente (3 lecturas) | +9.0 (+3.9 a +15.0) | +2.5 (+1.4 a +3.4) | +3.1 (+2.4 a +3.6) | 12 de 15 |
| MPC R1 realista (3 lecturas) | +4.0 (+2.1 a +6.0) | +0.3 (-0.5 a +1.0) | +1.8 (+1.5 a +2.2) | 12 de 15 |
| MPC conservadora realista (3 lecturas) | +0.8 (-0.9 a +2.6) | +1.5 (+0.7 a +2.4) | +2.6 (+2.2 a +3.0) | 8 de 15 |

**MPC (TBR ≤ 4 %) + stock + rescates ≤ 3 contra cada estrategia** (diferencia por persona, mismos días; media e IC 95 % por bootstrap sobre las personas):

| Contra | Δ TIR [puntos] | Δ bajo 70 [puntos] | Δ rescates/día | Personas con más TIR |
|---|---|---|---|---|
| reglas 500/1800 | +7.0 (+3.7 a +10.4) | +0.2 (-0.4 a +0.8) | +1.7 (+0.7 a +2.6) | 13 de 15 |
| reglas 500/1500 | +7.2 (+4.0 a +10.5) | -0.0 (-0.6 a +0.5) | +1.4 (+0.5 a +2.4) | 13 de 15 |
| habitual (titulada) | +5.8 (+2.4 a +9.5) | -0.2 (-1.1 a +0.6) | +1.3 (+0.4 a +2.3) | 12 de 15 |
| calibrada en el gemelo | +5.9 (+2.9 a +9.8) | -2.7 (-4.1 a -1.2) | -1.0 (-2.4 a +0.2) | 13 de 15 |
| calibrada + stock + regla | +5.3 (+2.3 a +9.4) | -2.9 (-4.5 a -1.3) | -1.2 (-2.6 a +0.2) | 11 de 15 |
| MPC (TBR ≤ 4 %) | +0.3 (-0.7 a +1.5) | +0.7 (+0.3 a +1.2) | +1.3 (+0.9 a +1.6) | 7 de 15 |
| MPC ajuste actual | +1.6 (+0.3 a +3.0) | -2.3 (-2.9 a -1.7) | -0.2 (-0.6 a +0.2) | 11 de 15 |
| MPC (TBR ≤ 4 %) + stock | -0.1 (-0.4 a +0.1) | -0.2 (-0.3 a -0.0) | -0.2 (-0.4 a -0.0) | 7 de 15 |
| calc inteligente (3 lecturas) | +10.6 (+6.4 a +15.8) | +0.3 (-1.3 a +1.3) | +2.8 (+2.0 a +3.6) | 14 de 15 |
| MPC R1 realista (3 lecturas) | +5.6 (+3.3 a +8.0) | -2.0 (-2.8 a -1.2) | +1.6 (+1.1 a +2.2) | 14 de 15 |
| MPC conservadora realista (3 lecturas) | +2.4 (+0.9 a +3.9) | -0.7 (-1.4 a -0.1) | +2.4 (+1.8 a +2.9) | 10 de 15 |

**MPC R1 realista (3 lecturas) contra cada estrategia** (diferencia por persona, mismos días; media e IC 95 % por bootstrap sobre las personas):

| Contra | Δ TIR [puntos] | Δ bajo 70 [puntos] | Δ rescates/día | Personas con más TIR |
|---|---|---|---|---|
| reglas 500/1800 | +1.4 (-1.8 a +5.4) | +2.2 (+1.4 a +3.0) | +0.0 (-0.5 a +0.6) | 7 de 15 |
| reglas 500/1500 | +1.6 (-1.6 a +5.3) | +2.0 (+1.2 a +2.7) | -0.2 (-0.7 a +0.3) | 8 de 15 |
| habitual (titulada) | +0.2 (-2.9 a +4.0) | +1.8 (+0.6 a +2.8) | -0.3 (-1.0 a +0.4) | 7 de 15 |
| calibrada en el gemelo | +0.3 (-3.2 a +4.5) | -0.7 (-1.9 a +0.7) | -2.7 (-4.0 a -1.4) | 5 de 15 |
| calibrada + stock + regla | -0.3 (-3.9 a +4.1) | -0.9 (-2.3 a +0.6) | -2.8 (-4.3 a -1.5) | 5 de 15 |
| MPC (TBR ≤ 4 %) | -5.3 (-7.8 a -2.9) | +2.7 (+1.9 a +3.6) | -0.3 (-1.1 a +0.2) | 1 de 15 |
| MPC ajuste actual | -4.0 (-6.0 a -2.1) | -0.3 (-1.0 a +0.5) | -1.8 (-2.2 a -1.5) | 3 de 15 |
| MPC (TBR ≤ 4 %) + stock | -5.7 (-8.2 a -3.4) | +1.8 (+1.0 a +2.6) | -1.8 (-2.6 a -1.2) | 1 de 15 |
| MPC (TBR ≤ 4 %) + stock + rescates ≤ 3 | -5.6 (-8.0 a -3.3) | +2.0 (+1.2 a +2.8) | -1.6 (-2.2 a -1.1) | 1 de 15 |
| calc inteligente (3 lecturas) | +5.0 (-0.2 a +10.8) | +2.3 (+0.9 a +3.4) | +1.2 (+0.6 a +1.7) | 10 de 15 |
| MPC conservadora realista (3 lecturas) | -3.2 (-5.0 a -1.3) | +1.3 (+0.6 a +2.0) | +0.7 (+0.5 a +0.9) | 2 de 15 |

**MPC conservadora realista (3 lecturas) contra cada estrategia** (diferencia por persona, mismos días; media e IC 95 % por bootstrap sobre las personas):

| Contra | Δ TIR [puntos] | Δ bajo 70 [puntos] | Δ rescates/día | Personas con más TIR |
|---|---|---|---|---|
| reglas 500/1800 | +4.6 (+2.0 a +7.6) | +0.9 (+0.1 a +1.7) | -0.7 (-1.2 a -0.2) | 13 de 15 |
| reglas 500/1500 | +4.8 (+2.3 a +7.6) | +0.7 (-0.1 a +1.4) | -1.0 (-1.5 a -0.4) | 12 de 15 |
| habitual (titulada) | +3.4 (+0.1 a +6.7) | +0.5 (-0.6 a +1.6) | -1.0 (-1.7 a -0.4) | 10 de 15 |
| calibrada en el gemelo | +3.5 (+0.9 a +6.8) | -1.9 (-3.3 a -0.7) | -3.4 (-4.8 a -2.1) | 10 de 15 |
| calibrada + stock + regla | +2.9 (+0.1 a +6.4) | -2.2 (-3.7 a -0.7) | -3.6 (-5.0 a -2.1) | 9 de 15 |
| MPC (TBR ≤ 4 %) | -2.1 (-3.8 a -0.2) | +1.4 (+0.8 a +2.2) | -1.1 (-1.8 a -0.6) | 4 de 15 |
| MPC ajuste actual | -0.8 (-2.6 a +0.9) | -1.5 (-2.4 a -0.7) | -2.6 (-3.0 a -2.2) | 7 de 15 |
| MPC (TBR ≤ 4 %) + stock | -2.5 (-4.1 a -1.0) | +0.5 (-0.1 a +1.2) | -2.6 (-3.3 a -1.9) | 4 de 15 |
| MPC (TBR ≤ 4 %) + stock + rescates ≤ 3 | -2.4 (-3.9 a -0.9) | +0.7 (+0.1 a +1.4) | -2.4 (-2.9 a -1.8) | 4 de 15 |
| calc inteligente (3 lecturas) | +8.2 (+3.8 a +13.3) | +1.0 (-0.7 a +2.3) | +0.5 (-0.3 a +1.1) | 12 de 15 |
| MPC R1 realista (3 lecturas) | +3.2 (+1.3 a +5.0) | -1.3 (-2.0 a -0.6) | -0.7 (-0.9 a -0.5) | 13 de 15 |

**TIR por grupo** [%] (bajo 70 entre paréntesis):

| Estrategia | niños | adolescentes | adultos |
|---|---|---|---|
| reglas 500/1800 | 76.8 (2.7) | 73.0 (0.9) | 89.0 (0.9) |
| reglas 500/1500 | 76.1 (2.8) | 72.6 (1.3) | 89.4 (1.0) |
| habitual (titulada) | 77.1 (2.8) | 75.9 (1.5) | 89.3 (1.3) |
| calibrada en el gemelo | 75.1 (5.5) | 75.1 (5.9) | 91.8 (1.5) |
| calibrada + stock + regla | 75.4 (5.8) | 75.8 (6.1) | 92.6 (1.7) |
| MPC (TBR ≤ 4 %) | 81.9 (1.8) | 82.4 (0.6) | 94.4 (0.3) |
| MPC ajuste actual | 81.5 (4.9) | 80.3 (4.3) | 93.0 (2.5) |
| MPC (TBR ≤ 4 %) + stock | 84.0 (2.6) | 82.3 (1.8) | 93.7 (1.1) |
| MPC (TBR ≤ 4 %) + stock + rescates ≤ 3 | 84.1 (2.3) | 82.2 (1.6) | 93.5 (1.1) |
| calc inteligente (3 lecturas) | 73.1 (2.9) | 72.5 (1.3) | 82.2 (0.0) |
| MPC R1 realista (3 lecturas) | 74.7 (5.6) | 75.6 (3.2) | 92.5 (2.1) |
| MPC conservadora realista (3 lecturas) | 81.2 (3.6) | 77.6 (2.6) | 93.6 (0.9) |

**Criterio del Informe 5.4 por persona** (bajo 70 ≤ 4 %, bajo 54 ≤ 1 %, sobre 180 ≤ 25 %, y más TIR que la calculadora sin más tiempo bajo 70):

- MPC (TBR ≤ 4 %) contra reglas 500/1800: 7 de 15 personas.
- MPC ajuste actual contra reglas 500/1800: 1 de 15 personas.
- MPC (TBR ≤ 4 %) + stock contra reglas 500/1800: 2 de 15 personas.
- MPC (TBR ≤ 4 %) + stock + rescates ≤ 3 contra reglas 500/1800: 2 de 15 personas.
- MPC R1 realista (3 lecturas) contra reglas 500/1800: 0 de 15 personas.
- MPC conservadora realista (3 lecturas) contra reglas 500/1800: 3 de 15 personas.
- MPC (TBR ≤ 4 %) contra reglas 500/1500: 7 de 15 personas.
- MPC ajuste actual contra reglas 500/1500: 1 de 15 personas.
- MPC (TBR ≤ 4 %) + stock contra reglas 500/1500: 3 de 15 personas.
- MPC (TBR ≤ 4 %) + stock + rescates ≤ 3 contra reglas 500/1500: 3 de 15 personas.
- MPC R1 realista (3 lecturas) contra reglas 500/1500: 0 de 15 personas.
- MPC conservadora realista (3 lecturas) contra reglas 500/1500: 4 de 15 personas.
- MPC (TBR ≤ 4 %) contra habitual (titulada): 6 de 15 personas.
- MPC ajuste actual contra habitual (titulada): 1 de 15 personas.
- MPC (TBR ≤ 4 %) + stock contra habitual (titulada): 1 de 15 personas.
- MPC (TBR ≤ 4 %) + stock + rescates ≤ 3 contra habitual (titulada): 2 de 15 personas.
- MPC R1 realista (3 lecturas) contra habitual (titulada): 0 de 15 personas.
- MPC conservadora realista (3 lecturas) contra habitual (titulada): 3 de 15 personas.
- MPC (TBR ≤ 4 %) contra calibrada + stock + regla: 8 de 15 personas.
- MPC ajuste actual contra calibrada + stock + regla: 2 de 15 personas.
- MPC (TBR ≤ 4 %) + stock contra calibrada + stock + regla: 5 de 15 personas.
- MPC (TBR ≤ 4 %) + stock + rescates ≤ 3 contra calibrada + stock + regla: 7 de 15 personas.
- MPC R1 realista (3 lecturas) contra calibrada + stock + regla: 1 de 15 personas.
- MPC conservadora realista (3 lecturas) contra calibrada + stock + regla: 4 de 15 personas.
- MPC (TBR ≤ 4 %) contra calc inteligente (3 lecturas): 4 de 15 personas.
- MPC ajuste actual contra calc inteligente (3 lecturas): 0 de 15 personas.
- MPC (TBR ≤ 4 %) + stock contra calc inteligente (3 lecturas): 1 de 15 personas.
- MPC (TBR ≤ 4 %) + stock + rescates ≤ 3 contra calc inteligente (3 lecturas): 1 de 15 personas.
- MPC R1 realista (3 lecturas) contra calc inteligente (3 lecturas): 0 de 15 personas.
- MPC conservadora realista (3 lecturas) contra calc inteligente (3 lecturas): 1 de 15 personas.

