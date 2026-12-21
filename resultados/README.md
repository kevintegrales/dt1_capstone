# Resultados

Una carpeta por experimento, en el orden del informe. Cada una tiene un README con la pregunta, el archivo que conviene
leer y el programa que la genera.

| Carpeta | Pregunta | Informe |
|---|---|---|
| [`exploracion_datos/`](exploracion_datos/README.md) | ¿Qué muestran los datos reales? | Sección 4 |
| [`validacion_simulador/`](validacion_simulador/README.md) | ¿El simulador reproduce el modelo publicado? | Sección 5.2 |
| [`sensibilidad_gemelo/`](sensibilidad_gemelo/README.md) | ¿Qué importa al ajustar el gemelo a una persona? | Sección 5.2 |
| [`diseno_mpc/`](diseno_mpc/README.md) | ¿Cómo se eligió el diseño del MPC? | Sección 5.3 |
| [`gemelo_datos_reales/`](gemelo_datos_reales/README.md) | ¿El gemelo predice a personas reales? | Sección 6.1 |
| [`prueba_final/`](prueba_final/README.md) | **¿El MPC es seguro, llevadero y eficaz?** | Sección 6.2 |
| [`ejercicio/`](ejercicio/README.md) | ¿Sirve avisar del ejercicio? | Sección 6.3 |
| [`oraculo/`](oraculo/README.md) | ¿Cuánto se ganaría con información perfecta? | Sección 6.4 |
| [`rl/`](rl/README.md) | ¿Lo hace mejor el aprendizaje reforzado? | Sección 6.4 |
| [`calibraciones/`](calibraciones/README.md) | Calculadoras ya ajustadas, que usan los experimentos | — |

**Cómo leer los archivos.** Los `.md` y `.pdf` son para leer. En los `runs.csv`, cada fila es un día simulado de una
persona con una estrategia; sirven para rehacer las tablas.

**Siglas.** TIR: porcentaje del tiempo con glucosa entre 70 y 180 mg/dL. «Bajo 70» y «bajo 54»: porcentaje del tiempo
en hipoglicemia y en hipoglicemia importante. Rescate: azúcar para tratar una baja. IC 95 %: intervalo de confianza.
