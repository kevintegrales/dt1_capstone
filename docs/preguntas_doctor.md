# Preguntas para el doctor

<style>body { font-size: 10pt; line-height: 1.42; } h2 { margin-top: 14pt; } h3 { margin-top: 11pt; margin-bottom: 3pt; } table { font-size: 8.8pt; } .k { background: #f4eefb; padding: 5pt 9pt; border-left: 3px solid #7a4fb5; }</style>

Capstone IMT2116 · asistente de dosificación de insulina en DT1 · noviembre de 2026.

Estas preguntas sirven para validar supuestos del simulador y del asistente, y para decidir qué efectos vale la pena
modelar. Primero va la lista completa, para usarla en la llamada. Después hay una sección con el porqué de cada
pregunta y qué haríamos según la respuesta. Todos los resultados que se mencionan son **simulados**.

## Lista de preguntas

**La noche**

1. ¿Qué porcentaje de noches con alguna alarma o despertar es aceptable para una persona con DT1? ¿Hay una cifra de
   referencia (por ejemplo, menos del 10 %)?
2. En la práctica, ¿las personas tienen activas las alarmas de glucosa baja del sensor durante la noche? ¿Se
   despiertan a tratar una baja, o la mayoría simplemente duerme?
3. ¿Es razonable bajar el umbral de la alarma nocturna (hoy, bajo 75 mg/dL por 15 minutos) a 70, o usar una alarma
   que mire la tendencia? ¿O eso pone en riesgo a la persona?
4. ¿Es habitual o recomendable una colación antes de dormir para evitar bajas nocturnas? ¿De cuántos gramos y de qué
   tipo?
5. ¿Es aceptable que la glucosa nocturna quede algo más alta (por ejemplo, evitar bajar de 100–120 mg/dL) a cambio
   de menos despertares?
6. ¿Cada cuánto se ajusta la insulina basal (de acción prolongada)? ¿Aceptaría que el asistente sugiera cambios de
   basal cuando hay bajas nocturnas repetidas?

**Carga diaria sobre la persona**

7. ¿Son razonables estos topes diarios: a lo más 2 rescates de azúcar, 6 inyecciones y 2 o 3 colaciones?
8. ¿Cuántas veces al día mira una persona su sensor o su aplicación? ¿Es realista pedirle una revisión cada 30
   minutos durante el día?
9. Para tratar una baja, ¿se usa la regla de 15 g y revisar en 15 minutos? ¿En niños se ajusta por peso?

**Comidas**

10. ¿Qué tan seguido la gente come sin registrar la comida o sin ponerse bolo? ¿Cuánto se equivoca, en general, al
    contar carbohidratos?
11. ¿Es frecuente que una persona coma a horas muy distintas de un día a otro, u omita comidas?

**Ejercicio**

12. ¿Cómo ajustan las personas la insulina o los carbohidratos antes de hacer ejercicio, si es que lo hacen?
13. ¿Qué tan frecuente es la hipoglucemia tardía (horas después del ejercicio, o de noche)? ¿Cambia según el tipo de
    ejercicio?

**Efectos fisiológicos que podríamos modelar o no**

14. ¿Qué tan importante es que la sensibilidad a la insulina cambie durante el día (por ejemplo, el fenómeno del
    alba)?
15. ¿Vale la pena modelar la respuesta del glucagón (la defensa propia del cuerpo ante una baja) en personas con DT1?
16. ¿Qué otros efectos cambian mucho la glucosa en la práctica: estrés, enfermedad, menstruación, alcohol, sueño? ¿Cuál
    sería el más importante de considerar?

**Comparador y metas**

17. ¿Qué usan hoy sus pacientes para decidir la dosis: reglas como 500/1800, la calculadora de una aplicación, o
    indicaciones fijas del médico? ¿Cómo se ajustan sus constantes?
18. Las metas que usamos son: más de 70 % del tiempo entre 70 y 180 mg/dL, menos de 4 % bajo 70 y menos de 1 % bajo
    54. ¿Las usaría igual en niños? ¿Exigiría cumplirlas también en el peor paciente, o basta el promedio?
19. ¿Qué sensores usan sus pacientes? ¿Nota diferencias importantes de retraso o ruido entre marcas?

**Datos y uso**

20. ¿Sería posible conseguir datos anonimizados de pacientes (sensor, insulina, comidas), con consentimiento, para
    validar el modelo con datos de Chile?
21. ¿Qué tendría que mostrar el asistente para que usted confíe en una recomendación: la curva prevista, el riesgo
    de baja, otra cosa?

## Explicación de cada pregunta

<div class="k">

Cómo leer esta sección: **Origen** dice de dónde sale la pregunta en el proyecto. **Si responde…** dice qué haríamos
según la respuesta. «Rescate» es comer azúcar para tratar una baja; «colación» es un snack planificado; «basal» es la
insulina de acción prolongada que se pone una o dos veces al día.

</div>

### La noche

**1. Noches con despertar aceptables.**
*Origen:* en el simulador, tanto el asistente (MPC) como la mejor calculadora despiertan a la persona en cerca de la
mitad de las noches (49 a 56 %). Queremos una meta concreta. *Si responde* una cifra (por ejemplo, 10 %), esa será
la meta de las próximas semanas. Si no hay cifra clara, buscaríamos una en la literatura y la usaríamos como
referencia.

**2. Alarmas nocturnas en la vida real.**
*Origen:* en la simulación, toda baja nocturna activa una alarma y la persona se despierta a comer. Puede que en la
vida real mucha gente no tenga la alarma o no se despierte. *Si responde* que la mayoría duerme sin alarmas, la
comparación justa de noche es contra una calculadora que no despierta, y mediríamos cuánta hipoglucemia nocturna
pasa sin tratar. Si responde que sí se despiertan, nuestro escenario actual es el realista.

**3. Umbral de la alarma nocturna.**
*Origen:* la alarma suena bajo 75 mg/dL; muchas alarmas podrían ser entre 70 y 75, sin hipoglucemia real. Bajar el
umbral reduciría despertares, pero **es la alarma que protege de una baja peligrosa**: mejorar los números moviéndola
podría ser hacer trampa. *Si responde* que 70 o una alarma por tendencia es segura, la probaríamos vigilando que no
suba el tiempo bajo 54. Si responde que no, la dejamos como está.

**4. Colación antes de dormir.**
*Origen:* hoy el asistente gasta sus 2 colaciones del día antes de las 22:30 y llega a la noche sin ninguna. Una idea
es reservar una colación especial para la hora de dormir que el asistente decide si usar. *Si responde* que es
habitual, la agregamos con la cantidad que indique. Si no se recomienda, buscamos otra forma de proteger la noche.

**5. Glucosa nocturna algo más alta.**
*Origen:* el asistente intenta pasar el mayor tiempo en rango, también de noche. Apuntar un poco más alto de noche
cambiaría algo de tiempo en rango por menos despertares. *Si responde* que es aceptable, agregamos ese objetivo
nocturno. Si no, mantenemos la misma meta todo el día.

**6. Ajuste de la basal.**
*Origen:* con inyecciones (sin bomba), la noche depende sobre todo de la basal, y el asistente hoy no la toca. *Si
responde* que se ajusta periódicamente según las bajas, agregaríamos un ajuste lento (semanal) de la basal. Si
prefiere que lo decida siempre el médico, el asistente solo mostraría una alerta.

### Carga diaria sobre la persona

**7. Topes diarios.**
*Origen:* sin topes, el asistente ganaba pidiéndole demasiado a la persona (4 o más rescates al día). Pusimos estos
límites para que sea realista, y los mismos se exigen a las calculadoras. *Si responde* otros números, cambiamos los
topes y repetimos las pruebas.

**8. Revisiones durante el día.**
*Origen:* el asistente puede sugerir algo cada 30 minutos de día. Si la gente mira el sensor mucho menos, eso es
optimista. *Si responde* que es menos frecuente, simularíamos revisiones más espaciadas.

**9. Cómo tratar una baja.**
*Origen:* el asistente usa un rescate fijo de 15 g, que fue lo que mejor funcionó. *Si responde* que en niños se usa
otra cantidad (por ejemplo, 0,3 g por kilo), la ajustamos por paciente.

### Comidas

**10. Comidas no registradas y errores al contar.**
*Origen:* el simulador supone un error al contar carbohidratos y algunas comidas sin registrar. *Si responde* con
cifras, las usamos para que el simulador se parezca más a la realidad. Ya probamos una alarma de «¿comiste algo que no
registraste?» y no mejoró el control.

**11. Horarios irregulares.**
*Origen:* probamos días con comidas corridas u omitidas y el asistente aguantó. *Si responde* que es muy frecuente,
haríamos esos días la norma y no un caso especial.

### Ejercicio

**12. Ajustes antes del ejercicio.**
*Origen:* el modelo representa bien el ejercicio, pero no sabemos qué hace la gente antes de entrenar. Antes nos
comentó que la gente no suele planificar el ejercicio. *Si responde* con prácticas concretas (bajar el bolo, comer
antes), las usamos en las calculadoras para que la comparación sea justa.

**13. Hipoglucemia tardía.**
*Origen:* el modelo predice bajas horas después del ejercicio, sobre todo de noche. Queremos saber si es tan frecuente
como en el simulador. *Si responde* que sí, es una prioridad para el trabajo de la noche.

### Efectos fisiológicos que podríamos modelar o no

**14. Sensibilidad que cambia en el día.**
*Origen:* el simulador de prueba la incluye como un efecto que el asistente no conoce, y sospechamos que explica
parte de las bajas nocturnas. *Si responde* que es importante, la agregaríamos al modelo del asistente.

**15. Glucagón.**
*Origen:* en DT1 esta defensa suele estar debilitada. El simulador de prueba la incluye; el modelo del asistente no.
*Si responde* que es poco relevante, no la agregamos.

**16. Otros efectos.**
*Origen:* el modelo no incluye estrés, enfermedad, menstruación, alcohol ni sueño. *Si responde* cuál pesa más,
elegimos ese para modelarlo o para simularlo como una perturbación.

### Comparador y metas

**17. Qué usan hoy los pacientes.**
*Origen:* comparamos el asistente contra calculadoras de bolo, incluso mejores que las usuales. *Si responde* lo que
se usa en la práctica, agregamos ese comparador para que la comparación refleje la realidad.

**18. Metas clínicas.**
*Origen:* usamos las metas del consenso internacional y además exigimos cumplirlas en el peor paciente. *Si responde*
que en niños son otras, o que basta el promedio, ajustamos el criterio de evaluación.

**19. Sensores.**
*Origen:* probamos seis sensores con distinto retraso y ruido. El asistente aguantó todos; las calculadoras no. *Si
responde* qué marcas se usan, priorizamos esas en las pruebas.

### Datos y uso

**20. Datos de pacientes.**
*Origen:* el modelo solo se ha validado con datos reales de España (HUPA-UCM, 10 personas). *Si responde* que es
posible, validaríamos el pronóstico con pacientes de Chile, con consentimiento y datos anonimizados que nunca salen
del equipo.

**21. Confianza en la recomendación.**
*Origen:* hoy el asistente muestra la dosis recomendada, la curva prevista y una cota del riesgo de baja. *Si
responde* que necesita otra información, la agregamos a la presentación de la recomendación.
