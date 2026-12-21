# Resumen: RL en vez de MPC

## Metodología

Asesor de bolos y carbohidratos para DT1 con lápices, entrenado con **aprendizaje reforzado** sobre el simulador de
Deichmann, como alternativa al MPC (Propuesta, secc. 4–5).

- **Semi-MDP por eventos**: la política decide en los mismos eventos que el MPC (comida, alarma, pre-ejercicio,
  hora de dormir y revisión cada 30 min); ~55 decisiones al día.
- **Observación**: solo lo registrado (CGM de 3 h, IOB y COB en mg/dL equivalentes, comida, ejercicio, hora,
  stock del día, CF e ICR del paciente).
- **Acción residual** sobre la calculadora: dosis = calculadora + Δ (−3…+3 U), carbohidratos extra (0–45 g) e
  instante del bolo (0/15/30 min). Con Δ = 0 reproduce exactamente la calculadora.
- **Seguridad**: el **mismo escudo del MPC** como máscara de acciones (MaskablePPO) y metas de hipoglicemia y
  rescates con **multiplicadores de Lagrange** (PPO-Lagrangiano). Recompensa: horas sobre 180 + λ·horas bajo 70 y 54
  + λ·rescates, con shaping de Kovatchev.
- **Evaluación justa**: en los mismos días y con la misma función (`run_day`) que el MPC, en mundos que el RL no vio
  al entrenar.

## Flujo

```
imitación de la calculadora (60 000 decisiones, 1,4 min)
   └─> PPO-Lagrangiano + currículo, 6 pacientes  ──> RL v1 (500 000 decisiones)
          ├─> + 100 pacientes de la población     ──> RL v2 (con error de normalización) y RL v4 (corregido)
          └─> + λ por paciente                    ──> RL v3
evaluación: cohorte del MPC (300 días) · 60 pacientes nuevos × 2 mundos de Deichmann (600 días) · UVA/Padova (5 personas, 50 días)
```

## Tiempo

~5,5 h en total (4 núcleos de CPU, sin GPU): ~1 h de código y pruebas, ~3 h 20 min de entrenamientos (v1 50 min;
v2, v3 y v4 de 40–55 min cada uno, en paralelo con las evaluaciones), ~1 h 30 min de evaluación del MPC y las
calculadoras en la población, y ~4 h de CPU (en paralelo) para preparar las personas de UVA/Padova, de las que solo
alcanzaron 5 de 30.

## Resultados (muy breve)

| | Mejor MPC (realista) | RL v1 | RL v4 |
|---|---|---|---|
| **Cohorte del MPC** (6 pacientes) — TIR / bajo 70 (peor) | 66,6 % / 1,4 % (2,4) | **73,1 %** / 2,9 % (**5,9**) | 68,4 % / 2,3 % (4,0) |
| Δ TIR vs mejor MPC | — | **+6,5 [+4,1; +9,8]** | +1,8 [−0,5; +4,7] |
| **60 pacientes nuevos**, Deichmann modificado — TIR / bajo 70 | 81,0 % / **1,6 %** | 82,9 % / 3,8 % | 79,7 % / 2,9 % |
| Pacientes con bajo 70 ≤ 4 % | **98 %** | 60 % | 72 % |
| **UVA/Padova** (5 personas) — TIR | **85,5 %** | 83,9 % | 78,5 % |

- **¿Le ganó al MPC?** **No de forma robusta.** El RL v1 sube el TIR **+6,5 puntos** en la cohorte con que se
  diseñó el MPC y **+1,9** en pacientes nuevos, con menos rescates y bolos, pero **con más hipoglicemia** y sin
  cumplir la meta en el peor paciente. Cuando se le exige la meta (v4), la cumple justo y la ventaja de TIR deja de
  ser significativa; en pacientes nuevos y en UVA/Padova, las versiones restringidas pierden frente al MPC.
- **Dónde gana**: en **niños** (+6 puntos de TIR en la población). **Dónde pierde**: en adultos con **alta
  efectividad de la glucosa (p1)** y **alta respuesta al ejercicio (b)**, que no estaban en su entrenamiento: la
  política no generaliza fuera de su distribución, mientras que el MPC planifica con el gemelo de cada paciente.
- **Biblioteca de presets** (una política por cada uno de 5 tipos de paciente, según p1 y p3): mejor que la política
  general con el mismo presupuesto en 4 de 5 tipos (+2,7 puntos de TIR en pacientes nuevos); casi el TIR de la v1 en
  la cohorte (72,7 %) con un peor paciente mejor (4,6 %); en pacientes nuevos empata con el mejor MPC en TIR (+1,3) y
  le gana mucho en niños poco sensibles (+8,9), pero cumple la meta de hipoglicemia en el 75 % de los pacientes
  contra el 98 % del MPC. Detalle en `resultados_rl.md` §7.
- **Recompensa de riesgo de Kovatchev** (ablación v1-K, igual a la v1 salvo la recompensa): el mismo TIR (73,9 %) pero
  casi el doble de tiempo bajo 70 (5,4 % contra 2,9 % en la cohorte; solo el 35 % de los pacientes nuevos cumple la
  meta). Para el riesgo de Kovatchev, 60 mg/dL cuesta lo mismo que 200–220 mg/dL, y sin restricción el agente cambia
  hiperglicemia por hipoglicemia leve. La recompensa binaria con multiplicadores es mejor. Detalle en §8.
- Lo más prometedor para seguir: una **política condicionada a los parámetros del gemelo** del paciente (o presets
  por p1 y p3) entrenada desde el inicio con una población amplia, con más cómputo.

Informe completo: [`resultados_rl.md`](resultados_rl.md). Metodología: [`rl_explicado.md`](../../docs/rl_explicado.md).
