# El gemelo y el MPC frente a personas UVA/Padova

<style>body { font-size: 9.6pt; line-height: 1.38; } table { font-size: 8.4pt; } h2 { margin-top: 12pt; } img { max-width: 92%; } .g { background: #f4f4f2; padding: 4pt 8pt; border-left: 3px solid #2a78d6; }</style>

Decisión M31 del [plan del MPC](../planes_y_bitacoras/plan_mpc.md). Los números salen de `scripts/control_mpc/uva_gemelo.py`; las tablas completas
están en [`resultados_uva_gemelo.md`](../../resultados/diseno_mpc/resultados_uva_gemelo.md). Todo es **simulado**.

## 1. Qué preguntamos y por qué

Hasta ahora, el MPC se probó con pacientes que salen del **mismo modelo** con que planifica (Deichmann). Es como
estudiar con las respuestas de la prueba: los resultados salen optimistas. Aquí la "persona" viene de **otro
modelo**, el simulador UVA/Padova. Así nos acercamos a lo que pasaría con una persona real, que tampoco es un
modelo de Deichmann. Tres preguntas:

1. **¿Qué tan bien imita el gemelo a una persona de otro modelo?** Se mide su pronóstico de la glucosa.
2. **¿En qué se parecen y en qué no?** Se ve cómo responden a una comida y a un bolo.
3. **¿El ajuste actual del MPC sigue ganándole a las calculadoras con estas personas?** Lazo cerrado durante 10 días.

**¿Por qué comparar varias versiones de Deichmann?** Cada una responde una pregunta distinta:

- **Original sin ajustar** (parámetros promedio de la población): ¿cuánto sirve el modelo "de libro", sin datos
  de la persona? Es el punto de partida.
- **Original ajustado** con 28 días de historial: es el gemelo que usa el MPC. Mide cuánto aporta personalizar.
- **Ajustado con $p_1$ fijo:** al ajustar, $p_1$ se va a ~0 en 12 de 15 personas. ¿Es un problema, o solo un
  parámetro que los datos no logran determinar?
- **Deichmann modificado.** En este proyecto, "modificado" es el modelo del artículo con nuestros cambios:
  - basal constante, sensor, ejercicio desde la frecuencia cardiaca y residuo anaeróbico;
  - **módulos opcionales**: glucagón, sensibilidad que cambia en el día y absorción con ejercicio.

  Con UVA/Padova no hay ejercicio, y la basal y el sensor ya están en todas las versiones. Lo único que cambia
  algo es el **glucagón**, que además probamos como variante del MPC ("gemelo con glucagón"). Por eso **sí
  conviene compararlo**: si el gemelo con glucagón imitara mejor a otro modelo, sería razón para usarlo. El filtro
  de Kalman del MPC también es una modificación: corrige al gemelo con cada lectura. Por eso cada versión se
  prueba "sola" y "con el filtro".

<div class="g">

**Términos que se usan:**

- **Gemelo:** el modelo de Deichmann con los parámetros de una persona, con el que el MPC imagina el futuro.
- **Ajustar:** elegir esos parámetros para que el modelo reproduzca lo que midió el sensor de la persona.
- **$p_1$, $p_3$, $G_b$:** cuánto baja la glucosa sola (efectividad de la glucosa), cuánto la baja la insulina
  (sensibilidad) y la glucosa en ayunas.
- **RMSD:** error típico del pronóstico, en mg/dL. Más bajo es mejor.
- **Persistencia:** el pronóstico más simple, "la glucosa seguirá igual". Un modelo útil debe ganarle.
- **Filtro de Kalman:** combina lo que predice el modelo con cada lectura del sensor para estimar el estado actual.
- **UVA/Padova 2008 (simglucose):** simulador de la Universidad de Virginia y Padova, con 30 pacientes
  virtuales. simglucose es su versión abierta en Python. No tiene ejercicio ni glucagón.
- **Lazo cerrado:** la estrategia recomienda, la persona simulada obedece y se mide cómo le fue.
- **TIR, TBR y TAR:** tiempo en 70–180, bajo 70 y sobre 180 mg/dL.
- **Rescate:** carbohidratos rápidos ante una glucosa baja.
- **Stock:** ≤ 8 bolos y ≤ 4 ingestas extra al día.
- **Reglas 500/1800 y 500/1500:** las calculadoras de uso común.
  - ICR = 500/TDD: gramos de carbohidratos que cubre 1 U.
  - CF = 1800/TDD (o 1500/TDD): mg/dL que baja 1 U.
  - TDD: dosis diaria total de insulina.
- **Habitual (titulada):** la calculadora de la persona, ajustada semana a semana por su equipo clínico.
- **IC 95 %:** rango donde probablemente está la diferencia real. Si no incluye el 0, la diferencia es
  convincente.

</div>

**Personas:** 15 pacientes de UVA/Padova (5 niños, 5 adolescentes y 5 adultos), con el protocolo "como en la
práctica" (M27–M28):
- su calculadora habitual se titula semana a semana;
- viven 28 días que quedan registrados como en la plataforma, con errores en las comidas y colaciones no
  anunciadas;
- el gemelo se ajusta **solo** con ese registro.

## 2. ¿Qué tan bien imita el gemelo? (pronóstico)

Error del pronóstico (RMSD [mg/dL]) en 7 días nuevos por persona, promedio de las 15:

| Pronóstico | 30 min | 60 min | 120 min | 240 min |
|---|---|---|---|---|
| Persistencia ("seguirá igual") | 28,1 | 43,4 | 59,4 | 68,8 |
| Original, población (sin ajustar), solo | 41,0 | 55,7 | 62,2 | 63,0 |
| Original, población, con el filtro | 33,1 | 45,8 | 57,1 | 59,4 |
| **Original ajustado (gemelo del MPC), solo** | **23,7** | **32,2** | **38,2** | **40,6** |
| Original ajustado, con el filtro | 25,0 | 33,4 | 40,1 | 42,2 |
| Ajustado con $p_1$ fijo, con el filtro | 24,6 | 32,4 | 39,0 | 41,9 |
| Modificado (ajustado + glucagón), con el filtro | 24,9 | 33,3 | 40,0 | 42,0 |

![Pronóstico](../../resultados/diseno_mpc/figuras/uva_pronostico.png)

- **Personalizar es lo que más importa.** Sin ajustar, Deichmann predice **peor que la persistencia** a 30–120 min
  en niños y adolescentes. Ajustado, le gana en todos los horizontes y grupos: a 4 h se equivoca en 41 mg/dL,
  contra 69 de la persistencia.
- **Que $p_1$ se vaya a ~0 no es grave.** Fijarlo en el valor de la población cambia el error en menos de 2 mg/dL.
  Los datos no alcanzan para distinguir a $p_1$ de $p_3$ y $G_b$: lo que pierde uno lo compensan los otros. Lo
  malo es que esas personas tardaron 40–65 min en ajustarse, contra 2–8 min las demás.
- **El glucagón no cambia nada.** UVA/Padova 2008 no lo tiene, y el módulo casi nunca se activa, porque solo
  actúa bajo ~80 mg/dL.
- **El filtro del MPC no ayuda aquí.** Empeora en 1–2 mg/dL al gemelo ajustado, al revés que con datos reales
  (HUPA-0027). Sus ajustes (ruido del sensor, perturbación) se eligieron para otro caso y se pueden afinar.

## 3. ¿En qué se parecen y en qué no?

![Respuestas](../../resultados/diseno_mpc/figuras/uva_respuestas.png)

Mediana de las 15 personas, desde el equilibrio:

| | Comida de 50 g sin bolo: subida máx. (minuto) | Bolo de 0,05 U/kg en ayunas: bajada máx. (minuto) |
|---|---|---|
| Persona UVA/Padova | +142 mg/dL (229 min) | **−69** mg/dL (214 min) |
| Deichmann sin ajustar | +123 (81 min) | −41 (175 min) |
| Deichmann ajustado (gemelo del MPC) | +143 (153 min) | **−40** (256 min) |

- **La comida:** el gemelo ajustado acierta cuánto sube, pero en UVA/Padova la glucosa **sube más lento y se queda
  arriba más tiempo**. La absorción de UVA/Padova tiene otra forma.
- **La insulina:** a la persona UVA/Padova un bolo le baja la glucosa **~1,7 veces más** que lo que cree el gemelo.
  En los niños, ~2 veces (−116 contra −61 en el niño 1). **El gemelo subestima el efecto de la insulina**, y eso
  empuja al MPC a dar más insulina de la necesaria.

## 4. ¿Sigue ganando el MPC? (lazo cerrado, 150 días)

| Estrategia | TIR | Bajo 70 (peor persona) | Bajo 54 | Rescates al día | Ingestas extra al día | Bolos al día (máx.) |
|---|---|---|---|---|---|---|
| Reglas 500/1800 | 79,6 % | 1,5 % (4,5) | 0,12 % | 2,2 | 2,5 | 3,8 (6) |
| Reglas 500/1500 | 79,4 % | 1,7 % (4,3) | 0,20 % | 2,5 | 2,7 | 3,8 (7) |
| Habitual (titulada) | 80,8 % | 1,9 % (5,9) | 0,30 % | 2,6 | 2,8 | 3,6 (7) |
| Calibrada en el gemelo + stock + regla | 81,3 % | 4,5 % (10,1) | 0,86 % | 5,1 | 5,2 | 3,4 (6) |
| MPC ajuste actual (M29–M30) | 84,9 % | **3,9 % (6,7)** | 0,61 % | 4,1 | 6,8 | 5,4 (8) |
| MPC (TBR ≤ 4 %), sin stock | 86,2 % | 0,9 % (3,2) | 0,07 % | 2,6 | **10,0** | 5,8 (**11**) |
| **MPC (TBR ≤ 4 %) + stock + rescates ≤ 3** | **86,6 %** | **1,7 % (3,9)** | 0,22 % | 3,9 | 6,7 | 5,3 (8) |

**MPC (TBR ≤ 4 %) + stock + rescates ≤ 3 frente a las calculadoras** (diferencia por persona, IC 95 %):

| Contra | Δ TIR | Δ bajo 70 | Personas con más TIR |
|---|---|---|---|
| Reglas 500/1800 | **+7,0** (+3,7 a +10,4) | +0,2 (−0,4 a +0,8) | 13 de 15 |
| Reglas 500/1500 | **+7,2** (+4,0 a +10,5) | 0,0 (−0,6 a +0,5) | 13 de 15 |
| Habitual (titulada) | **+5,8** (+2,4 a +9,5) | −0,2 (−1,1 a +0,6) | 12 de 15 |

- **Todos los MPC le ganan en TIR a todas las calculadoras**, por 4 a 7 puntos.
- **El ajuste actual no se traslada bien.** Con estas personas deja 3,9 % bajo 70 (6,7 % en la peor), más que las
  reglas (1,5 %), y cumple el criterio del Informe en 1 de 15 personas. Hay dos razones:
  - el presupuesto diario de TBR y la alarma menos sensible se eligieron en un mundo con glucagón, que protege de
    las bajas, y UVA/Padova 2008 no lo tiene;
  - el gemelo subestima el efecto de la insulina (sección 3).
- **La mejor versión aquí** es el MPC con la restricción original (TBR ≤ 4 %), el stock y el presupuesto de
  rescates, sin el presupuesto diario de TBR ni la alarma menos sensible. Gana +7 puntos de TIR a las reglas **sin
  más hipoglicemia**, con ≤ 8 bolos al día y ~4 rescates.
- **Sin stock**, el MPC conservador come 10 veces extra al día y llega a 11 bolos: el stock es necesario.

## 5. Conclusiones y qué sigue

1. **El gemelo de Deichmann sirve para otro modelo, siempre que se personalice** con el historial. Sin ajustar, no
   sirve.
2. **El ajuste del MPC depende del "mundo".** El ajuste actual es el mejor en el mundo de Deichmann (+2,5 puntos a
   la calculadora en 300 días), pero con UVA/Padova da demasiada hipoglicemia. La versión conservadora con stock y
   rescates rinde bien en los dos mundos. En el de Deichmann, la parecida R0 + rescates ≤ 2 empata con la
   calculadora, con una cuarta parte de su hipoglicemia. **Con lo que sabemos hoy, conviene dejar como ajuste por
   defecto la versión conservadora** y usar el presupuesto diario solo cuando la persona tenga protección
   comprobada contra las bajas.
3. **Qué hacer ahora:**
   - **Ajustar el presupuesto a cada persona**, como la titulación: si en la semana su tiempo bajo 70 quedó bajo la
     meta, se relaja un poco; si no, se aprieta.
   - **Mejorar el efecto de la insulina en el gemelo:** ajustar también la velocidad de absorción del bolo, o dar
     más peso a los días con correcciones.
   - **Afinar el filtro** para estas personas.
   - **Repetir con las 30 personas:** hoy son 15, por tiempo de cómputo.
4. **Límites:** UVA/Padova 2008 no tiene ejercicio ni glucagón, que son justo dos fortalezas del modelo del
   proyecto. Pasar esta prueba es necesario, no suficiente. Lo que sigue es probar con datos reales.
