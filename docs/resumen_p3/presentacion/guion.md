---
title: "Guion — Modelamiento y Resultados preliminares (P3)"
---

# Guion: Modelamiento y Resultados preliminares

**Duración objetivo: 5 min como máximo** (el 40 % de 12 min son 4:48). Unas 720 palabras: a ~150 palabras por minuto, un ritmo de exposición fluido, son ~4:48, más ~10 s de pausas. Si te pasas, acorta primero la diapo 2 y luego la 9.
El tiempo de cada diapositiva está entre corchetes. **En negrita** van las frases que no pueden faltar. Si vas atrasado,
puedes saltarte lo que está entre *[opcional]*.

---

### Diapo 1 · Modelamiento [0:05]

> Para recomendar dosis, nuestra estrategia es **decidir sobre un simulador personalizado**: un gemelo digital y un MPC.

---

### Diapo 2 · Gemelo digital: modelo de Deichmann [0:45 · acumulado 0:50]

> El gemelo es el modelo de Deichmann, de 2023: catorce ecuaciones diferenciales. La central es la de la glucosa en
> sangre. Baja por su propio efecto, por **la insulina**, y con el ejercicio porque **el músculo la consume**; sube por
> **el hígado** y por **la comida**. El ejercicio también **potencia la insulina por horas**: eso es la *Z*. Y la *d* la
> agregamos nosotros: **lo que no quedó registrado**.
>
> El gráfico muestra por qué esto importa: un trote baja la glucosa durante la sesión y **la deja más baja toda la
> noche**. Un modelo sin ejercicio no lo vería. Por eso elegimos Deichmann: **el único abierto, validado y con ejercicio**.

*[Señala los términos morados al decir «ejercicio»; no leas los símbolos.]*

---

### Diapo 3 · Cuatro ajustes al modelo [0:30 · acumulado 1:20]

> Le hicimos **cuatro ajustes** para nuestro caso. Uno: el modelo usa un acelerómetro y el paciente registra
> frecuencia cardíaca; con la fórmula de Swain y Leutholtz la llevamos a **intensidad del ejercicio** y de ahí al
> acelerómetro. Dos: el **sensor**, que mide diez minutos atrasado y con ruido. Tres: el **lápiz** y la basal fija. Y
> cuatro: lo **simulamos por lotes**. Sigue siendo Deichmann: **error menor a 0,1 mg/dL, cien veces menor que el del
> propio sensor**.

*[No leas la fórmula: señala las tres líneas diciendo «frecuencia cardíaca, intensidad, acelerómetro».]*

---

### Diapo 4 · ¿El gemelo personalizado predice? [0:30 · acumulado 1:50]

> Para personalizarlo ajustamos solo lo que el CGM permite conocer, y **un día no basta**: con tres, el error de la
> sensibilidad baja de 30 a 10 %. Además usamos un **filtro de Kalman**: con cada lectura del sensor **combina lo que
> predice el gemelo con lo que mide el CGM**. Con datos reales nunca usados para decidir, **le gana a suponer que la
> glucosa seguirá igual**: 46 contra 57 mg/dL a cuatro horas. Y también con pacientes de otro modelo.

---

### Diapo 5 · MPC: decidir simulando [0:30 · acumulado 2:20]

> Sobre el gemelo construimos un **control predictivo, MPC**. En cada evento estima el estado con el filtro, descarta
> lo peligroso y **simula cada acción en escenarios inciertos**. Elige la que **minimiza el tiempo sobre 180 sujeto a
> que el tiempo bajo 70 no pase de 4 %**. Si ninguna cumple, recomienda la más segura y avisa.

---

### Diapo 6 · Estrategia de solución [0:20 · acumulado 2:40]

> En el flujo: calibramos el gemelo y, **si no pronostica mejor que la persistencia, corregimos el ajuste**. Comparamos
> el MPC con la calculadora **en tres niveles de validación**, y si no gana, **ajustamos el controlador**: es el ciclo
> morado que recorrimos.

---

### Diapo 7 · Resultados preliminares [0:03 · acumulado 2:43]

> Ahora, los resultados.

---

### Diapo 8 · Replay con los datos del doctor — EN CURSO [0:20 · acumulado 3:03]

> Estamos haciendo el **replay con los datos del doctor**: simular sus días con lo que registró y compararlo con su
> CGM. *[Cuando esté: «El error es de __ mg/dL, contra la meta de 25».]* Ya vemos **tramos donde la curva se aleja sin
> un registro que lo explique**: lo **revisaremos con el doctor**.

---

### Diapo 9 · ¿Contra qué nos comparamos? [0:25 · acumulado 3:28]

> Nos comparamos con la **calculadora de bolo estándar**, con las reglas de ejercicio de Riddell, en tres versiones: las
> reglas 500/1800, la **titulada** y la **calibrada en el gemelo**, la más fuerte. El stock y la regla de los 15 son
> nuestros, pero **el MPC usa los mismos**, en los mismos días. En la **versión realista**, con topes de la
> literatura y el rescate confirmado con tres lecturas, la calculadora baja de cinco a dos rescates al día.

---

### Diapo 10 · Cada cambio, justificado con datos [0:27 · acumulado 3:55]

> En simulación con seis pacientes, **la primera versión del MPC era demasiado prudente**: 17 puntos menos de tiempo en
> rango. Cambiamos la restricción a la meta clínica y la brecha bajó a un punto. Con presupuestos diarios **gana en
> tiempo en rango y en hipoglicemia**, también en la versión realista: **+3,2 puntos, con 0,7 % bajo 70 contra 3,5 %**.

---

### Diapo 11 · ¿Fallaba el modelo o el controlador? [0:15 · acumulado 4:10]

> Con un **oráculo**, dándole al MPC el paciente exacto, el tiempo en rango casi no subió: **el límite era el
> controlador, no Deichmann**. Y lo que más ganaba lo pagaba con hasta diez rescates al día.

---

### Diapo 12 · ¿Funciona fuera de su propio modelo? [0:28 · acumulado 4:38]

> Probamos en dos mundos: el de Deichmann y personas de **otro simulador, UVA/Padova**. Allí, R1 deja **demasiada
> hipoglicemia**, mientras una versión más **conservadora** gana **casi 6 puntos** a la titulada **sin más
> hipoglicemia**. Lección: **el mejor ajuste depende del mundo**, y el gemelo subestima el efecto de la insulina.
> **En rojo**: estamos probando la versión realista en UVA/Padova para elegir el ajuste final.

---

### Diapo 13 · Próximos pasos [0:20 · acumulado 4:58]

> En rojo, lo que estamos haciendo: la versión realista en UVA/Padova y el replay. Lo que viene: **elegir el ajuste
> por defecto** y unificar los presupuestos; **corregir el efecto de la insulina** en el gemelo; experimentos sobre
> **cuándo avisar**; y un **detector de registros faltantes**.

*(La diapo 14, «Referencias», es de apoyo: no se presenta.)*

---

## Para ensayar

- **Practica con cronómetro** diapositiva por diapositiva. Si en la diapo 2 pasas de 55 s, nombra solo los términos
  de insulina, comida y *d*.
- **Puntos de control:** a la diapo 5 deberías llegar en ~1:50; a la 8, en ~2:45; a la 12, en ~4:05.
- **No leas los números del gráfico de la diapo 10**: señala las filas 1 y 5. En la diapo 12, señala primero el panel de Deichmann y luego el de UVA/Padova.
- **Lo rojo de las diapositivas** es lo que están haciendo en este momento (la versión realista en UVA/Padova y el
  replay con los datos del doctor): dilo como trabajo en curso, no como resultado.
- **Diapo 8:** cuando tengan el replay, reemplaza la figura y los «__» y di el RMSD en una frase. Si el replay no está
  listo, di solo que está en curso y lo que ya observan (unos 15 s).
- Si preguntan, el **resumen de estudio** (`docs/resumen_p3/resumen_p3.pdf`) tiene respuestas cortas en la secc. 11 y la
  tabla de críticas en la secc. 9.

## Preguntas probables (respuesta en una frase)

| Pregunta | Respuesta |
|---|---|
| ¿Por qué no UVA/Padova? | Es cerrado y su versión abierta no tiene ejercicio; la usamos para validar con otro modelo, y ahí el MPC conservador gana +5,8 puntos a la titulada sin más hipoglicemia. |
| ¿No están evaluando con el mismo modelo con que deciden? | No: el paciente de prueba tiene efectos que el MPC no conoce, el gemelo se ajusta solo con historial y probamos con pacientes de otro modelo. |
| ¿Basta un día para calibrar? | No: 30 % de error en la sensibilidad; con 3 días, 10 %. |
| ¿Probabilidad de hipoglicemia o tiempo bajo 70? | No son lo mismo; por eso cambiamos a restringir el tiempo bajo 70, que es la meta clínica. |
| ¿Es bueno un error de 0,1 mg/dL? | Sí: el sensor del paciente (Libre 2) tiene un error típico de ~9 % (unos 9 mg/dL a 100) y la norma ISO 15197 acepta ±15 mg/dL en un glucómetro. El error numérico es ~100 veces menor, así que no cambia ninguna decisión. Además es el máximo, no el promedio, y RK4 tiene error de orden h⁴. |
| ¿La calculadora con stock es una recomendación médica? | La fórmula y las reglas de ejercicio (Riddell) sí; el stock y la regla de los 15 inteligente son decisiones nuestras, informadas por la literatura, y el MPC usa exactamente las mismas, así que no favorecen a ninguno. Hay que validarlas con el médico. |
| ¿Cuánto tarda una decisión? | Mediana 0,1 s; la peor, unos segundos. |
| ¿Se anuncia la comida antes? | Hoy, al comer. En simulación, anunciarla 20 min antes sube todas las estrategias 3–4 puntos; lo vamos a probar con R1. |
| ¿Y el ejercicio? | Hoy se conoce el plan desde el inicio del día y hay una decisión 45 min antes; vamos a medir si hace falta tanta antelación. |
| ¿Qué es *d*? | Una perturbación que estima el filtro de Kalman: glucosa que entra o sale sin registro. Vale 0 en el modelo original. |
| ¿Cómo detectarían registros faltantes? | Si *d* (o la distancia entre el CGM y el gemelo) es grande por un rato, la app pregunta si hubo una comida o un bolo sin anotar; el umbral lo elegiríamos con los datos del paciente. |
| ¿Por qué R1 falla en UVA/Padova? | Su presupuesto diario de hipoglicemia se eligió en un mundo con glucagón, que protege de las bajas; UVA/Padova 2008 no lo tiene. Además, el gemelo subestima ~1,7 veces el efecto de la insulina. |
| ¿Por qué la calculadora rescataba tanto? | El 60 % de sus rescates ocurría con la glucosa real sobre 70 (ruido del sensor) y un tercio eran repeticiones; confirmando con 3 lecturas bajan a 2,3 al día (300 días). |
| ¿El MPC realista rescata más que la calculadora? | Sí, algo más: 3,2 contra 2,3 al día, pero con 0,7 % bajo 70 contra 3,5 % y +3,2 puntos de TIR [+1,4; +5,0]. |
| ¿Y el aprendizaje reforzado? | Queda condicionado a validar el MPC, como nos sugirieron. |
