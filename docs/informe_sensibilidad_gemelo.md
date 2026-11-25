# Sensibilidad de la personalización del gemelo digital

<style>body { font-size: 9.6pt; line-height: 1.38; } table { font-size: 8.4pt; } h2 { margin-top: 12pt; } img { max-width: 100%; }</style>

Análisis de sensibilidad de los hiperparámetros con que se **personaliza** el gemelo (el modelo de Deichmann
ajustado al historial de cada persona). Los números salen de `scripts/sensibilidad_gemelo.py`; las tablas completas
están en [`resultados_sensibilidad_gemelo.md`](resultados_sensibilidad_gemelo.md). Todos los resultados son **en
simulación**; ninguno es una prueba clínica.

**Resumen.**

- Los dos hiperparámetros que más importan son **ajustar $p_1$** y **comparar con el CGM usando el retardo del
  sensor**. Fijar $p_1$ en el valor de población sube el error de la dosificación de 13 % a 71 % (+41 pp), y quitar
  el retardo lo sube en +11 pp. La configuración actual hace bien las dos cosas.
- El **resorte sobre la absorción de las comidas** ($\sigma_{\ln\tau}$) es el factor que más mueve el pronóstico.
  Apretarlo de 0,4 a 0,2 baja el error a 120 min en 4,3 mg/dL (mejora en 11 de 12 personas), pero sube algo el
  error de la dosificación (+2 pp, peor en 9 de 12).
- Hay un **conflicto entre pronosticar y dosificar**: lo que mejora el pronóstico (fijar $p_1$, quitar el retardo,
  apretar el resorte de $\tau_m$) tiende a empeorar el modelo de la insulina. No se puede elegir la configuración
  del gemelo mirando solo el error de pronóstico.
- **No importan:** el resorte sobre $p_3$, el número de arranques del optimizador, y $f_{ref}$ y $\tau_{ref}$ dentro
  de rangos razonables. El tamaño de la ventana importa poco (7 días empeora la dosificación en 3 pp).
- El cribado de Morris (factores moviéndose a la vez) quedó **incompleto** (343 de 1200 ajustes); este informe se
  basa en el diseño de un factor a la vez.

## 1. Qué se estudia

### 1.1 El gemelo y su personalización

El gemelo es el modelo de Deichmann et al. (2023). De sus ~40 parámetros, la personalización ajusta solo los que se
pueden identificar con datos de CGM, bolos, comidas y actividad:

- $p_1$: efectividad de la glucosa (recuperación hacia $G_b$ sin insulina);
- $p_3$: ganancia de la acción de la insulina (la sensibilidad es $p_3/p_2$);
- $G_b$: glucosa basal;
- por cada comida, la fracción absorbida $f$ y el tiempo de máxima aparición $\tau_m$.

El ajuste es por mínimos cuadrados sobre el CGM (`t1dsim.fit.fit_days`), en **ventanas** de varios días con
$p_1$ y $p_3$ comunes. El gemelo final usa la mediana de las ventanas (`mpc.practice.fit_twin`). Como $f$ y
$\tau_m$ pueden compensar a $p_3$ (una subida grande se explica con más carbohidratos o con menos sensibilidad), se
agrega un **resorte** (término de máximo a posteriori) que los tira hacia valores de referencia:

$$
J(\theta) = \sum_k \big(\hat G_{\text{CGM}}(t_k;\theta) - G_{\text{CGM}}(t_k)\big)^2
+ \sigma_{\text{cgm}}^2 \sum_{j \in \text{comidas}} \left[\left(\frac{f_j - f_{ref}}{\sigma_f}\right)^2
+ \left(\frac{\ln \tau_j - \ln \tau_{ref}}{\sigma_{\ln\tau}}\right)^2\right]
\;\big[\,+\;\sigma_{\text{cgm}}^2 \left(\tfrac{\ln p_3 - \ln p_3^{ref}}{\sigma_{p_3}}\right)^2\big]
$$

### 1.2 Los hiperparámetros (grupo A)

| Factor | Qué controla | Valor actual | Niveles probados |
|---|---|---|---|
| Días por ventana | Cuántos días comparten $p_1$ y $p_3$ | 3 | 1, 2, 3, 5, 7 |
| $\sigma_f$ | Rigidez del resorte sobre $f$ | 0,3 | 0,1; 0,2; 0,3; 0,5; 1; sin resorte |
| $\sigma_{\ln\tau}$ | Rigidez del resorte sobre $\tau_m$ | 0,4 | 0,1; 0,2; 0,4; 0,7; 1 |
| $f_{ref}$ | Hacia dónde tira el resorte de $f$ | 1,0 | 0,7 a 1,3 |
| $\tau_{ref}$ | Hacia dónde tira el resorte de $\tau_m$ | 45 min | 25 a 75 min |
| $\sigma_{p_3}$ | Resorte sobre $p_3$ hacia la población | sin resorte | sin resorte; 0,25; 0,5; 1; 2 |
| Ajustar $p_1$ | Si $p_1$ se ajusta o queda en el valor de población | sí | sí, no |
| Retardo del sensor | Si el ajuste compara el CGM con la glucosa intersticial (con retardo de 10 min) o con la plasmática | sí | sí, no |
| Arranques | Puntos de partida del optimizador | 3 | 1, 3, 5 |
| Días de historial* | Cuántos días se usan para ajustar | 21 | 6, 12, 21 |

\* Es un dato, no un hiperparámetro; se incluye porque responde una pregunta práctica.

**`sigma_cgm` no es un factor propio.** Solo multiplica los resortes, así que lo único que importa es el cociente
$\sigma_{\text{cgm}}/\sigma_f$ (y lo mismo con $\sigma_{\ln\tau}$ y $\sigma_{p_3}$). Mover `sigma_cgm` equivale a
mover todos los $\sigma$ a la vez.

## 2. Metodología

### 2.1 Personas con verdad conocida

Para saber si un gemelo es bueno hay que conocer al paciente verdadero, así que se usan personas simuladas:

- **12 personas**, 2 por cada paciente base (5 niños del artículo y HUPA-0027). Sus $p_1$, $p_3$ y $G_b$ se sortean
  alrededor de los del paciente base y no cambian.
- Viven en el **mundo de prueba**: efectos que el gemelo no conoce (contrarregulación por glucagón, sensibilidad
  que varía en el día, absorción de insulina acelerada por el ejercicio, residuo anaeróbico), sensibilidad que cambia
  de un día a otro ($p_3 \cdot e^{\mathcal N(0,\,0{,}12^2)}$), colaciones sin anunciar (30 % de los días) y un sensor
  ruidoso.
- Cada una tiene su **terapia habitual titulada** (reglas del 500 y del 1800, ajustadas semana a semana) y
  **28 días de historial**, con lo que quedaría registrado en la plataforma: CGM, bolos, comidas con el error de la
  foto (25 %) y una hora aproximada, basal y actividad. Es el mismo protocolo de la validación «como en la práctica»
  (M27, `mpc/practice.py`).
- Las personas se sortearon con **semillas propias**, distintas de las de evaluación de las pruebas finales.

### 2.2 División de los datos

El gemelo se ajusta con los **días 1–21** y se evalúa en los **días 22–28**, que no vio. El ajuste parte siempre de
los valores de la población, no de los de la persona.

### 2.3 Métricas

Más bajo es mejor en todas.

1. **Error de la caída por 1 U** (dosificación). Desde el equilibrio, se inyecta 1 U y se mide la caída máxima de
   glucosa en 6 h, en el gemelo y en la persona verdadera:

   $$e_{cf} = \left|\ln \frac{\Delta G_{1U}^{\text{gemelo}}}{\Delta G_{1U}^{\text{verdad}}}\right|$$

   Es el «factor de corrección» del modelo, lo que usan la calculadora calibrada y el MPC para decidir dosis. Depende
   de $p_1$, $p_3$ y $G_b$ a la vez. Se reporta como porcentaje, $e^{e_{cf}} - 1$.
2. **Error de $p_3$**: $e_{p_3} = \left|\ln(\hat p_3 / p_3^{\text{verdad}})\right|$, también como porcentaje.
3. **Error del pronóstico** a $h$ = 30, 60, 120 y 240 min en los días de prueba. Cada 30 min se corrige el nivel del
   gemelo con la lectura del CGM y se predice $h$ minutos (`t1dsim.validation.horizon_forecast`, como lo usaría el
   MPC):

   $$\mathrm{RMSE}_h = \sqrt{\frac{1}{N_h}\sum_{k}\left(\hat G_{k+h\mid k} - G^{\text{CGM}}_{k+h}\right)^2}$$

4. **Error del ajuste**: RMSD dentro de la muestra (mediana de las ventanas). Se reporta solo como control, porque un
   ajuste más flexible siempre lo baja sin que el gemelo sea mejor.

### 2.4 Diseños

**Un factor a la vez.** Se cambia un factor y el resto queda en la configuración actual. Son 32 configuraciones ×
12 personas = 384 ajustes completos (unos 28 s cada uno). Muestra cómo responde el gemelo a cada perturbación, pero no
ve interacciones.

**Cribado de Morris.** Se recorren $r$ trayectorias en las que los 9 factores se mueven uno por uno, en orden
aleatorio, desde puntos de partida aleatorios; así cada efecto se mide con los demás factores en distintos valores.
Para el factor $i$, el efecto elemental en la trayectoria $j$ y sus resúmenes son:

$$
EE_i^{(j)} = Y\big(\theta^{(j)} + \Delta e_i\big) - Y\big(\theta^{(j)}\big), \qquad
\mu_i^* = \frac{1}{r}\sum_{j=1}^{r}\left|EE_i^{(j)}\right|, \qquad
\sigma_i = \operatorname{sd}_j\big(EE_i^{(j)}\big)
$$

con 4 niveles por factor y un salto $\Delta$ de 2 niveles. Un $\mu^*$ alto indica un factor importante, y un $\sigma$
alto, un efecto no lineal o que depende de los demás. Con $r = 10$ son 100 configuraciones (1200 ajustes).

### 2.5 Estadística

- **Comparaciones pareadas:** todas las configuraciones usan las mismas personas, días y ruido del sensor. Las
  diferencias se deben al hiperparámetro, no al azar.
- **Intervalos del 95 %** por *bootstrap* remuestreando **personas completas** (2000 réplicas), porque la unidad
  independiente es la persona y no la lectura.
- Además de la media se cuenta **en cuántas de las 12 personas** empeora cada métrica, porque una sola persona
  (HUPA-0027 · A) concentra buena parte del error (sección 3.1).

## 3. Resultados

### 3.1 La configuración actual

| Métrica | Media | Mediana | Peor persona |
|---|---|---|---|
| Error de la caída por 1 U | 13 % | 7 % | 88 % |
| Error de $p_3$ | 16 % | 11 % | 70 % |
| Pronóstico a 60 min [mg/dL] | 49,6 | 50,9 | 90,9 |
| Pronóstico a 120 min [mg/dL] | 58,0 | 58,3 | 114,2 |
| Pronóstico a 240 min [mg/dL] | 56,9 | 56,3 | 114,0 |
| Error del ajuste [mg/dL] | 14,4 | 14,1 | 16,9 |

- **La sensibilidad se recupera bien en la mayoría:** el error típico de $p_3$ es 11 %, con un sesgo medio de −5 %
  (el gemelo cree a la persona un poco menos sensible).
- **Un caso atípico:** HUPA-0027 · A tiene 88 % de error en la caída por 1 U y $p_3$ sobreestimado en 70 %. Sin ella,
  el error medio de la caída por 1 U baja a 8 %. Por eso se informan también la mediana y el conteo por persona.
- **El pronóstico es útil aunque su error sea alto.** Las personas, sobre todo las de niño 1, tienen oscilaciones
  grandes. Como referencia, la persistencia (suponer que la glucosa no cambia) tiene un RMSE de 82 mg/dL a 60 min y de
  113 a 120 min; el gemelo, 50 y 58.

### 3.2 Un factor a la vez

Diferencias medias pareadas contra la configuración actual. Positivo = peor. * = el intervalo del 95 % no incluye
el 0. «Peor en» cuenta las personas (de 12) en que la métrica empeora.

| Cambio | Caída por 1 U [pp] | Peor en | Error de $p_3$ [pp] | Peor en | Pronóstico 120 min [mg/dL] | Peor en |
|---|---|---|---|---|---|---|
| **No ajustar $p_1$** | **+41,3*** | 11 | +7,4 | 9 | −5,5* | 0 |
| **Sin retardo del sensor** | **+10,6*** | 10 | +15,2* | 11 | −4,3* | 4 |
| $\sigma_{\ln\tau}$ = 0,1 | +2,5 | 9 | −2,6 | 6 | **−8,4*** | 0 |
| $\sigma_{\ln\tau}$ = 0,2 | +1,8* | 9 | −4,2* | 4 | **−4,3*** | 1 |
| $\sigma_f$ = 0,1 | +2,1* | 8 | −7,5* | 0 | −1,1 | 7 |
| $\sigma_f$ = 0,2 | +0,5 | 9 | −3,9* | 1 | −1,4* | 4 |
| Sin resorte de comidas | +0,8 | 6 | +5,4* | 11 | +1,1 | 8 |
| Ventana de 7 días | +3,0* | 10 | −0,4 | 5 | −1,6 | 7 |
| Ventana de 1 día | +1,1 | — | −1,0 | — | +0,5 | — |
| $\tau_{ref}$ = 75 min | +0,3 | 8 | −2,8* | 4 | −1,8* | 2 |
| $f_{ref}$ = 0,7 | −0,2 | 5 | +4,7* | 10 | −1,6* | 3 |
| $\sigma_{p_3}$ = 0,25 | +1,5* | — | −1,2 | — | −0,5* | — |
| 1 arranque (en vez de 3) | −0,1 | — | −0,9* | — | −0,6* | — |
| 6 días de historial (en vez de 21) | +3,1 | 7 | +2,2 | 8 | −3,8* | 1 |

(«—»: no se calculó el conteo; el efecto medio es chico.)

![Un factor a la vez: dosificación](figuras/sensibilidad_gemelo_oat_dosis.png)

![Un factor a la vez: pronóstico](figuras/sensibilidad_gemelo_oat_pronostico.png)

### 3.3 Por qué pasa lo que pasa

**$p_1$.** Las personas tienen $p_1 \approx 0$ (como los niños del artículo) y el ajuste lo recupera. Si $p_1$ queda
en el valor de población ($0{,}0126\ \text{min}^{-1}$), el modelo devuelve sola la glucosa hacia $G_b$, y parte de lo
que hace la insulina se le atribuye a esa recuperación: la caída por 1 U queda muy mal. El pronóstico mejora porque,
con un sensor ruidoso y días muy variables, «volver a la media» es una buena apuesta a 2–4 h. Es un pronóstico mejor
por una razón que no sirve para dosificar.

**Retardo del sensor.** Sin el retardo de 10 min, el ajuste compara el CGM con la glucosa plasmática, que va
adelantada. Para cuadrar los tiempos distorsiona $p_3$ (+15 pp) y $G_b$ (−14 mg/dL respecto de la verdad, contra
+10 con el retardo). Otra vez el pronóstico mejora un poco, pero el modelo de la insulina empeora.

**Resorte sobre $\tau_m$.** La absorción verdadera de las comidas tiene una mediana de $\tau \approx 40$ min. Con el
resorte actual ($\sigma_{\ln\tau} = 0{,}4$), el ajuste deja a $\tau_m$ demasiado libre y lo lleva a valores cortos
(mediana de 30 min): usa comidas «rápidas» para explicar lo que en realidad son colaciones sin anunciar, errores de la
foto o cambios de sensibilidad. Como el gemelo predice los días nuevos con esa mediana, pronostica absorciones
demasiado rápidas. Apretar el resorte lleva la mediana a 34 min ($\sigma = 0{,}2$) y a 39 min ($\sigma = 0{,}1$), y el
pronóstico mejora en casi todas las personas. El costo: lo que $\tau_m$ ya no explica lo absorben otros parámetros, y
la caída por 1 U empeora un poco en 9 de 12.

**Resorte sobre $f$.** Apretarlo baja el error de $p_3$ en casi todas las personas (−3,9 pp con 0,2; −7,5 con 0,1),
porque $f$ deja de compensar a la sensibilidad. Quitarlo hace lo contrario (+5,4 pp, peor en 11 de 12): confirma la
decisión de la Fase 6 de usar el resorte. Su efecto en la caída por 1 U es chico.

**Lo que no importa.** El resorte sobre $p_3$ no ayuda: con $\sigma_{p_3} \geq 0{,}5$ no cambia nada, y con 0,25
empeora levemente la dosificación (coincide con `docs/rangos_parametros.md`). Con 1 arranque el resultado es igual que
con 3 o 5, es decir, el problema no tiene mínimos locales que importen y se puede ajustar 3 veces más rápido.

**Días de historial.** Con 6 días el pronóstico es algo mejor que con 21, aunque la dosificación es un poco peor y más
variable. Una explicación posible es que los días recientes representan mejor a la persona, pero las personas
simuladas no tienen deriva de la sensibilidad (cambia al azar cada día), así que no está explicado. Queda como
hipótesis.

## 4. Conclusiones y recomendaciones

1. **Mantener** ajustar $p_1$, el retardo del sensor y el resorte sobre las comidas. Son los factores con más
   efecto, y la configuración actual está del lado correcto en los tres.
2. **El criterio para elegir importa más que el valor.** Si el gemelo se usa para **dosificar** (calculadora calibrada
   y MPC), hay que mirar el error de la caída por 1 U y de $p_3$, no solo el RMSE del pronóstico. Los dos criterios se
   contradicen en los factores principales.
3. **Candidato a probar:** $\sigma_f = 0{,}2$ (baja el error de $p_3$ en 11 de 12 personas, casi sin costo en la caída
   por 1 U). Para $\sigma_{\ln\tau}$ hay una disyuntiva real: 0,2 mejora el pronóstico en 4 mg/dL a cambio de ~2 pp en
   la dosificación. Una salida es **separar el ajuste de la predicción**: ajustar con el resorte actual, pero predecir
   los días nuevos con una $\tau_m$ más cercana a la referencia. Habría que probarlo.
4. **Simplificar** donde no hay efecto: 1 arranque en vez de 3 (3 veces más rápido) y no usar el resorte sobre
   $p_3$.
5. Cualquier cambio debe **confirmarse** fuera del modelo del gemelo (UVA/Padova, mGIPsim) y en lazo cerrado. Recordar
   que el experimento del oráculo (M29) mostró que el modelo perfecto no le sube el TIR al MPC, así que estas mejoras
   del gemelo pueden no notarse en el TIR.

## 5. Limitaciones

- **12 personas, todas del mismo modelo que el gemelo.** Los efectos ocultos le agregan realismo, pero es la misma
  familia de ecuaciones; contra otra fisiología los resultados pueden cambiar.
- **Un factor a la vez no ve interacciones.** Por ejemplo, el efecto de $\sigma_{\ln\tau}$ podría depender de
  $\sigma_f$ o de la ventana. Para eso es el cribado de Morris.
- **Morris incompleto.** La corrida se detuvo en 343 de 1200 ajustes (unas 3 de 10 trayectorias), con muy pocos efectos
  por factor para calcular índices. Se puede retomar:
  `python scripts/sensibilidad_gemelo.py --procesos 4 --trayectorias 10` (unas 3 h más), o con `--trayectorias 5`
  (alrededor de 1 h).
- **Una persona atípica** (HUPA-0027 · A) pesa mucho en las medias; por eso se informan la mediana y el conteo por
  persona.
- La caída por 1 U es un resumen de la dosificación, no la dosificación misma. El efecto en el TIR y la hipoglicemia
  requeriría calibrar la calculadora en cada gemelo (unos 13 min por paciente y configuración).

## 6. Cómo reproducirlo

```bash
python scripts/sensibilidad_gemelo.py --procesos 4 --trayectorias 10   # ajustes (se puede cortar y retomar)
python scripts/sensibilidad_gemelo_reporte.py                         # tablas y figuras
```

- Resultados por (configuración, persona): `docs/experimentos/sensibilidad_gemelo/runs.csv`; las configuraciones, en
  `configs.json`.
- Las personas y sus historiales se guardan en `datos_locales/` (caché local que git ignora).
