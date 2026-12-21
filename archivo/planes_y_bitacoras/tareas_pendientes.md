# Tareas pendientes

> Las pruebas finales (`archivo/planes_y_bitacoras/pruebas_finales/PLAN.md`, sección 2.4) cubren varias de estas tareas con cientos de
> pacientes. Las de ejercicio marcadas como hechas se probaron con 6 pacientes en `ejercicio_resumen.md`.

Lista viva de lo que falta, para el equipo. Se actualiza al cerrar cada tarea (marcar con `[x]` y dejar el documento
donde quedó el resultado). Lo ya hecho y sus resultados están en `experimentos_y_objetivos.md` e `informe_final.md`.

## 1. La noche (prioridad de estas semanas)

Hoy, en el mundo de prueba, la persona despierta en la mitad de las noches (MPC final: 51 %; calculadora inteligente:
49 %; días de evaluación, `resultados_fase3_evaluacion.md`).

- [ ] **Reducir las noches con algún despertar a menos del 10 %**, o a la cifra que fije la literatura o el doctor.
- [ ] **Comparar contra calculadoras que no despiertan de noche**: lo que la mayoría de la gente hace al dormir (sin
      alarma ni rescates después de las 22:30).
- [ ] Agregar «noches con algún despertar» como meta de la evaluación, al mismo nivel que el tiempo bajo 70.

Ideas para lograrlo:

- [ ] Una **colación especial para la hora de dormir**, aparte del tope de colaciones del día; el MPC decide si se
      consume o no. (Hoy el MPC llega a las 22:30 con las 2 colaciones del día gastadas.)
- [ ] **Más varianza en los escenarios nocturnos**: con un tope de 0,1 rescates nocturnos esperados ocurren ~0,6.
      Primero medir la calibración: probabilidad de alarma que predice el gemelo a las 22:30 contra lo que pasa.
- [ ] Una **meta de despertares esperados** en la decisión de la hora de dormir (partir del tope de 0,1 rescates
      nocturnos, que no le cuesta nada al día).
- [ ] **Ajustar la insulina basal con un lazo lento** (semanal), como titulan los médicos.
- [ ] **Consultar con el doctor** si conviene cambiar el umbral de la alarma nocturna. Es la alarma que protege de una
      hipoglucemia peligrosa: moverla puede mejorar los números sin mejorar la seguridad.

## 2. Ejercicio

- [x] **Comprobar que el anuncio planificado del ejercicio tiene un efecto en los resultados del MPC**: mismos días con
      la sesión anunciada al inicio del día, anunciada 45 min antes y sin anunciar; comparar TIR, bajo 70 y rescates.
- [x] Probar ejercicio **sin anunciar** (según el doctor, la gente no suele planificarlo) y ejercicio que **no ocurre
      tal como se planificó** (otra duración o intensidad).
- [ ] **Validar la conversión frecuencia cardíaca → ejercicio del modelo** con glucosa real después de sesiones:
      pronóstico de 0 a 6 h con la FC minuto a minuto, con la intensidad promedio y sin ejercicio, contra la
      persistencia. Datos: HUPA-UCM (Fitbit), actividades de P001, T1DEXI si se consigue acceso. Ver
      `explicacion/explicacion_gemelo_mpc.pdf`, sección 3.4.

## 3. Otros mundos y simuladores

- [ ] **py-mgipsim como tercer mundo de evaluación** (Hovorka extendido con ejercicio por frecuencia cardíaca; Python;
      licencia GPL-3, revisar implicancias si se copia código). Cubre lo que falta hoy: otra fisiología *con* ejercicio.
      Integración parecida a `mpc/uva_padova.py`.
- [ ] Decidir con datos si vale la pena cambiar el gemelo: ajustar el Hovorka extendido por persona con HUPA-UCM y
      comparar su pronóstico a 1, 2 y 4 h con el de Deichmann. No reemplazar el gemelo sin esa evidencia.
- [ ] **Cohorte de pacientes virtuales más grande** (hoy 96 pacientes × 3 días; calibrar las calculadoras cuesta
      ~13 min de cómputo por paciente).
- [ ] Revisar el replay con muchos pacientes de UVA/Padova.

## 4. Datos reales y validación del gemelo

- [ ] **Replay con datos reales de la plataforma dm1lab.cl para los tres modelos** (Deichmann, UVA/Padova y mGIPsim):
      cuál reproduce mejor a personas reales. Ver `archivo/planes_y_bitacoras/pruebas_finales/PLAN.md`, sección R1.
- [ ] **Replay del gemelo de Deichmann sobre UVA/Padova y mGIPsim**, como diagnóstico: cruzar la calidad del
      gemelo con la ganancia del MPC. Ver `archivo/planes_y_bitacoras/pruebas_finales/PLAN.md`, sección R2.

- [ ] Buscar otras bases de datos reales además de HUPA-UCM.
- [ ] Importar la frecuencia cardíaca de HUPA-UCM a la plataforma, para validar el gemelo con ejercicio.
- [ ] Reporte completo de P001 con `scripts/gemelo/platform_validation.py` (tiene fuerza y carrera, y días con sensor de 5 min).
- [ ] Identificabilidad: agregar perfiles de verosimilitud de $p_3$ (barato, con el mismo código de ajuste) y,
      opcionalmente, un análisis estructural formal.

## 5. Parámetros de entrada por persona

- [ ] **Permitir configurar por persona los parámetros de entrada del asistente**, en vez de dejarlos fijos en el
      código. Cada uno con un valor por defecto, su rango permitido y una advertencia cuando se elige un valor riesgoso:
  - **Horas de las comidas**: un horario inicial que se reajuste solo a medida que lleguen datos de la persona.
  - **Horas de dormir y despertar**: hoy son fijas, de 22:30 a 7:00, y definen la última decisión del día y la
        noche tranquila.
  - **Tipo de insulina**: rápida, por ejemplo lispro, aspart o fiasp, con su curva de acción, y basal, por ejemplo
        glargina o degludec, con su dosis y hora.
  - **Tipo de rescate**: cantidad fija (10, 15 o 20 g) o por peso, tipo de carbohidrato (rápido o lento) y cuántas
        lecturas confirman la alarma.
  - **Tope de rescates al día**: hoy 1,5 rescates esperados.
  - **Tope de colaciones al día**: hoy 2, más la posible colación especial de la noche.
- [ ] **Documentar los riesgos de cada parámetro** y mostrarlos al configurar. Por ejemplo:
  - Topes altos de rescates o colaciones dejan que el MPC «gane comiendo». Sube el tiempo en rango, pero también los
        carbohidratos y las calorías del día, con riesgo de aumento de peso. La persona termina comiendo sin hambre y se
        acerca a la hiperglucemia, y la carga se vuelve poco realista: el primer MPC llegaba a 4 o más rescates al día.
  - Topes muy bajos dejan al MPC sin forma de evitar una hipoglucemia que ya viene, salvo esperar.
  - Un horario de comidas o de sueño equivocado hace que el MPC planifique para comidas que no llegan, o que deje la
        noche sin cubrir.
  - Un tipo de insulina mal declarado cambia la curva de acción. El modelo creería que la insulina actúa más rápido o
        más lento de lo real, con riesgo de dosis acumuladas.
- [ ] Revisar con el doctor los rangos permitidos y los valores por defecto.

## 6. Preguntas abiertas para el asesor

- [ ] La cota de t de Student sobre una variable con mucha masa en cero: ¿hay una cota mejor?
- [ ] La restricción es por decisión y la meta clínica es por día: ¿cómo componerlas sin sobreajustar a un simulador?
- [ ] ¿Vale la pena un método de aprendizaje reforzado sobre el mismo gemelo?

## 7. Entrega

- [ ] Presentación final y su orden.
- [ ] Plantilla del informe, si falta.
- [ ] Reunión con el doctor esta semana y otra la última semana de clases (llevar las preguntas de la noche y de la
      alarma).
