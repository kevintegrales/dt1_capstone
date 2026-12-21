# El asesor con aprendizaje reforzado (RL), explicado

> Implementación de la **versión 1** del RL de la Propuesta (secc. 4–5) sobre el mismo simulador y el mismo
> escudo que el MPC. Los resultados están en [`resultados_rl.md`](../resultados/rl/resultados_rl.md).

## 1. Idea

El MPC decide **simulando** en cada evento: prueba todas las acciones con el gemelo y elige la mejor. El RL
decide con una **política aprendida**: una red neuronal que mira lo que ve el paciente (CGM, insulina activa,
comida, ejercicio) y responde en milisegundos. Todo el costo de simular se paga antes, al entrenar con miles de
días simulados.

| | MPC | RL |
|---|---|---|
| Cuándo simula | En cada decisión (~0,1–0,8 s) | Solo al entrenar (horas, una vez) |
| Qué necesita del paciente | Gemelo ajustado + filtro de Kalman | Solo lo registrado + la calculadora del paciente |
| Seguridad | Restricción de TBR por escenarios + escudo | Multiplicadores de Lagrange + el **mismo escudo** como máscara |

## 2. Formulación (semi-MDP por eventos)

El agente decide solo en los **mismos eventos que el MPC** (`mpc/closed_loop.py`): comida anunciada, alarma de
glucosa baja, 45 min antes del ejercicio, hora de dormir (22:30) y revisión cada 30 min. Entre eventos el
simulador avanza solo en pasos de 5 min. Son ~55 decisiones por día. Un episodio es **un día** (6:00 → 6:00).

### Observación (68 números, solo lo registrado)

- CGM de las últimas 3 h (36 lecturas) y su pendiente.
- Insulina activa (IOB) y carbohidratos activos (COB), **en mg/dL equivalentes** (IOB·CF, COB/ICR·CF): así la
  misma red sirve para pacientes con sensibilidades distintas.
- Tipo de evento; gramos anunciados y su equivalente en glucosa; el bolo que daría la calculadora.
- Ejercicio planificado (cuánto falta, duración, intensidad, tipo) y si hubo ejercicio en las últimas 12 h.
- Hora del día, minutos desde el último bolo, bolos, rescates y colaciones del día, minutos bajo 70 del día.
- Parámetros de la calculadora (CF, ICR), basal diaria y riesgo de Kovatchev de la lectura actual.

El estado interno del modelo **nunca** se observa.

### Acción (decisión R1: residual sobre la calculadora)

Una acción discreta entre 126 = 7 × 6 × 3:

- **Dosis = base + Δ**, con Δ ∈ {−3, …, +3} U, donde *base* es lo que inyectaría la calculadora calibrada en el
  gemelo (su bolo en la comida, su corrección en la revisión, 0 en los demás eventos).
- **Carbohidratos extra** ∈ {0, 10, 15, 20, 30, 45} g (en la alarma, el rescate).
- **Instante del bolo** δ ∈ {0, 15, 30} min (solo en comidas).

**Por qué residual y no la dosis absoluta de la Propuesta.** Con la dosis absoluta (0–10 U) la red tiene que
aprender primero el ICR y el CF de cada paciente; al inicio, con dosis al azar, el paciente pasa el día en
hipoglicemia y los multiplicadores se disparan (lo vimos en la prueba de humo: 9 % bajo 70). El MPC también parte
de la calculadora como política base. Con Δ = 0 la política reproduce **exactamente** la calculadora (prueba
`tests/test_rl.py`), así que el RL solo tiene que aprender **cuándo y cuánto desviarse** de ella.

### Máscara = escudo de seguridad

Para cada evento se arman las acciones candidatas y pasan por `mpc.shield.apply_shield`, el mismo escudo del MPC
con los topes realistas del mejor MPC (≤ 6 bolos y ≤ 2 colaciones al día; los rescates no se bloquean). Las que el
escudo descarta quedan **enmascaradas** (MaskablePPO): la política nunca puede elegirlas, ni al entrenar ni al
evaluar. Además: sin δ fuera de las comidas, sin dosis en la alarma y dosis entre 0 y max(10, base + 3) U.

### Recompensa (en horas, con restricciones)

$$r_k = -h_{>180} - \lambda_1\,h_{<70} - \lambda_2\,h_{<54} - \lambda_3\,\mathbb{1}\{\text{rescate}\} + \gamma\,\Phi(o_{k+1}) - \Phi(o_k)$$

- El objetivo es el tiempo sobre 180 (Propuesta, «restricciones en vez de pesos»), medido con la **glucosa en
  sangre verdadera** del simulador entre una decisión y la siguiente.
- **PPO-Lagrangiano**: λ₁, λ₂ y λ₃ se ajustan solos al final de cada lote. Suben si en los últimos 200 días el
  tiempo bajo 70 pasa de 3 %, el bajo 54 pasa de 0,5 % o los rescates pasan de 1,5 al día, y bajan si sobra
  margen. Las metas son algo más estrictas que el consenso (4 % y 1 %), porque el peor paciente también debe
  cumplir.
- **Shaping con potencial** (Ng et al., 1999): Φ = −0,02 · riesgo de Kovatchev del CGM. Avisa antes de cruzar 70
  o 180 sin cambiar (aproximadamente) la política óptima.

## 3. Entrenamiento

| Pieza | Elección |
|---|---|
| Algoritmo | **MaskablePPO** (sb3-contrib) + multiplicadores de Lagrange en un *callback* |
| Red | MLP 256 × 256 (política y valor separados por defecto de SB3) |
| Lote | 4 entornos en paralelo × 512 decisiones = 2048 por actualización; 5 épocas; lote de 256 |
| Descuento | γ = 0,99 por decisión (~30 min), GAE λ = 0,95 |
| Arranque | **Imitación de la calculadora** (60 000 decisiones; 99,9 % de acierto) antes de PPO |
| Pacientes | Los 6 de la cohorte del MPC (5 niños del artículo + HUPA-0027) con su calculadora calibrada |
| Aleatorización | Tipo de día (5), comidas (hora, tamaño, absorción, error de la foto), ejercicio real ≠ planificado, parámetros p1, p3, Gb alrededor del gemelo y ruido del sensor (×1,0–1,4) |
| Currículo | El ancho de la incertidumbre de p1, p3 y Gb crece de 0,5× a 1,5× (σ log de 0,125 a 0,375) en la primera mitad |
| Modelo de entrenamiento | Deichmann **sin** los módulos del mundo de prueba: glucagón, sensibilidad intradiaria y absorción por ejercicio quedan solo para evaluar (igual que para el MPC) |

## 4. Evaluación

Exactamente el protocolo del MPC:

- **Mundo de Deichmann**: 300 días (6 pacientes × 5 tipos de día × 10), con las **mismas semillas** que
  `scripts/control_mpc/mpc_experiments.py`. El paciente «real» tiene parámetros distintos del gemelo y los efectos del mundo
  de prueba, y otro sensor. Se ejecuta con `mpc.closed_loop.run_day`, la misma función del MPC.
- **UVA/Padova**: 150 días (15 personas × 10, sin ejercicio), los mismos de `scripts/control_mpc/uva_gemelo.py`. El RL usa el
  gemelo ajustado a cada persona solo para su calculadora (CF, ICR) y su IOB.
- **Criterios** (`mpc/presets.py`): metas (bajo 70 ≤ 4 % en promedio y en el peor paciente, bajo 54 ≤ 1 %) y carga
  realista (≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día). Δ TIR pareado por día con IC 95 % por bootstrap
  sobre pacientes.

## 5. Versiones entrenadas

| Versión | Qué cambia respecto a la v1 |
|---|---|
| v1 | La descrita arriba: 500 000 decisiones con la cohorte del MPC |
| v2 | +500 000 decisiones con 100 pacientes de la población y meta de bajo 70 ≤ 2 % (tenía un error al continuar el entrenamiento: no cargaba la normalización de la recompensa) |
| v3 | +300 000 decisiones con **multiplicadores de Lagrange por paciente** (`--por-paciente`) |
| v4 | +200 000 decisiones con la población (error corregido) y meta 3 % |
| v1-K | Igual a la v1 desde cero, con la recompensa del riesgo de Kovatchev (`--recompensa kovatchev --shaping 0`): ablación |
| presets | 5 políticas (`rl/presets.py`, `--preset 0…4`): cada una +200 000 decisiones solo con los pacientes de su tipo según p1 y p3; al evaluar se elige con el gemelo del paciente |

## 6. Archivos

| Archivo | Qué hace |
|---|---|
| `rl/agent.py` | `RLStrategy`: observación, tabla de acciones, máscara del escudo (misma interfaz que las estrategias del MPC) |
| `rl/env.py` | `GlucoseEventEnv`: entorno Gymnasium por eventos, aleatorización y recompensa |
| `scripts/control_rl/rl_train.py` | Imitación + MaskablePPO-Lagrangiano + currículo; guarda en `modelos_rl/` |
| `scripts/control_rl/rl_evaluate.py` | Evalúa en los mismos días que el MPC (Deichmann y `--uva`) |
| `scripts/control_rl/rl_reporte.py` | Tablas y figuras frente al MPC |
| `rl/population.py` | Población virtual amplia de Deichmann (160 pacientes: 60 de prueba, 100 de entrenamiento) |
| `scripts/control_rl/rl_poblacion.py` | RL, MPC y calculadoras en la población, en Deichmann original y modificado |
| `scripts/control_rl/rl_uva.py` | Lo mismo en las personas de UVA/Padova (con edad, peso, TDI, CR y CF) |
| `scripts/control_rl/rl_poblacion_reporte.py` | Tablas por mundo, por grupo y correlaciones con los atributos fisiológicos |
| `tests/test_rl.py` | Entorno, máscara y «Δ = 0 = calculadora» |

Para reproducir:

```bash
pip install -e ".[dev,rl]"
python scripts/control_rl/rl_train.py --nombre v1 --pasos 2500000
python scripts/control_rl/rl_evaluate.py --base --modelo modelos_rl/v1/final --nombre "RL v1"
python scripts/control_rl/rl_evaluate.py --uva --base --modelo modelos_rl/v1/final --nombre "RL v1"
python scripts/control_rl/rl_reporte.py --rl "RL v1"
python -m rl.population 100 60          # calibra las calculadoras de la población
python scripts/control_rl/rl_poblacion.py --pacientes 60 --dias 1
python scripts/control_rl/rl_uva.py --dias 10      # necesita datos_locales/uva_gemelo/ (scripts/control_mpc/uva_gemelo.py)
python scripts/control_rl/rl_poblacion_reporte.py --rl "RL v1"
```
