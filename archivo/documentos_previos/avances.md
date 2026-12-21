# Avances del asistente digital para la dosificación de insulina

## Contexto

Una persona con diabetes tipo 1 no produce insulina, la hormona que permite que la glucosa de la sangre entre a las
células. Por eso debe inyectársela. Usa una insulina lenta, llamada **basal**, que cubre las necesidades de fondo del
día, y dosis de insulina rápida, llamadas **bolos**, para las comidas o para corregir una glucosa alta. Muchas personas
miden su glucosa con un **sensor continuo (CGM)**, un pequeño dispositivo en el brazo que entrega una lectura cada 5 a
15 minutos.

Cada día, la persona toma varias decisiones: cuánta insulina inyectarse, cuándo comer algo extra y cuándo tomar azúcar
porque la glucosa está bajando. Si se inyecta de menos, la glucosa sube demasiado (**hiperglicemia**), lo que daña el
cuerpo a largo plazo. Si se inyecta de más, la glucosa baja demasiado (**hipoglicemia**), lo que puede ser peligroso en
minutos. Hoy la mayoría usa una **calculadora de bolo**, una fórmula simple que mira los gramos de carbohidratos de la
comida, la glucosa actual y la insulina que todavía está actuando.

Nuestro asistente decide de otra manera. Primero construye un **gemelo digital**: un simulador de la glucosa de la
persona, basado en un modelo matemático publicado (el modelo de Deichmann et al., 2023, de 14 ecuaciones
diferenciales), y ajustado a sus datos. Sobre ese gemelo funciona un **control predictivo (MPC)**. Cada vez que hay
que decidir algo, el MPC prueba en el simulador todas las acciones posibles, imagina cientos de futuros inciertos para
cada una y recomienda la que deja menos tiempo con la glucosa alta sin pasarse de un límite de hipoglicemia. Es
parecido a un GPS que recalcula la ruta en cada esquina.

Para medir el desempeño usamos las métricas del consenso internacional. El **tiempo en rango** es el porcentaje del día
con la glucosa entre 70 y 180 mg/dL; mientras más alto, mejor. El **tiempo bajo 70** es el porcentaje del día en
hipoglicemia; la meta es que no pase de 4 %, y que el tiempo bajo 54 (hipoglicemia más grave) no pase de 1 %. Un
**rescate** es tomar unos 15 g de azúcar rápida cuando la glucosa baja, y una **colación** es una comida extra que el
asistente recomienda para prevenir una baja.

Todos los resultados del control que se describen aquí son **simulados**: el asistente nunca le ha recomendado una
dosis a una persona real. Lo único que medimos con datos reales es qué tan bien el gemelo **predice** la glucosa.

## 1. Reglas comunes para comparar

Teníamos varias versiones del MPC, cada una evaluada con criterios algo distintos. La que mejor funcionaba en nuestro
simulador principal provocaba demasiada hipoglicemia cuando la probábamos con pacientes de otro simulador. Por eso, lo
primero fue fijar **las mismas reglas de comparación para todos los mundos de prueba**.

Las reglas tienen un orden. Primero se exigen las metas de hipoglicemia, no solo en promedio sino también en el peor
paciente. Después se exige una **carga realista**: que el asistente no le pida a la persona más de lo que una persona
con diabetes tipo 1 hace normalmente en un día. Tomamos los promedios de la literatura y les sumamos uno: a lo más 2
rescates, 6 bolos y 3 colaciones al día. Recién cuando se cumple todo eso se compara el tiempo en rango contra las
calculadoras.

Con esas reglas probamos muchas combinaciones de los límites internos del MPC. Solo una familia cumplió la carga
realista en los dos mundos de prueba: la que nunca acepta más de 4 % de tiempo bajo 70 en ninguna decisión, apunta a
no más de 1,5 rescates al día y recomienda a lo más 2 colaciones diarias. En el simulador principal, esa versión
empató en tiempo en rango con la regla clínica más común (66,6 % contra 66,4 %), pero con menos de la mitad de
hipoglicemia (1,4 % contra 3,1 %) y menos de la mitad de rescates. Con pacientes de otro simulador, le ganó a esa
regla por 5,2 puntos de tiempo en rango.

La principal lección fue que hay un intercambio real entre tiempo en rango y carga. Una versión sin límites de carga
llegaba a 73,7 % de tiempo en rango, pero pedía más de 3 rescates y casi 3 colaciones al día. Cada rescate que se le
ahorra a la persona cuesta algo de tiempo en rango, y elegir ese punto es una decisión clínica.

## 2. Una alternativa: aprendizaje reforzado

Después probamos si una política aprendida podía decidir mejor que el MPC. El **aprendizaje reforzado** entrena una red
neuronal por ensayo y error en el simulador: la red decide, observa qué pasa con la glucosa y recibe un premio o un
castigo, hasta aprender qué decisiones mantienen a la persona en rango.

La diseñamos para que fuera una comparación justa. La política decide en los mismos momentos que el MPC y solo ve lo
que vería una persona real: las lecturas del sensor, la insulina activa, las comidas y el ejercicio. En vez de elegir
la dosis desde cero, propone una corrección a lo que diría la calculadora. Las mismas reglas de seguridad del MPC le
prohíben las acciones peligrosas, y las metas de hipoglicemia y de rescates entran como restricciones que el
entrenamiento debe respetar. Entrenamos varias versiones: con unos pocos pacientes, con una población de cien
pacientes, con restricciones propias de cada paciente y con una política distinta para cada tipo de paciente.
Probamos también dos formas de premiar: una que solo cuenta el tiempo fuera de rango y otra basada en un índice
clásico de riesgo de glucosa. Luego evaluamos todo con pacientes que la política nunca había visto.

El resultado fue que **no le gana al MPC de forma robusta**. La primera versión subía el tiempo en rango 6,5 puntos con
los pacientes del simulador principal, pero con más hipoglicemia, y su peor paciente quedaba en 5,9 % de tiempo bajo
70. Cuando se le exigía cumplir la meta, la ventaja desaparecía. Con pacientes nuevos, el MPC cumplía la meta de
hipoglicemia en el 98 % de ellos y la mejor política, en el 60 a 75 %. La política funcionaba bien en niños, pero
fallaba en adultos con rasgos fisiológicos que no estaban en su entrenamiento. El MPC no tiene ese problema, porque
planifica con el gemelo de cada persona. El premio basado en el índice de riesgo resultó peor: casi duplicaba la
hipoglicemia, porque ese índice castiga igual una glucosa de 60 que una de 210.

## 3. ¿El gemelo predice bien con datos reales?

Hasta entonces habíamos validado el gemelo con datos reales de solo dos personas. Lo ampliamos a un conjunto público
de datos de pacientes de un hospital de Madrid (HUPA-UCM), que tiene 25 personas. De ellas, 10 tenían suficientes días
con comidas anotadas en gramos para usarlas.

Para cada persona, ajustamos el gemelo con hasta 14 días anteriores y le pedimos predecir la glucosa de un día que no
había visto, desde distintos momentos del día y a distintos plazos. Lo comparamos con la **persistencia**, que consiste
en suponer que la glucosa seguirá igual que ahora. Parece una referencia ingenua, pero a corto plazo es difícil de
superar. El gemelo le ganó a la persistencia en 7 de las 10 personas a 30 minutos, en 8 a una hora, en 9 a dos horas y
**en las 10 a cuatro horas**. Su ventaja crece con el plazo: mientras más lejos se mira, más aporta un modelo que
entiende cómo actúan la comida y la insulina.

También probamos si convenía rellenar las comidas que la persona olvidó anotar. Buscamos bolos grandes sin comida
registrada cerca, y cuando la glucosa subía después del bolo, como tras una comida, estimamos los gramos. Resultó que
la mayoría de esos bolos eran correcciones de glucosa alta, no comidas olvidadas, y que rellenar las que sí parecían
comidas **no mejoraba la predicción**. Descartamos la idea.

## 4. Afinar el MPC y llegar a una versión final

Con las reglas de comparación fijadas, hicimos una serie de experimentos para afinar el MPC. Los corrimos en un **mundo
de prueba**: pacientes simulados con efectos que el gemelo no conoce, como una hormona que frena las bajas (el
glucagón), una sensibilidad a la insulina que cambia durante el día y un sensor más ruidoso. Así evitamos evaluar al
MPC en el mismo modelo con que decide, lo que inflaría los resultados. Además separamos los días: las ideas se
eligieron con unos días simulados y se confirmaron con otros distintos. Y desde aquí asumimos siempre que la persona
duerme desde las 22:30 y no revisa nada de noche; solo la despierta la alarma del sensor.

El comparador más exigente fue una **calculadora inteligente**: la fórmula clásica con parámetros ajustados a cada
paciente y una regla de rescate que confirma la baja con tres lecturas seguidas del sensor, para no reaccionar al
ruido. Con ella, el MPC perdía algo de tiempo en rango, pero era la única estrategia que cumplía las metas de
hipoglicemia incluso en el peor paciente.

Varias ideas no funcionaron: planificar con el horario habitual de comidas de la persona no aportó nada, y soltar el
límite de hipoglicemia de 4 % a 6 % mejoraba el mundo de prueba, pero subía demasiado la hipoglicemia con pacientes de
otro simulador. Otras pruebas confirmaron que el MPC es robusto: mantiene las metas cuando la persona come a otra hora
u omite comidas, y con seis sensores de distinta precisión, mientras que las calculadoras las pierden con los sensores
peores. También encontramos que mirar 5 horas hacia adelante es lo adecuado: con menos sube la hipoglicemia y con más
no mejora nada. La mejora más clara fue simplificar el rescate: en vez de dejar que el MPC eligiera cuánto azúcar
tomar, fijarlo en 15 g y que solo decida si tomarlo o esperar. Eso subió el tiempo en rango 2,3 puntos sin más
hipoglicemia.

Probamos también una **alarma de registro faltante**. El gemelo estima cuánta glucosa entra o sale sin explicación. Si
esa cantidad se mantiene alta un rato, puede ser una comida no anotada, y la aplicación podría preguntar «¿comiste algo
sin anotar?». La alarma detectó entre 38 % y 45 % de las comidas no anotadas, con menos de una falsa alarma cada tres
días, pero no mejoró el control de la glucosa. Quedó fuera.

Con esto quedó definida la **versión final del MPC**. La evaluamos en tres mundos:

- **En el mundo de prueba**, con 6 pacientes, empata en tiempo en rango con la calculadora inteligente (69,3 % contra
  69,8 %; la diferencia no es significativa), pero con **menos de la mitad de hipoglicemia**: 1,4 % contra 3,6 % en
  promedio, y 2,7 % contra 5,4 % en el peor paciente. También usa menos rescates.
- **Con 15 personas de otro simulador** (UVA/Padova, el simulador de referencia en el área, que no tiene ejercicio), el
  gemelo se ajustó solo con 28 días de historial, como se haría con una persona real. El MPC logró 86,9 % de tiempo en
  rango, contra 80,2 % de la terapia habitual ajustada por un médico: **6,8 puntos más**, con una hipoglicemia similar.
  En la persona más difícil, ninguna estrategia cumplió la meta de hipoglicemia.
- **Con una cohorte de 96 pacientes virtuales** sorteados alrededor de los del mundo de prueba, en tres perfiles de
  ejercicio (sedentario, moderado y activo), el MPC empata en tiempo en rango con la calculadora y tiene **la mitad de
  hipoglicemia** (1,1 % contra 2,2 %). Gana 1,6 puntos de tiempo en rango en las personas sedentarias. En las activas
  empata, pero es donde más reduce la hipoglicemia (1,3 % contra 3,3 %), y ahí la calculadora ya necesita más
  rescates de los que una persona suele tomar.

En resumen, el MPC final iguala o supera a la mejor calculadora en tiempo en rango, con menos hipoglicemia y con una
carga que una persona puede sostener.

## 5. La noche

Después medimos algo que hasta entonces no mirábamos: **cuántas noches despierta el asistente a la persona**. Contamos
como despertar cualquier alarma de glucosa baja después de la hora de dormir. Con el MPC final y con la calculadora
inteligente, la persona despertaba en cerca de la mitad de las noches.

Probamos que el MPC planificara la noche sabiendo que a la hora de dormir toma su última decisión, con un límite de
rescates esperados durante la noche. El tiempo en rango no cambió, pero sí las decisiones: en algunas noches el MPC
puso menos insulina de corrección al acostarse, y los despertares bajaron un poco. El efecto fue pequeño porque el MPC
ya simulaba la noche completa antes de decidir. Los despertares que quedan vienen sobre todo de efectos que el gemelo no
anticipa.

## 6. El ejercicio

El ejercicio baja la glucosa durante la sesión y la deja más baja por horas, incluso hasta la noche. Hicimos más de
2.500 simulaciones con cuatro tipos de sesión (aeróbico suave, aeróbico intenso, intervalos y fuerza) para responder
cuatro preguntas.

**¿Hace falta avisarle al asistente que habrá ejercicio?** Sí, y es lo más importante. Cuando la sesión se anuncia al
comienzo del día, el MPC pasa 2,4 % del tiempo bajo 70 en las horas que rodean el ejercicio; sin aviso, 11,3 %, peor
que la calculadora. El mecanismo es simple: sabiendo que habrá ejercicio, el MPC pone menos insulina en la comida
anterior y la persona llega a la sesión con menos insulina activa.

**¿Qué hay que avisar y cuándo?** Basta con la hora y el tipo de ejercicio; ni siquiera hace falta la intensidad
exacta, porque durante la sesión el reloj deportivo entrega la intensidad real. Lo que sí importa es avisar **antes de
la comida previa**. Avisar 45 minutos antes del ejercicio da lo mismo que no avisar, porque para entonces la insulina
de esa comida ya está puesta.

**¿Funciona a cualquier hora del día?** Sí. Con aviso, el MPC se mantiene entre 1 % y 4 % de tiempo bajo 70 en la
mañana, la tarde y la noche, contra 7 % a 16 % de la calculadora. El ejercicio nocturno sin avisar es especialmente
dañino: casi triplica los despertares.

**¿Qué pasa si la persona no cumple lo que anunció?** Anunciar sigue conviniendo en todos los casos. Si la sesión se
adelanta, no hay problema. Si se cancela, no hay bajas, pero la glucosa queda alta durante horas. El caso peligroso es
el **atraso**: a la hora anunciada no hay ejercicio y la glucosa está alta, así que el MPC corrige con insulina, y
cuando el ejercicio finalmente llega, encuentra esa insulina actuando. El tiempo bajo 70 sube a 7–8 %, aunque sigue
siendo mejor que no haber avisado.

## 7. Un tercer simulador

Para probar el MPC con otra fisiología que sí incluyera ejercicio, incorporamos un tercer simulador de código abierto,
**mGIPsim**, basado en otro modelo matemático conocido (el de Hovorka). Copiamos sus ecuaciones y verificamos que
coinciden con las originales. También corregimos su generador de pacientes, que producía algunos pacientes con dosis
diarias de insulina imposibles.

Al usarlo apareció un problema importante. Con estas personas, el MPC y la calculadora ajustada en el gemelo
recomendaban **dosis varias veces mayores** que las necesarias. En un caso, la persona pasaba dos tercios del tiempo en
hipoglicemia. No era un error de programación. El gemelo, ajustado solo con el historial de la persona, no lograba
imitarla, por dos razones principales. En mGIPsim la insulina actúa más lento que en nuestro modelo, y nuestro gemelo
no ajusta esa velocidad. Además, con datos del día a día no se puede distinguir «comida grande con insulina fuerte» de
«comida chica con insulina débil»: ambas dejan curvas de glucosa parecidas. El ajuste elegía la segunda explicación, y
un gemelo que cree que la insulina es débil pide dosis enormes.

Probamos varias correcciones del ajuste, sin éxito parejo. Lo que sí funcionó fue un **ancla**: no permitir que las
dosis que sugiere el gemelo se alejen más de un 20–25 % de la terapia que la persona ya usa con su médico. Con el ancla,
el tiempo en rango de las cuatro personas revisadas pasó de entre 16 % y 86 % a entre 84 % y 93 %. Una revisión de la
literatura mostró que ese margen equivale a uno o dos ajustes de dosis de los que haría un médico en una consulta, así
que es razonable.

También comparamos cuánto predice el gemelo con personas de mGIPsim. Le gana a la persistencia, pero por poco (entre
5 % y 15 % según el plazo), mientras que con personas de nuestro propio modelo gana entre 30 % y 45 %. La revisión de
la literatura, con 26 fuentes, sirvió además para definir valores por defecto y rangos razonables para los parámetros
que cada persona podría configurar, como los gramos de un rescate, el umbral de las alarmas o la hora de dormir.
Confirmó que los supuestos actuales del asistente caen dentro de lo que recomiendan las guías clínicas.

## 8. Preparación de las pruebas a gran escala

Hasta ahora, el MPC se ha probado con decenas de pacientes. Para saber con más certeza para quién funciona y para quién
no, diseñamos una batería de pruebas con **cientos de pacientes en los tres simuladores**, repartida entre varias
máquinas en la nube.

El diseño separa dos etapas. En la etapa de **validación** se eligen todos los ajustes, usando solo el simulador
principal. En la etapa de **prueba** se mide el resultado final con los otros dos simuladores y con **pacientes nuevos**,
porque algunos de los originales ya influyeron en decisiones anteriores. Se agregó una meta nueva: que la persona
despierte a lo más en 10 % de las noches. Y para que la comparación nocturna sea justa, las calculadoras de referencia
no tienen alarmas de noche, como ocurre con la mayoría de las personas. Ya están implementados el ancla, el generador de
pacientes del segundo simulador, el ejercicio en los simuladores externos, las calculadoras sin alarmas nocturnas y las
herramientas para repartir, reanudar y unir las simulaciones, con sus pruebas automáticas.

Por último, preparamos material para explicar y validar el trabajo: un documento que explica en detalle cómo se ajusta
el gemelo a una persona, cómo corrige sus predicciones con cada lectura del sensor, cómo se traduce la frecuencia
cardíaca en intensidad de ejercicio y cómo se generan los futuros que imagina el MPC. También preparamos una lista de
preguntas para el médico que acompaña el proyecto, sobre la noche, la carga diaria, las comidas y el ejercicio, cada
una con su motivo y con lo que haríamos según la respuesta.
