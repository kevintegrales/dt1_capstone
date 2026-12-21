# Resultados del RL frente al MPC

> Versión 1 del RL de la Propuesta (secc. 4–5), tres variantes y una biblioteca de 5 presets (§7), entrenadas y evaluadas el 13-11-2026 en
> ~5,5 h de trabajo (4 núcleos de CPU, sin GPU). Metodología en [`rl_explicado.md`](../../docs/rl_explicado.md); resumen corto
> en [`resumen_rl.md`](resumen_rl.md). Tablas generadas por `scripts/control_rl/rl_reporte.py` y
> `scripts/control_rl/rl_poblacion_reporte.py` a partir de `resultados/rl/*.csv`.

## Lo que importa

1. **En la cohorte con que se diseñó el MPC** (6 pacientes, mismos 300 días), el **RL v1 sube el TIR +6,5 puntos**
   sobre el mejor MPC [IC 95 %: +4,1; +9,8], con menos rescates y bolos. **No cumple las metas**: el peor paciente
   pasa el 5,9 % del tiempo bajo 70 (meta ≤ 4 %).
2. Al exigirle la meta (v3, v4), el RL la cumple justo (v4: peor paciente 3,999 %) y la **ventaja de TIR se achica
   a +1,8 puntos, no significativa** [−0,5; +4,7].
3. **En 60 pacientes nuevos** (población amplia, nunca vistos al entrenar), el **v1 gana +1,9 puntos de TIR** en el
   mundo modificado [+0,5; +3,3], pero con **más del doble de hipoglicemia** (3,8 % contra 1,6 %): solo el 60 % de
   los pacientes cumple bajo 70 ≤ 4 %, frente al 98 % del mejor MPC. Las versiones restringidas (v2–v4) pierden
   TIR frente al MPC.
4. **Dónde gana y dónde pierde**: el RL gana en **niños** (+6 puntos de TIR) y pierde en **adultos con alta
   efectividad de la glucosa (p1) y alta respuesta al ejercicio (b)**, que no estaban en su entrenamiento.
5. **En UVA/Padova** (5 personas que alcanzaron a prepararse, de 30), ningún RL supera al mejor MPC (v1: −1,6 puntos,
   no significativo).

6. **Biblioteca de presets (§7)**: una política por tipo de paciente (según p1 y p3) le gana a la política general
   con el mismo presupuesto en 4 de 5 tipos, y al mejor MPC en el tipo de niños poco sensibles (+8,9 puntos), pero
   sigue con más hipoglicemia que el MPC (cumple en el 75 % de los pacientes contra 98 %).

7. **Ablación con la recompensa de Kovatchev (§8)**: el mismo TIR que la v1 pero casi el doble de hipoglicemia; la
   recompensa binaria con restricciones es mejor.

**Veredicto: el RL no le gana al mejor MPC de forma robusta.** Le gana en TIR en la cohorte con que se entrenó y en
niños, pero a costa de más hipoglicemia, y cuando se le exige la misma seguridad su ventaja desaparece. El MPC
con presupuesto de rescates (el «mejor MPC») sigue siendo la opción más segura, y el **MPC R1** sigue teniendo el
mayor TIR en todos los mundos (aunque con más carga para el paciente).

## 1. Qué se comparó

| Estrategia | Qué es |
|---|---|
| **Mejor MPC (realista)** | MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 2 (`mpc/presets.py`, M33): la mejor versión del repositorio, igual en todas las ramas |
| MPC R1 (M30) | El MPC de mayor TIR (no cumple la carga realista) |
| Calculadora inteligente, reglas 500/1800, habitual | Líneas base de la práctica |
| **Base del RL** | La calculadora calibrada en el gemelo con el escudo del RL (= el RL con Δ = 0) |
| **RL v1** | MaskablePPO-Lagrangiano, 500 000 decisiones, cohorte del MPC (6 pacientes), metas bajo 70 ≤ 3 % en promedio |
| RL v2 | v1 + 500 000 decisiones con 100 pacientes de la población y meta 2 % (**con un error**: al continuar no cargaba la normalización de la recompensa; ver §5) |
| RL v3 | v1 + 300 000 decisiones con multiplicadores de Lagrange **por paciente** (corregido) |
| RL v4 | v1 + 200 000 decisiones con la población (corregido), meta 3 % |

## 2. Cohorte del MPC (el protocolo con que se eligió el mejor MPC)

300 días (6 pacientes × 5 tipos de día × 10) en el mundo de prueba de Deichmann, **los mismos** de
`resultados/diseno_mpc/resultados_mpc_final.md`. Δ TIR: pareado por día, IC 95 % por bootstrap sobre pacientes.

| Estrategia | TIR | Bajo 70 (peor) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor MPC | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 66.4 % | 3.1 % (7.4) | 0.48 % | 30.6 % | 3.8 | 0.3 | 3.8 | -0.2 [-6.0; +4.3] | no | no |
| Calculadora inteligente | 69.5 % | 3.5 % (5.3) | 0.42 % | 27.0 % | 2.3 | 0.3 | 3.3 | +2.9 [-0.2; +6.2] | no | no |
| MPC R1 (M30) | 73.7 % | 2.7 % (3.5) | 0.18 % | 23.7 % | 3.6 | 2.7 | 4.7 | +7.1 [+5.0; +9.3] | sí | no |
| **Mejor MPC (realista)** | 66.6 % | 1.4 % (2.4) | 0.01 % | 32.0 % | 1.6 | 2.0 | 4.5 | — | sí | sí |
| **RL v1** | **73.1 %** | 2.9 % (**5.9**) | 0.38 % | 23.9 % | 1.2 | 1.8 | 3.2 | **+6.5 [+4.1; +9.8]** | no | sí |
| RL v2 | 65.4 % | 2.5 % (4.5) | 0.37 % | 32.1 % | 1.1 | 1.8 | 4.9 | -1.1 [-3.6; +1.5] | no | sí |
| RL v3 | 67.2 % | 2.4 % (4.7) | 0.32 % | 30.4 % | 0.8 | 1.4 | 3.3 | +0.6 [-1.9; +3.5] | no | sí |
| **RL v4** | 68.4 % | 2.3 % (**4.0**) | 0.35 % | 29.3 % | 1.2 | 1.8 | 3.3 | +1.8 [-0.5; +4.7] | sí (justo: 3,999 %) | sí |
| Base del RL | 72.2 % | 6.5 % (9.7) | 0.97 % | 21.3 % | 3.8 | 0.6 | 3.2 | +5.6 [+3.7; +8.3] | no | no |

TIR / bajo 70 [%] por tipo de día:

| Tipo de día | Mejor MPC | MPC R1 | Calc. inteligente | RL v1 | RL v4 |
|---|---|---|---|---|---|
| sin ejercicio | 66.8 / 1.3 | 74.5 / 2.3 | 68.0 / 1.8 | 72.3 / 1.7 | 67.7 / 1.5 |
| aeróbico < 80 % | 67.3 / 1.7 | 75.4 / 2.8 | 70.2 / 3.7 | 72.9 / 3.3 | 69.4 / 2.3 |
| aeróbico ≥ 80 % | 65.4 / 1.6 | 70.1 / 2.8 | 69.6 / 5.9 | 72.3 / 5.1 | 67.8 / 3.8 |
| intervalos | 66.8 / 1.0 | 74.0 / 2.3 | 69.3 / 2.3 | 73.1 / 1.6 | 67.9 / 1.6 |
| fuerza | 66.6 / 1.2 | 74.4 / 3.0 | 70.4 / 3.7 | 75.0 / 3.0 | 68.9 / 2.9 |

**Qué aprendió el RL.** Su base (la calculadora sin la regla conservadora) ya tiene TIR alto (72 %) pero 6,5 % bajo
70 y 3,8 rescates al día. El v1 conservó el TIR y bajó la hipoglicemia a menos de la mitad y los rescates en dos
tercios. El problema son los **días de aeróbico intenso** (5,1 % bajo 70) y el **niño 2** (5,9 %).

![RL frente al MPC](figuras/rl_vs_mpc.png)

## 3. Población amplia: 60 pacientes nuevos en dos mundos de Deichmann

**Población** (`rl/population.py`): 160 pacientes virtuales; 60 de **prueba** (nunca usados al entrenar) y 100 de
entrenamiento (solo v2 y v4). Cada uno sale de uno de los 261 conjuntos de parámetros del estudio de validación
T1D-V1 (adultos: p1, p3 y los del ejercicio varían juntos; 50–100 kg; basal 0,2–0,4 U/kg/día) o de los 5 niños del
artículo perturbados (25–60 kg; basal 0,25–0,5 U/kg/día), con Gb de 100 a 140 mg/dL y 125–250 g de carbohidratos
al día. **El modelo de Deichmann no tiene edad ni altura**: la edad solo entra a través del origen (niño/adulto).
Cada paciente tiene su calculadora calibrada en su gemelo (base del MPC y del RL) y su calculadora inteligente.

**Mundos**: *original* (el paciente es Deichmann del artículo con parámetros distintos del gemelo; solo falla la
estimación) y *modificado* (el mundo de prueba del MPC: glucagón, sensibilidad intradiaria, absorción acelerada por
ejercicio y otro sensor). 1 día por paciente y tipo de día = 300 días por mundo, los mismos para las 10 estrategias.

### Deichmann modificado (mundo de prueba)

| Estrategia | TIR | Bajo 70 (peor) | Pacientes con bajo 70 ≤ 4 % | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor MPC | Pacientes donde gana al mejor MPC |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 79.7 % | 2.5 % (9.1) | 80 % | 0.42 % | 17.8 % | 4.0 | 0.4 | 3.3 | -1.4 [-2.5; -0.2] | 33 % |
| Calculadora inteligente | 80.3 % | 1.9 % (5.4) | 93 % | 0.24 % | 17.8 % | 3.4 | 0.5 | 3.2 | -0.7 [-1.7; +0.3] | 42 % |
| Base del RL | 82.3 % | 6.3 % (13.6) | 20 % | 1.16 % | 11.4 % | 4.3 | 0.8 | 3.1 | +1.3 [-0.1; +2.7] | 50 % |
| MPC R1 (M30) | **84.4 %** | 2.1 % (5.8) | 93 % | 0.19 % | 13.5 % | 3.7 | 2.8 | 4.1 | +3.4 [+2.4; +4.4] | 82 % |
| **Mejor MPC (realista)** | 81.0 % | **1.6 %** (5.1) | **98 %** | 0.11 % | 17.4 % | 1.9 | 2.0 | 4.0 | — | — |
| **RL v1** | 82.9 % | 3.8 % (12.1) | 60 % | 0.65 % | 13.2 % | 1.6 | 1.9 | 3.0 | +1.9 [+0.5; +3.3] | 50 % |
| RL v2 | 77.9 % | 2.9 % (10.1) | 72 % | 0.43 % | 19.2 % | 1.7 | 1.8 | 4.4 | -3.1 [-4.4; -1.9] | 25 % |
| RL v3 | 78.4 % | 3.0 % (10.2) | 73 % | 0.57 % | 18.6 % | 1.3 | 1.5 | 3.0 | -2.7 [-4.1; -1.2] | 25 % |
| RL v4 | 79.7 % | 2.9 % (9.9) | 72 % | 0.42 % | 17.4 % | 1.6 | 1.8 | 3.0 | -1.3 [-2.6; -0.1] | 32 % |

### Deichmann original

| Estrategia | TIR | Bajo 70 (peor) | Pacientes con bajo 70 ≤ 4 % | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor MPC | Pacientes donde gana al mejor MPC |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 80.9 % | 2.0 % (8.2) | 90 % | 0.20 % | 17.0 % | 2.7 | 0.4 | 3.2 | -2.1 [-3.3; -0.9] | 38 % |
| Calculadora inteligente | 81.5 % | 1.5 % (4.8) | 95 % | 0.10 % | 17.0 % | 2.2 | 0.4 | 3.1 | -1.5 [-2.2; -0.8] | 30 % |
| Base del RL | 83.2 % | 5.9 % (11.9) | 25 % | 0.76 % | 10.9 % | 3.3 | 0.7 | 3.0 | +0.2 [-0.9; +1.4] | 38 % |
| MPC R1 (M30) | **86.5 %** | 1.7 % (3.8) | 100 % | 0.05 % | 11.8 % | 3.1 | 2.8 | 3.6 | +3.5 [+2.5; +4.5] | 83 % |
| **Mejor MPC (realista)** | 83.0 % | **0.9 %** (3.9) | **100 %** | 0.02 % | 16.2 % | 1.4 | 2.0 | 3.5 | — | — |
| **RL v1** | 84.0 % | 3.0 % (9.0) | 73 % | 0.39 % | 13.0 % | 1.2 | 1.8 | 2.9 | +1.0 [-0.1; +2.2] | 52 % |
| RL v2 | 78.3 % | 2.5 % (10.7) | 82 % | 0.29 % | 19.2 % | 1.2 | 1.7 | 3.9 | -4.7 [-5.7; -3.7] | 8 % |
| RL v3 | 78.9 % | 2.8 % (10.6) | 80 % | 0.34 % | 18.3 % | 1.0 | 1.4 | 2.9 | -4.1 [-5.2; -3.0] | 13 % |
| RL v4 | 81.0 % | 2.3 % (10.1) | 78 % | 0.32 % | 16.7 % | 1.2 | 1.7 | 3.0 | -2.0 [-3.1; -0.9] | 28 % |

### Por origen del paciente (TIR / bajo 70 [%])

| Mundo | Grupo | Pacientes | Mejor MPC | MPC R1 | Calc. inteligente | RL v1 | RL v4 |
|---|---|---|---|---|---|---|---|
| modificado | adulto | 38 | 89.2 / 1.7 | 90.3 / 1.8 | 87.3 / 1.9 | 88.6 / 4.3 | 85.8 / 3.4 |
| modificado | niño | 22 | 67.0 / 1.5 | 74.2 / 2.5 | 68.2 / 1.8 | **73.2** / 3.0 | 69.2 / 2.0 |
| original | adulto | 38 | 90.6 / 1.0 | 91.9 / 1.5 | 88.6 / 1.3 | 89.5 / 3.6 | 86.9 / 2.9 |
| original | niño | 22 | 69.8 / 0.6 | 77.1 / 2.1 | 69.3 / 1.9 | **74.4** / 2.0 | 70.7 / 1.4 |

### Qué atributos explican la ventaja del RL v1 sobre el mejor MPC

Correlación de Spearman por paciente (60 pacientes; \* p < 0,05). Δ = RL v1 − mejor MPC.

| Atributo | Rango | Δ TIR (modif.) | Δ bajo 70 (modif.) | Δ TIR (orig.) | Δ bajo 70 (orig.) | Bajo 70 del RL (orig.) |
|---|---|---|---|---|---|---|
| Peso [kg] | 26–98 | −0,35\* | +0,19 | −0,40\* | +0,21 | +0,21 |
| Sensibilidad a la insulina p3 | 1,6·10⁻⁶–4,4·10⁻⁵ | +0,07 | −0,30\* | +0,26\* | −0,52\* | −0,55\* |
| Efectividad de la glucosa p1 | ~0–0,031 | **−0,42\*** | +0,25 | **−0,57\*** | **+0,46\*** | +0,49\* |
| Glucosa basal Gb [mg/dL] | 101–140 | −0,33\* | +0,14 | −0,25 | +0,07 | +0,09 |
| Basal [U/kg/día] | 0,20–0,50 | +0,23 | +0,04 | +0,32\* | +0,02 | +0,06 |
| Carbohidratos [g/día] | 125–250 | −0,22 | +0,33\* | −0,23 | +0,42\* | +0,38\* |
| Respuesta al ejercicio b | 1,8·10⁻⁶–3,2·10⁻⁵ | −0,30\* | +0,31\* | **−0,43\*** | **+0,52\*** | +0,57\* |

**Lectura.** El RL v1 se entrenó con 6 pacientes: 5 niños con **p1 ≈ 0** y **b fijo** (3,6·10⁻⁶) y un adulto. Donde
la población se parece a eso (niños, livianos, p3 alta) gana con holgura (hasta +15 puntos); donde no (adultos del
estudio V1 con p1 ≈ 0,02 que vuelven solos hacia Gb, y respuesta al ejercicio fuerte), corrige de más y aparece la
hipoglicemia. Es el comportamiento típico de una política que **no generaliza fuera de su distribución de
entrenamiento**. El MPC no tiene ese problema porque planifica con el gemelo de **cada** paciente. Las mismas
correlaciones aparecen con el v4 (p1: ρ = +0,46 con el Δ bajo 70 en el mundo original; b: +0,49): entrenar con la
población ayudó poco.

![Ventaja del RL por paciente](figuras/rl_poblacion_original.png)

## 4. UVA/Padova

**Solo 5 de las 30 personas** alcanzaron a prepararse (titulación de 12 semanas, 28 días de historial y ajuste del
gemelo: ~40 min de CPU por persona con el simulador UVA/Padova; ver §6). Se evaluaron 10 días por persona, los
mismos de `scripts/control_mpc/uva_gemelo.py` (se verificó que el mejor MPC reproduce exactamente el resultado guardado). Con 5
personas los intervalos son anchos: es una indicación, no una conclusión.

| Estrategia | TIR | Bajo 70 (peor) | Bajo 54 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor MPC |
|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 75.6 % | 1.2 % (4.5) | 0.07 % | 2.1 | 0.4 | 3.9 | -9.9 [-16.9; -2.2] |
| Habitual (titulada) | 83.2 % | 2.2 % (5.9) | 0.24 % | 2.8 | 0.4 | 3.7 | -2.4 [-7.0; +1.5] |
| Calculadora inteligente | 77.5 % | 2.5 % (10.1) | 0.46 % | 1.5 | 0.3 | 3.7 | -8.0 [-20.3; +1.6] |
| MPC R1 (M30) | 85.4 % | 4.1 % (6.7) | 1.13 % | 3.8 | 2.8 | 5.3 | -0.2 [-2.9; +2.5] |
| **Mejor MPC (realista)** | **85.5 %** | 2.5 % (5.8) | 0.50 % | 1.6 | 2.0 | 5.1 | — |
| **RL v1** | 83.9 % | 2.5 % (5.1) | 0.21 % | 0.7 | 1.6 | 3.5 | -1.6 [-5.9; +2.5] |
| RL v2 | 70.6 % | 2.7 % (5.2) | 0.51 % | 0.7 | 1.4 | 5.3 | -14.9 [-24.7; -5.9] |
| RL v3 | 72.6 % | 1.9 % (4.3) | 0.09 % | 0.4 | 1.0 | 3.8 | -13.0 [-19.0; -7.1] |
| RL v4 | 78.5 % | 2.3 % (4.6) | 0.31 % | 0.8 | 1.4 | 3.6 | -7.0 [-10.9; -3.2] |

Personas: niños 1 y 2 (9 años, 29–35 kg, TDI 17–18 U) y adultos 8, 9 y 10 (48–68 años, 74–103 kg, TDI 43–67 U). El RL v1 empata en TIR con menos rescates (0,7
contra 1,6) y menos bolos; gana en los niños (82,6 % contra 79,3 %) y pierde en los adultos (84,7 % contra 89,6 %),
igual que en Deichmann (ρ edad–Δ TIR = −0,95 con 5 personas).

## 5. Entrenamiento: qué pasó con cada versión

![Entrenamiento](figuras/rl_entrenamiento.png)

| Versión | Desde | Decisiones | Tiempo | Qué cambió | Resultado |
|---|---|---|---|---|---|
| v1 | imitación de la calculadora | 500 000 | ~50 min | — | Gran mejora de TIR; peor paciente sobre la meta |
| v2 | v1 | +500 000 | ~38 min | + 100 pacientes de la población, meta 2 % | Peor en todo. **Error**: al continuar se reiniciaba la normalización de la recompensa (VecNormalize) y el valor quedaba desajustado |
| v3 (1.º intento) | v1 | +250 000 | ~55 min | λ por paciente | Mismo error; descartado |
| v3 | v1 | +300 000 | ~45 min | λ por paciente (error corregido) | A 600 k: 71,8 % / peor 4,6 %; al final (800 k): 67,2 % / 4,7 %. Los λ del niño 2 y 3 subieron a ~10 y, como la política es una sola, se volvió conservadora con todos |
| v4 | v1 | +200 000 | ~50 min | población + meta 3 % (corregido) | Cumple las metas en la cohorte (justo) con +1,8 de TIR; en pacientes nuevos pierde TIR frente al MPC |

Los modelos finales son el último checkpoint de cada entrenamiento (no se eligió el checkpoint con los datos de
evaluación). El de 600 k de la v3 se menciona solo como referencia.

## 7. Biblioteca de presets: una política por tipo de paciente

Prueba de la «biblioteca de presets» de la Propuesta (secc. 5): **5 políticas, una por tipo de paciente**, y a cada
paciente se le aplica la de su tipo según el p1 y el p3 de **su gemelo** (`rl/presets.py`). Tipos (cortes sacados
solo de la población de entrenamiento):

| Tipo | p1 (efectividad de la glucosa) | p3 (sensibilidad a la insulina) | Pacientes de entrenamiento | Pacientes de prueba |
|---|---|---|---|---|
| 0 | < 0,005 | < 1,95·10⁻⁵ | 25 (incluye niños 1–4 y HUPA-0027) | 15 |
| 1 | < 0,005 | ≥ 1,95·10⁻⁵ | 22 (incluye niño 5) | 10 |
| 2 | ≥ 0,005 | < 6,9·10⁻⁶ | 20 | 13 |
| 3 | ≥ 0,005 | 6,9·10⁻⁶ – 1,36·10⁻⁵ | 19 | 10 |
| 4 | ≥ 0,005 | ≥ 1,36·10⁻⁵ | 20 | 12 |

Cada política parte de la v1 y entrena 200 000 decisiones más **solo con los pacientes de su tipo** (~7 min cada
una; ~35 min las cinco). La **política general comparable es la v4**: el mismo punto de partida y el mismo
presupuesto por política, pero con todos los tipos juntos. Así la única diferencia es especializarse.

### Resultado global

| Mundo | Mejor MPC | MPC R1 | RL v1 (general, 6 pacientes) | RL v4 (general, población) | **RL presets** |
|---|---|---|---|---|---|
| Cohorte del MPC — TIR / bajo 70 (peor) | 66,6 % / 1,4 % (2,4) | 73,7 % / 2,7 % (3,5) | 73,1 % / 2,9 % (5,9) | 68,4 % / 2,3 % (4,0) | **72,7 % / 2,8 % (4,6)** |
| Δ TIR vs mejor MPC | — | +7,1 [+5,0; +9,3] | +6,5 [+4,1; +9,8] | +1,8 [−0,5; +4,7] | **+6,1 [+4,0; +9,0]** |
| 60 nuevos, modificado — TIR / bajo 70 | 81,0 % / 1,6 % | 84,4 % / 2,1 % | 82,9 % / 3,8 % | 79,7 % / 2,9 % | **82,4 % / 3,1 %** |
| Pacientes con bajo 70 ≤ 4 % | 98 % | 93 % | 60 % | 72 % | **75 %** |
| Δ TIR vs mejor MPC | — | +3,4 [+2,4; +4,4] | +1,9 [+0,5; +3,3] | −1,3 [−2,6; −0,1] | **+1,3 [−0,0; +2,8]** |
| 60 nuevos, original — TIR / bajo 70 | 83,0 % / 0,9 % | 86,5 % / 1,7 % | 84,0 % / 3,0 % | 81,0 % / 2,3 % | **83,3 % / 2,9 %** |
| Pacientes con bajo 70 ≤ 4 % | 100 % | 100 % | 73 % | 78 % | **70 %** |
| UVA/Padova (5 personas) — TIR / bajo 70 | 85,5 % / 2,5 % | 85,4 % / 4,1 % | 83,9 % / 2,5 % | 78,5 % / 2,3 % | **83,0 % / 2,1 %** |

### Por tipo de paciente (Deichmann modificado, 60 pacientes nuevos; TIR / bajo 70 [%])

| Tipo | Pacientes | Mejor MPC | MPC R1 | RL v1 | RL v4 | **RL presets** | Δ TIR presets − v4 | Δ TIR presets − mejor MPC |
|---|---|---|---|---|---|---|---|---|
| 0: p1 bajo · p3 baja | 15 | 64.1 / 1.3 | 72.3 / 2.4 | 73.3 / 2.6 | 67.7 / 1.9 | 73.0 / 2.2 | **+5.3 [+3.5; +7.3]** | **+8.9 [+6.4; +10.8]** |
| 1: p1 bajo · p3 alta | 10 | 79.7 / 1.8 | 83.4 / 2.6 | 78.8 / 3.6 | 78.4 / 2.2 | 80.2 / 2.0 | +1.8 [+1.0; +2.7] | +0.5 [-0.6; +1.7] |
| 2: p1 alto · p3 baja | 13 | 86.9 / 1.4 | 87.8 / 1.5 | 84.7 / 5.8 | 81.0 / 4.9 | 85.3 / 4.5 | +4.3 [+2.8; +6.0] | −1.6 [−3.3; −0.3] |
| 3: p1 alto · p3 media | 10 | 91.0 / 1.7 | 92.7 / 1.5 | 91.4 / 3.8 | 87.8 / 3.3 | 86.6 / 3.8 | −1.2 [−2.2; −0.0] | **−4.5 [−5.8; −3.1]** |
| 4: p1 alto · p3 alta | 12 | 88.6 / 1.9 | 89.7 / 2.3 | 89.4 / 3.4 | 87.8 / 2.1 | 89.2 / 2.9 | +1.4 [+0.4; +2.3] | +0.6 [−0.7; +2.1] |

En el mundo original el patrón es el mismo (presets − v4: +4,3 / +0,2 / +3,8 / −0,3 / +2,1; presets − mejor MPC:
+5,7 / −0,3 / −2,1 / −4,9 / +0,9).

### Lectura

1. **Especializar ayuda frente a la política general con el mismo presupuesto**: los presets ganan a la v4 en
   **4 de los 5 tipos** (+1,4 a +5,3 puntos de TIR) y en promedio (+2,7 puntos en el mundo modificado), con menos
   hipoglicemia que la v1 (75 % de los pacientes cumplen, contra 60 %). En la cohorte del MPC recuperan casi todo el
   TIR de la v1 (72,7 % contra 73,1 %) con un peor paciente mejor (4,6 % contra 5,9 %).
2. **Frente al mejor MPC, los presets ganan donde el MPC es débil y pierden donde es fuerte**: **+8,9 puntos en el
   tipo 0** (p1 bajo, p3 baja: niños poco sensibles, donde el MPC conservador se queda corto) y **−4,5 en el tipo 3**
   (adultos con p1 alta y p3 media, donde el MPC ya logra 91 %). En los tipos 1 y 4 empatan.
3. **La seguridad sigue siendo el problema**: el mejor MPC cumple bajo 70 ≤ 4 % en el 98–100 % de los pacientes; los
   presets, en el 70–75 %. Los tipos 2 y 3 (p1 alta) concentran la hipoglicemia (4,5 y 3,8 % en promedio). Con 20
   pacientes y 200 000 decisiones por tipo, los multiplicadores de esos tipos aún subían al terminar (λ₁ ≈ 8–10).
4. **¿Le gana al MPC?** En TIR, sí en la cohorte (+6,1 puntos, significativo) y empata en pacientes nuevos (+1,3,
   IC que toca el 0), pero **sin cumplir las metas de hipoglicemia** en todos los pacientes. Sigue sin superar al
   mejor MPC de forma robusta; el MPC R1 tiene más TIR que los presets en todos los mundos.
5. **Qué sugiere**: el diseño por tipos es la dirección correcta (la v4 general es peor en 4 de 5 tipos). El
   siguiente paso sería entrenar cada preset más tiempo y con una meta más estricta en los tipos 2 y 3, o una
   política condicionada a (p1, p3) que comparta lo común entre tipos.

## 8. Ablación: recompensa = riesgo de Kovatchev (v1-K)

La v1-K es **idéntica a la v1** (imitación inicial, 500 000 decisiones, los mismos 6 pacientes, currículo e
hiperparámetros); solo cambia la recompensa. En vez de horas fuera de rango con multiplicadores y shaping, usa el
riesgo de Kovatchev integrado minuto a minuto sobre la glucosa en sangre, que tiene gradiente en todo el rango:

$$r_k = -0{,}1\int_{t_k}^{t_{k+1}} \text{riesgo}\big(G(t)\big)\,dt \;-\; \lambda_3\,\mathbb{1}\{\text{rescate}\}$$

(sin λ₁, λ₂ ni shaping; se mantiene el multiplicador de los rescates para que la carga sea comparable). Se entrenó
en 16 min.

| Mundo | Mejor MPC | RL v1 (binaria + λ + shaping) | **RL v1-K (Kovatchev)** |
|---|---|---|---|
| Cohorte del MPC — TIR / bajo 70 (peor) / bajo 54 | 66,6 % / 1,4 % (2,4) / 0,01 % | 73,1 % / 2,9 % (5,9) / 0,38 % | **73,9 % / 5,4 % (10,1) / 0,74 %** |
| 60 nuevos, modificado — TIR / bajo 70 / pacientes que cumplen | 81,0 % / 1,6 % / 98 % | 82,9 % / 3,8 % / 60 % | **83,0 % / 6,0 % / 35 %** |
| 60 nuevos, original — TIR / bajo 70 / pacientes que cumplen | 83,0 % / 0,9 % / 100 % | 84,0 % / 3,0 % / 73 % | **83,7 % / 5,4 % / 35 %** |
| UVA/Padova (5) — TIR / bajo 70 | 85,5 % / 2,5 % | 83,9 % / 2,5 % | **83,2 % / 6,8 %** |
| Rescates/día (cohorte) | 1,6 | 1,2 | 0,9 |

Por tipo de día (cohorte), el mayor daño está en el ejercicio: aeróbico intenso 9,3 % bajo 70 (v1: 5,1 %), aeróbico
suave 6,0 % (v1: 3,3 %), fuerza 5,7 % (v1: 3,0 %).

**Lectura.** Con el riesgo de Kovatchev el TIR sube apenas (+0,1 a +0,8 puntos) pero el tiempo bajo 70 casi se
**duplica** en todos los mundos, y solo el 35 % de los pacientes nuevos cumple la meta (contra 60 % con la v1).
La razón está en la forma de la función: el riesgo de una glucosa de **60 mg/dL (≈ 14) es parecido al de 200–220
mg/dL (≈ 12–15)**. El agente aprende que pasar un rato levemente bajo «cuesta» lo mismo que estar moderadamente alto
y, como el tiempo sobre 180 es mucho mayor (~20 %) que el tiempo bajo 70, le conviene inyectar más. Además, sin una
restricción explícita no hay nada que limite el tiempo bajo 70 a una meta. Con la binaria + multiplicadores de
Lagrange, la meta de hipoglicemia se impone directamente (λ sube mientras no se cumpla), y el shaping de Kovatchev
solo orienta.

**Conclusión:** la recompensa binaria con restricciones (la de la Propuesta) es mejor para este problema. Si se
quisiera un gradiente continuo en el objetivo, habría que combinarlo con la restricción de tiempo bajo 70 (riesgo de
Kovatchev + λ₁·horas bajo 70) o usar una versión asimétrica que castigue más la hipoglicemia.

## 6. Limitaciones

- **Poco entrenamiento**: 0,5–1 millón de decisiones (~10 000–20 000 días simulados) en CPU. La Propuesta hablaba de
  millones de pasos; con más tiempo y GPU se puede entrenar con mucha más diversidad.
- **El RL generaliza mal fuera de su entrenamiento**: la política depende de cómo responden los pacientes que vio.
  Opciones: entrenar con una población más amplia **desde el inicio** (no como ajuste fino), condicionar la política a
  los parámetros del gemelo de cada paciente (la «política condicionada» de la Propuesta) o la biblioteca de presets
  por p1 y p3.
- **Metas por paciente**: con una sola política, subir el multiplicador de un paciente la vuelve conservadora con
  todos (v3). Un RL condicionado al paciente lo resolvería mejor.
- **UVA/Padova con 5 personas**: la preparación de cada persona (titulación + historial + ajuste del gemelo) costó
  ~40 min de CPU, mucho más de lo estimado; no alcanzaron las 30.
- **La población de Deichmann usa 1 día por paciente y tipo de día** (300 días por mundo). Los 2 días previstos no
  alcanzaron para todas las estrategias.
- **Las metas del RL se miden en entrenamiento** sobre el modelo sin glucagón; el mundo de prueba (con glucagón)
  tiene algo menos de hipoglicemia, por eso el RL queda algo más conservador al evaluarse.
