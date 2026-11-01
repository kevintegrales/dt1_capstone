# El gemelo de Deichmann frente a personas UVA/Padova

> Generado por `scripts/uva_gemelo.py` (3 min en esta corrida). No editar a mano. Todos los datos son simulados.

Personas: 1 pacientes del simulador UVA/Padova 2008 (versión abierta *simglucose*): 1 niños. Sin ejercicio (ese modelo no lo tiene). Protocolo de la validación «como en la práctica» (M27–M28): terapia titulada, historial de 28 días y gemelo ajustado solo con ese historial.

## 1. El gemelo ajustado

p1: efectividad de la glucosa (cuánto baja la glucosa sola, sin insulina extra); p3: sensibilidad a la insulina; Gb: glucosa basal. RMSD del ajuste: error típico [mg/dL] del modelo contra el CGM del historial.

| Persona | Peso [kg] | TIR del historial [%] | p1 libre | p3 libre | Gb libre | RMSD libre | p3 con p1 fijo | Gb con p1 fijo | RMSD con p1 fijo |
|---|---|---|---|---|---|---|---|---|---|
| niño 1 (UVA/Padova) | 35 | 79 | 1.1e-02 | 4.44e-05 | 144 | 15.8 | 4.68e-05 | 146 | 16.1 |

p1 < 10⁻⁴ (prácticamente 0) en 0 de 1 personas. El valor de la población es 1.26e-02.

## 2. ¿Cuánto se equivoca al predecir? (RMSD [mg/dL], promedio de las personas)

7 días nuevos por persona con la terapia habitual; un pronóstico cada 30 min. «Modelo solo»: el gemelo parte de la lectura de CGM y simula con lo registrado. «Con el filtro del MPC»: el filtro de Kalman corrige el estado (y la perturbación) con cada lectura, como lo usa el MPC.

**Niños**

| Pronóstico | 30 min | 60 min | 120 min | 240 min |
|---|---|---|---|---|
| Persistencia («seguirá igual») | 41.6 | 63.1 | 75.4 | 77.7 |
| Deichmann original, población (sin ajustar) — modelo solo | 42.1 | 56.8 | 63.0 | 58.2 |
| Deichmann original, ajustado (gemelo del MPC) — modelo solo | 36.2 | 46.2 | 49.2 | 44.0 |
| Ajustado con p1 fijo (población) — modelo solo | 36.1 | 45.6 | 48.3 | 43.3 |
| Deichmann original, población (sin ajustar) — con el filtro del MPC | 33.1 | 44.2 | 52.9 | 47.0 |
| Deichmann original, ajustado (gemelo del MPC) — con el filtro del MPC | 38.7 | 50.4 | 57.6 | 50.7 |
| Ajustado con p1 fijo (población) — con el filtro del MPC | 38.6 | 50.1 | 57.3 | 50.7 |
| Deichmann modificado: ajustado + glucagón — con el filtro del MPC | 38.7 | 50.4 | 57.6 | 50.7 |

**Todas las personas**

| Pronóstico | 30 min | 60 min | 120 min | 240 min |
|---|---|---|---|---|
| Persistencia («seguirá igual») | 41.6 | 63.1 | 75.4 | 77.7 |
| Deichmann original, población (sin ajustar) — modelo solo | 42.1 | 56.8 | 63.0 | 58.2 |
| Deichmann original, ajustado (gemelo del MPC) — modelo solo | 36.2 | 46.2 | 49.2 | 44.0 |
| Ajustado con p1 fijo (población) — modelo solo | 36.1 | 45.6 | 48.3 | 43.3 |
| Deichmann original, población (sin ajustar) — con el filtro del MPC | 33.1 | 44.2 | 52.9 | 47.0 |
| Deichmann original, ajustado (gemelo del MPC) — con el filtro del MPC | 38.7 | 50.4 | 57.6 | 50.7 |
| Ajustado con p1 fijo (población) — con el filtro del MPC | 38.6 | 50.1 | 57.3 | 50.7 |
| Deichmann modificado: ajustado + glucagón — con el filtro del MPC | 38.7 | 50.4 | 57.6 | 50.7 |

## 3. Respuesta a una comida y a un bolo (mediana de las personas)

Desde el equilibrio con la basal: una comida de 50 g sin bolo, o un bolo de 0,05 U/kg en ayunas. Cambio máximo de la glucosa [mg/dL] y minuto en que ocurre.

| Versión | Comida: subida máx. | min | Bolo: bajada máx. | min |
|---|---|---|---|---|
| Persona UVA/Padova | +254 | 264 | -116 | 167 |
| Deichmann original, población (sin ajustar) | +212 | 85 | -43 | 179 |
| Deichmann original, ajustado (gemelo del MPC) | +201 | 59 | -61 | 167 |
| Ajustado con p1 fijo (población) | +198 | 58 | -61 | 165 |
| Deichmann modificado: ajustado + glucagón | +201 | 59 | -61 | 167 |

![Respuestas](figuras/uva_respuestas.png)

## 4. Lazo cerrado: el ajuste actual del MPC con personas UVA/Padova

1 personas, 1 días en total (los mismos para todas las estrategias). «Rescates»: carbohidratos de una alarma de glucosa baja. «Ingestas extra»: colaciones, pre-ejercicio y rescates.

| Estrategia | TIR [%] | Bajo 70 [%] (peor persona) | Bajo 54 [%] | Sobre 180 [%] | Sobre 250 [%] | Insulina [U/día] | Rescates/día (p90) | Ingestas extra/día | Inyecciones/día (máx.) |
|---|---|---|---|---|---|---|---|---|---|
| reglas 500/1800 | 77.0 | 6.94 (6.9) | 0.00 | 16.1 | 1.0 | 8.0 | 3.0 (3) | 4.0 | 4.0 (4) |
| habitual (titulada) | 77.0 | 6.94 (6.9) | 0.00 | 16.1 | 1.0 | 8.0 | 3.0 (3) | 4.0 | 4.0 (4) |
| calibrada en el gemelo | 73.1 | 14.02 (14.0) | 1.18 | 12.9 | 0.6 | 12.0 | 7.0 (7) | 8.0 | 4.0 (4) |
| calibrada + stock + regla | 79.1 | 13.39 (13.4) | 4.16 | 7.5 | 0.6 | 11.0 | 5.0 (5) | 5.0 | 3.0 (3) |
| MPC (TBR ≤ 4 %) | 81.5 | 5.90 (5.9) | 0.00 | 12.6 | 4.6 | 9.0 | 1.0 (1) | 8.0 | 4.0 (4) |
| MPC ajuste actual | 79.4 | 8.12 (8.1) | 2.64 | 12.5 | 1.2 | 11.0 | 5.0 (5) | 7.0 | 6.0 (6) |

**El MPC con el ajuste actual contra cada estrategia** (diferencia por persona, mismos días; media e IC 95 % por bootstrap sobre las personas):

| Contra | Δ TIR [puntos] | Δ bajo 70 [puntos] | Δ rescates/día | Personas con más TIR |
|---|---|---|---|---|
| reglas 500/1800 | +2.4 (+2.4 a +2.4) | +1.2 (+1.2 a +1.2) | +2.0 (+2.0 a +2.0) | 1 de 1 |
| habitual (titulada) | +2.4 (+2.4 a +2.4) | +1.2 (+1.2 a +1.2) | +2.0 (+2.0 a +2.0) | 1 de 1 |
| calibrada en el gemelo | +6.3 (+6.3 a +6.3) | -5.9 (-5.9 a -5.9) | -2.0 (-2.0 a -2.0) | 1 de 1 |
| calibrada + stock + regla | +0.3 (+0.3 a +0.3) | -5.3 (-5.3 a -5.3) | +0.0 (+0.0 a +0.0) | 1 de 1 |
| MPC (TBR ≤ 4 %) | -2.2 (-2.2 a -2.2) | +2.2 (+2.2 a +2.2) | +4.0 (+4.0 a +4.0) | 0 de 1 |

**TIR por grupo** [%] (bajo 70 entre paréntesis):

| Estrategia | niños |
|---|---|
| reglas 500/1800 | 77.0 (6.9) |
| habitual (titulada) | 77.0 (6.9) |
| calibrada en el gemelo | 73.1 (14.0) |
| calibrada + stock + regla | 79.1 (13.4) |
| MPC (TBR ≤ 4 %) | 81.5 (5.9) |
| MPC ajuste actual | 79.4 (8.1) |

**Criterio del Informe 5.4 por persona** (bajo 70 ≤ 4 %, bajo 54 ≤ 1 %, sobre 180 ≤ 25 %, y más TIR que la calculadora sin más tiempo bajo 70):

- MPC ajuste actual contra habitual (titulada): 0 de 1 personas.
- MPC (TBR ≤ 4 %) contra habitual (titulada): 0 de 1 personas.
- MPC ajuste actual contra calibrada + stock + regla: 0 de 1 personas.
- MPC (TBR ≤ 4 %) contra calibrada + stock + regla: 0 de 1 personas.

