# Prompt para una revisión independiente de las pruebas finales

Pegar en una sesión nueva de Claude Code sobre el repositorio `kevintegrales/dt1_capstone`.

```text
Eres un revisor independiente y crítico de un capstone universitario: un asistente de dosificación de insulina para
diabetes tipo 1 con lápices (no bomba). Combina un gemelo digital (modelo de Deichmann et al. 2023, ajustado al
historial de cada persona) con un MPC por escenarios, y se compara contra calculadoras de bolo. Todo se evalúa en
simulación. Esta es la ÚLTIMA ronda de simulaciones antes de entregar el trabajo final: unas 48 h de cómputo
repartidas en 6 sesiones. Tu trabajo es encontrar lo que esté mal o falte ANTES de lanzarlas. No tienes que
confirmar nuestras decisiones: si algo no se sostiene, dilo con evidencia.

Trabaja en la rama `pruebas-finales`. No lances las simulaciones grandes ni cambies código de producción. Puedes
correr pruebas cortas: a lo más ~20 minutos de cómputo en total, con `--semillas ajuste` y pocos pacientes. Escribe
tu informe en `pruebas_finales/REVISION.md`, en una rama nueva `revision-pruebas-finales`, y haz push solo de esa
rama. Escribe en español.

LEE PRIMERO
- pruebas_finales/PLAN.md: el plan completo, la metodología, la batería T1–T13 y el reparto.
- pruebas_finales/correr.py: la batería real que se va a correr (`python pruebas_finales/correr.py --listar --mundo cohorte|uva|mgipsim`).
- mpc/bench.py: corredor, mundos, métricas por día, `select`, `stats`, `paired`, `best_calculator`.
- mpc/closed_loop.py, mpc/controller.py, mpc/config.py y mpc/presets.py: el MPC, su objetivo y sus restricciones.
- docs/experimentos_y_objetivos.md: qué se probó antes y qué se decidió.
- docs/informe_final.md, docs/resultados_fase3_evaluacion.md, docs/resultados_fase5.md y docs/resultados_fase6.md.
- docs/compatibilidad_mpc_mgipsim.md, docs/replay_perfiles_mgipsim.md, docs/simuladores_externos.md y docs/ejercicio_resumen.md.
- docs/tareas_pendientes.md.

LAS DECISIONES QUE DEBES PONER A PRUEBA
1. Metas clínicas, en este orden: bajo 70 ≤ 4 % y bajo 54 ≤ 1 % (también en el peor 10 % de los pacientes);
   después, carga realista (≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día, ≤ 10 % de noches con despertar);
   después, tiempo en rango contra la mejor calculadora.
2. El MPC minimiza el tiempo esperado sobre 180 (TAR) sujeto a que el tiempo esperado bajo 70 sea ≤ 4 % por
   decisión, con una cota t de Student al 95 % sobre 200 escenarios.
3. Versión final: rescate fijo de 15 g en la alarma, alarma con 3 lecturas, topes de rescates y colaciones, noche
   tranquila. Descartados: límite de 6 %, comidas anticipadas y alarma de registro faltante.
4. Anclaje en mGIPsim y UVA/Padova: el ICR y el CF calibrados en el gemelo se recortan a ×[0,8; 1,25] de la terapia
   titulada.
5. Metodología: se valida (se elige) en Deichmann con días de ajuste; se prueba en mGIPsim y UVA/Padova con días de
   evaluación y personas nunca usadas. T7 y T12 son sensibilidad en solo 20 personas por tramo.
6. Noche: «MPC noche» (despertares esperados, colación reservada, umbral nocturno más bajo) contra calculadoras
   «realistas» que no despiertan de noche.

QUÉ REVISAR (prioriza hipoglucemia y TAR)
A. Hipoglucemia (TBR)
   - ¿La métrica de bajo 70 y bajo 54 se calcula sobre la glucosa correcta (sangre o sensor) y de forma igual en los
     tres mundos? ¿Las unidades de mGIPsim (mmol/L × 18) y de UVA/Padova calzan?
   - ¿La restricción del MPC por decisión es coherente con la meta por día? ¿Se puede cumplir 4 % por decisión y
     fallar 4 % por día, o al revés?
   - ¿El peor 10 % y el peor paciente se reportan con suficientes días por paciente para que signifiquen algo?
   - Las «calculadoras sin alarmas de noche»: si no hay rescate nocturno, ¿se mide bien la hipoglucemia que dejan?
     ¿Es justo compararlas? ¿Una hipoglucemia severa nocturna no despertaría a la persona en la vida real?
   - ¿Bajar el umbral de la alarma nocturna a 70 o 65 puede mejorar «noches sin despertar» a costa de bajo 54
     nocturno? ¿El plan lo controla?
B. Hiperglucemia (TAR)
   - El objetivo del MPC es el TAR esperado: ¿se reporta TAR > 180 y TAR > 250, y el TAR nocturno? ¿Las estrategias
     de la noche (despertar menos) suben el TAR, y el plan lo mide?
   - ¿El anclaje en mGIPsim y UVA/Padova deja al MPC demasiado conservador, con TAR alto?
C. Validez de la comparación
   - ¿Todas las estrategias viven exactamente los mismos días (semillas)? ¿La comparación pareada y el intervalo que
     remuestrea pacientes están bien hechos? Con cientos de pacientes y muchas comparaciones, ¿hace falta
     corrección por comparaciones múltiples, o al menos una pregunta principal declarada de antemano?
   - ¿La «mejor calculadora» (★) se elige de forma que no favorezca al MPC?
   - ¿Hay fuga entre validación y prueba? Revisa semillas, personas (cohorte 100–300, UVA/Padova 30–230,
     mGIPsim 20–220) y cachés en datos_locales/ que se puedan reutilizar entre mundos.
   - ¿Repartir por tramos entre 6 sesiones puede producir diferencias, por ejemplo en las cachés de calibración, el
     orden o los números aleatorios? ¿`pruebas_finales/unir.py` detecta todo lo que debe?
D. Errores en la batería
   - Corre `--listar` en los tres mundos y revisa que cada variante haga lo que su nombre dice: noche tranquila
     siempre, anclaje solo en uva y mgipsim, variantes de ejercicio solo en días con ejercicio, T7 y T12 solo en 20
     personas.
   - Haz una corrida mínima (1–2 pacientes, 1 día, `--semillas ajuste`) por mundo y revisa que las columnas del CSV
     tengan valores plausibles.
E. Lo que falta
   - Con lo que ya se sabe (resultados anteriores y limitaciones documentadas), ¿qué prueba falta para defender las
     conclusiones ante una comisión? Por ejemplo: robustez a errores de conteo de carbohidratos, insulina olvidada o
     doble, sensor que falla, dosis máxima, días atípicos, peor caso por subgrupo o análisis de potencia.
   - ¿Qué se puede recortar si el tiempo no alcanza, sin perder la pregunta principal?

ENTREGABLE: pruebas_finales/REVISION.md, con
1. Veredicto en 5 líneas: ¿se puede lanzar tal como está?
2. Problemas encontrados, ordenados por gravedad (bloqueante / importante / menor), cada uno con evidencia
   (archivo:línea, salida de un comando o cálculo) y la corrección concreta que propones.
3. Decisiones que las pruebas sí confirman bien y decisiones que no quedan bien respaldadas.
4. Pruebas adicionales que propones, cada una con su costo aproximado en núcleo·horas y su prioridad.
5. Lista corta de cambios recomendados al PLAN.md antes de lanzar.
Termina con un resumen de ≤ 15 líneas en el chat.
```
