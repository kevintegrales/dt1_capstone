# Experimentos realizados y qué buscaba cada uno

Lista corta de los experimentos de esta etapa del capstone y la pregunta que respondía cada uno sobre el gemelo o el
MPC. Todos los resultados de control son **simulados**. Las tablas completas están en los documentos que se citan.

Abreviaturas: TIR, tiempo entre 70 y 180 mg/dL; «bajo 70», tiempo bajo 70 mg/dL (entre paréntesis, el del peor
paciente); Δ TIR, diferencia pareada contra la mejor calculadora, con intervalo de confianza de 95 %.

Tipos de pregunta:

- **Validez**: ¿el gemelo pronostica bien con datos reales?
- **Desempeño**: ¿el MPC es mejor que la mejor calculadora?
- **Mejora**: ¿una idea nueva mejora al MPC?
- **Sensibilidad**: ¿cuánto cambia el resultado al mover una perilla?
- **Robustez**: ¿el resultado se sostiene cuando el mundo es distinto de lo que supone el MPC?
- **Realismo**: ¿el resultado se sostiene con reglas más parecidas a la vida real?
- **Generalización**: ¿el resultado se sostiene en días, pacientes o simuladores que no se usaron para elegir?

## Pronóstico con el gemelo (datos reales)

| Experimento | Tipo | Qué se quería saber | Resultado | Documento |
|---|---|---|---|---|
| Varias personas de HUPA-UCM | Validez | Si el pronóstico vale para más de una persona | A 4 h el gemelo gana a la persistencia en las 10 personas | `experimentos/hupa_ucm/pronostico.md` |
| Imputar comidas no registradas | Mejora | Si adivinar comidas faltantes mejora el pronóstico | No aporta | `resultados_imputacion.md` |
| Ventanas de futuro de 30 min a 6 h | Sensibilidad | Hasta qué horizonte sirve el pronóstico | El gemelo aventaja más a la persistencia mientras más largo es el horizonte | `resultados_ventanas.md` |

## MPC contra calculadoras, mundo de prueba (Fase 3)

Mundo de prueba: 6 pacientes del modelo de Deichmann, 5 tipos de día, con efectos que el gemelo no modela.
Tablas en `resultados_fase3.md` (días de ajuste) y `resultados_fase3_evaluacion.md` (días de evaluación).

| Experimento | Tipo | Qué se quería saber | Resultado |
|---|---|---|---|
| MPC contra 4 calculadoras (300 días) | Desempeño | Si el MPC le gana a la mejor calculadora con carga realista | MPC mejor: TIR 67,2 %, bajo 70 1,0 % (1,4). Calculadora inteligente: 70,6 %, 3,5 % (4,7). El MPC pierde 3,4 puntos de TIR pero es el único que cumple las metas en el peor paciente |
| Calculadora de referencia mejor que las reglas 500/1800 | Desempeño | Que el comparador no sea débil | La calculadora inteligente (calibrada, con stock realista y regla de rescate con 3 lecturas) supera a las reglas en TIR y en rescates |
| Comidas habituales anticipadas | Mejora | Si planificar con el patrón de comidas de la persona ayuda | No aporta, ni con comidas regulares ni irregulares |
| Comidas corridas u omitidas | Robustez | Si el MPC aguanta que la persona no coma como siempre | El MPC mantiene las metas (bajo 70 1,6 %, peor paciente 2,5 %) |
| Tope de 0 a 3 rescates al día | Sensibilidad | Cuánto depende el MPC de los rescates | Casi nada: TIR 66,8 a 67,6 % con cualquier tope. La calculadora sí depende de ellos |
| Ventana de futuro de 3, 4, 5 y 7 h | Sensibilidad | Qué horizonte de planificación conviene | 5 h: con menos sube la hipoglucemia, con más no mejora |
| Sensores con otro retardo y ruido (6 variantes) | Robustez | Si el resultado vale para otra marca de sensor | El MPC cumple las metas con todos; las calculadoras las pierden con sensores peores |
| Versiones menos conservadoras (límite de 4 a 10 %, confianza, escudo) | Mejora | Si soltar la restricción de hipoglucemia recupera TIR sin perder seguridad | Con límite de 6 % sube 1,7 puntos de TIR con carga realista; desde 7 % se pasa de 2 rescates al día |
| Confirmación del límite de 6 % en días de evaluación | Generalización | Si la mejora no era ruido de los días de ajuste | Se confirma: Δ TIR −1,2 [−3,7; +1,6] contra la mejor calculadora |
| Sin revisiones mientras la persona duerme | Realismo | Si el resultado dependía de pedirle cosas de noche | Casi no cambia: a lo más −0,2 puntos de TIR y 0,6 bolos menos al día. Desde aquí se usa siempre |
| Tipos de rescate (10, 15, 20 g, 0,3 g/kg; 1 a 3 lecturas) | Sensibilidad | Qué regla de rescate conviene | Cambiar la cantidad casi no afecta al MPC; con 1 lectura mejora el TIR pero pasa de 2 rescates |
| Rescate de cantidad fija en la alarma | Mejora | Si quitarle al MPC la elección de la cantidad ayuda | Sí: +2,3 puntos de TIR sin más hipoglucemia (días de evaluación: 69,3 %, bajo 70 1,4 % (2,7), Δ TIR −0,5 [−2,1; +1,2]) |
| Rescate fijo combinado con límite de 6 % | Mejora | Si las dos mejoras se suman | En el mundo de prueba sí (TIR 70,4 %), pero ver UVA/Padova |
| El MPC sabe que a la hora de dormir toma su última decisión (escudo más suelto, tope de 0,3 o 0,1 rescates nocturnos esperados) | Realismo | Si planificar la noche explícitamente reduce los rescates que despiertan a la persona | Sí cambia decisiones, aunque no el TIR: con tope de 0,1 la decisión al dormir cambia en 7 % de las noches (menos bolo), los despertares bajan de 67 a 63 por 100 noches y el bajo 70 nocturno de 1,0 a 0,8 %. En días de evaluación se confirma la dirección con efecto menor (61 → 59 despertares por 100 noches [−5; 0]); queda como punto de partida del trabajo de la noche |

## Alarma de registro faltante (Fase 4)

| Experimento | Tipo | Qué se quería saber | Resultado | Documento |
|---|---|---|---|---|
| Detector de comida no registrada | Mejora | Si el filtro puede avisar que falta un registro | Detecta 38 a 45 % de los casos con 0,28 falsas alarmas al día | `resultados_fase4.md` |
| Alarma en lazo cerrado | Mejora | Si avisar mejora el control | No: TIR +0,2 [−0,2; +0,7] sin bolo y −0,5 [−0,9; −0,1] con bolo. Queda fuera de la versión final | `resultados_fase4.md` |

## Versión final en otro simulador (Fase 5)

| Experimento | Tipo | Qué se quería saber | Resultado | Documento |
|---|---|---|---|---|
| UVA/Padova, 15 personas | Generalización | Si el MPC vale con otra fisiología y un gemelo ajustado con 28 días de historial | MPC final: TIR 86,9 %, bajo 70 2,0 % (5,1), Δ TIR +6,8 [+3,3; +11,1] contra la calculadora titulada | `resultados_fase5.md` |
| Los dos cambios por separado en UVA/Padova | Robustez | Cuál cambio se sostiene fuera del mundo de prueba | El rescate fijo sí. El límite de 6 % sube la hipoglucemia (2,8 %, peor persona 7,4) y los rescates: queda fuera | `resultados_fase5.md` |

## Cohorte de pacientes virtuales (Fase 6)

| Experimento | Tipo | Qué se quería saber | Resultado | Documento |
|---|---|---|---|---|
| 96 pacientes sorteados, 3 días cada uno | Generalización | Si el resultado con 6 pacientes vale en una población más variada | MPC final: TIR 69,7 %, bajo 70 1,1 %, 1,7 rescates. Calculadora inteligente: 69,7 %, 2,2 %, 1,9. Δ TIR +0,1 [−0,8; +0,9] | `resultados_fase6.md` |
| Tres perfiles de ejercicio | Robustez | Si el resultado depende de cuánto ejercicio hace la persona | Sedentario: Δ TIR +1,6 [+0,3; +2,9]. Moderado: −0,6 [−2,1; +1,0]. Activo: −1,1 [−2,8; +0,7], con bajo 70 de 1,3 % contra 3,3 % | `resultados_fase6.md` |

## Qué quedó decidido

- **Versión final** (`MPC final` en `mpc/presets.py`, igual a `CURRENT_MPC` en `mpc/config.py`): restricción de tiempo
  bajo 70 de 4 % por decisión, alarma con 3 lecturas, a lo más 1,5 rescates esperados al día, rescate fijo de 15 g en la
  alarma, a lo más 6 bolos y 2 colaciones al día, sin revisiones de noche en las pruebas.
- **Quedan fuera**: comidas anticipadas, imputación de comidas, alarma de registro faltante y el límite de 6 %. El
  tope de 0,1 rescates nocturnos no cuesta nada y queda como punto de partida del trabajo de la noche.

## Salvedades

- El control solo se ha probado en simulación.
- En UVA/Padova ninguna estrategia cumple la meta de hipoglucemia en la peor persona.
- La cohorte tiene 3 días por paciente, así que el dato del «peor paciente» es ruidoso; son 96 pacientes y no miles
  porque calibrar las calculadoras cuesta unos 13 minutos de cómputo por paciente.
- Las calculadoras del mundo de prueba se calibraron con días regulares y con el sensor de siempre.
- Cerca de 0,65 rescates al día ocurren de noche con el MPC y con la calculadora inteligente (la mitad de los días
  tiene alguno); la planificación nocturna los reduce poco.
