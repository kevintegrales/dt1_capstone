# Gemelo de Deichmann frente a personas de mGIPsim: revisión, replays y pronóstico

*Rama `claude/peaceful-meitner-7eyf7a`. Script: `archivo/scripts/replay_perfiles.py` (7,4 min de cómputo). Tablas completas: `archivo/experimentos_intermedios/resultados_replay_perfiles.md`.*

**Resumen.** La copia del Hovorka extendido de py-mgipsim está bien implementada. Se corrigió la cohorte sorteada, que daba basales imposibles. Con 9 personas de mGIPsim en tres perfiles de ejercicio, el pronóstico del gemelo **le gana a la persistencia, pero por poco**: empata a 30 min y gana un 5 %, un 10 % y un 15 % a 60, 120 y 240 min. En el perfil activo la ventaja casi desaparece. Contra personas del propio modelo de Deichmann (control), en cambio, gana un 30–45 %. Es una conclusión preliminar: son 9 personas por mundo y 14 días de prueba cada una.

## 1. Revisión de la implementación de mGIPsim

| Qué se revisó | Resultado |
|---|---|
| Ecuaciones (`mpc/mgipsim.py` frente a `ExtHovorka/Model.py`, commit `b985f8c`) | Idénticas: 16 estados, 35 parámetros en el mismo orden, sensibilidad no lineal, F01, aclaramiento renal, tope de Q1 en [VG, 32·VG], RK4 de 1 min y estado inicial |
| Entradas y unidades | Rápidos en el canal 0 y lentos en el 1, como el original; g → mmol (1000/180,156), U/h → mU/min, bolo en un minuto |
| Datos | Los 20 `Patient_*.json` y la licencia GPL-3.0 son idénticos byte a byte al original |
| Tests | 30 de mGIPsim y la suite completa pasan |
| Comparación ejecutando el original | No se pudo correr en este entorno; la equivalencia se respalda por lectura línea a línea |

**Cohorte sorteada (corregido).** Las personas 21 en adelante se sortean variando `kb`, `EGP0`, `tmaxI` y `tmaxG`, y su basal se recalcula como la de equilibrio. Esa basal depende de los parámetros de forma no lineal, y el sorteo daba de **0,55 a 102 U/día** (un 5,5 % fuera de 8–60 U/día). Los 20 pacientes del original van de 9,3 a 48 U/día. Ahora, si la basal queda fuera de **8–60 U/día**, se vuelve a sortear con el mismo generador: quien ya estaba en el rango no cambia y el sorteo sigue siendo determinista.

**Limitaciones del modelo (no son errores de la copia).** En algunos pacientes el ejercicio aeróbico baja mucho la glucosa. La fuerza solo se representa por la frecuencia cardíaca (≈ 100 lpm), así que la baja un poco en vez de subirla. El ejercicio de alta intensidad sube la glucosa por la producción hepática.

## 2. Experimento

- **Personas.** 9 de la cohorte sorteada de mGIPsim (otro modelo que el gemelo) y, como control, 9 de la cohorte sorteada de Deichmann con los efectos ocultos del mundo de prueba (el mismo modelo que el gemelo). En cada mundo hay 3 por perfil de ejercicio: **sedentario** (sin ejercicio), **moderado** y **activo** (`mpc/bench.py`, `PROFILES`).
- **Historial.** 28 días por persona con la terapia habitual titulada. Queda lo que se registraría: CGM, comidas anotadas, bolos y reloj.
- **Prueba.** Para cada día del 15 al 28, el gemelo se ajusta con los 14 días previos (comidas y Gb comunes, como en el pronóstico con datos reales). Luego se mide:
  - **Replay:** el gemelo en lazo abierto todo el día, con lo registrado.
  - **Pronóstico:** desde una lectura cada 30 min, el filtro de Kalman del MPC pronostica a 30, 60, 120 y 240 min. «Oráculo» conoce las comidas y bolos futuros (no es realizable); «sin futuro» no, que es lo que ve el MPC.
  - **Persistencia:** la glucosa futura es la lectura actual.

## 3. El ajuste

![Ajuste del gemelo: último día de la primera ventana de cada persona.](figuras/replay_perfiles_ajuste.png)

El ajuste dentro de la ventana tiene un error mediano de 34 mg/dL en mGIPsim y de 38 en Deichmann. En mGIPsim el gemelo responde muy poco a las comidas. Es la misma falta de calce descrita en `docs/compatibilidad_mpc_mgipsim.md`: el gemelo no ajusta la cinética de la insulina y, con solo el historial, no logra separar el efecto de la comida del de la insulina.

## 4. Fuera de la ventana: replay y pronóstico

![Un día de prueba por persona (el de error de replay mediano). Rojo: replay; verde: pronóstico a 60 min; morado: persistencia a 60 min.](figuras/replay_perfiles_prueba.png)

**¿Por qué hay valores de 400 mg/dL?** Aparecen solo en las filas de Deichmann: es el techo del CGM simulado, por eso se ve una meseta plana. En mGIPsim la glucosa no pasa de unos 250 mg/dL. Lo llamativo es otra cosa: la cohorte sorteada de Deichmann, que sale sobre todo de los niños del artículo, tiene picos de comida mucho más rápidos que los datos reales.

| | Persistencia a 30 min (RMSD) |
|---|---:|
| Datos reales (HUPA-0027 / P001) | 16 / 19 mg/dL |
| mGIPsim | 20 mg/dL |
| Mundo de Deichmann sorteado | 47 mg/dL |

mGIPsim se parece más a un CGM real que nuestro propio mundo de prueba. Conviene revisar la cohorte de Deichmann aparte.

## 5. ¿Le ganamos a la persistencia?

![Error del pronóstico según el horizonte, por mundo y perfil.](figuras/replay_perfiles_horizontes.png)

| Mundo | Horizonte | Persistencia | Gemelo, oráculo | Gemelo, sin futuro |
|---|---:|---:|---:|---:|
| mGIPsim | 30 min | 20,0 | 20,6 | 20,6 |
| | 60 min | 28,2 | 26,8 | 26,9 |
| | 120 min | 38,4 | 33,6 | 34,5 |
| | 240 min | 46,9 | 38,5 | 40,2 |
| Deichmann (control) | 30 min | 46,8 | 32,6 | 33,9 |
| | 60 min | 77,8 | 43,8 | 54,0 |
| | 120 min | 104,9 | 48,0 | 75,5 |
| | 240 min | 98,9 | 44,7 | 73,1 |

*RMSD en mg/dL. Replay (mediana): 33,5 en mGIPsim y 37,8 en Deichmann.*

| mGIPsim, por perfil | 60 min: persistencia / gemelo | 120 min: persistencia / gemelo |
|---|---:|---:|
| Sedentario | 28,8 / 26,6 | 40,1 / 34,6 |
| Moderado | 26,6 / 24,6 | 36,3 / 31,2 |
| Activo | 29,1 / 29,2 | 38,6 / 37,4 |

*Gemelo sin futuro.*

![Por persona: bajo 1, el gemelo sin futuro le gana a la persistencia.](figuras/replay_perfiles_personas.png)

## 6. Conclusiones preliminares

1. **Contra mGIPsim ganamos poco y solo a horizontes largos.** A 30 min hay empate o perdemos un poco. A 120 min ganamos en 8 de 9 personas; la excepción es una persona activa (41 contra 36 mg/dL).
2. **El perfil activo es el más difícil:** a 60 min la ventaja desaparece (29 contra 29 mg/dL).
3. **Lo que gana es el filtro, no el modelo.** El replay en lazo abierto tiene una mediana de 33 mg/dL y el gemelo casi no responde a las comidas. La ventaja viene de que el filtro de Kalman corrige con cada lectura.
4. **La tubería funciona:** contra personas del mismo modelo, el gemelo gana un 30–45 %.
5. **Conocer las comidas futuras casi no ayuda en mGIPsim** (el oráculo y «sin futuro» difieren 1–2 mg/dL), justamente porque el gemelo les da poco efecto.

## 7. ¿Cambiar mGIPsim por otro modelo con ejercicio?

No se recomienda.

- Ya cumple lo que se busca: es de código abierto (GPL-3.0), tiene ejercicio y la copia es exacta.
- Su comportamiento es realista: su CGM se parece al de los datos reales.
- El problema que muestra (el gemelo no imita a una persona de otro modelo) aparecería con cualquier simulador distinto, y es justo lo que se quiere medir: la robustez del MPC a un modelo mal especificado.

Si se quiere un tercer mundo con ejercicio, para no depender de uno solo, hay modelos con ecuaciones publicadas que se podrían imitar, como la extensión de ejercicio de Roy y Parker sobre el modelo de Bergman. Falta confirmar si tienen código abierto.

**Próximos pasos posibles:** repetir con más personas y días (`--por-perfil`, `--dias`); ajustar la duración de la insulina del gemelo, que es la causa principal de la falta de calce; y revisar la rapidez de los picos de la cohorte de Deichmann.
