---
title: "Guion — Modelamiento y Resultados preliminares (P3)"
---

# Guion: Modelamiento y Resultados preliminares

**Duración objetivo: 5 min como máximo** (el 40 % de 12 min son 4:48). Unas 720 palabras: a ~150 palabras por minuto, un ritmo de exposición fluido, son ~4:49, más ~10 s de pausas. Si te pasas, acorta primero la diapo 2 y luego la 9.
El tiempo de cada diapositiva está entre corchetes. **En negrita** van las frases que no pueden faltar. Si vas atrasado,
puedes saltarte lo que está entre *[opcional]*.

---

### Diapo 1 · Modelamiento [0:05]

> Para recomendar dosis, nuestra estrategia es **decidir sobre un simulador personalizado**: un gemelo digital y un MPC.

---

### Diapo 2 · Gemelo digital: modelo de Deichmann [0:40 · acumulado 0:45]

> El gemelo es el modelo de Deichmann, de 2023: catorce ecuaciones diferenciales. La central es la de la glucosa en
> sangre. Baja por su propio efecto, por **la insulina**, y con el ejercicio porque **el músculo la consume**; sube por
> **el hígado** y por **la comida**. El ejercicio también **potencia la insulina por horas**: eso es la *Z*. Y la *d* la
> agregamos nosotros: **lo que no quedó registrado**.
>
> En el gráfico, un trote **deja la glucosa más baja toda la noche**; un modelo sin ejercicio no lo vería. Por eso
> elegimos Deichmann: **el único abierto, validado y con ejercicio**.

*[Señala los términos morados al decir «ejercicio»; no leas los símbolos.]*

---

### Diapo 3 · Cuatro ajustes al modelo [0:30 · acumulado 1:15]

> Le hicimos **cuatro ajustes** para nuestro caso. Uno: el modelo usa un acelerómetro y el paciente registra
> frecuencia cardíaca; con la fórmula de Swain y Leutholtz la llevamos a **intensidad del ejercicio** y de ahí al
> acelerómetro. Dos: el **sensor**, que mide diez minutos atrasado y con ruido. Tres: el **lápiz** y la basal fija. Y
> cuatro: lo **simulamos por lotes**. Sigue siendo Deichmann: **error menor a 0,1 mg/dL, cien veces menor que el del
> propio sensor**.

*[No leas la fórmula: señala las tres líneas diciendo «frecuencia cardíaca, intensidad, acelerómetro».]*

---

### Diapo 4 · ¿El gemelo personalizado predice? [0:30 · acumulado 1:45]

> Para personalizarlo ajustamos solo lo que el CGM permite conocer, y **un día no basta**: con tres, el error de la
> sensibilidad baja de 30 a 10 %. Además usamos un **filtro de Kalman**: con cada lectura del sensor **combina lo que
> predice el gemelo con lo que mide el CGM**. Con datos reales nunca usados para decidir, **le gana a suponer que la
> glucosa seguirá igual**: 46 contra 57 mg/dL a cuatro horas. Y también con pacientes de otro modelo.

---

### Diapo 5 · MPC: decidir simulando [0:30 · acumulado 2:15]

> Sobre el gemelo construimos un **control predictivo, MPC**. En cada evento estima el estado con el filtro, descarta
> lo peligroso y **simula cada acción en escenarios inciertos**. Elige la que **minimiza el tiempo sobre 180 sujeto a
> que el tiempo bajo 70 no pase de 4 %**. Si ninguna cumple, recomienda la más segura y avisa.

---

### Diapo 6 · Estrategia de solución [0:15 · acumulado 2:30]

> Calibramos el gemelo y, **si no pronostica mejor que la persistencia, lo corregimos**. Validamos el MPC contra la
> calculadora **en tres niveles**, y si no gana, **ajustamos el controlador**: el ciclo morado.

---

### Diapo 7 · Resultados preliminares [0:03 · acumulado 2:33]

> Ahora, los resultados.

---

### Diapo 8 · Lo que ve el MPC con datos reales [0:21 · acumulado 2:54]

> Así se ve el gemelo con datos reales. En azul, **el filtro de Kalman lo corrige con cada lectura**, así que calza casi
> exacto. En la comida se corta la información y **el MPC predice cinco horas solo con lo declarado**; la banda son sus
> escenarios. En un día elegido automáticamente, se equivoca en 30 mg/dL, contra 38 de suponer que la glucosa seguirá igual.

*[Señala primero el tramo azul y luego la línea vertical de la comida. Si preguntan por el gráfico de la derecha: es un
ejemplo favorable elegido a mano, y por eso mostramos también el automático.]*

---

### Diapo 9 · ¿Contra qué nos comparamos? [0:25 · acumulado 3:19]

> Nos comparamos con la **calculadora de bolo estándar**, con las reglas de ejercicio de Riddell, en tres versiones: las
> reglas 500/1800, la **titulada** y la **calibrada en el gemelo**, la más fuerte. El stock y la regla de los 15 son
> nuestros, pero **el MPC usa los mismos**, en los mismos días. En la **versión realista**, con topes de la
> literatura y el rescate confirmado con tres lecturas, la calculadora baja de cinco a dos rescates al día.

---

### Diapo 10 · Cada cambio, justificado con datos [0:18 · acumulado 3:37]

> **La primera versión del MPC era demasiado prudente**: 17 puntos menos de tiempo en rango. Cambiamos la restricción
> a la meta clínica y agregamos presupuestos diarios, hasta **ganar en tiempo en rango y en hipoglicemia**.

---

### Diapo 11 · ¿Fallaba el modelo o el controlador? [0:15 · acumulado 3:52]

> Con un **oráculo**, dándole al MPC el paciente exacto, el tiempo en rango casi no subió: **el límite era el
> controlador, no Deichmann**. Y lo que más ganaba lo pagaba con hasta diez rescates al día.

---

### Diapo 12 · Resultado principal: MPC realista [0:28 · acumulado 4:20]

> Nuestro resultado principal es el **MPC realista**, con topes de la literatura y rescates confirmados con tres
> lecturas. En el mundo de Deichmann, en trescientos días, le gana a la calculadora con esas mismas reglas por **3,2 puntos de tiempo en rango**,
> con intervalo de 1,4 a 5, y a las reglas 500/1800 por **6,3**, con **0,7 % bajo 70, contra 3,5 y 3,1 %**. El costo:
> **más ingestas extra al día**.

---

### Diapo 13 · ¿Funciona fuera de su propio modelo? [0:22 · acumulado 4:42]

> Con personas de **otro simulador, UVA/Padova**, R1 realista deja **demasiada hipoglicemia**, y la **conservadora
> realista** gana **4,6 puntos** a las reglas. **El mejor ajuste depende del mundo**: la candidata por defecto es la
> conservadora, que cumple los topes en ambos.

---

### Diapo 14 · Próximos pasos [0:17 · acumulado 4:59]

> Lo que viene: **elegir el ajuste por defecto** y unificar los presupuestos; **corregir el efecto de la insulina** en
> el gemelo; experimentos sobre **cuándo avisar**; y un **detector de registros faltantes**.

*(La diapo 15, «Referencias», es de apoyo: no se presenta.)*

---

## Para ensayar

- **Practica con cronómetro** diapositiva por diapositiva. Si en la diapo 2 pasas de 55 s, nombra solo los términos
  de insulina, comida y *d*.
- **Puntos de control:** a la diapo 5 deberías llegar en ~1:45; a la 8, en ~2:35; a la 12, en ~3:50.
- **No leas los números del gráfico de la diapo 10**: señala las filas 1 y 5. En la diapo 12, los números van en las tarjetas de abajo; en el gráfico, basta con mostrar que el punto morado queda a la derecha (TIR) y a la izquierda (bajo 70) en casi todos los pacientes.
- **Diapo 13:** señala primero el panel de Deichmann y luego el de UVA/Padova.
- **Diapo 8:** no leas los errores del pie de la figura; di solo el del día automático (30 contra 38).
- Si preguntan, el **resumen de estudio** (`archivo/documentos_previos/resumen_p3/resumen_p3.pdf`) tiene respuestas cortas en la secc. 11 y la
  tabla de críticas en la secc. 9.

## Preguntas probables (respuesta en una frase)

| Pregunta | Respuesta |
|---|---|
| ¿Por qué no UVA/Padova? | Es cerrado y su versión abierta no tiene ejercicio; la usamos para validar con otro modelo, y ahí la conservadora realista gana +4,6 puntos a las reglas 500/1800 [+2,0; +7,6] y +3,4 a la titulada [+0,1; +6,7]. |
| ¿No están evaluando con el mismo modelo con que deciden? | No: el paciente de prueba tiene efectos que el MPC no conoce, el gemelo se ajusta solo con historial y probamos con pacientes de otro modelo. |
| ¿Basta un día para calibrar? | No: 30 % de error en la sensibilidad; con 3 días, 10 %. |
| ¿Probabilidad de hipoglicemia o tiempo bajo 70? | No son lo mismo; por eso cambiamos a restringir el tiempo bajo 70, que es la meta clínica. |
| ¿Es bueno un error de 0,1 mg/dL? | Sí: el sensor del paciente (Libre 2) tiene un error típico de ~9 % (unos 9 mg/dL a 100) y la norma ISO 15197 acepta ±15 mg/dL en un glucómetro. El error numérico es ~100 veces menor, así que no cambia ninguna decisión. Además es el máximo, no el promedio, y RK4 tiene error de orden h⁴. |
| ¿La calculadora con stock es una recomendación médica? | La fórmula y las reglas de ejercicio (Riddell) sí; el stock y la regla de los 15 inteligente son decisiones nuestras, informadas por la literatura, y el MPC usa exactamente las mismas, así que no favorecen a ninguno. Hay que validarlas con el médico. |
| ¿Cuánto tarda una decisión? | Mediana 0,1 s; la peor, unos segundos. |
| ¿Se anuncia la comida antes? | Hoy, al comer. En simulación, anunciarla 20 min antes sube todas las estrategias 3–4 puntos; lo vamos a probar con R1. |
| ¿Y el ejercicio? | Hoy se conoce el plan desde el inicio del día y hay una decisión 45 min antes; vamos a medir si hace falta tanta antelación. |
| ¿Qué es *d*? | Una perturbación que estima el filtro de Kalman: glucosa que entra o sale sin registro. Vale 0 en el modelo original. |
| ¿Por qué el seguimiento calza tan bien? | Porque el filtro de Kalman corrige el gemelo con cada lectura; lo que mide el modelo es la predicción desde la comida, que no usa ninguna lectura posterior. |
| ¿Cómo detectarían registros faltantes? | Si *d* (o la distancia entre el CGM y el gemelo) es grande por un rato, la app pregunta si hubo una comida o un bolo sin anotar; el umbral lo elegiríamos con los datos del paciente. |
| ¿Por qué R1 falla en UVA/Padova? | Su presupuesto diario de hipoglicemia se eligió en un mundo con glucagón, que protege de las bajas; UVA/Padova 2008 no lo tiene. Además, el gemelo subestima ~1,7 veces el efecto de la insulina. |
| ¿Por qué la calculadora rescataba tanto? | El 60 % de sus rescates ocurría con la glucosa real sobre 70 (ruido del sensor) y un tercio eran repeticiones; confirmando con 3 lecturas bajan a 2,3 al día (300 días). |
| ¿Entonces cuál es el ajuste final? | Aún no está decidido: la candidata por defecto es la conservadora realista (cumple los topes en los dos mundos); el R1 con la alarma normal es el mejor en Deichmann, pero falta probarlo en UVA/Padova. |
| ¿Qué es exactamente el «MPC realista»? | R1 con la alarma normal (no la menos sensible), topes de la literatura (≤ 6 bolos, ≤ 3 colaciones, ≤ 2 rescates esperados al día) y rescate confirmado con 3 lecturas, igual que la calculadora inteligente con que se compara. |
| ¿El MPC realista rescata más que la calculadora? | Sí, algo más: 3,2 contra 2,3 al día, pero con 0,7 % bajo 70 contra 3,5 % y +3,2 puntos de TIR [+1,4; +5,0]. |
| ¿Y el aprendizaje reforzado? | Queda condicionado a validar el MPC, como nos sugirieron. |
