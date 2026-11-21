# Pruebas finales del MPC: plan paso a paso

Este documento sirve para **implementar** y **correr** las pruebas finales del proyecto en una máquina con una NVIDIA
RTX PRO 6000 Blackwell, con un plazo de **48 horas de cómputo**. Lo puede seguir una persona o una IA, como Claude
Code. Cada paso tiene un recuadro **«Para la IA»** con instrucciones precisas: qué leer, qué correr, qué revisar y
cuándo detenerse a preguntar.

Todo lo que se mide aquí es **simulado**. Ningún resultado de este plan es una prueba clínica.

---

## 0. Qué queremos responder

Repetir con **muchos más pacientes** las pruebas que hicimos con 6 a 96 pacientes, en **tres simuladores**:

| Mundo | Modelo de la persona | Ejercicio | Para qué sirve |
|---|---|---|---|
| `cohorte` | Deichmann con efectos ocultos (glucagón, sensibilidad que varía en el día, absorción con ejercicio), sorteada alrededor de los 6 pacientes del mundo de prueba | sí | mismo modelo que el gemelo: mide el desempeño con efectos que el gemelo no conoce |
| `uva` | UVA/Padova 2008 (simglucose) | **no** | otra fisiología, sin ejercicio |
| `mgipsim` | Hovorka extendido de py-mgipsim | **sí, por frecuencia cardíaca** | otra fisiología, con ejercicio: el mundo nuevo |

Para cada prueba se pregunta lo mismo que antes, en el mismo orden:
1. ¿Se cumplen las metas de hipoglucemia: bajo 70 ≤ 4 % y bajo 54 ≤ 1 %, también en el peor 10 % de los pacientes?
2. ¿La carga es realista: ≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día?
3. ¿Cuánto cambia el tiempo en rango contra la mejor calculadora de ese mundo? Es una diferencia pareada, con
   intervalo de 95 % que remuestrea pacientes completos.

> **Para la IA (reglas generales, valen en todos los pasos)**
> - Lee primero `README.md`, `docs/guia_de_lectura.md`, `docs/experimentos_y_objetivos.md`,
>   `docs/simuladores_externos.md` (rama mGIPsim) y `docs/ejercicio_resumen.md` (rama de ejercicio).
> - **Nunca** subas a git `datos_locales/`, `secrets/`, `.env` ni archivos con datos de participantes. Solo se suben
>   resultados agregados (`docs/experimentos/**/runs.csv`, documentos y figuras).
> - Usa siempre las semillas de **evaluación** (`--semillas evaluacion`) para las pruebas finales. Las de **ajuste**
>   solo sirven para elegir o arreglar algo antes, y así debe quedar escrito.
> - No cambies una estrategia después de ver sus resultados de evaluación. Si algo está roto, detente, anótalo en
>   `pruebas_finales/BITACORA.md` y pregunta.
> - Haz un commit con los resultados parciales al menos cada 2 horas. Las simulaciones se reanudan donde quedaron.

---

## 1. Preparar la rama de trabajo

Las piezas están en tres ramas:

| Rama | Qué trae |
|---|---|
| `main` | versión final del MPC, mundos `deichmann`, `cohorte` y `uva`, noche tranquila, despertares nocturnos, informe final |
| `claude/trusting-mccarthy-gm0fa7` | mundo `mgipsim` (`mpc/mgipsim.py`, 20 pacientes, cohorte ampliada), `scripts/bench.py` con `--mundo`, diagnóstico de compatibilidad |
| `claude/fervent-turing-idadsj` | experimentos de ejercicio: anuncio de la sesión, qué anunciar (hora y tipo), desvíos (sesión que no ocurre o se mueve), `run_day(session_lead=..., session_info=...)` |

> **Para la IA**
> 1. `git fetch origin` y crea `pruebas-finales` desde `origin/main`.
> 2. Fusiona `origin/claude/trusting-mccarthy-gm0fa7` y luego `origin/claude/fervent-turing-idadsj`
>    (`git merge --no-ff`). Es probable que haya conflictos en `mpc/bench.py`, `mpc/closed_loop.py`,
>    `mpc/practice.py` y `mpc/presets.py`: **conserva las dos funcionalidades**. Por ejemplo, en `bench.py` deben
>    quedar los mundos `cohorte`, `uva` y `mgipsim`, las columnas de la noche (`rescates_noche`, `alarmas_noche`,
>    `dosis_dormir`…) y las del ejercicio.
> 3. Corre `pytest -q`. Todo debe pasar. Si una prueba falla por la fusión, arréglala sin cambiar el comportamiento
>    de ninguna rama y anótalo en la bitácora.
> 4. Comprueba que estos tres comandos corren un día sin errores:
>    `python scripts/bench.py --experimento humo --mundo cohorte --estrategias "calculadoras;MPC final" --dias 1 --pacientes 2`
>    y lo mismo con `--mundo uva` y `--mundo mgipsim`. Después borra `docs/experimentos/humo/`.

---

## 2. Requisito antes de usar mGIPsim: anclar la calculadora a la terapia titulada

El diagnóstico de la rama mGIPsim (`docs/compatibilidad_mpc_mgipsim.md`) encontró que el gemelo de Deichmann, ajustado
solo con el historial, **no logra imitar** a las personas de mGIPsim. En ese gemelo la insulina actúa de 3 a 18 veces
más débil que en la persona. La calculadora calibrada en el gemelo, que también es la política base del MPC, pide dosis
enormes: en 2 de 4 personas, 68 a 84 % del tiempo bajo 70. Si se corre así, los resultados de mGIPsim no dicen nada
sobre el MPC.

Hay una corrección que ya se probó y funcionó en las 4 personas: **recortar el ICR y el CF calibrados a × [0,8; 1,25]
de los de la terapia titulada**. Ese es el cambio a implementar.

> **Para la IA**
> 1. Agrega una opción, por ejemplo `PracticeSettings.anchor = (0.8, 1.25)`, que recorte el ICR y el CF de la
>    calculadora calibrada en el gemelo a ese rango alrededor de la terapia habitual titulada. Esa calculadora es
>    también la política base del MPC. Agrega además un tope por dosis del MPC relativo a la terapia titulada:
>    a lo más 1,5 veces el bolo que daría la calculadora titulada para la misma comida y glucosa.
> 2. Crea el preset **`MPC final anclado`** en `mpc/presets.py`: el `MPC final` con el anclaje.
> 3. Pruébalo con **días de ajuste** (`--semillas ajuste`) en las 20 personas de mGIPsim y en 30 de UVA/Padova,
>    2 días cada una. Criterio: bajo 70 promedio ≤ 4 % en mGIPsim. Escribe el resultado en la bitácora.
> 4. Pruébalo también en el mundo `cohorte` con días de ajuste, para verificar que no empeora donde el gemelo sí
>    calza: ΔTIR contra `MPC final` dentro de ±1 punto y bajo 70 sin subir más de 0,5 puntos.
> 5. **Decisión**: si cumple en los tres mundos, `MPC final anclado` pasa a ser la estrategia principal de las pruebas
>    finales en todos ellos. Si no cumple, detente y pregunta: no sigas con mGIPsim sin esto.

---

## 3. Cohortes grandes en los tres mundos

| Mundo | Hoy | Falta |
|---|---|---|
| `cohorte` | hasta 300 pacientes sorteados alrededor de los 6; 3 perfiles de ejercicio (sedentario, moderado, activo) | permitir N > 300 si hace falta; la calibración queda en `calibracion_cohorte.json` |
| `uva` | 30 personas fijas (10 niños, 10 adolescentes, 10 adultos) | **una cohorte sorteada**, como la de mGIPsim |
| `mgipsim` | 20 del original + cohorte sorteada (`--cohorte-mgipsim N`) | nada; revisar que N grande funcione |

> **Para la IA**
> 1. **UVA/Padova**: escribe `uva_person(k)` en `mpc/practice.py`, análogo a `mgipsim_person(k)`. Las personas 0–29
>    son las originales; desde la 30 se sortean alrededor de la `k % 30`, con `Vmx` y `kp3` × e^{N(0; 0,3²)},
>    `kabs` y `kmax` × e^{N(0; 0,15²)}, y peso × e^{N(0; 0,1²)}. La basal se recalcula para el equilibrio de cada
>    persona. Usa una semilla propia que no choque con las de `docs/simuladores_externos.md` («Semillas»). Agrega
>    `--cohorte-uva N` a `scripts/bench.py`.
> 2. Verifica que cada persona sorteada tenga glucosa basal entre 80 y 180 mg/dL y que su terapia titulada no dé más
>    de 10 % del tiempo bajo 70 en su historial. Descarta y reemplaza las que no cumplan, y deja registrado cuántas
>    se descartaron.
> 3. **Cohorte de Deichmann**: comprueba que `CohortWorld(n=N)` acepte el N que se elija en el paso 5 y que los
>    primeros pacientes sean los mismos al agrandar la cohorte.
> 4. Agrega pruebas en `tests/` que fijen que la persona `k` es siempre la misma.

---

## 4. La máquina: CPU, GPU y entorno

**¿La GPU acelera las simulaciones? Hoy no.** Todo el código corre en CPU, compilado con numba: el modelo, el filtro
de Kalman, los escenarios y las calculadoras. Cada día simulado es una cadena de decisiones que dependen una de otra,
y en cada decisión se simulan unos cientos a pocos miles de escenarios cortos. Para aprovechar una GPU habría que
reescribir el integrador, por ejemplo con `numba.cuda` o JAX, y además reorganizar el corredor para que muchos pacientes
decidan a la vez. Es trabajo de varios días y con riesgo de errores. **No conviene hacerlo dentro de las 48 horas.**

**Lo que sí manda es el número de núcleos de la CPU.** El corredor usa un proceso por día simulado. Una estación con
esa tarjeta suele tener entre 16 y 96 núcleos.

> **Para la IA**
> 1. Registra en la bitácora la salida de `nproc`, `lscpu | head -20`, `free -g`, `df -h .` y `nvidia-smi`.
> 2. Crea un entorno: `python -m venv .venv && . .venv/bin/activate && pip install -e ".[dev]"`, con Python 3.11 o
>    superior.
> 3. Fija un hilo por proceso, que ya lo hace `scripts/bench.py`: `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`,
>    `MKL_NUM_THREADS=1`, `NUMBA_NUM_THREADS=1`.
> 4. Usa `--procesos` igual al número de núcleos **físicos** menos 2.
> 5. No escribas código para la GPU. Si el usuario insiste, primero mide con el piloto (paso 5) cuánto tiempo se va
>    en integrar escenarios y cuánto en el resto. Si integrar no supera el 70 % del tiempo, la GPU no vale la pena.

### 4.1 Repartir entre varias máquinas

Las máquinas disponibles son una de 4 núcleos con 32 GB, la sesión en la nube de Claude Code (4 núcleos Xeon a
2,1 GHz, 15 GB) y un portátil i5-12500H, que tiene 12 núcleos: 4 de rendimiento y 8 de eficiencia, más lentos.
Se reparte **por mundo**, no por paciente: así todas las estrategias de un mismo paciente y día corren en la misma
máquina, la comparación pareada no depende del procesador y cada máquina tiene su propia carpeta de resultados, sin
conflictos.

| Máquina | Capacidad aproximada en 48 h | Mundo |
|---|---|---|
| Portátil i5-12500H, `--procesos 10` | ≈ 300 núcleo·horas, si no se calienta | `mgipsim`: el más caro, 5 tipos de día y las pruebas de ejercicio |
| Escritorio de 4 núcleos, `--procesos 4` | ≈ 160 | `cohorte` (Deichmann) |
| Sesión en la nube de Claude Code, `--procesos 4` | hasta ≈ 160, pero se puede reiniciar o cerrar por inactividad | `uva`: el más barato, sin ejercicio y 3 días |

> **Para la IA**
> - Cada máquina corre el piloto (paso 5) **en su propio mundo** y elige su N con sus propios tiempos.
> - Portátil: enchufado, plan de energía de máximo rendimiento, suspensión desactivada y bien ventilado. Revisa cada
>   2 horas que la velocidad no caiga por temperatura.
> - Cada máquina hace commit y push solo de su carpeta (`docs/experimentos/final_*` de su mundo), en su propia rama
>   (`pruebas-finales-<mundo>`). Al final se fusionan las tres ramas: no tocan los mismos archivos.
> - La sesión en la nube debe relanzar su corrida si el contenedor se reinicia. Es reanudable, pero no corre mientras
>   está cerrada, así que su mundo debe ser el que más fácil se recorta.

### 4.2 Alternativa recomendada: varias sesiones de Claude Code en la nube

Cada sesión en la nube es una máquina de 4 núcleos independiente. Con varias sesiones en paralelo, cada una a cargo de
**un mundo y un tramo de pacientes**, la capacidad crece con el número de sesiones. Por ejemplo, 12 sesiones son unos
48 núcleos: ≈ 1.900 núcleo·horas en 48 h, suficiente para unos 600 pacientes por mundo con la batería completa.

**Cómo se reparte.** Por paciente dentro de cada mundo: la sesión `mgipsim-2` corre los pacientes 100 a 199 de
mGIPsim, con **todas** las estrategias de la batería. Así cada paciente y día queda entero en una sola máquina y la
comparación pareada no se mezcla. El paciente `k` es siempre el mismo, sin importar qué sesión lo corra, porque su
semilla depende solo de `k`.

> **Para la IA (preparación, una sola vez, en una sesión)**
> 1. Haz los pasos 1, 2, 3 y 6.1 en la rama `pruebas-finales` y haz push.
> 2. Agrega a `scripts/bench.py` las opciones `--desde K --hasta M`, para correr solo los pacientes `K ≤ k < M`
>    de un mundo, y guarda cada tramo en su propia carpeta:
>    `docs/experimentos/final_TX/<mundo>_<K>-<M>/runs.csv`.
> 3. Escribe `pruebas_finales/unir.py`, que junte los `runs.csv` de todos los tramos de una prueba en
>    `docs/experimentos/final_TX/runs.csv`. Antes de juntar, debe revisar que no haya pacientes repetidos ni
>    encabezados distintos. `--reporte` trabaja sobre el archivo unido.
> 4. Escribe `pruebas_finales/correr_tramo.sh <mundo> <K> <M>`, que corra toda la batería (en el orden de
>    prioridad del paso 7) para ese tramo.
>
> **Para la IA (cada sesión trabajadora)**
> 1. Crea la rama `pruebas-finales/<mundo>-<K>-<M>` desde `pruebas-finales` y corre el piloto solo si es la primera
>    sesión de su mundo.
> 2. Lanza `setsid nohup bash pruebas_finales/correr_tramo.sh <mundo> <K> <M> > ... 2>&1 &`. Deja una espera en
>    segundo plano de a lo más 2 horas que despierte a la sesión, y repítela: eso mantiene la sesión activa y permite
>    relanzar si el contenedor se reinicia.
> 3. Cada vez que despierte: revisa el log, haz commit y push de la carpeta de su tramo y vuelve a lanzar la espera.
>    Si el proceso murió, relánzalo: reanuda donde quedó.
> 4. Al terminar, haz push y deja un resumen de una línea: tramo, días simulados y errores.
>
> **Al final**: en una sesión, fusiona todas las ramas de tramo en `pruebas-finales`, sin conflictos porque cada una
> tiene sus propias carpetas, corre `unir.py` y sigue con el paso 8.

Precauciones: cada sesión consume uso de la cuenta, aunque esperar cuesta poco; puede haber un límite de sesiones
simultáneas; y un contenedor puede reiniciarse. Empieza con pocas sesiones (por ejemplo, una por mundo), revisa que
avancen bien durante las primeras 2 horas y recién entonces agrega más.

---

## 5. Piloto: medir y elegir cuántos pacientes

Lo que ya medimos con 4 núcleos:

| Qué | Costo |
|---|---|
| Un día del MPC final, mundo de Deichmann, noche tranquila | ≈ 50 núcleo·segundos |
| Un día de una calculadora | unos pocos núcleo·segundos |
| Calibrar las calculadoras de un paciente de la cohorte | ≈ 13 núcleo·minutos |
| Preparar una persona de UVA/Padova o mGIPsim (titulación, historial de 28 días y ajuste del gemelo) | algunos minutos; **sin medir** |

**Estimación de presupuesto.** Con $C$ núcleos, 48 h y 85 % de uso efectivo hay
$48 \cdot C \cdot 0{,}85$ núcleo·horas. Para un paciente, en un mundo, con $D$ días y $V$ variantes del MPC:

$$\text{costo por paciente} \approx \text{preparación} + D\,(V \cdot 50\ \text{s} + 4 \cdot 3\ \text{s}).$$

Con $D=5$ (un día por tipo de sesión), $V=10$ y 13 min de preparación da ≈ 0,9 núcleo·horas por paciente y mundo,
y ≈ 2,8 núcleo·horas por paciente en los tres mundos.

| Núcleos | Núcleo·horas en 48 h | Pacientes por mundo, tres mundos con $V=10$ y $D=5$ |
|---|---|---|
| 16 | 650 | ≈ 230 |
| 32 | 1.300 | ≈ 460 |
| 64 | 2.600 | ≈ 930 |
| 96 | 3.900 | ≈ 1.000, con holgura |

**Recomendación**: 300 pacientes por mundo como objetivo base. Si el piloto confirma estos costos y la máquina tiene
64 núcleos o más, sube a 500 y después a 1.000, **agregando pacientes** a lo ya corrido. Todo es reanudable y los
primeros pacientes son siempre los mismos.

> **Para la IA**
> 1. Corre un piloto con días de **ajuste**, de 5 pacientes por mundo, 1 día por tipo de sesión y todas las variantes
>    de la batería (paso 6), con `--procesos` del paso 4. Usa `/usr/bin/time -v` y guarda el log en
>    `pruebas_finales/piloto.log`.
> 2. Calcula, por mundo, los núcleo·segundos por día de cada variante y el costo de preparar a una persona. Escríbelo
>    en la bitácora.
> 3. Con la fórmula de arriba, elige $N$ entre 100, 300, 500 y 1.000: el mayor que deje **25 % de holgura** dentro de
>    las 48 h. Si ni 100 cabe, recorta variantes de prioridad C, después B, y después días.
> 4. Escribe en la bitácora el $N$ elegido y el cálculo. Borra el experimento del piloto: no es parte de los resultados.

---

## 6. La batería de pruebas

Son las mismas pruebas que hicimos con pocos pacientes. La **prioridad** decide el orden y qué se recorta si falta
tiempo: A es imprescindible, B importante y C deseable.

| ID | Prueba | Tipo | Mundos | Estrategias, todas con noche tranquila | Prior. |
|---|---|---|---|---|---|
| T1 | **Base**: MPC contra calculadoras | Desempeño | los 3 | reglas 500/1800, habitual titulada, calibrada, calculadora inteligente, `MPC final` (o `MPC final anclado`) | A |
| T2 | **Rescate fijo** de 15 g contra cantidad elegida por el MPC | Mejora | los 3 | `MPC final` contra `MPC mejor` | A |
| T3 | **Noche**: despertares y tope de 0,1 rescates nocturnos esperados | Realismo | los 3 | `MPC final`, `MPC final · ≤ 0,1 rescates nocturnos` | A |
| T4 | **Anuncio del ejercicio**: al inicio del día, 45 min antes o sin anunciar | Robustez | cohorte, mgipsim | `MPC final` y calculadora inteligente, 3 formas de anuncio | A |
| T5 | **Qué anunciar**: todo, o solo hora y tipo | Realismo | cohorte, mgipsim | `MPC final` con `session_info` completo o solo hora y tipo | B |
| T6 | **Desvíos**: la sesión no ocurre o se atrasa | Robustez | cohorte, mgipsim | `MPC final` y calculadora inteligente | B |
| T7 | **Límite de 6 %** por decisión | Sensibilidad | los 3 | `MPC final · TBR ≤ 6 %` | B |
| T8 | **Comidas corridas u omitidas** | Robustez | cohorte, uva | `MPC final` con el plan de comidas alterado | B |
| T9 | **Otro sensor**, con más retardo y ruido | Robustez | cohorte | `MPC final` y calculadora inteligente con 2 sensores | C |
| T10 | **Calculadora que no despierta de noche**, sin alarma ni rescates después de las 22:30 | Comparador | los 3 | calculadora inteligente sin noche | C, si ya está implementada |

**Días**: en `cohorte` y `mgipsim`, 1 día por tipo de sesión (5 días por paciente); en `uva`, 3 días sin ejercicio.
T4 a T6 usan solo días con ejercicio (4 tipos).

> **Para la IA**
> 1. **Presets**: `scripts/bench.py` solo corre estrategias por nombre. Cada variante de la tabla debe existir en
>    `mpc/presets.py`, con el mismo `cfg` que se usó en `scripts/fase3.py` o en los scripts de ejercicio. Copia los
>    valores exactos, no los reinventes. Prueba con `pytest` que cada preset nuevo coincide con su definición original.
> 2. **Ejercicio (T4 a T6)**: los scripts de la rama de ejercicio usan `run_day(session_lead=..., session_info=...)` y
>    solo el mundo de Deichmann. Generalízalos para que reciban `--mundo cohorte|mgipsim` y `--pacientes N`, o
>    expón esas opciones como variantes del corredor. Mide también la **ventana del ejercicio**: desde que empieza la
>    sesión hasta 4 h después de que termina.
> 3. **Una carpeta por prueba y mundo**: `docs/experimentos/final_T1/` y así con cada una, con la columna `mundo` en
>    `runs.csv`.
> 4. Revisa que T1 a T3 compartan los mismos días para poder compararlas. El corredor recorre por día primero, así
>    que si se corta, todas las estrategias quedan con los mismos días.

---

## 7. Correr

Orden: primero la prioridad A en los tres mundos, después la B y al final la C. Dentro de cada prueba, los pacientes
se agregan de a tramos: 100, después 300, después el N elegido. Así, si el tiempo se acaba, hay resultados completos
con menos pacientes en vez de resultados a medias.

```bash
# ejemplo: T1 en mGIPsim con 300 pacientes, 1 día por tipo de sesión, días de evaluación
setsid nohup python scripts/bench.py --experimento final_T1 --mundo mgipsim --cohorte-mgipsim 300 \
  --estrategias "calculadoras;MPC final anclado" --dias 1 --semillas evaluacion --procesos 62 \
  > pruebas_finales/logs/T1_mgipsim.log 2>&1 &
```

> **Para la IA**
> 1. Escribe `pruebas_finales/correr.sh`, que lance las pruebas en el orden de arriba, de a una para no repartir los
>    núcleos, y con un log por prueba en `pruebas_finales/logs/` (fuera de git si pesa más de unos MB).
> 2. Lánzalo con `setsid nohup bash pruebas_finales/correr.sh > pruebas_finales/logs/correr.log 2>&1 &` para que
>    sobreviva si se cierra la terminal. Si la máquina se reinicia, vuelve a lanzarlo: cada prueba sigue donde quedó.
> 3. Cada 2 horas revisa el avance (la cuenta «k/N» del log), anota en la bitácora la velocidad y la hora estimada de
>    término, y haz commit y push de `docs/experimentos/final_*`.
> 4. Si la hora estimada pasa de las 44 h, detente al terminar la prueba en curso y recorta según la prioridad
>    (paso 5.3). No cortes una prueba a la mitad de un tramo de pacientes.
> 5. Si aparece un `Traceback`, no lo ignores: corrige, anota y relanza. El corredor reanuda.

---

## 8. Analizar

> **Para la IA**
> 1. Para cada prueba y mundo, genera la tabla con `python scripts/bench.py --experimento final_TX --reporte`.
>    Debe reportar TIR, bajo 70 promedio y del peor 10 % de los pacientes, bajo 54, rescates, colaciones, bolos y
>    Δ TIR con intervalo de 95 %. En la noche agrega despertares por 100 noches y noches con algún despertar; en el
>    ejercicio, bajo 70 en la ventana del ejercicio.
> 2. Separa por subgrupo: perfil de ejercicio en `cohorte`, grupo de edad en `uva` y tipo de sesión en `mgipsim`.
> 3. Escribe `docs/resultados_pruebas_finales.md` con una sección por prueba que diga qué se preguntaba, la tabla,
>    la respuesta en una frase y si confirma o contradice lo que vimos con pocos pacientes. Cita el documento anterior
>    (`docs/experimentos_y_objetivos.md`).
> 4. Haz dos figuras como las de `scripts/informe_final_figuras.py`: TIR contra bajo 70 por mundo, y Δ TIR por
>    subgrupo.
> 5. Actualiza `docs/tareas_pendientes.md` y `docs/experimentos_y_objetivos.md` con lo que cambió.
> 6. **No declares un resultado como «mejor» sin su intervalo.** Con cientos de pacientes los intervalos se
>    achican: distingue entre diferencias estadísticamente claras y diferencias clínicamente relevantes, como menos
>    de 1 punto de TIR.

---

## 9. Lista de entrega

- [ ] Rama `pruebas-finales` con las tres ramas fusionadas y `pytest` en verde.
- [ ] Anclaje de la calculadora implementado y probado en días de ajuste (paso 2).
- [ ] Cohortes de UVA/Padova y de mGIPsim de tamaño N, reproducibles (paso 3).
- [ ] Piloto medido y N justificado en `pruebas_finales/BITACORA.md` (paso 5).
- [ ] Pruebas A completas en los tres mundos; B y C hasta donde alcanzó el tiempo.
- [ ] `docs/resultados_pruebas_finales.md` y sus figuras.
- [ ] Commit y push de todo, sin datos de participantes ni credenciales.
