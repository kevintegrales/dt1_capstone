Los resultados se presentan en el orden en que se obtuvieron: primero los estudios con pocos pacientes, que sirvieron para diseñar; después la prueba final con 300 personas nuevas en cada simulador de prueba; luego el contraste con datos reales, los experimentos complementarios y la alternativa de aprendizaje reforzado. Al final se discute su coherencia con el objetivo del proyecto. Todos los resultados de control son simulados.

## **6.1 Estudios con pocos pacientes: fases 3 a 6**

Estas fases usaron el MPC v2, antes del anclaje y del tope de dosis, y como referencia la mejor calculadora de cada bloque. La Tabla 6.1 y la Figura 6.1 resumen sus resultados.

**Tabla 6.1.** Fases 3, 5 y 6 con el MPC v2. Días por persona: 30 en Deichmann, 4 en UVA/Padova (15 personas originales del simulador, que no forman parte de la prueba final) y 3 en la cohorte virtual de la fase 6. Entre paréntesis, el peor paciente.

| Mundo | Mejor calculadora: TIR, bajo 70 (peor) | MPC v2: TIR, bajo 70 (peor) | Δ TIR [IC 95 %] |
|:--|:--|:--|:--|
| Deichmann, 6 pacientes, 180 días | 69,8 %, 3,6 % (5,4) | 69,3 %, 1,4 % (2,7) | −0,5 [−2,1; +1,2] |
| UVA/Padova, 15 personas, 60 días | 80,2 %, 1,7 % (5,1) | 86,9 %, 2,0 % (5,1) | +6,8 [+3,3; +11,1] |
| Cohorte virtual, 96 pacientes, 288 días | 69,7 %, 2,2 % (10,7) | 69,7 %, 1,1 % (10,3) | +0,1 [−0,8; +0,9] |

![](fig/fases.png){width=6.5in}

**Figura 6.1.** Fases 3–6: el MPC v2 queda a la izquierda (menos hipoglicemia) con un TIR igual o mayor. En la figura, «MPC final» es el MPC v2 y «Mundo de prueba (Deichmann)» es el mundo de diseño.

La lectura de entonces era alentadora: el mismo TIR con la mitad de la hipoglicemia y, en UVA/Padova, +6,8 puntos. Pero tenía límites claros: eran 6 a 96 pacientes, con solo 3 a 4 días por persona en UVA/Padova y en la cohorte virtual; con tan pocos días, entre 64 y 100 % de la variación entre personas era ruido de un día a otro, así que el «peor paciente» decía poco. Además, la persona despertaba con una alarma en cerca de la mitad de las noches, tanto con el MPC como con la calculadora. Limitar a 0,1 los rescates nocturnos esperados en la decisión de dormir cambió la decisión en 7 % de las noches y bajó los despertares solo de 61 a 59 por cada 100 noches en días de evaluación. Estas limitaciones motivaron la prueba final a gran escala.

## **6.2 Ejercicio: qué anunciar y cuándo**

Una de las mayores motivaciones de la contraparte fue el uso del asistente como prevención en sesiones de ejercicio. Con 6 pacientes y 120 días con ejercicio se estudió qué tiene que avisar la persona, comparando tres modalidades: anunciar **toda** la información de la sesión (inicio, término, intensidad), anunciar solo la **hora y el tipo**, y **no anunciar**. La conclusión principal es que **anunciar el ejercicio es lo que hace seguro al MPC**: con anuncio, el MPC tiene 2,4 % del tiempo bajo 70 en la ventana del ejercicio (la sesión y las 4 horas siguientes); sin anuncio tiene 11,3 %, y la calculadora inteligente, 10,3 % (Figura 6.2). Basta con la hora y el tipo, pero el anuncio debe llegar antes del bolo de la comida previa a la sesión: avisar 45 minutos antes da lo mismo que no avisar, porque a esa altura el bolo ya se puso. El mecanismo es que el MPC pone 3,7 U menos en las 2,5 horas antes de la sesión. El principal riesgo de un anuncio que no se cumple es la hiperglicemia: si la sesión no ocurre, el MPC queda seguro (0,53 % bajo 70 en la cohorte), pero el TIR cae a 68,0 %, porque se preparó para un ejercicio que no llegó.

![](fig/ejercicio.png){width=5.6in}

**Figura 6.2.** Tiempo bajo 70 mg/dL en la ventana del ejercicio según qué y cuándo se anuncia. En la figura, «MPC final» es el MPC v2.

En la prueba final (prueba T4, solo días con ejercicio) se repitió lo anterior en la cohorte de Deichmann: el MPC v3 anunciado a las 6:00 deja 1,27 % bajo 70; con aviso 90 minutos antes, 2,05 %; con aviso 45 minutos antes, 3,01 %; y sin anuncio, 2,85 %. En mGIPsim, en cambio, anunciar mantiene baja la hipoglicemia (1,99 % contra 2,74 % sin anuncio) pero baja el TIR (74,3 % contra 83,7 %), porque la respuesta de ese simulador al ejercicio no se parece a la de las personas (Sección 6.5).

## **6.3 Prueba final: 300 personas nuevas por simulador**

Cada persona de la población amplia vivió 30 días de evaluación: en UVA/Padova, todos sin ejercicio; en mGIPsim, 6 de cada tipo de día (sin ejercicio, aeróbico suave, aeróbico intenso, intervalos y fuerza). Las simulaciones corrieron en dos tandas (100 y luego 200 personas por mundo). La versión evaluada es el **MPC entregado**: el MPC v3 con anclaje y tope de dosis, más las reglas de la noche, que se eligieron entre cuatro candidatas con la primera tanda de la cohorte de Deichmann y una regla escrita antes. La Tabla 6.2 resume el resultado principal y la Figura 6.3 lo muestra.

**Tabla 6.2.** Prueba final, 300 personas por simulador, días de evaluación. S2: % de personas dentro de S1, con IC 95 %. Δ TIR contra la calculadora realista, en puntos, con IC 95 %.

| Simulador | Estrategia | TIR (%) | < 70 (%) | < 54 (%) | S2 (%) | Rescates/día | Noches con despertar (%) | Δ TIR vs calc. realista |
|:--|:--|--:|--:|--:|:--|--:|--:|:--|
| UVA/Padova | Calc. realista (habitual sin alarmas) | 77,5 | 3,26 | 0,59 | 63 | 1,68 | 15 | — |
| UVA/Padova | MPC | 75,8 | 0,73 | 0,09 | 99 [97; 100] | 0,69 | 18 | −1,8 [−2,5; −1,1] |
| mGIPsim | Calc. realista (habitual sin alarmas) | 80,9 | 4,70 | 1,39 | 45 | 2,76 | 17 | — |
| mGIPsim | MPC | 75,3 | 2,00 | 0,55 | 79 [74; 84] | 1,68 | 25 | −5,6 [−6,1; −5,0] |

![](fig/final.png){width=6.5in}

**Figura 6.3.** Resumen de la prueba final. A: diferencia de TIR contra la calculadora realista (la línea punteada es el margen de no inferioridad). B: tiempo bajo 70 mg/dL. C: personas dentro de S1. En ambos simuladores la calculadora realista es la receta titulada sin alarmas de noche.

**Veredicto por simulador, con las metas en orden:**

- **UVA/Padova.** *Nivel 1 (seguridad): cumple.* Bajo 70 de 0,73 %, bajo 54 de 0,09 %, 99 % de las personas dentro de S1 [97; 100] y 1,2 % de noches con un evento bajo 54, contra 15,1 % de la calculadora realista. *Nivel 2 (carga): no cumple*, solo por C4 (18 % de noches con despertar). Descriptivamente, el TIR es 1,8 puntos menor que el de la calculadora realista, con menos de un cuarto de su tiempo bajo 70. Aunque se ignorara C4, la eficacia tampoco se cumpliría: la cota inferior (−2,5) queda bajo el margen de no inferioridad de −2 (E1), y la proporción de personas con TIR sobre 70 % es menor (71 contra 76 %; E2). Contra la otra calculadora que cumplía, la calculadora inteligente anclada sin alarmas, el MPC queda a la par (−0,3 [−1,1; +0,4]) con 0,73 contra 2,91 % bajo 70.
- **mGIPsim.** *Nivel 1: no cumple.* S1 se cumple en promedio (2,00 % bajo 70 y 0,55 % bajo 54), pero solo 79 % de las personas lo cumplen [74; 84], lejos del 95 %. Los niveles 2 y 3 no se juzgan. El TIR es 5,6 puntos menor que el de la calculadora realista, pero con menos de la mitad de su tiempo bajo 70 y más personas dentro de S1 (79 contra 45 %). Aquí, además, el MPC no es la estrategia más segura: la habitual titulada **con** alarmas de noche tiene menos tiempo bajo 70 (1,88 %), más personas en S1 (87 %) y 8,3 puntos más de TIR.

**Conclusión de la prueba.** Según lo declarado antes de la prueba, al no cumplir el nivel 1 en mGIPsim corresponde concluir que «el MPC no se transfiere sin validar el gemelo». En UVA/Padova el MPC es seguro, pero no cumple la carga nocturna y no demuestra la no inferioridad en TIR. El MPC no se retocó con estos resultados, y con la segunda tanda sola la lectura es la misma. Cabe destacar que **ninguna calculadora cumple el nivel 1** en ninguno de los dos simuladores: la calculadora realista deja a 63 % (UVA/Padova) y 45 % (mGIPsim) de las personas dentro de S1, y la mejor calculadora en S2, la receta titulada con alarmas de noche, llega a 91 y 87 %. Reponderar a la composición de Chile (83 % adultos) no cambia nada relevante.

**Lo que agrega el MPC es seguridad, no rango.** La política base anclada, usada sola como calculadora, logra más TIR (el MPC queda −3,5 puntos en UVA/Padova y −10,3 en mGIPsim), pero no es segura: 74 y 35 % de personas en S1, contra 99 y 79 % del MPC (meta E3). El tope de dosis explica buena parte, porque el MPC no puede poner más insulina que la receta.

**Decisiones certificadas.** El MPC certificó, en promedio por día, el 88 % de sus decisiones en UVA/Padova y el 78 % en mGIPsim, con unas 36–38 decisiones al día. Las personas con menos decisiones certificadas son las que más tiempo en rango pierden: en el cuartil con menos certificación el Δ TIR es −4,1 (UVA/Padova) y −9,1 (mGIPsim), contra +0,3 y −3,3 en el cuartil con más. Es una asociación, no una prueba, pero sugiere que parte de la pérdida viene de momentos en que ninguna acción cumplía la restricción y el MPC eligió la más prudente.

**La noche.** Sin las reglas nocturnas, el MPC v3 despertaba a la persona en 35–47 % de las noches; con ellas, en 18–27 % (cohorte 47 → 27 %, UVA/Padova 43 → 18 %, mGIPsim 35 → 25 %), con menos rescates y menos tiempo bajo 70, a cambio de 0,4–1,4 puntos de TIR. No llega a la meta de 10 %. Al separar los despertares por causa (Figura 6.4) aparecen dos cosas. Primero, la definición premia no tratar: las calculadoras sin alarmas solo despiertan cuando la persona pasa 20 minutos bajo 54 mg/dL, así que sus noches con despertar coinciden casi exactamente con sus noches con un evento de nivel 2, y pasan 6,6–10,9 % de la noche bajo 70, contra 0,4–2,6 % del MPC. Segundo, el MPC despierta mucho, pero casi siempre de forma preventiva: entre 59 y 83 % de sus noches con despertar son alarmas con rescate en las que la glucosa nunca bajó de 70; las falsas alarmas puras son ≤ 0,3 %.

![](fig/noches.png){width=6.5in}

**Figura 6.4.** Noches con algún despertar, por causa. Naranjo: despertar espontáneo por ≥ 20 min bajo 54; azul oscuro: alarma con rescate y glucosa bajo 70; azul claro: rescate preventivo (la glucosa nunca bajó de 70). La línea negra marca las noches con un evento bajo 54.

**¿Explica la calidad del gemelo quién falla?** El plan preveía cruzar la calidad del gemelo con los resultados y proponer la regla «usar el MPC solo si el gemelo pasa la validación». Con lo que se guardó (el error del ajuste y cuánto cree el gemelo que actúa la insulina, comparado con la receta), la respuesta es distinta en cada mundo (Figura 6.5). En **UVA/Padova**, un gemelo peor ajustado le quita ganancia al MPC (cuartil de peor ajuste: −6,8 puntos de TIR contra la calculadora realista, frente a +1,2 en el mejor), pero no seguridad: 97–100 % de las personas cumplen S1 en todos los cuartiles. En **mGIPsim**, el error del ajuste no tiene una relación monótona con cumplir S1 (correlación de rangos −0,08), aunque el cuartil de peor ajuste cumple menos (68 %, contra 79–86 %). Hay señales de que parte del problema está en las personas: 55 de las 62 que fallan con el MPC también fallan con la calculadora realista, y los fallos se agrupan por la persona virtual de origen. Con esta validación no se puede ni sostener ni descartar la regla de uso propuesta; hace falta una validación por persona más directa.

![](fig/gemelo.png){width=6.5in}

**Figura 6.5.** Calidad del gemelo y resultado del MPC. Izquierda y centro: en mGIPsim, ni el error del ajuste ni el desajuste de la insulina separan con claridad a quienes cumplen S1 (azul) de quienes no (naranjo). Derecha: personas que cumplen S1 por cuartil del error del ajuste, con IC 95 %.

**Subgrupos (exploratorios; Figura 6.6).** En UVA/Padova el resultado es parecido en adultos y menores de 20 años: Δ TIR de −1,6 [−2,6; −0,8] y −2,1 [−2,9; −1,2], con 100 y 98 % de las personas en S1, contra 68 y 55 % con la calculadora realista. En mGIPsim la pérdida de TIR se concentra en los días con ejercicio (aeróbico intenso: −16,2 puntos); en los días sin ejercicio el MPC empata con la calculadora realista (−0,4 [−1,1; +0,2]) con menos de la mitad de su tiempo bajo 70.

![](fig/subgrupos.png){width=4.2in}

**Figura 6.6.** Δ TIR del MPC contra la calculadora realista por subgrupo. Las filas de la cohorte de Deichmann no se usan para concluir (Sección 6.4).

**Pruebas de robustez (exploratorias, con el MPC v3).** Con comidas corridas u omitidas el MPC mantiene la seguridad (0,93 % bajo 70 en la cohorte y 1,20 % en UVA/Padova). Con un sensor peor, el bajo 70 sube de 0,99 a 1,82 % y 98 % de las personas siguen en S1, mientras la calculadora inteligente anclada pasa a 3,69 % y 64 %. Subir el límite por decisión a 6 u 8 % recupera 1,3–2,8 puntos de TIR, con el bajo 70 aún bajo 1,9 % y sin más carbohidratos extra.

## **6.4 Cohorte de Deichmann: referencia aparte y evidencia del ejercicio**

La prueba final también se corrió con 300 personas nuevas de una cohorte del modelo de Deichmann con efectos ocultos. Sus resultados **no se usan para concluir**: ahí el gemelo no se ajusta con el historial, sino que es el centro de la persona simulada (que cada día se aleja de él por un error de ±25 % en $p_1$ y $p_3$, ±10 mg/dL en $G_b$ y los efectos ocultos), y es el mismo modelo con que el MPC planifica y se diseñó. Como referencia: el MPC tiene 0,90 % bajo 70, 0,04 % bajo 54 y 100 % de las personas en S1, contra 66 % de la calculadora realista (en este mundo, las reglas 500/1800 sin alarmas); 1,22 rescates, 3,9 bolos y 2,6 colaciones al día, pero 27 % de noches con despertar; y un TIR de 72,0 % contra 64,9 % (+7,1 [+5,8; +8,5]). Esta ventaja está inflada porque la calculadora realista de este mundo es débil: frente a la calculadora inteligente anclada con alarmas (74,5 %), el MPC tiene 2,5 puntos menos, con menos de un tercio de su tiempo bajo 70. La ganancia es de los adultos (+9,9); en los menores de 20 es pequeña (+1,4).

Como el modelo de Deichmann reproduce el ejercicio real mucho mejor que mGIPsim (Sección 6.5), sus días con ejercicio se presentan como **evidencia complementaria**, no como prueba (Tabla 6.3): en la cohorte el MPC mantiene en S1 a 92–99 % de las personas en cada tipo de día con ejercicio, contra 39–63 % de la calculadora realista, y le gana en TIR en todos (+4,2 a +6,9 puntos). En mGIPsim, en cambio, pierde TIR en todos los tipos de sesión. Hay dos salvedades: en la cohorte el gemelo no se aprende desde el historial, y sus efectos ocultos nunca se contrastaron con datos reales.

**Tabla 6.3.** MPC contra la calculadora realista (CR) por perfil de ejercicio y por tipo de día. TIR y bajo 70 en %; S1: % de personas dentro de la meta en esos días; Δ TIR pareado con IC 95 %.

| Grupo | Personas | TIR MPC (CR) | Bajo 70 MPC (CR) | Δ TIR [IC 95 %] | S1 MPC (CR) | Noches desp. MPC |
|:--|--:|:--|:--|:--|:--|--:|
| *Cohorte, por perfil* |  |  |  |  |  |  |
| Sedentario | 99 | 71,3 (62,5) | 0,66 (2,20) | +8,8 [6,0; 11,6] | 100 (82) | 19 |
| Moderado | 102 | 73,1 (66,9) | 0,91 (4,06) | +6,2 [4,1; 8,4] | 100 (64) | 28 |
| Activo | 99 | 71,6 (65,3) | 1,13 (5,99) | +6,3 [4,3; 8,4] | 100 (53) | 33 |
| *Cohorte, por tipo de día* |  |  |  |  |  |  |
| Sin ejercicio | 299 | 72,1 (64,1) | 0,70 (2,38) | +8,0 [6,4; 9,8] | 99 (80) | 22 |
| Aeróbico suave | 201 | 72,3 (67,2) | 1,13 (6,86) | +5,1 [3,9; 6,4] | 99 (43) | 33 |
| Aeróbico intenso | 194 | 70,6 (66,4) | 1,65 (7,70) | +4,2 [3,0; 5,4] | 92 (39) | 44 |
| Intervalos | 182 | 74,2 (67,3) | 0,89 (4,82) | +6,9 [5,3; 8,7] | 96 (63) | 30 |
| Fuerza | 191 | 72,9 (67,0) | 0,95 (4,51) | +5,8 [4,3; 7,4] | 97 (61) | 29 |
| *mGIPsim, por tipo de día* |  |  |  |  |  |  |
| Sin ejercicio | 300 | 83,2 (83,7) | 2,05 (4,62) | −0,4 [−1,1; 0,2] | 77 (50) | 24 |
| Aeróbico suave | 300 | 68,9 (73,0) | 1,52 (3,52) | −4,2 [−5,0; −3,4] | 82 (61) | 22 |
| Aeróbico intenso | 300 | 64,7 (80,9) | 2,17 (5,59) | −16,2 [−17,3; −15,1] | 78 (38) | 29 |
| Intervalos | 300 | 79,8 (83,0) | 2,19 (5,06) | −3,2 [−4,0; −2,4] | 75 (45) | 28 |
| Fuerza | 300 | 80,0 (83,9) | 2,04 (4,69) | −3,9 [−4,8; −3,0] | 78 (54) | 23 |

## **6.5 Con datos reales: pronóstico y replay**

El control no se probó en personas; lo que sí se probó con datos reales es el pronóstico. **El gemelo pronostica mejor que la persistencia**: en 10 personas de HUPA-UCM, el gemelo con el filtro del MPC le gana a la persistencia a 4 horas en las 10 personas y a 2 horas en 9 de 10, y la ventaja crece con el horizonte (en HUPA-0027, el error a 6 horas es 39,6 contra 52,2 mg/dL). Imputar comidas no registradas no mejora el pronóstico.

**¿Cuál de los tres modelos se parece más a las personas reales?** Con las seis personas autorizadas en la plataforma (cinco de HUPA-UCM y P001) se ajustó cada modelo con 14 días y se predijo el día siguiente, en 197 días de prueba (Tabla 6.4).

**Tabla 6.4.** Error típico (RMSD, mg/dL) al predecir días reales con parámetros ajustados con los 14 días previos.

| Días | Modelo | Replay del día | Pronóstico a 2 h |
|:--|:--|--:|--:|
| Sin ejercicio | UVA/Padova | 41,9 | 37,8 |
|  | Deichmann | 42,3 | 39,1 |
|  | mGIPsim | 46,4 | 40,8 |
|  | Persistencia | — | 44,8 |
| Ventana del ejercicio (sesión + 4 h) | Deichmann | 40,2 | 43,3 |
|  | mGIPsim | 53,4 | 94,3 |
|  | Persistencia | — | 44,6 |

En días sin ejercicio los tres modelos se parecen a las personas casi por igual, y los tres le ganan a la persistencia a 2 horas en 5 o 6 de las 6 personas. Con ejercicio, mGIPsim se aleja mucho (error a 2 horas de 94 mg/dL, contra 43 de Deichmann), y por eso sus días con ejercicio miden robustez frente a otra fisiología, no lo que pasaría con una persona real. El modelo de Deichmann, en los días con sesión, solo empata con la persistencia a 2 horas (38,9 contra 38,8 mg/dL) y diverge en 2 días de HUPA-0027 con frecuencia cardíaca cercana al máximo. Ningún modelo explica bien la insulina de corrección: los tres predicen demasiado bajo después de un bolo sin comida (sesgo de −18 a −29 mg/dL). Respecto del control diario de las personas reales (TIR mediano 81 %, coeficiente de variación 28 %), el más parecido es UVA/Padova (83 %, 25 %); mGIPsim es más fácil y estable (92 %, 20 %) y la cohorte de Deichmann es más variable (CV 41 %).

En cuanto al criterio de validación planeado en el Informe de Avance (RMSD < 25 mg/dL), con datos reales ningún modelo lo alcanza al predecir un día completo (el mejor, unos 40 mg/dL), en parte porque los gramos registrados son imprecisos y el CGM real de la plataforma se lee cada 15 minutos. Por eso el criterio que se usó en la práctica fue relativo: que el gemelo pronostique mejor que la persistencia, lo que sí se cumple.

## **6.6 Experimentos complementarios**

**Sensibilidad de la personalización del gemelo.** La personalización depende de nueve hiperparámetros (días por ventana, rigidez y valores de referencia del resorte de las comidas, un resorte opcional sobre $p_3$, si se ajusta $p_1$, si se considera el retardo del sensor y el número de arranques del optimizador). Para saber cuáles importan se usaron 12 personas del mundo de diseño, cuya fisiología verdadera es conocida: el gemelo se ajustó con los días 1–21 y se evaluó en los días 22–28, midiendo el error de la caída de glucosa tras 1 U (lo que importa para dosificar) y el del pronóstico. Se aplicó un diseño de un factor a la vez (384 ajustes) y un cribado de Morris (600 ajustes), que mueve todos los factores a la vez y detecta interacciones (Tabla 6.5 y Figura 6.7).

**Tabla 6.5.** Cribado de Morris sobre la personalización del gemelo (12 personas, 5 trayectorias). $\mu^*$: efecto medio absoluto, con IC 95 %; $\mu$: efecto con signo (positivo: activar o subir el factor empeora la métrica); $\sigma$: dispersión del efecto. Caída por 1 U en puntos porcentuales; pronóstico a 2 h en mg/dL.

| Factor | Caída por 1 U: $\mu^*$ [IC 95 %] | $\mu$ | $\sigma$ | Pronóstico 2 h: $\mu^*$ [IC 95 %] | $\mu$ | $\sigma$ |
|:--|:--|--:|--:|:--|--:|--:|
| Ajustar $p_1$ | 38,2 [25,9; 49,4] | −38,2 | 4,1 | 4,5 [2,3; 6,6] | +4,5 | 1,8 |
| Retardo del sensor en el ajuste | 29,5 [26,1; 33,6] | −29,5 | 1,1 | 1,5 [1,1; 2,3] | −1,1 | 1,5 |
| Resorte de comidas $\sigma_{\ln\tau}$ | 8,0 [6,6; 9,6] | +8,0 | 5,7 | 4,0 [2,0; 6,1] | +4,0 | 2,4 |
| $\tau_{\text{ref}}$ | 7,8 [6,2; 9,6] | −6,6 | 10,1 | 3,3 [1,7; 5,0] | −3,3 | 2,1 |
| Resorte de comidas $\sigma_f$ | 5,5 [3,5; 8,1] | −5,5 | 3,2 | 1,8 [1,0; 3,0] | +1,0 | 2,0 |
| Días por ventana | 1,4 [1,0; 2,7] | +1,4 | 1,2 | 1,3 [0,5; 2,7] | −1,3 | 1,2 |
| $f_{\text{ref}}$ | 0,9 [0,5; 1,9] | +0,1 | 1,5 | 0,6 [0,2; 1,2] | +0,4 | 0,9 |
| Resorte sobre $p_3$ | 0,4 [0,3; 0,7] | +0,4 | 0,5 | 0,1 [0,0; 0,2] | +0,0 | 0,1 |
| Arranques del optimizador | 0,1 [0,0; 0,4] | +0,1 | 0,3 | 0,2 [0,1; 0,4] | +0,1 | 0,4 |

![](fig/morris.png){width=5.2in}

**Figura 6.7.** Plano $\mu^*$–$\sigma$ del cribado de Morris. A la derecha, los factores importantes; sobre la diagonal, los que dependen de los demás.

**Ajustar $p_1$ y considerar el retardo del sensor es lo que más importa**: fijar $p_1$ en su valor de población sube el error de la caída por 1 U de 13 a 71 %, y la configuración usada en el MPC hace bien ambas cosas. El resorte de las comidas tiene efectos medianos y fuertes interacciones, así que sus tres hiperparámetros no deben elegirse por separado. El resto no tiene efecto práctico (con un solo arranque del optimizador basta, y el ajuste es tres veces más rápido). El hallazgo de fondo es un **conflicto entre pronosticar y dosificar**: ajustar $p_1$ baja el error de la dosificación en 38 puntos, pero sube el del pronóstico a 2 horas en 4,5 mg/dL. Por eso el gemelo no se puede elegir mirando solo su error de pronóstico: si se usa para dosificar, hay que mirar su respuesta a la insulina.

**El gemelo oráculo.** Para saber si el MPC perdía TIR por culpa del modelo o del controlador, en el mundo de Deichmann (90 días de 6 pacientes, MPC v2) se le dio al MPC información perfecta en escalones acumulativos (Tabla 6.6): **O0**, el gemelo nominal (el centro de la persona) con comidas anunciadas con error y ejercicio planificado; **O1**, el modelo exacto de la persona de ese día; **O2**, además las comidas y el ejercicio reales; y **O3**, además escenarios sin dispersión.

**Tabla 6.6.** Resultados del experimento oráculo (MPC v2, mundo de Deichmann).

| Estrategia | TIR (%) | Bajo 70 (%) | Sobre 180 (%) | Rescates/día | Δ TIR vs O0 |
|:--|--:|--:|--:|--:|:--|
| Calculadora calibrada en el gemelo | 72,6 | 4,6 | 22,8 | 5,0 | +3,1 |
| MPC – O0 | 69,4 | 1,7 | 28,8 | 1,6 | — |
| MPC – O1 | 70,9 | 1,0 | 28,1 | 1,5 | +1,5 [+0,3; +2,9] |
| MPC – O2 | 72,9 | 0,8 | 26,3 | 1,6 | +3,5 [+2,0; +4,6] |
| MPC – O3 | 74,0 | 1,8 | 24,2 | 2,0 | +4,6 [+3,4; +5,7] |

![](fig/oraculo.png){width=4.6in}

**Figura 6.8.** Fronteras TIR–hipoglicemia del MPC v2 (azul, variando el límite por decisión) y de la calculadora (naranjo, variando la dosis). O0 es el gemelo nominal y O1 («oráculo») el paciente real del día.

A medida que la información mejora, el MPC obtiene mejores resultados, pero **dentro del mismo modelo el error del gemelo cuesta poco**: conocer exactamente a la persona vale +1,5 puntos de TIR, y conocer además lo que realmente pasa en el día, +3,5. La calculadora logra más TIR que el MPC-O0, pero **no cumple la meta de hipoglicemia** (4,6 % bajo 70, sobre el 4 %) y necesita más de tres veces los rescates. Las fronteras TIR–hipoglicemia del MPC quedan siempre a la izquierda de las de la calculadora y no se solapan: para cualquier nivel de TIR, el MPC lo logra con menos hipoglicemia. Lo que este experimento no demuestra es que ajustar el gemelo desde el historial sea casi tan bueno como conocer a la persona: aquí el gemelo nunca se ajustó con datos, y en otra fisiología, como mGIPsim, ese error puede ser mucho mayor.

**Sensibilidad del límite y del rescate.** El límite de hipoglicemia por decisión funciona como una perilla de titulación. En la validación «como en la práctica» con 12 personas del modelo de Deichmann, un límite de 8 % dio más TIR y menos tiempo bajo 70 que la calculadora titulada en 10 de 12 personas (+3,1 puntos), pero lo hacía poniendo un tercio más de insulina y unos 90 g más de carbohidratos al día (cerca de 370 kcal), algo que una persona no podría sostener sin subir de peso. Por eso se agregaron los presupuestos de colaciones y rescates y el tope de dosis, y el límite quedó en 4 %.

## **6.7 Aprendizaje reforzado**

La Tabla 6.7 compara las principales versiones de RL con el mejor MPC de ese momento (MPC v1 con topes realistas), en los mismos días. En la cohorte de diseño (6 pacientes, 300 días), la **RL v1** subió el TIR en **+6,5 puntos** [+4,1; +9,8] sobre el MPC, con menos rescates y bolos, pero con más hipoglicemia y sin cumplir la meta en el peor paciente (5,9 % bajo 70). Cuando se le exigió la meta (v4), la cumplió justo y la ventaja dejó de ser significativa (+1,8 [−0,5; +4,7]). En **60 pacientes nuevos** del modelo de Deichmann modificado, solo el 60 % cumplió la meta de bajo 70 con la RL v1, contra 98 % con el MPC.

**Tabla 6.7.** Aprendizaje reforzado contra el mejor MPC de esa etapa. TIR y bajo 70 en %; entre paréntesis, el peor paciente. Simulado.

| Mundo | Métrica | Mejor MPC | RL v1 | RL v4 | RL presets | RL v1-K |
|:--|:--|:--|:--|:--|:--|:--|
| Cohorte de diseño (6 pacientes) | TIR / bajo 70 | 66,6 / 1,4 (2,4) | 73,1 / 2,9 (5,9) | 68,4 / 2,3 (4,0) | 72,7 / 2,8 (4,6) | 73,9 / 5,4 (10,1) |
|  | Δ TIR vs MPC | — | +6,5 [+4,1; +9,8] | +1,8 [−0,5; +4,7] | +6,1 [+4,0; +9,2] | +7,3 [+5,3; +10,2] |
| 60 pacientes nuevos (Deichmann modificado) | TIR / bajo 70 | 81,0 / 1,6 | 82,9 / 3,8 | 79,7 / 2,9 | 82,4 / 3,1 | 83,0 / 6,0 |
|  | Pacientes con bajo 70 ≤ 4 % | 98 % | 60 % | 72 % | 75 % | 35 % |

El RL **no generaliza** fuera de la población con que se entrenó: gana en niños (+6 puntos de TIR) y pierde en adultos con alta efectividad de la glucosa ($p_1$) y alta respuesta al ejercicio, perfiles que no estaban en su entrenamiento, mientras que el MPC planifica con el gemelo de cada persona. La biblioteca de *presets* (una política por tipo de paciente) mejoró a la política general en 4 de 5 tipos y empató con el MPC en TIR en pacientes nuevos (+1,3), pero dejó en la meta de hipoglicemia al 75 % de ellos, contra 98 %. La recompensa basada solo en el riesgo de Kovatchev (v1-K) dio el mismo TIR con casi el doble de tiempo bajo 70: para ese índice, 60 mg/dL cuesta lo mismo que 200–220 mg/dL, y sin restricción el agente cambia hiperglicemia por hipoglicemia leve. La recompensa binaria con multiplicadores resultó mejor. Por estas razones el RL no superó de forma robusta al MPC y no se eligió como estrategia; lo más prometedor para continuar es una política condicionada a los parámetros del gemelo de cada paciente, entrenada con una población amplia.

## **6.8 Discusión: coherencia con los objetivos, fortalezas y limitaciones**

**Cumplimiento del objetivo específico.** El objetivo pedía que, en la evaluación simulada, las recomendaciones mantuvieran a las personas menos de 4 % del tiempo en hipoglicemia y menos de 25 % en hiperglicemia. La Tabla 6.8 resume el resultado del MPC entregado y de la calculadora realista con las mismas personas y días.

**Tabla 6.8.** Objetivo específico: resultado del MPC y de la calculadora realista (UVA/Padova / mGIPsim; 300 personas por simulador, 30 días cada una). Simulado.

| Criterio | MPC | Calculadora realista |
|:--|:--|:--|
| *Hipoglicemia: menos de 4 % del tiempo bajo 70* |  |  |
| Promedio | 0,73 / 2,00 % | 3,26 / 4,70 % |
| Personas que cumplen | 99 / 88 % | 65 / 51 % |
| Personas en S1 (además bajo 54 ≤ 1 %); meta ≥ 95 % | 99 / 79 % | 63 / 45 % |
| *Hiperglicemia: menos de 25 % del tiempo sobre 180* |  |  |
| Promedio | 23,5 / 22,7 % | 19,2 / 14,4 % |
| Personas que cumplen | 66 / 66 % | 75 / 87 % |
| *Los dos límites a la vez* |  |  |
| Personas que cumplen | 65 / 59 % | 55 / 48 % |

El límite de hipoglicemia se cumple en promedio en los dos simuladores, y por persona (al menos 95 %) solo en UVA/Padova; siempre muy por sobre la calculadora realista. El de hiperglicemia se cumple en promedio en ambos, pero para menos personas que con la calculadora: el MPC cambia algo de tiempo sobre 180 por menos hipoglicemia, que es lo que su diseño prioriza. Con los dos límites a la vez, el MPC deja dentro a más personas que la calculadora realista en ambos simuladores, con un TIR de 75–76 %, sobre la meta del consenso de 70 %.

**Fortalezas.** El MPC convierte un buen modelo en menos hipoglicemia. En UVA/Padova, donde el gemelo capta bien la respuesta a la insulina y que según el replay real se parece a las personas tanto como el gemelo, cumple la seguridad con holgura: menos de un cuarto del tiempo bajo 70 de la calculadora realista y 99 % de las personas dentro de la meta, contra 63 %. Es el resultado más robusto del proyecto: ya aparecía con 6 pacientes, con la cohorte virtual de 96 y se repite en la cohorte de la prueba final. La seguridad viene de cuatro vías: la restricción por decisión, la mirada a la cola de cientos de futuros posibles, los rescates y colaciones planificados (previene las bajas con comida en vez de corregirlas después) y el tope de dosis. Las noches con un evento bajo 54 mg/dL bajan de 15,1 a 1,2 % en UVA/Padova y de 16,8 a 3,5 % en mGIPsim. Además, cada recomendación es explicable, porque sale de una simulación.

**Debilidades.** La ventaja en tiempo en rango **no se transfiere sola**: el MPC pierde 1,8 puntos en UVA/Padova y 5,6 en mGIPsim frente a la calculadora realista. Hay dos causas que se refuerzan. La primera es el tope de dosis, impuesto a sabiendas: el MPC solo puede ganar TIR con el momento de la dosis y con colaciones, no con más insulina. La segunda es el gemelo: en mGIPsim, el gemelo cree que la insulina es varias veces más débil de lo que es (su calculadora pide unas 2,4 veces la insulina por gramo de la receta, contra 1,1 en UVA/Padova), y planifica mal; el tope evitó que eso terminara en hipoglicemia grave, pero no lo vuelve un buen planificador. A eso se suma que la insulina de corrección está mal modelada en los tres modelos y que el ejercicio de mGIPsim no se parece al real. El signo del Δ TIR depende en buena parte del comparador: contra las reglas 500/1800 el MPC gana, contra una receta bien titulada pierde; lo que no cambia con el comparador es la reducción de la hipoglicemia. La **noche** es el pendiente principal: ninguna versión cumplió la meta de 10 % de noches con despertar, y el MPC sigue despertando a la persona en una de cada cuatro o cinco noches, en su mayoría para rescates preventivos. Es un intercambio real entre dormir y estar seguro que hay que discutir con el equipo clínico.

**Limitaciones.** Todo el control es simulado; con datos reales solo se validó el pronóstico, en diez personas de una base pública y en el replay de seis. Se supuso que la persona sigue siempre la recomendación, y los errores de conducta se probaron solo en parte (comidas corridas u omitidas sí; error de conteo de carbohidratos no). La basal no se titula: es fija e igual en todas las estrategias, y en la práctica el equipo clínico la bajaría ante hipoglicemias nocturnas repetidas, así que la ventaja nocturna del MPC puede estar algo inflada. La restricción de hipoglicemia no es una garantía: su cota cubre el error de muestreo de los escenarios, no el error del modelo, y solo el 78–88 % de las decisiones quedaron certificadas. El ejercicio no tiene un simulador de prueba fiel, por lo que las conclusiones sobre los días con ejercicio son las más débiles del trabajo. Diseño y prueba no son del todo independientes, porque algunas personas de los simuladores de prueba influyeron en el diseño. Por último, la validación del gemelo que se guardó en la prueba final (el error del ajuste, dentro de la muestra) fue insuficiente para decidir a quién recomendarle el MPC.

**Posibles mejoras.** Lo principal no es un controlador más astuto, sino **un gemelo que se pueda validar persona por persona** antes de confiarle una dosis: un pronóstico fuera de muestra, la respuesta a una corrección o un período en modo sugerencia. Con esa validación se podría usar un tope de dosis que dependa de la calidad del gemelo (liberar al MPC donde el gemelo es bueno y volver a la calculadora anclada donde no). Otras mejoras son: elegir en conjunto los hiperparámetros del resorte de las comidas; medir en UVA/Padova el pronóstico del gemelo persona por persona y cruzarlo con los resultados; una meta nocturna que cuente solo los despertares con glucosa bajo 70 y escenarios nocturnos con más varianza; un gemelo más fiel (contrarregulación aproximada, insulina de corrección que calce con los datos reales y un efecto de alta intensidad que no diverja); sumar los datos de P001 y más personas con frecuencia cardíaca; y, finalmente, un estudio clínico supervisado en modo «sugerencia», sin dosificar, que compare lo que recomienda el asistente con lo que decide la persona.
