---
title: "Guion — Modelamiento y Resultados preliminares (P3)"
---

# Guion: Modelamiento y Resultados preliminares

**Duración objetivo: ~4 min 55 s** (40 % de 12 min). Unas 650 palabras (~4:30 a ~145 palabras por minuto) más ~30 s de pausas para señalar la ecuación y las figuras, y para decir el resultado del replay cuando esté.
El tiempo de cada diapositiva está entre corchetes. **En negrita** van las frases que no pueden faltar. Si vas atrasado,
puedes saltarte lo que está entre *[opcional]*.

---

### Diapo 1 · Modelamiento [0:05]

> Para recomendar dosis, nuestra estrategia es **decidir sobre un simulador personalizado**: un gemelo digital y un MPC.

---

### Diapo 2 · Gemelo digital: modelo de Deichmann [0:50 · acumulado 0:55]

> El gemelo es el modelo de Deichmann, de 2023: catorce ecuaciones diferenciales. La central es esta, la de la glucosa en
> sangre. La glucosa **baja** por su propio efecto, por **la insulina, potenciada por el ejercicio**, y por el músculo que
> la consume al entrenar; **sube** por la producción del hígado y por **la comida**. El último término, *d*, lo agregamos
> nosotros: captura **lo que no quedó registrado**.
>
> En el gráfico: la insulina llega **cerca de una hora y media después que la comida**, y por eso aparece el pico.
> Lo elegimos porque es **el único modelo abierto, validado y con ejercicio**.

*[Señala los términos de izquierda a derecha mientras los nombras; no leas los símbolos.]*

---

### Diapo 3 · Cuatro ajustes al modelo [0:30 · acumulado 1:25]

> Le hicimos **cuatro ajustes** para nuestro caso. Uno: el modelo usa un acelerómetro y el paciente registra
> frecuencia cardíaca; con la fórmula de Swain y Leutholtz la llevamos a **intensidad del ejercicio** y de ahí al
> acelerómetro. Dos: el **sensor**, que mide diez minutos atrasado y con ruido. Tres: el **lápiz** y la basal fija. Y
> cuatro: lo **simulamos por lotes**. Sigue siendo Deichmann: **error menor a 0,1 mg/dL, cien veces menor que el del
> propio sensor**.

*[No leas la fórmula: señala las tres líneas diciendo «frecuencia cardíaca, intensidad, acelerómetro».]*

---

### Diapo 4 · ¿El gemelo personalizado predice? [0:30 · acumulado 1:55]

> Para personalizarlo ajustamos solo lo que el CGM permite conocer, y **un día no basta**: con tres, el error de la
> sensibilidad baja de 30 a 10 %. Además usamos un **filtro de Kalman**: con cada lectura del sensor **combina lo que
> predice el gemelo con lo que mide el CGM**, y así corrige lo que no se ve. Con datos reales nunca usados para decidir,
> **le gana a suponer que la glucosa seguirá igual**: a cuatro horas, 46 contra 57 mg/dL.

---

### Diapo 5 · MPC: decidir simulando [0:35 · acumulado 2:30]

> Sobre el gemelo construimos un **control predictivo, MPC**. En cada evento, como una comida, estima el estado con el
> filtro, descarta lo peligroso con reglas fijas y **simula cada acción en escenarios inciertos**. Elige la que
> **minimiza el tiempo sobre 180 sujeto a que el tiempo bajo 70 no pase de 4 %**, certificada al 95 %. Si ninguna
> cumple, recomienda la más segura y avisa.

---

### Diapo 6 · Estrategia de solución [0:20 · acumulado 2:50]

> En el flujo: calibramos el gemelo y, **si no pronostica mejor que la persistencia, corregimos el ajuste**. Comparamos
> el MPC con la calculadora **en tres niveles de validación**, y si no gana, **ajustamos el controlador**: es el ciclo
> morado que recorrimos.

---

### Diapo 7 · Resultados preliminares [0:05 · acumulado 2:55]

> Partimos por el gemelo con datos reales, y luego el MPC, siempre **contra la calculadora en los mismos días**.

---

### Diapo 8 · Replay con los datos del doctor — EN CURSO [0:20 · acumulado 3:15]

> Estamos haciendo el **replay con los datos del doctor**: simular sus días con lo que registró y compararlo con su
> CGM. *[Cuando esté: «El error es de __ mg/dL, contra la meta de 25».]* Ya vemos **tramos donde la curva se aleja sin
> un registro que lo explique**: lo **revisaremos con el doctor**.

---

### Diapo 9 · Cada cambio, justificado con datos [0:30 · acumulado 3:45]

> Ahora el MPC, en simulación con seis pacientes. **La primera versión era demasiado prudente**: casi sin hipoglicemia,
> pero con 17 puntos menos de tiempo en rango. Cambiamos la restricción a la meta clínica y la brecha bajó a un punto.
> La versión actual, con presupuestos diarios, **gana en tiempo en rango y en hipoglicemia**.

---

### Diapo 10 · ¿Fallaba el modelo o el controlador? [0:20 · acumulado 4:05]

> Con un **oráculo**, dándole al MPC el paciente exacto, el tiempo en rango casi no subió: **el límite era el
> controlador, no Deichmann**. Y lo que más ganaba lo pagaba con hasta diez rescates al día: por eso los limitamos.

---

### Diapo 11 · Ajuste actual del MPC (R1) [0:25 · acumulado 4:30]

> En trescientos días, le gana a la calculadora en **2,5 puntos de tiempo en rango, con intervalo de 0,5 a 4,7**, con
> **2,7 % bajo 70 contra 4,6 %** y menos rescates. Tres de seis pacientes cumplen el criterio; con la calculadora,
> ninguno. Con pacientes de otro modelo, **R1 está en curso**.

---

### Diapo 12 · Próximos pasos [0:25 · acumulado 4:55]

> En rojo, lo que estamos haciendo: el replay y R1 con UVA/Padova. Lo que viene: **unificar los presupuestos** del MPC,
> una **sensibilidad confiable para dosificar**, experimentos sobre **cuándo avisar** la comida y el ejercicio, y un
> **detector de «falta de registro»**: si el CGM se aleja del gemelo, preguntar «¿comiste o te inyectaste?».

*(La diapo 13, «Referencias», es de apoyo: no se presenta.)*

---

## Para ensayar

- **Practica con cronómetro** diapositiva por diapositiva. Si en la diapo 2 pasas de 55 s, nombra solo los términos
  de insulina, comida y *d*.
- **Puntos de control:** a la diapo 5 deberías llegar en ~1:55; a la 8, en ~2:55; a la 11, en ~4:05.
- **No leas los números del gráfico de la diapo 9**: señala las filas 1 y 4. Los números exactos los dice la diapo 11.
- **Lo rojo de las diapositivas** es lo que están haciendo en este momento (replay con los datos del doctor y R1 con
  UVA/Padova): dilo como trabajo en curso, no como resultado.
- **Diapo 8:** cuando tengan el replay, reemplaza la figura y los «__» y di el RMSD en una frase. Si el replay no está
  listo, di solo que está en curso y lo que ya observan (unos 15 s).
- Si preguntan, el **resumen de estudio** (`docs/resumen_p3/resumen_p3.pdf`) tiene respuestas cortas en la secc. 11 y la
  tabla de críticas en la secc. 9.

## Preguntas probables (respuesta en una frase)

| Pregunta | Respuesta |
|---|---|
| ¿Por qué no UVA/Padova? | Es cerrado y su versión abierta no tiene ejercicio; la usamos para validar con otro modelo, y ahí el MPC también gana. |
| ¿No están evaluando con el mismo modelo con que deciden? | No: el paciente de prueba tiene efectos que el MPC no conoce, el gemelo se ajusta solo con historial y probamos con pacientes de otro modelo. |
| ¿Basta un día para calibrar? | No: 30 % de error en la sensibilidad; con 3 días, 10 %. |
| ¿Probabilidad de hipoglicemia o tiempo bajo 70? | No son lo mismo; por eso cambiamos a restringir el tiempo bajo 70, que es la meta clínica. |
| ¿Es bueno un error de 0,1 mg/dL? | Sí: el sensor del paciente (Libre 2) tiene un error típico de ~9 % (unos 9 mg/dL a 100) y la norma ISO 15197 acepta ±15 mg/dL en un glucómetro. El error numérico es ~100 veces menor, así que no cambia ninguna decisión. Además es el máximo, no el promedio, y RK4 tiene error de orden h⁴. |
| ¿Cuánto tarda una decisión? | Mediana 0,1 s; la peor, unos segundos. |
| ¿Se anuncia la comida antes? | Hoy, al comer. En simulación, anunciarla 20 min antes sube todas las estrategias 3–4 puntos; lo vamos a probar con R1. |
| ¿Y el ejercicio? | Hoy se conoce el plan desde el inicio del día y hay una decisión 45 min antes; vamos a medir si hace falta tanta antelación. |
| ¿Qué es *d*? | Una perturbación que estima el filtro de Kalman: glucosa que entra o sale sin registro. Vale 0 en el modelo original. |
| ¿Cómo detectarían registros faltantes? | Si *d* (o la distancia entre el CGM y el gemelo) es grande por un rato, la app pregunta si hubo una comida o un bolo sin anotar; el umbral lo elegiríamos con los datos del paciente. |
| ¿Y el aprendizaje reforzado? | Queda condicionado a validar el MPC, como nos sugirieron. |
