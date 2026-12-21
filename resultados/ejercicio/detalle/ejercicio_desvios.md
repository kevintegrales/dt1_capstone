# Sesiones anunciadas que no ocurren o se mueven de hora

<style>body { font-size: 10pt; line-height: 1.42; } h2 { margin-top: 13pt; } table { font-size: 8.6pt; } img { width: 100%; } .k { background: #f4eefb; padding: 5pt 9pt; border-left: 3px solid #7a4fb5; }</style>

Capstone IMT2116 · asistente de dosificación de insulina en DT1 · noviembre de 2026. Todos los resultados son
**simulados**. Continúa los documentos `ejercicio_anuncio.pdf` y `ejercicio_hora_tipo.pdf`.

<div class="k">

**Respuesta corta: anunciar sigue conviniendo aunque la persona no cumpla.** En los tres desvíos probados, el MPC con
anuncio tiene menos tiempo bajo 70 mg/dL y menos rescates que sin anuncio, y la diferencia siempre es significativa.

Cada desvío tiene un costo distinto:

* **Si la sesión no ocurre**, el costo es **hiperglucemia**, no seguridad. El MPC bajó el bolo para un ejercicio que
  no llegó: en la ventana, la glucosa pasa la mitad del tiempo sobre 180 mg/dL (52 %, contra 27 % sin anuncio), y el
  TIR del día baja 6 puntos.
* **Si la sesión se atrasa 1–2 h**, es el peor caso para la seguridad. El tiempo bajo 70 sube de 2,4 % a 7,3 % y el
  tiempo bajo 54 de 0,1 % a 1,9 %. Aun así, queda mejor que sin anuncio (10,7 %).
* **Si se adelanta**, no hay problema (1,1 %).

Anunciar todo o solo la hora y el tipo da lo mismo en todos los casos.

</div>

## Cómo se probó

Se usaron los mismos 120 días con ejercicio de los documentos anteriores: 6 pacientes del mundo de Deichmann, días de
evaluación, 5 por paciente y por tipo de sesión. El **MPC final** recibe la sesión a las 6:00 de dos formas, con
**todo** (hora, duración, tipo e intensidad) o con **hora y tipo**, o bien **sin anuncio**. Después, la sesión real:

* **se cumple**: el caso de los documentos anteriores;
* **no ocurre**: la persona no hace la sesión y no avisa;
* **se atrasa** entre 60 y 120 min;
* **se adelanta** entre 45 y 75 min.

El MPC **no se entera del cambio**: solo ve lo que mide el reloj. Son 3 anuncios × 3 desvíos × 120 días = 1080
simulaciones nuevas.

La **ventana del ejercicio** va desde que empieza la sesión real (o la anunciada, si no ocurre) hasta 4 h después de
que termina. Las diferencias son pareadas contra «sin anuncio» con el mismo desvío. El intervalo de 95 % remuestrea
pacientes completos.

## Resultados

| Desvío · anuncio | Bajo 70 ventana | Bajo 54 ventana | Rescates ventana | Sobre 180 ventana | TIR día | Despertares/noche | Δ bajo 70 vs sin anuncio [IC 95 %] |
|---|---|---|---|---|---|---|---|
| se cumple · todo | 2,4 % | 0,12 % | 0,52 | 25 % | 69,0 % | 0,58 | −8,9 [−12,0; −6,0] |
| se cumple · hora y tipo | 2,2 % | 0,06 % | 0,53 | 26 % | 69,0 % | 0,57 | −9,1 [−11,9; −6,4] |
| se cumple · sin anuncio | 11,3 % | 2,96 % | 1,24 | 16 % | 69,9 % | 0,93 | — |
| no ocurre · todo | 0,1 % | 0,00 % | 0,10 | **52 %** | **64,2 %** | 0,44 | −2,1 [−2,6; −1,5] |
| no ocurre · hora y tipo | 0,1 % | 0,00 % | 0,14 | **52 %** | **64,3 %** | 0,46 | −2,1 [−2,8; −1,5] |
| no ocurre · sin anuncio | 2,2 % | 0,01 % | 0,41 | 27 % | 70,0 % | 0,53 | — |
| se atrasa · todo | **7,3 %** | **1,85 %** | 1,00 | 26 % | 64,7 % | 0,79 | −3,4 [−4,4; −2,4] |
| se atrasa · hora y tipo | **7,8 %** | **2,10 %** | 0,96 | 26 % | 64,5 % | 0,76 | −2,9 [−3,9; −1,9] |
| se atrasa · sin anuncio | 10,7 % | 2,90 % | 1,31 | 17 % | 68,4 % | 0,91 | — |
| se adelanta · todo | 1,1 % | 0,00 % | 0,29 | 37 % | 70,2 % | 0,52 | −7,7 [−9,6; −6,0] |
| se adelanta · hora y tipo | 1,3 % | 0,00 % | 0,29 | 37 % | 70,0 % | 0,53 | −7,6 [−9,3; −5,9] |
| se adelanta · sin anuncio | 8,8 % | 1,28 % | 1,09 | 24 % | 71,8 % | 0,84 | — |

![Bajo 70 y sobre 180 mg/dL en la ventana del ejercicio, por desvío y anuncio](../figuras/ejercicio_desvios.png)

**Qué se ve:**

1. **Sesión que no ocurre: el MPC queda alto, pero seguro.** Bajó el bolo de la comida previa, así que la glucosa
   sube: pasa más de la mitad de la ventana sobre 180 mg/dL. No hay bajas (0,1 %, contra 2,2 % en el mismo día sin
   anuncio). El MPC sí corrige (pone unas 3 U más en el día que cuando la sesión se cumple), pero la glucosa tarda horas en
   bajar. El costo es 6 puntos de TIR en el día.
2. **Sesión atrasada: el caso peligroso.** El MPC baja el bolo, la glucosa sube y a la hora anunciada no hay ejercicio.
   Entre la hora anunciada y la real, el MPC **corrige con unas 1,9 U** en promedio (sin anuncio, 0,2 U; muestra de 12 días aeróbicos), porque ya no
   espera ejercicio. Cuando el ejercicio llega, encuentra esa insulina activa. El tiempo bajo 54 llega a 1,9–2,1 %, del
   orden de no anunciar (2,9 %). Pasa sobre todo en el aeróbico (13 % bajo 70); en intervalos y fuerza casi no se nota
   (1–3 %).
3. **Sesión adelantada: sin problema.** El ejercicio queda más cerca de la comida, cuando el bolo ya estaba reducido. El
   tiempo bajo 70 queda en 1,1 %. El costo es algo más de hiperglucemia en la ventana (37 % sobre 180).
4. **Anunciar todo o solo la hora y el tipo da lo mismo** en los cuatro casos. Esto confirma el documento anterior: lo
   que el MPC usa es saber que habrá ejercicio y cuándo.
5. **Sin anuncio, el MPC no gana con ningún desvío.** Siempre queda con 9–11 % bajo 70 cuando hay ejercicio. Su única
   ventaja es la glucosa más baja cuando la sesión no ocurre.

## Qué significa para el asistente

* **Pedir el anuncio sigue siendo lo correcto.** El peor caso con anuncio (la sesión se atrasa) queda igual o mejor
  que el caso normal sin anuncio.
* **Hay que poder decir «ya no voy» o «lo cambio para las 17:00».** Con ese aviso, los dos casos malos se arreglan:
  se corrige la hiperglucemia cuando la sesión no ocurre, y se evitan las bajas cuando se atrasa. Una forma simple de
  hacerlo: si a la hora anunciada el reloj no ve actividad, el asistente pregunta **«¿vas a hacer el ejercicio?»**.
  Según la respuesta, borra la sesión o la mueve.
* **Mientras no se confirme, conviene no corregir fuerte.** El daño del atraso viene de las correcciones que el MPC
  pone entre la hora anunciada y la real. Mantener la prudencia en esas 1–2 h evitaría la mayor parte de esas bajas.

## Límites

* Son 6 pacientes simulados, con 5 días por paciente y por tipo de sesión (120 días por combinación).
* Los desvíos son simples: la sesión ocurre completa a otra hora o no ocurre. No se probaron sesiones más cortas o más
  largas de lo anunciado, más allá de la variación habitual de ±15 %.
* La persona nunca avisa el cambio. Es el peor caso: en la práctica, parte de las personas avisaría.

**Siguientes pasos:** (1) agregar la pregunta «¿vas a hacer el ejercicio?» cuando el reloj no ve actividad a la hora
anunciada, y medir cuánto recupera; (2) probar prudencia en las correcciones mientras la sesión anunciada no
empieza.

Datos y código: `scripts/control_mpc/ejercicio_desvios.py` (tablas completas en `resultados/ejercicio/resultados_ejercicio_desvios.md`),
`mpc/closed_loop.py` (`deviate_session`).
