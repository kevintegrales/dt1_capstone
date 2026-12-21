# Simuladores externos: UVA/Padova, mGIPsim y cómo agregar otros

El MPC planifica con el gemelo de **Deichmann**. Si la persona «real» que lo evalúa es del mismo modelo, la
evaluación es optimista: el planificador conoce la forma de las ecuaciones que lo juzgan («crimen inverso»). Por
eso el corredor común (`mpc/bench.py`) tiene mundos cuyas personas son de **otros modelos**, con el mismo
protocolo «como en la práctica» (`mpc/practice.py`):

1. persona fija del otro modelo;
2. terapia habitual titulada semana a semana (reglas 500/1800 ajustadas);
3. historial de 28 días con esa terapia (lo que quedaría en la plataforma);
4. gemelo de Deichmann ajustado **solo** con ese historial;
5. calculadoras de la práctica (reglas, habitual, calibrada en el gemelo, inteligente) y MPC, todos en los
   mismos días (comparación pareada contra la mejor calculadora).

| Mundo (`--mundo`) | Modelo de la persona | Personas | Ejercicio | Tipos de día | Código |
|---|---|---|---|---|---|
| `deichmann` | Deichmann + efectos ocultos del mundo de prueba | 6 | sí (counts/min) | 5 | `mpc/virtual_patients.py` |
| `cohorte` | ídem, sorteados alrededor de los 6 | hasta 300 | sí | según perfil | `mpc/virtual_patients.py` |
| `uva` | UVA/Padova 2008 (simglucose, MIT) | 30 (10 niños, 10 adolescentes, 10 adultos) | no | 1 (sin ejercicio) | `mpc/uva_padova.py` |
| `mgipsim` | Hovorka extendido de py-mgipsim (GPL-3.0) | 20 del original + cohorte sorteada | **sí (por FC)** | 5 | `mpc/mgipsim.py` |

## mGIPsim (py-mgipsim)

[py-mgipsim](https://github.com/illinoistech-itm/py-mgipsim) (Illinois Tech) simula 20 adultos virtuales con DT1
con el modelo de Hovorka (2004) extendido: sensibilidad a la insulina no lineal en hipo e hiperglicemia,
captación del sistema nervioso, aclaramiento renal, carbohidratos lentos y rápidos, y **ejercicio a través de la
frecuencia cardíaca** (efecto rápido, de alta intensidad y prolongado sobre la producción y la utilización de
glucosa).

### Qué se copió y cómo se verificó

- `mpc/mgipsim.py` copia las ecuaciones de `pymgipsim/VirtualPatient/Models/T1DM/ExtHovorka/Model.py` y el paso
  RK4 de `pymgipsim/ODESolvers/ode_solvers.py` (paso de 1 min, entradas constantes en el paso, Q1 acotado a
  [VG, 32·VG] como en el original). Se compila con numba para un paciente.
- `mpc/data/mgipsim/Patient_*.json` son las 20 fichas del original (parámetros del modelo y datos demográficos:
  peso, basal, CR, factor de corrección, FC de reposo, HbA1c). `mpc/data/mgipsim/LICENSE` es su licencia.
- No se importa el paquete original: fija versiones de numba/scipy y trae dependencias que el proyecto no usa
  (streamlit, bokeh, py_agata, qpsolvers…).
- **Verificación**: `reference/mgipsim/verificar_port.py` integra 24 h de tres pacientes (comida, bolo, ejercicio,
  bolo de más con hipoglicemia y rescate) con el código original y con la copia. La mayor diferencia en los 16
  estados es ≤ 1e-15 (commit `b985f8c` del original). `tests/test_mgipsim.py` fija esos valores.

```bash
git clone https://github.com/illinoistech-itm/py-mgipsim.git /ruta/py-mgipsim
python reference/mgipsim/verificar_port.py /ruta/py-mgipsim
```

### Cómo vive un día una persona de mGIPsim (`MGIPsimWorld`)

| Elemento | Decisión | Por qué |
|---|---|---|
| Basal | la de la ficha (U/h), constante | es la del equilibrio a 6 mmol/L (108 mg/dL); el estado inicial es ese equilibrio (`Model.preprocessing`) |
| Comidas | carbohidratos **lentos** (`tmaxG`) repartidos en 30–60 min (sorteo con la semilla del día) | `meal_duration` del escenario por defecto del original |
| Colaciones y colaciones no anunciadas | carbohidratos **rápidos** (`tmaxGFast`) en 5 min | el original trata los *snacks* como rápidos (5–15 min) |
| Rescates | rápidos, en 1 min | como el rescate de 15 g del controlador SAPT del original |
| Bolo | en un minuto | como el original |
| Ejercicio | la sesión real (counts/min del reloj) → %VO2máx (ec. 12 de Deichmann) → FC con Swain y Leutholtz invertida, con la FC de reposo y máxima de la ficha; fuera de las sesiones, FC de reposo | el modelo recibe FC; el MPC sigue viendo counts/min del reloj, como con las otras personas |
| Sensibilidad día a día | `kb1`, `kb2`, `kb3` × e^{N(0, 0,12²)} | análogo a `Vmx`, `kp3` (UVA) y `p3` (Deichmann) |
| CGM | sensor del mundo de prueba (`TEST_SENSOR`) sobre la glucosa intersticial (`IG`) | igual que en los otros mundos |
| Glucosa evaluada | plasma, Q1/VG × 18 mg/dL | igual que el original (1 mmol/L = 18 mg/dL) |
| Biodisponibilidad | `AG = 0,8` del modelo (se ignora la `f` de cada comida del plan) | es un parámetro del modelo, como en UVA/Padova |

### Lo que se sabe de la persona (paciente base)

Como en UVA/Padova, el paciente base solo da lo que se sabría de la persona: **peso, basal y carbohidratos del
día**. Los parámetros de Deichmann parten de la población (T1D-V1) con Gb = 108 mg/dL, y el gemelo se ajusta con
el historial.

- Carbohidratos del día: **3 g/kg/día** (`DAILY_CARBS_PER_KG`; ≈ 185–265 g en estos adultos). Es un supuesto del
  equipo: las fichas no traen la dosis diaria total (en UVA/Padova se usó (TDI − basal) × CR) y el escenario por
  defecto del original usa 260–400 g/día, mucho más que el resto de los mundos. Se puede revisar en
  `mpc/mgipsim.py`.
- La CR y el factor de corrección de la ficha **no** se usan: la calculadora de cada persona sale de su
  historial, como en el resto del protocolo.

### Cohorte ampliada

`mgipsim_person(k)` (en `mpc/practice.py`): las personas 0–19 son los pacientes del original; desde la 20 se
sortean alrededor del paciente `k % 20` cambiando la sensibilidad a la insulina (`kb1–3` × e^{N(0, 0,3²)}), la
producción de glucosa (`EGP0`, sd 0,15) y los tiempos de absorción (`tmaxI`, `tmaxG`, sd 0,15). La basal se
recalcula para que el equilibrio siga en 6 mmol/L (`basal_equilibrium`, la fórmula del original). La misma `k` da
siempre la misma persona (semilla 740 000 + k).

### Semillas

| Uso | Semillas |
|---|---|
| Índice de la persona | 200 + k (UVA/Padova usa 100–149, Deichmann 0–59) |
| Días de evaluación | 830 000 + 1000 · índice + 100 · tipo de sesión + día |
| Días de ajuste | 860 000 + … |
| Titulación e historial | las de `mpc/practice.py` (710 000+, 720 000+) con el índice de la persona |

### Diagnóstico: el gemelo de Deichmann no logra imitar a las personas de mGIPsim

Resumen de 2 páginas con figura: [`compatibilidad_mpc_mgipsim.pdf`](compatibilidad_mpc_mgipsim.pdf) (fuente en `compatibilidad_mpc_mgipsim.md`, figura con `scripts/control_mpc/mgipsim_compatibilidad.py`).

En una prueba de humo, la calculadora calibrada en el gemelo fue unas 5 veces más agresiva que la habitual
titulada y dejó mucha hipoglicemia. Se revisó con 4 personas (insulina lenta y rápida), comparando con lo que de
verdad funciona en cada persona mGIPsim: un barrido del ICR con la calculadora en 6 días sin ejercicio (semillas
990 000+, distintas de las de evaluación). Nada de esto quedó en `resultados/`.

| Persona | `tmaxI` [min] | Caída de glucosa a las 4 h por 1 U (mGIPsim / gemelo) [mg/dL] | ICR titulado | ICR calibrado en el gemelo | Mejor ICR en la persona (TIR / bajo 70) | Calculadora del gemelo en la persona (TIR / bajo 70) |
|---|---|---|---|---|---|---|
| mgipsim 1 | 114 | −15,8 / −2,2 | 15,5 | 3,2 | 15 (91 % / 0,6 %) | 32 % / 68 % |
| mgipsim 3 | 84 | −27,6 / −7,1 | 14,1 | 16,7 | 15–17,5 (89 % / 5 %) | 86 % / 5 % |
| mgipsim 7 | 122 | −10,6 / −0,7 | 11,5 | 1,8 | 12,5 (97 % / 2,5 %) | 16 % / 84 % |
| mgipsim 12 | 58 | −22,6 / −9,7 | 16,2 | 9,6 | 17,5 (89 % / 3 %) | 76 % / 23 % |

**Qué pasa.** No es un error de la copia del simulador (coincide con el original hasta 1e-15) ni del código del
MPC: el MPC y la calculadora confían en un gemelo que está mal ajustado. Los dos modelos son estructuralmente
distintos y el historial no alcanza para separar los efectos:

1. **La insulina de mGIPsim es lenta, larga y fuerte**: el efecto de 1 U llega a su máximo entre las 4 y las 6 h y
   sigue a las 8 h. En Deichmann (población) llega a su máximo cerca de las 3 h y se acaba a las 8 h.
2. **mGIPsim casi no tiene efectividad de la glucosa**: sin bolo, una comida de 50 g sigue 43–71 mg/dL arriba a
   las 8 h, porque la glucosa baja casi solo por la insulina. En Deichmann, `p1` la devuelve sola a Gb en 4–8 h.
3. **Identificabilidad**: en el historial el bolo siempre es proporcional a la comida. El ajuste puede explicar
   las curvas con comidas «chicas» (f ≈ 0,45–0,65) y una insulina débil (p3 3 a 30 veces menor que en la
   población, con Gb de 69 a 103 en vez de 108). Con un gemelo en el que la insulina casi no actúa, la calibración
   pide dosis enormes.

**Correcciones probadas** (mismas 4 personas):

- Ajustar el gemelo con `p1` fijo, con un resorte más fuerte sobre las comidas (f ≈ 0,9 ± 0,1), o con ambos, **no
  lo resuelve de forma pareja**: la respuesta a 1 U del gemelo sigue siendo de 3 a 18 veces más débil. Ayuda en una
  persona y empeora otra.
- **Acotar la calibración alrededor de la terapia titulada** (ICR y CF del gemelo recortados a × [0,8; 1,25] de la
  habitual) **funciona en las 4**: TIR de 84 a 93 % y bajo 70 de 4 a 10 %, en vez de 16–86 % y 5–84 %.

**Qué se puede hacer** (de más simple a más profundo):

1. **Anclar a lo observado**: que la calculadora calibrada y la política base del MPC no se alejen más de un
   margen de la terapia titulada, que sí se probó en la persona; y un tope de dosis del MPC relativo a esa terapia.
   Es barato y es lo que haría un equipo clínico.
2. **Validar el gemelo antes de usarlo**: pronóstico en días del historial que no se usaron para ajustar, y
   comparar el ICR y el CF que implica el gemelo con los titulados. Si se alejan demasiado, volver a la habitual.
3. **Dar al gemelo una insulina que se pueda ajustar**: un factor de tiempo sobre `k1`–`k4` (duración de la acción)
   ajustado con el historial, o tomado del tipo de insulina de la persona. Ataca la causa principal; falta probarlo.
4. **No ajustar mGIPsim para que se parezca al gemelo**: justamente sirve para medir qué pasa cuando el modelo del
   MPC está mal especificado.

## Correr las simulaciones

Las corridas con mGIPsim que respaldan el informe están en `resultados/prueba_final/`. Para correr otras: la primera corrida de cada persona hace
la titulación, el historial y el ajuste del gemelo (minutos por persona) y lo guarda en
`datos_locales/mgipsim_gemelo/` (caché local, git la ignora).

```bash
# las calculadoras y el MPC elegido con las 20 personas del original, 2 días por tipo de sesión
python scripts/control_mpc/bench.py --experimento mgipsim --mundo mgipsim --estrategias "calculadoras;MPC mejor" --dias 2

# prueba rápida: 2 personas, 1 día por tipo
python scripts/control_mpc/bench.py --experimento mgipsim_prueba --mundo mgipsim --pacientes 2 --dias 1

# cohorte ampliada: 20 del original + 80 sorteadas
python scripts/control_mpc/bench.py --experimento mgipsim_cohorte --mundo mgipsim --cohorte-mgipsim 100 --dias 1

# resumen (todas las filas del experimento, por mundo)
python scripts/control_mpc/bench.py --experimento mgipsim --reporte
```

Para **comparar los simuladores** con las mismas estrategias, se corre el mismo `--estrategias` en un mismo
`--experimento` con cada `--mundo` (`deichmann`, `uva`, `mgipsim`): el resumen tiene una tabla por mundo, cada una
contra la mejor calculadora de ese mundo. `resultados/<experimento>/runs.csv` guarda un día por fila con la
columna `mundo`.

## Agregar otro simulador

1. **El modelo** en `mpc/<modelo>.py`: un mundo con la interfaz de `mpc.closed_loop.SimWorld`
   (`read(t)`, `ac(t0, t1)`, `add_bolus(t, U)`, `add_carbs(t, g, tau, kind)`, `finish(n)`), que reciba
   `(parámetros, plan, rng, sd de la sensibilidad día a día, sensor=)`. Copiar la licencia del original en
   `mpc/data/<modelo>/` y agregar sus datos a `package-data` en `pyproject.toml`.
2. **Las personas** en `mpc/practice.py`: una función que arme `Person(..., external="<modelo>", ext={...})` con un
   índice propio (para las semillas), los tipos de día que puede vivir (`sessions`) y un paciente base con peso,
   basal y carbohidratos del día; y el mundo en `EXTERNAL_WORLDS["<modelo>"]`.
3. **El mundo del corredor** en `mpc/bench.py`: una subclase de `ExternalWorld` con `name`, `bases` (semillas
   nuevas), `sessions`, `cache_name`, la lista de sujetos y `make_person`; y su entrada en `WORLDS`. Opcional: el
   título en `WORLD_TITLE` de `scripts/control_mpc/bench.py`.
4. **La verificación**: un script en `reference/<modelo>/` que compare la copia con el código original y una
   prueba en `tests/` con esos valores.

## Licencia

py-mgipsim se publica con licencia **GPL-3.0** (copia en `mpc/data/mgipsim/LICENSE`). `mpc/mgipsim.py` y las
fichas de los pacientes son obras derivadas: si el repositorio se distribuye, esa parte queda sujeta a la GPL-3.0
(el resto del proyecto no tiene licencia declarada). UVA/Padova (simglucose) es MIT.
