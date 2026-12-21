# MPC y py-mgipsim: problemas de compatibilidad

<style>body { font-size: 10pt; line-height: 1.38; } h2 { margin-top: 11pt; } img { margin: 4pt auto; }</style>

**Resumen.** Cuando la persona «real» viene de py-mgipsim (modelo de Hovorka extendido), la calculadora calibrada en el gemelo y el MPC pueden recomendar dosis varias veces mayores que las que la persona necesita, con mucha hipoglicemia. **No es un error del simulador ni del código del MPC**: la copia de py-mgipsim coincide con el original hasta 10⁻¹⁵, y el MPC hace lo que debe con el gemelo que recibe. El problema es que **el gemelo de Deichmann, ajustado al historial, no logra imitar a estas personas**, y nada en el flujo actual lo detecta.

## 1. Cómo se evalúa

Como con UVA/Padova (`mpc/practice.py`): de la persona solo se conoce un historial de 28 días con su terapia habitual titulada. Con él se ajustan p1, p3, Gb y las comidas del gemelo de Deichmann; la calculadora se calibra en el gemelo, y el MPC planifica con él y parte de esa calculadora. Se revisaron 4 personas de mGIPsim (insulina lenta y rápida); cada calculadora se probó en la persona (6 días sin ejercicio, semillas distintas de las de evaluación).

![Persona «mgipsim 1»: respuestas de la persona, de su gemelo y del modelo de la población (a, b), y resultado de la calculadora en la persona según su ICR (c).](figuras/mgipsim_compatibilidad.png)

| Persona | Caída de glucosa a las 4 h por 1 U: persona / gemelo | ICR titulado | ICR calibrado en el gemelo | Mejor ICR en la persona | Calculadora del gemelo en la persona: TIR / bajo 70 |
|---|---|---|---|---|---|
| mgipsim 1 | −15,8 / −2,2 mg/dL | 15,5 g/U | 3,2 | ≈ 15 | 32 % / 68 % |
| mgipsim 3 | −27,6 / −7,1 | 14,1 | 16,7 | ≈ 15–17,5 | 86 % / 5 % |
| mgipsim 7 | −10,6 / −0,7 | 11,5 | 1,8 | ≈ 12,5 | 16 % / 84 % |
| mgipsim 12 | −22,6 / −9,7 | 16,2 | 9,6 | ≈ 17,5 | 76 % / 23 % |

La terapia titulada, que no usa ningún modelo, queda cerca del óptimo en las cuatro personas. La calibrada en el gemelo queda muy lejos en tres.

## 2. Por qué no calzan

1. **La insulina actúa con otro ritmo.** En mGIPsim, el efecto de 1 U llega a su máximo a las 4–6 h y sigue a las 8 h (fig. a); su absorción (`tmaxI`) va de 58 a 131 min según el paciente. En Deichmann el máximo llega cerca de las 3 h y se acaba antes de las 8 h. El gemelo **no ajusta la cinética de la insulina** (k1–k4 son fijos), así que solo puede cambiar cuánto actúa, no cuándo.
2. **mGIPsim casi no baja la glucosa por sí solo.** Sin bolo, una comida de 50 g sigue 43–71 mg/dL arriba a las 8 h (fig. b): ahí la glucosa baja casi solo por la insulina. En Deichmann, la efectividad de la glucosa (p1) la devuelve a su nivel basal en 4–8 h.
3. **El historial no permite separar comida e insulina.** En la práctica, el bolo es proporcional a los carbohidratos, así que «comida grande + insulina fuerte» y «comida chica + insulina débil» dejan curvas parecidas. El ajuste elige la segunda: comidas con f ≈ 0,45–0,65, p3 de 3 a 30 veces menor que el de la población y Gb de 69–103 mg/dL en vez de 108. En ese gemelo 1 U casi no hace nada (fig. a, curva naranja).
4. **Nadie revisa al gemelo antes de usarlo.** La calibración busca el ICR que mejor funciona *en el gemelo*. Si en el gemelo la insulina es débil, pide dosis enormes (3,2 g/U frente a 15,5 titulado; fig. c). El MPC hereda el problema dos veces: planifica con el mismo gemelo y su política base es esa calculadora. El escudo de seguridad limita eventos, no la credibilidad del modelo.

## 3. ¿Del MPC, del simulador o de ambos?

- **Simulador:** funciona bien (copia exacta). Su insulina es más lenta que la de un análogo rápido típico (Hovorka 2004 usa `tmaxI` ≈ 55 min): es un caso exigente, pero válido.
- **MPC:** el algoritmo funciona según su diseño; la debilidad es de diseño: confía sin control en un gemelo que puede estar mal especificado.
- **Los dos modelos (el fondo):** Deichmann es un modelo mínimo con insulina rápida y efectividad de la glucosa fuerte; el Hovorka de mGIPsim, lo contrario. Con solo el historial habitual, el ajuste compensa la diferencia con parámetros equivocados.

## 4. Qué se probó y qué se puede hacer

**Probado.** Ajustar el gemelo con p1 fijo, con más resorte sobre las comidas o con ambos **no lo resuelve de forma pareja**: su respuesta a 1 U sigue de 3 a 18 veces más débil (ayuda en una persona, empeora otra). **Acotar la calibración** a × [0,8; 1,25] del ICR y el CF titulados **funciona en las cuatro**: TIR 84–93 % y bajo 70 4–10 % (antes 16–86 % y 5–84 %); dos aún pasan la meta de 4 %.

**Propuestas**, de más simple a más profunda:

1. **Anclar a lo observado:** la calculadora calibrada y la política base del MPC dentro de un margen de la terapia titulada, y un tope de dosis del MPC relativo a ella. Barato; es lo que haría un equipo clínico.
2. **Validar el gemelo antes de usarlo:** pronóstico en días del historial no usados en el ajuste, y su ICR/CF frente a los titulados; si se alejan demasiado, volver a la habitual.
3. **Ajustar la duración de la insulina del gemelo:** un factor de tiempo sobre k1–k4, estimado con el historial o según el tipo de insulina. Ataca la causa principal (2.1); falta probarlo.
4. **No modificar mGIPsim para que se parezca al gemelo:** sirve para medir la robustez del MPC a un modelo mal especificado, junto a Deichmann y UVA/Padova.

*Figura: `scripts/control_mpc/mgipsim_compatibilidad.py`. Detalle: `docs/simuladores_externos.md`. Rama `claude/trusting-mccarthy-gm0fa7`.*
