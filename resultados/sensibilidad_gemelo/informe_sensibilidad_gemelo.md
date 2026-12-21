# Sensibilidad de la personalización del gemelo digital

*Análisis de los hiperparámetros del ajuste (grupo A). Versión Markdown generada desde [`informe_sensibilidad_gemelo.tex`](informe_sensibilidad_gemelo.tex), la fuente del [PDF](informe_sensibilidad_gemelo.pdf); para cambiar el informe, editar el `.tex`.*

Análisis de sensibilidad de los hiperparámetros con que se **personaliza** el gemelo, es decir, el modelo de Deichmann ajustado al historial de cada persona. Los números salen de `scripts/gemelo/sensibilidad_gemelo.py`; las tablas completas están en `resultados/sensibilidad_gemelo/resultados_sensibilidad_gemelo.md`. Todos los resultados son **en simulación**; ninguno es una prueba clínica.

## Resumen

- Los dos hiperparámetros que más importan son **ajustar $p_1$** y **comparar con el CGM usando el retardo del sensor**. En el diseño de un factor a la vez, fijar $p_1$ en el valor de población sube el error de la dosificación de 13 % a 71 % ($+41$ pp) y quitar el retardo lo sube en $+11$ pp. En el cribado de Morris son también los dos primeros ($\mu^* = 38$ y $30$ pp), con efectos estables. La configuración actual hace bien las dos cosas.

- El tercer grupo en importancia es el **resorte sobre la absorción de las comidas**: $\sigma_{\ln\tau}$, $\tau_{\mathrm{ref}}$ y $\sigma_f$. Son los factores que más mueven el pronóstico y los únicos con **interacciones fuertes**: el efecto de cada uno depende de los otros. En promedio, un resorte más firme sobre $\tau_m$ y una $\tau_{\mathrm{ref}}$ cercana a la absorción verdadera ($\approx 40$ min) mejoran a la vez la dosificación, $p_3$ y el pronóstico.

- Alrededor de la configuración actual hay un **conflicto entre pronosticar y dosificar**: fijar $p_1$ mejora el pronóstico pero arruina el modelo de la insulina. No se puede elegir el gemelo mirando solo el error de pronóstico.

- **No importan**: el tamaño de la ventana, $f_{\mathrm{ref}}$, el resorte sobre $p_3$ y el número de arranques del optimizador (con 1 basta, y es 3 veces más rápido).

## Qué se estudia

### El gemelo y su personalización

El gemelo es el modelo de Deichmann et al. (2023). De sus cerca de 40 parámetros, la personalización ajusta solo los que se pueden identificar con datos de CGM, bolos, comidas y actividad:

- $p_1$: efectividad de la glucosa (recuperación hacia $G_b$ sin insulina);

- $p_3$: ganancia de la acción de la insulina (la sensibilidad es $p_3/p_2$);

- $G_b$: glucosa basal;

- por cada comida, la fracción absorbida $f$ y el tiempo de máxima aparición $\tau_m$.

El ajuste es por mínimos cuadrados sobre el CGM (`t1dsim.fit.fit_days`), en **ventanas** de varios días con $p_1$ y $p_3$ comunes; el gemelo final usa la mediana de las ventanas (`mpc.practice.fit_twin`). Como $f$ y $\tau_m$ pueden compensar a $p_3$ (una subida grande se explica con más carbohidratos o con menos sensibilidad), se agrega un **resorte** (término de máximo a posteriori) que los tira hacia valores de referencia: $$\begin{split}
J(\theta) = {} & \sum_k \big(\hat G_{\mathrm{CGM}}(t_k;\theta) - G_{\mathrm{CGM}}(t_k)\big)^2
+ \sigma_{\mathrm{cgm}}^2 \sum_{j} \left[\left(\frac{f_j - f_{\mathrm{ref}}}{\sigma_f}\right)^2
+ \left(\frac{\ln \tau_j - \ln \tau_{\mathrm{ref}}}{\sigma_{\ln\tau}}\right)^2\right] \\
& + \sigma_{\mathrm{cgm}}^2 \left(\frac{\ln p_3 - \ln p_3^{\mathrm{ref}}}{\sigma_{p_3}}\right)^2 ,
\end{split}$$ donde $j$ recorre las comidas y el último término (resorte sobre $p_3$) es opcional y está apagado por defecto.

### Los hiperparámetros (grupo A)

<div class="tabularx">

@l Y l l@ Factor & Qué controla & Actual & Niveles probados  
Días por ventana & Cuántos días comparten $p_1$ y $p_3$ & 3 & 1, 2, 3, 5, 7  
$\sigma_f$ & Rigidez del resorte sobre $f$ & 0,3 & 0,1; 0,2; 0,3; 0,5; 1; sin resorte  
$\sigma_{\ln\tau}$ & Rigidez del resorte sobre $\tau_m$ & 0,4 & 0,1; 0,2; 0,4; 0,7; 1  
$f_{\mathrm{ref}}$ & Hacia dónde tira el resorte de $f$ & 1,0 & 0,7 a 1,3  
$\tau_{\mathrm{ref}}$ & Hacia dónde tira el resorte de $\tau_m$ & 45 min & 25 a 75 min  
$\sigma_{p_3}$ & Resorte sobre $p_3$ hacia la población & sin resorte & sin resorte; 0,25; 0,5; 1; 2  
Ajustar $p_1$ & Si $p_1$ se ajusta o queda en el valor de población & sí & sí, no  
Retardo del sensor & Si el ajuste compara el CGM con la glucosa intersticial (retardo de 10 min) o con la plasmática & sí & sí, no  
Arranques & Puntos de partida del optimizador & 3 & 1, 3, 5  
Días de historial$^\dagger$ & Cuántos días se usan para ajustar & 21 & 6, 12, 21  

</div>

$^\dagger$ Es un dato, no un hiperparámetro; se incluye porque responde una pregunta práctica.

#### `sigma_cgm` no es un factor propio.

Solo multiplica los resortes, así que lo único que importa es el cociente $\sigma_{\mathrm{cgm}}/\sigma_f$ (y lo mismo con $\sigma_{\ln\tau}$ y $\sigma_{p_3}$). Mover `sigma_cgm` equivale a mover todos los $\sigma$ a la vez.

## Metodología

### Personas con verdad conocida

Para saber si un gemelo es bueno hay que conocer al paciente verdadero, así que se usan personas simuladas:

- **12 personas**, 2 por cada paciente base (5 niños del artículo y HUPA-0027). Sus $p_1$, $p_3$ y $G_b$ se sortean alrededor de los del paciente base y no cambian.

- Viven en el **mundo de prueba**: efectos que el gemelo no conoce (contrarregulación por glucagón, sensibilidad que varía en el día, absorción de insulina acelerada por el ejercicio, residuo anaeróbico), sensibilidad que cambia de un día a otro ($p_3 \cdot e^{\mathcal N(0,\,0{,}12^2)}$), colaciones sin anunciar (30 % de los días) y un sensor ruidoso.

- Cada una tiene su **terapia habitual titulada** (reglas del 500 y del 1800, ajustadas semana a semana) y **28 días de historial** con lo que quedaría registrado en la plataforma: CGM, bolos, comidas con el error de la foto (25 %) y una hora aproximada, basal y actividad. Es el mismo protocolo de la validación “como en la práctica” (M27, `mpc/practice.py`).

- Las personas se sortearon con **semillas propias**, distintas de las de evaluación de las pruebas finales.

### División de los datos

El gemelo se ajusta con los **días 1 a 21** y se evalúa en los **días 22 a 28**, que no vio. El ajuste parte siempre de los valores de la población, no de los de la persona.

### Métricas

Más bajo es mejor en todas.

1.  **Error de la caída por 1 U** (dosificación). Desde el equilibrio se inyecta 1 U y se mide la caída máxima de glucosa en 6 h, en el gemelo y en la persona verdadera: $$e_{cf} = \left|\ln \frac{\Delta G_{1U}^{\text{gemelo}}}{\Delta G_{1U}^{\text{verdad}}}\right| .$$ Es el “factor de corrección” del modelo, lo que usan la calculadora calibrada y el MPC para decidir dosis. Depende de $p_1$, $p_3$ y $G_b$ a la vez. Se reporta como porcentaje, $e^{e_{cf}}-1$, y las diferencias en puntos porcentuales (pp, $\times 100$).

2.  **Error de $p_3$**: $e_{p_3} = \left|\ln(\hat p_3 / p_3^{\text{verdad}})\right|$, también como porcentaje.

3.  **Error del pronóstico** a $h = 30, 60, 120$ y $240$ min en los días de prueba. Cada 30 min se corrige el nivel del gemelo con la lectura del CGM y se predice $h$ minutos (`t1dsim.validation.horizon_forecast`, como lo usaría el MPC): $$\mathrm{RMSE}_h = \sqrt{\frac{1}{N_h}\sum_{k}\left(\hat G_{k+h\mid k} - G^{\mathrm{CGM}}_{k+h}\right)^2} .$$

4.  **Error del ajuste**: RMSD dentro de la muestra (mediana de las ventanas). Es solo un control: un ajuste más flexible siempre lo baja sin que el gemelo sea mejor.

### Diseños

#### Un factor a la vez.

Se cambia un factor y el resto queda en la configuración actual: 32 configuraciones $\times$ 12 personas = 384 ajustes completos (unos 28 s cada uno). Muestra cómo responde el gemelo a cada perturbación, pero no ve interacciones.

#### Cribado de Morris.

Se recorren $r$ trayectorias en las que los 9 factores (todos menos los días de historial) se mueven uno por uno, en orden aleatorio, desde puntos de partida aleatorios; así cada efecto se mide con los demás factores en distintos valores. Para el factor $i$, el efecto elemental en la trayectoria $j$ y sus resúmenes son $$EE_i^{(j)} = \pm\Big[Y\big(\theta^{(j)} + \Delta e_i\big) - Y\big(\theta^{(j)}\big)\Big], \qquad
\mu_i^* = \frac{1}{r}\sum_{j=1}^{r}\left|EE_i^{(j)}\right|, \qquad
\mu_i = \frac{1}{r}\sum_{j=1}^{r}EE_i^{(j)}, \qquad
\sigma_i = \operatorname{sd}_j\big(EE_i^{(j)}\big),$$ donde $Y$ es la métrica promediada sobre las 12 personas y el signo hace que $EE_i > 0$ signifique que *subir* el factor empeora la métrica. Cada factor tiene 4 niveles y el salto $\Delta$ es de 2 niveles (2/3 de su rango). Un $\mu^*$ alto indica un factor importante; un $\sigma$ alto, un efecto no lineal o que depende de los demás. Se usaron $r = 5$ trayectorias: 50 configuraciones, 600 ajustes. Los niveles son:

<div class="center">

| Factor                             | Niveles de Morris                                   |
|:-----------------------------------|:----------------------------------------------------|
| Días por ventana                   | 1, 3, 5, 7                                          |
| $\sigma_f$ y $\sigma_{\ln\tau}$    | 0,1; 0,215; 0,464; 1 (escala logarítmica)           |
| $f_{\mathrm{ref}}$                 | 0,7; 0,9; 1,1; 1,3                                  |
| $\tau_{\mathrm{ref}}$              | 25; 41,7; 58,3; 75 min                              |
| $\sigma_{p_3}$                     | 0,25; 0,63; 1,59; 4 (4 equivale casi a sin resorte) |
| Ajustar $p_1$ y retardo del sensor | no, sí                                              |
| Arranques                          | 1, 2, 3, 5                                          |

</div>

### Estadística

- **Comparaciones pareadas**: todas las configuraciones usan las mismas personas, días y ruido del sensor; las diferencias se deben al hiperparámetro, no al azar.

- **Intervalos del 95 %** por *bootstrap* remuestreando **personas completas** (2000 réplicas en el diseño de un factor a la vez; 300 para $\mu^*$), porque la unidad independiente es la persona y no la lectura.

- Además de la media se cuenta **en cuántas de las 12 personas** empeora cada métrica, porque una sola persona (HUPA-0027 $\cdot$ A) concentra buena parte del error (sección <a href="#sec:actual" data-reference-type="ref" data-reference="sec:actual">3.1</a>).

## Resultados

### La configuración actual

| Métrica                        | Media | Mediana | Peor persona |
|:-------------------------------|------:|--------:|-------------:|
| Error de la caída por 1 U      |  13 % |     7 % |         88 % |
| Error de $p_3$                 |  16 % |    11 % |         70 % |
| Pronóstico a 60 min \[mg/dL\]  |  49,6 |    50,9 |         90,9 |
| Pronóstico a 120 min \[mg/dL\] |  58,0 |    58,3 |        114,2 |
| Pronóstico a 240 min \[mg/dL\] |  56,9 |    56,3 |        114,0 |
| Error del ajuste \[mg/dL\]     |  14,4 |    14,1 |         16,9 |

Gemelo con la configuración actual (12 personas).

- **La sensibilidad se recupera bien en la mayoría**: el error típico de $p_3$ es 11 %, con un sesgo medio de $-5$ % (el gemelo cree a la persona un poco menos sensible).

- **Un caso atípico**: HUPA-0027 $\cdot$ A tiene 88 % de error en la caída por 1 U y $p_3$ sobreestimado en 70 %. Sin ella, el error medio de la caída por 1 U baja a 8 %. Por eso se informan también la mediana y el conteo por persona.

- **El pronóstico es útil aunque su error sea alto**. Las personas, sobre todo las de niño 1, tienen oscilaciones grandes. Como referencia, la persistencia (suponer que la glucosa no cambia) tiene un RMSE de 82 mg/dL a 60 min y de 113 a 120 min; el gemelo, 50 y 58.

### Un factor a la vez

<div id="tab:oat">

|                                    |                      |         |                       |         |                              |         |
|:-----------------------------------|---------------------:|--------:|----------------------:|--------:|-----------------------------:|--------:|
|                                    | Caída por 1 U \[pp\] |         | Error de $p_3$ \[pp\] |         | Pronóstico 120 min \[mg/dL\] |         |
| Cambio                             |             $\Delta$ | Peor en |              $\Delta$ | Peor en |                     $\Delta$ | Peor en |
| **No ajustar $p_1$**               | $\mathbf{+41{,}3}$\* |      11 |              $+7{,}4$ |       9 |                   $-5{,}5$\* |       0 |
| **Sin retardo del sensor**         | $\mathbf{+10{,}6}$\* |      10 |           $+15{,}2$\* |      11 |                   $-4{,}3$\* |       4 |
| $\sigma_{\ln\tau} = 0{,}1$         |             $+2{,}5$ |       9 |              $-2{,}6$ |       6 |          $\mathbf{-8{,}4}$\* |       0 |
| $\sigma_{\ln\tau} = 0{,}2$         |           $+1{,}8$\* |       9 |            $-4{,}2$\* |       4 |          $\mathbf{-4{,}3}$\* |       1 |
| $\sigma_f = 0{,}1$                 |           $+2{,}1$\* |       8 |            $-7{,}5$\* |       0 |                     $-1{,}1$ |       7 |
| $\sigma_f = 0{,}2$                 |             $+0{,}5$ |       9 |            $-3{,}9$\* |       1 |                   $-1{,}4$\* |       4 |
| Sin resorte de comidas             |             $+0{,}8$ |       6 |            $+5{,}4$\* |      11 |                     $+1{,}1$ |       8 |
| Ventana de 7 días                  |           $+3{,}0$\* |      10 |              $-0{,}4$ |       5 |                     $-1{,}6$ |       7 |
| Ventana de 1 día                   |             $+1{,}1$ |       7 |              $-1{,}0$ |       5 |                     $+0{,}5$ |       7 |
| $\tau_{\mathrm{ref}} = 75$ min     |             $+0{,}3$ |       8 |            $-2{,}8$\* |       4 |                   $-1{,}8$\* |       2 |
| $f_{\mathrm{ref}} = 0{,}7$         |             $-0{,}2$ |       5 |            $+4{,}7$\* |      10 |                   $-1{,}6$\* |       3 |
| $\sigma_{p_3} = 0{,}25$            |           $+1{,}5$\* |      10 |              $-1{,}2$ |       2 |                   $-0{,}5$\* |       3 |
| 1 arranque (en vez de 3)           |             $-0{,}1$ |       6 |            $-0{,}9$\* |       3 |                   $-0{,}6$\* |       5 |
| 6 días de historial (en vez de 21) |             $+3{,}1$ |       7 |              $+2{,}2$ |       8 |                   $-3{,}8$\* |       1 |

Diferencias medias pareadas contra la configuración actual (positivo = peor). \*: el intervalo del 95 % no incluye el 0. “Peor en”: personas (de 12) en que la métrica empeora.

</div>

<figure>
<img src="figuras/sensibilidad_gemelo_oat_dosis.png" />
<figcaption>Un factor a la vez: cambio del error de la caída por 1 U (dosificación). Punto negro: configuración actual; banda: IC del 95 % de la diferencia pareada.</figcaption>
</figure>

<figure>
<img src="figuras/sensibilidad_gemelo_oat_pronostico.png" />
<figcaption>Un factor a la vez: cambio del error del pronóstico a 120 min.</figcaption>
</figure>

### Por qué pasa lo que pasa

#### $p_1$.

Las personas tienen $p_1 \approx 0$ (como los niños del artículo) y el ajuste lo recupera. Si $p_1$ queda en el valor de población ($0{,}0126\ \text{min}^{-1}$), el modelo devuelve sola la glucosa hacia $G_b$, y parte de lo que hace la insulina se le atribuye a esa recuperación: la caída por 1 U queda muy mal. El pronóstico mejora porque, con un sensor ruidoso y días muy variables, “volver a la media” es una buena apuesta a 2–4 h. Es un pronóstico mejor por una razón que no sirve para dosificar.

#### Retardo del sensor.

Sin el retardo de 10 min, el ajuste compara el CGM con la glucosa plasmática, que va adelantada. Para cuadrar los tiempos distorsiona $p_3$ ($+15$ pp) y $G_b$ ($-14$ mg/dL respecto de la verdad, contra $+10$ con el retardo). Otra vez el pronóstico mejora un poco, pero el modelo de la insulina empeora.

#### Resorte sobre $\tau_m$.

La absorción verdadera de las comidas tiene una mediana de $\tau \approx 40$ min. Con el resorte actual ($\sigma_{\ln\tau} = 0{,}4$) el ajuste deja a $\tau_m$ demasiado libre y lo lleva a valores cortos (mediana de 30 min): usa comidas “rápidas” para explicar lo que en realidad son colaciones sin anunciar, errores de la foto o cambios de sensibilidad. Como el gemelo predice los días nuevos con esa mediana, pronostica absorciones demasiado rápidas. Apretar el resorte lleva la mediana a 34 min ($\sigma = 0{,}2$) y a 39 min ($\sigma = 0{,}1$), y el pronóstico mejora en casi todas las personas. El costo: lo que $\tau_m$ ya no explica lo absorben otros parámetros, y la caída por 1 U empeora un poco en 9 de 12.

#### Resorte sobre $f$.

Apretarlo baja el error de $p_3$ en casi todas las personas ($-3{,}9$ pp con 0,2; $-7{,}5$ con 0,1), porque $f$ deja de compensar a la sensibilidad. Quitarlo hace lo contrario ($+5{,}4$ pp, peor en 11 de 12): confirma la decisión de la Fase 6 de usar el resorte. Su efecto en la caída por 1 U es chico.

#### Lo que no importa.

El resorte sobre $p_3$ no ayuda: con $\sigma_{p_3} \geq 0{,}5$ no cambia nada, y con 0,25 empeora levemente la dosificación (en 10 de 12 personas; coincide con `docs/rangos_parametros.md`). Con 1 arranque el resultado es igual que con 3 o 5: el problema no tiene mínimos locales que importen y se puede ajustar 3 veces más rápido.

#### Días de historial.

Con 6 días el pronóstico es algo mejor que con 21, aunque la dosificación es un poco peor y más variable. Una explicación posible es que los días recientes representan mejor a la persona, pero las personas simuladas no tienen deriva de la sensibilidad (cambia al azar cada día), así que no está explicado. Queda como hipótesis.

### Cribado de Morris: los factores moviéndose a la vez

<div id="tab:morris">

|                       |                      |           |          |                       |           |          |                              |          |          |
|:----------------------|---------------------:|----------:|---------:|----------------------:|----------:|---------:|-----------------------------:|---------:|---------:|
|                       | Caída por 1 U \[pp\] |           |          | Error de $p_3$ \[pp\] |           |          | Pronóstico 120 min \[mg/dL\] |          |          |
| Factor                |              $\mu^*$ |     $\mu$ | $\sigma$ |               $\mu^*$ |     $\mu$ | $\sigma$ |                      $\mu^*$ |    $\mu$ | $\sigma$ |
| Ajustar $p_1$         |  **38,2** \[26; 49\] | $-38{,}2$ |      4,1 |                   6,4 |  $-6{,}4$ |      3,3 |         **4,5** \[2,3; 6,6\] | $+4{,}5$ |      1,8 |
| Retardo del sensor    |  **29,5** \[26; 34\] | $-29{,}5$ |      1,1 |              **23,1** | $-23{,}1$ |      3,3 |             1,5 \[1,1; 2,3\] | $-1{,}1$ |      1,5 |
| $\sigma_{\ln\tau}$    |     8,0 \[6,6; 9,6\] |  $+8{,}0$ |      5,7 |                  11,2 | $+11{,}2$ |      6,1 |         **4,0** \[2,0; 6,1\] | $+4{,}0$ |      2,4 |
| $\tau_{\mathrm{ref}}$ |     7,8 \[6,2; 9,6\] |  $-6{,}6$ | **10,1** |                  12,1 | $-12{,}1$ | **13,2** |             3,3 \[1,7; 5,0\] | $-3{,}3$ |      2,1 |
| $\sigma_f$            |     5,5 \[3,5; 8,1\] |  $-5{,}5$ |      3,2 |                   7,0 |  $-5{,}6$ |  **7,2** |             1,8 \[1,0; 3,0\] | $+1{,}0$ |      2,0 |
| Días por ventana      |     1,4 \[1,0; 2,7\] |  $+1{,}4$ |      1,2 |                   1,3 |  $-0{,}0$ |      1,6 |             1,3 \[0,5; 2,7\] | $-1{,}3$ |      1,2 |
| $f_{\mathrm{ref}}$    |     0,9 \[0,5; 1,9\] |  $+0{,}1$ |      1,5 |                   1,2 |  $-1{,}2$ |      0,8 |             0,6 \[0,2; 1,2\] | $+0{,}4$ |      0,9 |
| $\sigma_{p_3}$        |     0,4 \[0,3; 0,7\] |  $+0{,}4$ |      0,5 |                   0,4 |  $+0{,}4$ |      0,4 |             0,1 \[0,0; 0,2\] | $+0{,}0$ |      0,1 |
| Arranques             |     0,1 \[0,0; 0,4\] |  $+0{,}1$ |      0,3 |                   0,3 |  $+0{,}1$ |      0,5 |             0,2 \[0,1; 0,4\] | $+0{,}1$ |      0,4 |

Índices de Morris (5 trayectorias). $\mu^*$: efecto medio absoluto de mover el factor 2 de sus 4 niveles; $\mu$: efecto con signo (positivo = *subir* el factor, o activarlo, empeora); $\sigma$: dispersión del efecto (alto = depende de los demás factores). Entre corchetes, IC del 95 % de $\mu^*$ remuestreando personas. Ordenado por $\mu^*$ en la caída por 1 U.

</div>

<figure>
<img src="figuras/sensibilidad_gemelo_morris.png" />
<figcaption>Plano <span class="math inline"><em>μ</em><sup>*</sup></span>–<span class="math inline"><em>σ</em></span> de Morris. A la derecha, los factores importantes; sobre la diagonal (<span class="math inline"><em>σ</em> &gt; <em>μ</em><sup>*</sup></span>), los que interactúan o tienen efectos no lineales.</figcaption>
</figure>

El pronóstico a 240 min ordena los factores igual que a 120 min (tablas completas en `resultados_sensibilidad_gemelo.md`). Lo que agrega Morris respecto del diseño de un factor a la vez:

#### Tres grupos de factores.

\(1\) **Ajustar $p_1$ y el retardo del sensor**: efectos grandes y estables ($\sigma \ll \mu^*$), en la misma dirección desde cualquier punto del espacio. (2) **El resorte de las comidas** ($\sigma_{\ln\tau}$, $\tau_{\mathrm{ref}}$, $\sigma_f$): efectos medianos y con interacciones ($\sigma \approx \mu^*$, y $\sigma > \mu^*$ para $\tau_{\mathrm{ref}}$). (3) **El resto** (ventana, $f_{\mathrm{ref}}$, $\sigma_{p_3}$, arranques): $\mu^* \lesssim 1{,}4$, sin efecto práctico. Se pueden fijar.

#### El retardo del sensor importa más de lo que parecía.

Alrededor de la configuración actual, quitarlo subía el error de la caída por 1 U en 11 pp; en promedio sobre el espacio lo sube en 30 pp. Además, su supuesta ventaja en el pronóstico no se sostiene: en Morris el retardo *mejora* el pronóstico en promedio ($\mu =
-1{,}1$). Mantenerlo no tiene costo.

#### El conflicto de $p_1$ sí es general.

Ajustar $p_1$ baja el error de la dosificación en 38 pp y sube el del pronóstico en 4,5 mg/dL, desde cualquier punto ($\sigma$ chico). Es la disyuntiva más robusta del estudio y apunta a usar el mismo gemelo con criterios distintos: $p_1$ ajustado para dosificar.

#### El resorte de las comidas: lo que importa es la combinación.

En promedio sobre el espacio, aflojar el resorte de $\tau_m$ empeora las tres métricas ($\mu > 0$ en todas), y subir $\tau_{\mathrm{ref}}$ las mejora ($\mu < 0$). Pero el efecto de $\tau_{\mathrm{ref}}$ cambia mucho según los demás factores ($\sigma = 10$–$13$ pp): con un resorte firme, una $\tau_{\mathrm{ref}}$ errada (25 min, lejos de los 40 verdaderos) obliga al ajuste a usar una absorción equivocada, y el error se va a $p_3$; con un resorte suelto, $\tau_{\mathrm{ref}}$ casi no pesa. Por eso, alrededor de la configuración actual ($\sigma_{\ln\tau} = 0{,}4$, $\tau_{\mathrm{ref}} = 45$), apretar el resorte tenía un costo pequeño en la dosificación, pero en el resto del espacio es beneficioso. Con $\sigma_f$ pasa algo parecido: aflojarlo mejora $p_3$ en promedio ($\mu = -5{,}6$ pp) y lo empeora alrededor de la configuración actual, según cuán lejos esté $f_{\mathrm{ref}}$ de la absorción verdadera ($\approx 0{,}9$). Estos tres factores no deben ajustarse por separado.

## Conclusiones y recomendaciones

1.  **Mantener** ajustar $p_1$ y el retardo del sensor. Son los factores con más efecto, en ambos diseños, y la configuración actual está del lado correcto. El retardo no tiene costo; ajustar $p_1$ cuesta unos 4–5 mg/dL de pronóstico, un precio que vale la pena si el gemelo se usa para dosificar.

2.  **El criterio para elegir importa más que el valor.** Si el gemelo se usa para dosificar (calculadora calibrada y MPC), hay que mirar el error de la caída por 1 U y de $p_3$, no solo el RMSE del pronóstico. Los dos criterios se contradicen en el factor más importante.

3.  **Elegir el resorte de las comidas en conjunto.** Como $\sigma_{\ln\tau}$, $\tau_{\mathrm{ref}}$ y $\sigma_f$ interactúan, el siguiente paso es una grilla pequeña en dos dimensiones, $\sigma_{\ln\tau} \in \{0{,}1;
      0{,}2; 0{,}4\}$ por $\tau_{\mathrm{ref}} \in \{35, 45, 55\}$ min, con $\sigma_f$ en 0,2 y 0,3: 18 configuraciones, alrededor de 1,5 h. Morris sugiere que un resorte más firme con $\tau_{\mathrm{ref}}$ entre 40 y 60 min mejora las tres métricas, pero hay que confirmarlo en esa grilla. Otra opción es **separar el ajuste de la predicción**: ajustar con el resorte actual y predecir los días nuevos con una $\tau_m$ más cercana a la referencia.

4.  **Simplificar** donde no hay efecto: 1 arranque en vez de 3 (3 veces más rápido), no usar el resorte sobre $p_3$, y dejar la ventana y $f_{\mathrm{ref}}$ como están.

5.  Cualquier cambio debe **confirmarse** fuera del modelo del gemelo (UVA/Padova, mGIPsim) y en lazo cerrado. El experimento del oráculo (M29) mostró que el modelo perfecto no le sube el TIR al MPC, así que estas mejoras del gemelo pueden no notarse en el TIR.

## Limitaciones

- **12 personas, todas del mismo modelo que el gemelo.** Los efectos ocultos le agregan realismo, pero es la misma familia de ecuaciones; contra otra fisiología los resultados pueden cambiar.

- **Morris con 5 trayectorias.** Cada índice sale de 5 efectos elementales, así que $\mu^*$ y $\sigma$ son aproximados. Los intervalos de $\mu^*$ solo remuestrean personas, no trayectorias. Sirven para ordenar los factores en grupos, no para comparar valores cercanos (por ejemplo, $\sigma_{\ln\tau}$ contra $\tau_{\mathrm{ref}}$). Con 10 trayectorias serían unas 3 h más de cómputo.

- **Una persona atípica** (HUPA-0027 $\cdot$ A) pesa mucho en las medias; por eso se informan la mediana y el conteo por persona en el diseño de un factor a la vez. Los índices de Morris usan la media de las personas y también la incluyen.

- **La caída por 1 U es un resumen de la dosificación**, no la dosificación misma. El efecto en el TIR y la hipoglicemia requeriría calibrar la calculadora en cada gemelo (unos 13 min por persona y configuración).

- **Días de historial**: el resultado de que 6 días pronostican mejor que 21 quedó sin explicar.

## Cómo reproducirlo

    # ajustes (se puede cortar y retomar)
    python scripts/gemelo/sensibilidad_gemelo.py --procesos 4 --trayectorias 5
    # tablas y figuras
    python scripts/gemelo/sensibilidad_gemelo_reporte.py 5
    # este informe
    cd docs && latexmk -pdf informe_sensibilidad_gemelo.tex

Los resultados por (configuración, persona) están en `resultados/sensibilidad_gemelo/runs.csv` y las configuraciones en `configs.json`. Las personas y sus historiales se guardan en `datos_locales/` (caché local que git ignora).
