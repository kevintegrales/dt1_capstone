---
title: "Guion — Modelamiento y Resultados preliminares (P3)"
---

# Guion: Modelamiento y Resultados preliminares

**Duración objetivo: 4 min 50 s** (40 % de 12 min). Unas 700 palabras a ~145 palabras por minuto (ritmo de conversación tranquila).
El tiempo de cada diapositiva está entre corchetes. **En negrita** van las frases que no pueden faltar. Si vas atrasado,
puedes saltarte lo que está entre *[opcional]*.

---

### Diapo 1 · Modelamiento [0:05]

> Para recomendar dosis, nuestra estrategia es **decidir sobre un simulador personalizado**: un gemelo digital y un MPC.

---

### Diapo 2 · Gemelo digital: modelo de Deichmann [0:45 · acumulado 0:50]

> El gemelo digital es el modelo de Deichmann, de 2023: catorce ecuaciones diferenciales que simulan la glucosa minuto a
> minuto. Al comer, la glucosa sube; la insulina inyectada la baja, pero
> **llega desde la piel con cerca de una hora y media de retraso**, y por eso aparece este pico. Inyectar veinte minutos
> antes lo recorta.
>
> Además, el modelo incluye **el ejercicio**: el consumo de glucosa durante la sesión y el aumento de la sensibilidad a la
> insulina por horas, que explica las hipoglicemias nocturnas que vimos en los datos.
>
> Lo elegimos porque es **el único modelo abierto, validado y con ejercicio**. UVA/Padova es cerrado y simglucose no
> tiene ejercicio.

---

### Diapo 3 · Ajustes y personalización, con datos [0:45 · acumulado 1:35]

> Le hicimos **cuatro ajustes** para nuestro caso: el ejercicio entra por la frecuencia cardíaca, modelamos el sensor
> con su retardo y su ruido, la insulina con lápiz, y lo reprogramamos para simular por lotes: una decisión toma una
> décima de segundo.
>
> **Reproduce el código original con error menor a 0,1 mg/dL**, y **un día de
> datos no basta** para personalizarlo: la sensibilidad a la insulina queda con 30 % de error; con tres días, con 10 %.
>
> Con datos reales, en noventa días que nunca usamos para decidir, **el pronóstico a horas le gana a suponer que la
> glucosa seguirá igual en todos los horizontes**. A cuatro horas, 46 contra 57 mg/dL de error.

---

### Diapo 4 · MPC: decidir simulando [0:45 · acumulado 2:20]

> Sobre ese gemelo construimos un **control predictivo, MPC**. En cada evento, como una comida o antes de entrenar, estima el estado del paciente con un filtro de Kalman, descarta lo peligroso con reglas fijas y
> **simula cada acción posible en escenarios inciertos**: errores al contar carbohidratos, en el ejercicio o en los
> parámetros.
>
> Elige la acción que **minimiza el tiempo sobre 180 sujeto a que el tiempo bajo 70 no pase de 4 %**, la misma meta
> clínica, certificada con una cota al 95 % sobre 200 escenarios. Si ninguna acción cumple, recomienda la más segura y
> avisa. Y siempre muestra la trayectoria prevista.

---

### Diapo 5 · Estrategia de solución [0:30 · acumulado 2:50]

> Este es el flujo completo. El paciente registra sus datos, los limpiamos y calibramos el gemelo; **si no pronostica
> mejor que la persistencia, corregimos el ajuste**. Luego evaluamos en paralelo la calculadora, que es la línea base,
> y el MPC. El aprendizaje reforzado queda como extensión, solo si el MPC se valida.
>
> **Validamos en tres niveles**: un mundo de prueba con efectos que el MPC no conoce, un gemelo ajustado solo con el
> historial, y pacientes de otro modelo. Si no gana, **ajustamos el controlador**: ese ciclo morado es el que recorrimos.

---

### Diapo 6 · Resultados preliminares [0:05 · acumulado 2:55]

> Todos los resultados son en simulación, con seis pacientes virtuales y **contra la calculadora en los mismos días**.

---

### Diapo 7 · Cada cambio, justificado con datos [0:40 · acumulado 3:35]

> Las fichas grises son la calculadora y los puntos morados, el MPC. **La primera versión era demasiado prudente**:
> casi sin hipoglicemia, pero con 17 puntos menos de tiempo en rango. Por eso cambiamos la restricción a la meta
> clínica, el tiempo bajo 70, y la diferencia bajó a un punto.
>
> Con topes realistas de inyecciones e ingestas empata. Y la versión actual, con presupuestos diarios, **gana en tiempo en rango y en hipoglicemia**, con intervalo de confianza
> que no cruza el cero.

---

### Diapo 8 · ¿Fallaba el modelo o el controlador? [0:25 · acumulado 4:00]

> Para decidir qué cambiar hicimos un experimento de **oráculo**: le dimos al MPC el paciente exacto. El tiempo en rango
> casi no subió, así que **el límite no era el modelo de Deichmann, era el controlador**. Y vimos que las variantes que
> más ganaban lo pagaban con hasta diez rescates al día. Por eso agregamos un presupuesto de rescates.

---

### Diapo 9 · Ajuste actual del MPC (R1) [0:35 · acumulado 4:35]

> En trescientos días, el ajuste actual le gana a la calculadora en **2,5 puntos de tiempo en rango, con intervalo de
> 0,5 a 4,7**, con **2,7 % del tiempo bajo 70 contra 4,6 %** y menos rescates. Tres de seis pacientes cumplen el criterio
> completo; con la calculadora, ninguno. Con pacientes de otro modelo, la versión anterior ya ganaba 3,8 puntos.
>
> *[opcional]* La ganancia todavía es modesta, y el paciente aún come muchas veces al día.

---

### Diapo 10 · Próximos pasos [0:15 · acumulado 4:50]

> Lo que sigue: **unificar los presupuestos en una sola formulación**, darle al gemelo **una sensibilidad confiable para
> dosificar** y probar con los **datos del Paciente 1**.

---

## Para ensayar

- **Practica con cronómetro** diapositiva por diapositiva. Si en la diapo 4 pasas de 50 s, recorta la lista de escenarios
  («escenarios inciertos» basta).
- **Puntos de control:** a la diapo 4 deberías llegar en ~1:35; a la 7, en ~2:55; a la 9, en ~4:00.
- **No leas los números del gráfico de la diapo 7**: señala las filas 1 y 4. Los números exactos los dice la diapo 9.
- Si preguntan, el **resumen de estudio** (`docs/resumen_p3/resumen_p3.pdf`) tiene respuestas cortas en la secc. 11 y la
  tabla de críticas en la secc. 9.

## Preguntas probables (respuesta en una frase)

| Pregunta | Respuesta |
|---|---|
| ¿Por qué no UVA/Padova? | Es cerrado y su versión abierta no tiene ejercicio; la usamos para validar con otro modelo, y ahí el MPC también gana. |
| ¿No están evaluando con el mismo modelo con que deciden? | No: el paciente de prueba tiene efectos que el MPC no conoce, el gemelo se ajusta solo con historial y probamos con pacientes de otro modelo. |
| ¿Basta un día para calibrar? | No: 30 % de error en la sensibilidad; con 3 días, 10 %. |
| ¿Probabilidad de hipoglicemia o tiempo bajo 70? | No son lo mismo; por eso cambiamos a restringir el tiempo bajo 70, que es la meta clínica. |
| ¿Cuánto tarda una decisión? | Mediana 0,1 s; la peor, unos segundos. |
| ¿Se anuncia la comida antes? | No: al comer. Si se anunciara 20 min antes, todas las estrategias suben 3–4 puntos. |
| ¿Y el aprendizaje reforzado? | Queda condicionado a validar el MPC, como nos sugirieron. |
