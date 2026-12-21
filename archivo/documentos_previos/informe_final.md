# Informe final: gemelo digital y MPC para dosificar insulina en DT1

<style>body { font-size: 9.6pt; line-height: 1.38; } table { font-size: 8.2pt; } h2 { margin-top: 12pt; } img { max-width: 98%; } .k { background: #f4eefb; padding: 5pt 9pt; border-left: 3px solid #7a4fb5; }</style>

Capstone IMT2116 · noviembre de 2026. Todos los resultados de control son **simulados**: el asistente nunca dosificó
insulina a una persona. Los números salen de las simulaciones guardadas en `resultados/`; las tablas completas
están en los documentos `resultados_fase3.md` a `resultados_fase6.md`, y la lista de experimentos con lo que buscaba
cada uno, en [`experimentos_y_objetivos.md`](../experimentos_intermedios/experimentos_y_objetivos.md).

<div class="k">

**En una frase.** El MPC final iguala a la mejor calculadora de bolo en tiempo en rango en el mundo de prueba y en una
cohorte de 96 pacientes, le gana por 6,8 puntos en UVA/Padova, y en los tres casos lo hace con **menos hipoglucemia**
y con una carga que una persona real puede sostener (≤ 2 rescates, ≤ 6 bolos y ≤ 2 colaciones al día).

| Mundo | Mejor calculadora: TIR, bajo 70 (peor) | MPC final: TIR, bajo 70 (peor) | Δ TIR [IC 95 %] |
|---|---|---|---|
| Deichmann, 6 pacientes, 180 días de evaluación | 69,8 %, 3,6 % (5,4) | 69,3 %, 1,4 % (2,7) | −0,5 [−2,1; +1,2] |
| UVA/Padova, 15 personas, 60 días | 80,2 %, 1,7 % (5,1) | 86,9 %, 2,0 % (5,1) | +6,8 [+3,3; +11,1] |
| Cohorte virtual, 96 pacientes, 288 días | 69,7 %, 2,2 % (10,7) | 69,7 %, 1,1 % (10,3) | +0,1 [−0,8; +0,9] |

</div>

## 1. El problema y cómo se compara

Una persona con diabetes tipo 1 decide varias veces al día cuánta insulina inyectarse, cuándo comer una colación y
cuándo tomar un rescate de azúcar. La práctica habitual es una **calculadora de bolo**: $\text{bolo} =
\text{carbohidratos}/\text{ICR} + (G - G_\text{obj})/\text{CF} - \text{IOB}$. El proyecto propone un asistente que
decide con un **gemelo digital** de la persona y un **control predictivo (MPC)** que mira las próximas horas.

**Metas clínicas** (consenso internacional): tiempo bajo 70 mg/dL ≤ 4 %, bajo 54 ≤ 1 %, y, con eso cumplido, el mayor
tiempo en rango 70–180 (TIR). Se exigen también en el **peor paciente**, no solo en promedio. **Carga realista**: en
promedio ≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día. La regla de decisión fue siempre la misma: primero las metas
de hipoglucemia, después la carga, y recién entonces el TIR contra la mejor calculadora.

**Comparación justa.** Todas las estrategias viven los mismos días (mismas comidas, ejercicio y ruido). La diferencia
de TIR es pareada y su intervalo de 95 % remuestrea pacientes completos. Las ideas se eligieron en días de **ajuste**
y se confirmaron en días de **evaluación** con otras semillas. Desde la mitad del proyecto, toda prueba usa **noche
tranquila**: después de las 22:30 nadie revisa nada y solo actúa la alarma del sensor.

Comparadores: reglas 500/1800 y 500/1500; calculadora calibrada con el historial de cada paciente; y la **calculadora
inteligente** (calibrada, con stock realista de insulina y una regla de rescate con 3 lecturas), que fue la más fuerte
en el mundo de prueba. En UVA/Padova la más fuerte fue la terapia **habitual titulada** de cada persona.

## 2. El modelo

**Gemelo digital.** Modelo de Deichmann et al. (2023): 14 ecuaciones para insulina subcutánea, absorción de
carbohidratos en dos compartimentos, efecto del ejercicio y retardo del sensor. Se ajusta por persona con su historial.
Con datos reales de HUPA-UCM (10 personas), a 4 horas el gemelo pronostica mejor que la persistencia en las 10, y su
ventaja crece con el horizonte (`experimentos/hupa_ucm/pronostico.md`, `resultados_ventanas.md`).

**Estimación de estado.** Un filtro de Kalman *unscented* estima, con cada lectura del sensor, el estado
$z = (X, Q_1, Q_2, G_\text{cgm}, d, s)$: acción de la insulina, carbohidratos en el intestino, glucosa del sensor y
dos perturbaciones lentas ($d$, desvío de glucosa; $s$, cambio de sensibilidad).

**MPC.** En cada momento de decisión (comida, revisión, alarma, hora de dormir) el MPC:

1. Enumera acciones posibles $a$ (bolo, colación, rescate, esperar) y descarta las que el **escudo** prohíbe (dosis
   máximas, tiempo mínimo entre correcciones, stock disponible).
2. Simula cada acción con el gemelo en $N$ escenarios de incertidumbre (estado, sensibilidad, comida real) hasta un
   horizonte de 5 h, o hasta las 7:00 si es la hora de dormir. Después de la acción, el futuro usa una política base
   sin correcciones (*rollout*).
3. Elige la acción de menor costo esperado que cumple la restricción de hipoglucemia **certificada**:

$$
\min_a \ \mathbb{E}\big[J(a)\big] \quad \text{s.a.} \quad \widehat{\text{TBR}}_{70}(a) + t_{0{,}95}\,
\frac{\hat\sigma(a)}{\sqrt{N}} \le 4\,\%, \qquad \mathbb{E}[\text{rescates}(a)] \le 1{,}5 .
$$

Primero se filtra con 20 escenarios y las acciones que sobreviven se certifican con 200.

## 3. Del MPC base al MPC final

| Cambio | Por qué | Efecto |
|---|---|---|
| Restricción de tiempo bajo 70 ≤ 4 % por decisión, con cota t de Student | La meta clínica es de hipoglucemia; el promedio solo no basta | El MPC es la única estrategia que cumple las metas en el peor paciente del mundo de prueba |
| Alarma: sensor < 75 mg/dL en 3 lecturas seguidas | Una lectura sola es ruido del sensor | Menos rescates innecesarios |
| Topes de carga: ≤ 1,5 rescates esperados, ≤ 6 bolos y ≤ 2 colaciones al día, stock realista | Que una persona lo pueda seguir | Sin topes, el MPC llegaba a 73,7 % de TIR pero con 3,6 rescates al día |
| Rescate fijo de 15 g en la alarma (el MPC solo elige esperar o rescatar) | El MPC subestimaba la cantidad necesaria | +2,3 puntos de TIR sin más hipoglucemia; se sostiene en UVA/Padova |
| Noche tranquila en las pruebas | Nadie corrige mientras duerme | Casi no cambia el resultado (≤ 0,2 puntos de TIR) |

**Probado y descartado**: comidas habituales anticipadas, imputación de comidas no registradas, alarma de registro
faltante (detecta 38–45 % de los casos, pero no mejora el control) y el límite de 6 % (mejora el mundo de prueba pero
sube la hipoglucemia en UVA/Padova, peor persona 7,4 %). La planificación nocturna explícita está en la sección 5.

## 4. Resultados

![TIR contra tiempo bajo 70 en los tres mundos](../experimentos_intermedios/figuras/final_mundos.png)

**Mundo de prueba (Deichmann, días de evaluación).** El MPC final queda a −0,5 puntos de TIR de la calculadora
inteligente [−2,1; +1,2], pero con 1,4 % bajo 70 contra 3,6 %, peor paciente 2,7 % contra 5,4 %, y 1,6 rescates contra
2,2. Es la única estrategia que cumple metas y carga a la vez. Las calculadoras pierden las metas con sensores de otro
retardo o ruido; el MPC las mantiene con los seis sensores probados, y también cuando la persona come a otra hora u
omite comidas.

**UVA/Padova** (otra fisiología; gemelo y calculadoras ajustados solo con 28 días de historial). El MPC final logra
86,9 % de TIR contra 80,2 % de la terapia habitual titulada: +6,8 [+3,3; +11,1]. La hipoglucemia es similar (2,0 %
contra 1,7 %) y la peor persona queda en 5,1 % con ambas: **ninguna estrategia cumple la meta en esa persona**.

**Cohorte virtual** (96 pacientes sorteados alrededor de los seis originales, 3 días cada uno, tres perfiles de
ejercicio). Mismo TIR (+0,1 [−0,8; +0,9]) con la mitad del tiempo bajo 70 (1,1 % contra 2,2 %) y menos rescates.

![Cohorte por perfil de ejercicio](../experimentos_intermedios/figuras/final_cohorte.png)

Por perfil, el MPC gana 1,6 puntos de TIR en sedentarios [+0,3; +2,9] y queda igual o levemente abajo con ejercicio,
que es justo donde más reduce la hipoglucemia: en el perfil activo, 1,3 % contra 3,3 %, y la calculadora ya no cumple
la carga realista (2,6 rescates al día).

## 5. La noche

Se probó que el MPC planifique sabiendo que a las 22:30 toma su última decisión: un escudo más permisivo solo en esa
decisión, y un tope de 0,3 o 0,1 rescates nocturnos esperados. Un «despertar» es cualquier alarma después de las 22:30
(casi todas terminan en rescate). Mundo de Deichmann, 6 pacientes, 90 noches de ajuste por estrategia:

| Estrategia | Despertares por 100 noches | Noches con algún despertar | Bajo 70 de noche | Decisión al dormir distinta | TIR del día |
|---|---|---|---|---|---|
| Calculadora inteligente | 74 | 58 % | 2,8 % | — | 70,8 % |
| MPC final | 67 | 56 % | 1,0 % | — | 69,5 % |
| MPC final · ≤ 0,3 rescates nocturnos | 66 | 54 % | 0,8 % | 4 % | 69,5 % |
| MPC final · ≤ 0,1 rescates nocturnos | 63 | 52 % | 0,8 % | 7 % | 69,5 % |

El tiempo en rango no cambia, pero **las decisiones sí**: con el tope de 0,1, en 7 % de las noches el MPC pone menos
bolo de corrección al dormir (0,17 → 0,07 U en promedio), y eso baja los despertares (−3 por 100 noches, IC 95 %
[−8; 0]) y el tiempo bajo 70 nocturno, sin costo en el día. El escudo permisivo no cambió ninguna decisión. El efecto
es pequeño porque el MPC rara vez corrige a la hora de dormir: el rollout desde las 22:30 ya simulaba la noche sin
correcciones, así que la restricción de hipoglucemia ya la cubría en casi todas las noches. Los despertares que quedan
vienen de lo que el gemelo no anticipa (efectos ocultos del mundo de prueba). En días de evaluación (180 noches por estrategia) se
confirma la dirección, pero el efecto es aún menor: la decisión cambia en 5 % de las noches, los despertares bajan de
61 a 59 por 100 noches [−5; 0] y el tiempo bajo 70 nocturno queda igual (0,7 %). El tope de 0,1 no cuesta nada y queda
como punto de partida del trabajo de la noche; los números de «MPC final» de este informe son sin él. Con la mitad de
las noches con algún despertar (la calculadora inteligente también, 49 %), la noche es el principal pendiente.

## 6. Salvedades

- Todo el control es simulado. El gemelo se validó con datos reales solo como pronóstico.
- En UVA/Padova ninguna estrategia cumple la meta de hipoglucemia en la peor persona.
- La cohorte tiene 3 días por paciente; el dato del peor paciente es ruidoso. Son 96 pacientes porque calibrar las
  calculadoras cuesta unos 13 minutos de cómputo por paciente. Una cohorte más grande queda para después.
- El MPC usa 2 colaciones al día y más bolos que las calculadoras (4 contra 3); está dentro de la carga realista,
  pero es una exigencia distinta para la persona.
- Las calculadoras del mundo de prueba se calibraron con días regulares y con el sensor de siempre.

## 7. Cómo reproducir

| Qué | Comando |
|---|---|
| Mundo de prueba, días de ajuste o evaluación | `python archivo/scripts/fase3.py --dias 3 --noche-tranquila --bloques <bloque>` (con `--dias 6 --semillas evaluacion`) |
| Alarma de registro faltante | `python archivo/scripts/fase4_alarma.py` |
| UVA/Padova | `python archivo/scripts/fase5.py` |
| Cohorte | `python archivo/scripts/fase6.py` |
| Figuras de este informe | `python archivo/scripts/informe_final_figuras.py` |
| PDF | `bash scripts/pdf/build_pdf.sh informe_final` |

La versión final es el preset `MPC final` de `mpc/presets.py`, igual a `CURRENT_MPC` en `mpc/config.py`; un test
(`tests/test_mpc_stock_rescates.py`) verifica que coincidan. Las simulaciones se reanudan si se interrumpen.
