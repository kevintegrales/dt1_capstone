# El MPC hoy: resultados unificados

<style>body { font-size: 9.6pt; line-height: 1.38; } table { font-size: 8.3pt; } h2 { margin-top: 12pt; } img { max-width: 96%; } .k { background: #eef4fb; padding: 5pt 9pt; border-left: 3px solid #2a78d6; }</style>

Decisión M33. Todo es **simulado**. Los números salen de `scripts/control_mpc/mpc_resumen_final.py`, que lee las simulaciones
guardadas, y las tablas completas están en [`resultados_mpc_final.md`](../../resultados/diseno_mpc/resultados_mpc_final.md). Las estrategias
tienen nombre y configuración en `mpc/presets.py`.

<div class="k">

**Lo que importa para la P3**

- **El mejor MPC hoy** es la versión **conservadora realista con ≤ 2 colaciones** ("MPC mejor"). Es la única familia
  que cumple la carga de un paciente real en los dos mundos.
- **En el mundo de Deichmann**, iguala a las reglas 500/1800 en TIR (66,6 % contra 66,4 %). Lo hace con **menos de
  la mitad de hipoglicemia** (1,4 % contra 3,1 % bajo 70) y **menos de la mitad de rescates** (1,6 contra 3,8 al
  día).
- **Con personas de otro modelo (UVA/Padova)**, le gana a las reglas 500/1800 por **+5,2 puntos de TIR** (84,8 %
  contra 79,6 %; IC 95 % +2,5 a +8,5), con 1,8 rescates y 2 colaciones al día.
- **El precio:** sin topes, el MPC llega a 73,7 % de TIR (R1), pero con 3,6 rescates y casi 3 colaciones al día. La
  carga realista cuesta TIR en el mundo de Deichmann.

</div>

## 1. Cómo se compara

**Dos mundos**, con los mismos días para todas las estrategias:
- **Mundo de Deichmann:** 6 pacientes virtuales (5 niños y HUPA-0027), 5 tipos de día (sin ejercicio, aeróbico
  suave e intenso, intervalos y fuerza), 300 días. El paciente "real" difiere del gemelo: tiene glucagón, sensibilidad
  que cambia en el día y un sensor ruidoso.
- **UVA/Padova 2008:** 15 personas de otro modelo (5 niños, 5 adolescentes y 5 adultos), 10 días cada una, sin
  ejercicio. El gemelo se ajusta solo con 28 días de historial, como se haría con una persona real.

**Criterios**, iguales en los dos mundos:
- **Metas clínicas:** tiempo bajo 70 ≤ 4 % (en promedio y en el peor paciente) y bajo 54 ≤ 1 %.
- **Carga realista:** lo que hace en promedio una persona con DT1, + 1:
  - ≤ 2 rescates al día (hipoglicemias ≈ 1 al día con CGM; Hill et al. 2023);
  - ≤ 6 bolos al día (≈ 5 al día; Hellman et al. 2024; Adolfsson et al. 2022);
  - ≤ 3 colaciones al día (1–2 al día; Øverby et al. 2008).
- **Frente a las calculadoras:** diferencia de TIR día a día, con intervalo de confianza del 95 %.

## 2. Qué mira y qué tolera el MPC

**Todas las versiones comparten esto:**
- **Mira 5 h hacia adelante** en cada comida y en cada revisión (cada 30 min). A la hora de dormir (22:30), hasta las
  7:00 (~8,5 h). En una alarma, 3 h. Antes del ejercicio, hasta el fin de la sesión + 4 h (máximo 11 h).
- **Tolera por decisión:** tiempo esperado bajo 70 ≤ 4 % del horizonte y bajo 54 ≤ 1 %, con una cota al 95 % sobre
  200 escenarios. Además, en el escenario más probable la glucosa nunca baja de 54.
- **Elige entre:** dosis de 0 a 10 U (en comidas, hasta la de la calculadora + 3 U), carbohidratos extra de 0 a 45 g
  y, en comidas, inyectar ahora o en 15 o 30 min.
- **Busca:** el menor tiempo sobre 180.

**Lo que cambia entre ellas:**

| MPC | Presupuesto diario bajo 70 | Rescates | Alarma predictiva (pronóstico < 70 en 30 min) | Regla de rescate (15 g) | Topes al día |
|---|---|---|---|---|---|
| R1 (M30) | 3 % del día (relaja el 4 % si el día va bien) | ≤ 3 | CGM < 80, bajando, 2 lecturas seguidas | 1 lectura bajo 70; no repite si sube | 8 bolos, 4 ingestas |
| R1 realista | 3 % del día | ≤ 2 | CGM < 75, bajando, 3 lecturas seguidas | 3 lecturas bajo 70 (o 1 bajo 55); no si sube | 6 bolos, 3 colaciones |
| **MPC mejor** | **no (siempre ≤ 4 %)** | ≤ 1,5 | CGM < 75, bajando, 3 lecturas seguidas | 3 lecturas bajo 70 (o 1 bajo 55); no si sube | **6 bolos, 2 colaciones** |

**Las calculadoras de referencia:**
- **Reglas 500/1800 y 500/1500:** las de uso común. ICR = 500/TDD y CF = 1800/TDD (o 1500/TDD), sin titular.
- **Calculadora calibrada:** ICR y CF elegidos en el gemelo.
- **Calculadora inteligente:** la regla de los 15 con 3 lecturas, calibrada con ≤ 2 rescates al día.

## 3. Resultados

![TIR contra rescates](../../resultados/diseno_mpc/figuras/mpc_final.png)

**Mundo de Deichmann (300 días)**

| Estrategia | TIR | Bajo 70 (peor) | Bajo 54 | Rescates/día (p90) | Colaciones | Bolos (máx.) | Δ TIR vs reglas 500/1800 |
|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 66,4 % | 3,1 % (7,4) | 0,48 % | 3,8 (9) | 0,3 | 3,8 (7) | — |
| Calculadora calibrada + stock | 71,2 % | 4,6 % (7,6) | 0,58 % | 5,0 (9) | 0,2 | 3,4 (6) | +4,8 [+0,1; +12,4] |
| Calculadora inteligente | 69,5 % | 3,5 % (5,3) | 0,42 % | 2,3 (5) | 0,3 | 3,3 (6) | +3,1 [−2,6; +11,5] |
| MPC R1 | **73,7 %** | 2,7 % (3,5) | 0,18 % | 3,6 (5) | 2,7 | 4,7 (8) | **+7,3** [+1,4; +14,6] |
| MPC R1 realista | 68,7 % | 2,5 % (3,0) | 0,13 % | 2,1 (3) | 3,0 | 4,6 (6) | +2,3 [−2,9; +8,9] |
| **MPC mejor** | 66,6 % | **1,4 % (2,4)** | **0,01 %** | **1,6 (3)** | 2,0 | 4,5 (6) | +0,2 [−4,3; +6,0] |

**UVA/Padova (15 personas, 150 días)**

| Estrategia | TIR | Bajo 70 (peor) | Bajo 54 | Rescates/día (p90) | Colaciones | Bolos (máx.) | Δ TIR vs reglas 500/1800 |
|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 79,6 % | 1,5 % (4,5) | 0,12 % | 2,2 (6) | 0,3 | 3,8 (6) | — |
| Habitual (titulada) | 80,8 % | 1,9 % (5,9) | 0,30 % | 2,6 (6) | 0,2 | 3,6 (7) | +1,2 [−1,0; +3,4] |
| Calculadora inteligente | 75,9 % | 1,4 % (10,1) | 0,16 % | 1,0 (3) | 0,2 | 3,6 (6) | −3,7 [−9,5; +1,4] |
| MPC R1 | **84,9 %** | 3,9 % (6,7) | 0,61 % | 4,1 (6) | 2,7 | 5,4 (8) | +5,3 [+2,3; +9,1] |
| MPC R1 realista | 81,0 % | 3,7 % (7,1) | 0,63 % | 2,2 (4) | 3,0 | 5,2 (6) | +1,4 [−1,9; +5,4] |
| **MPC mejor** | **84,8 %** | 2,6 % (5,8) | 0,34 % | **1,8 (4)** | 2,0 | 5,0 (6) | **+5,2** [+2,5; +8,5] |

## 4. Cómo leerlo

- **El MPC mejor cumple la carga realista y las metas en promedio en los dos mundos.** Ninguna calculadora logra eso:
  - las reglas pasan los 2 rescates en el mundo de Deichmann;
  - la calibrada pasa los 4–5 rescates y el 4 % bajo 70;
  - la inteligente deja a su peor persona en 10 % bajo 70.
- **En el mundo de Deichmann, el MPC mejor empata en TIR con las reglas, pero con mucha menos hipoglicemia y menos
  rescates.** Si se acepta más carga, el R1 sube a 73,7 % de TIR.
- **En UVA/Padova, el MPC mejor le gana en TIR a todas las calculadoras.** Su tiempo bajo 70 es algo mayor que el de
  las reglas (2,6 % contra 1,5 %), pero dentro de la meta.
- **La grilla** cruzó el presupuesto diario bajo 70, el de rescates y las colaciones. Solo las combinaciones **sin
  presupuesto diario** cumplieron la carga. Con presupuesto se gana ~2,5 puntos de TIR, pero se pasa a ~2,3 rescates
  al día.

## 5. Lo que falta

1. **El peor paciente de UVA/Padova** sigue sobre el 4 % bajo 70 (5,8 %). El gemelo subestima el efecto de la
   insulina en esas personas. Hay que mejorarlo, o ajustar el presupuesto a cada persona con su historial.
2. **La frontera TIR–carga es real:** cada rescate menos cuesta algo de TIR. Elegir el punto es una decisión clínica
   para conversar con el médico.
3. **Limitaciones:**
   - UVA/Padova 2008 no tiene ejercicio ni glucagón;
   - hay 15 personas en UVA/Padova y 6 pacientes en el mundo de Deichmann;
   - la validación con datos reales sigue pendiente.
4. **El ajuste por defecto del código** (`CURRENT_MPC`) sigue siendo el R1 (M30). Falta decidir si pasa a ser el
   "MPC mejor".
