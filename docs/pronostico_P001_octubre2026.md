# Pronóstico glicémico de P001 con el filtro de Kalman ajustado (8 al 10 de octubre de 2026)

Pronóstico de la glucosa a **30, 60, 120 y 240 min** desde la lectura actual del CGM, con el
filtro de Kalman del MPC ajustado a P001, para cuatro configuraciones del modelo.

*Datos para investigación: no son consejos de dosis ni de tratamiento.*

## Qué se hizo

**Pronóstico (no replay).** Cada 30 min, desde una lectura real del CGM, el filtro de Kalman
corrige el estado del modelo con las lecturas hasta ese momento. Desde ahí se simula el modelo
4 horas hacia adelante y se guardan los valores a 30, 60, 120 y 240 min. Cada valor se compara
con la lectura real del CGM en ese instante.

En las figuras, para un horizonte H, cada punto es el valor que se pronosticó H minutos antes
para ese instante. Los puntos negros son el CGM medido.

**Filtro de Kalman ajustado a P001** (`mpc/tuning.py`). Se eligió con 38 días de julio y agosto
de 2026, que no incluyen los días evaluados:
- **R = 2²:** el filtro confía casi del todo en cada lectura;
- **q_d = 0.4:** la perturbación que estima lo que el modelo no explica puede cambiar rápido;
- **ruido de la glucosa al doble;**
- **τ_d = 30 min:** al predecir, esa perturbación se apaga en unos 30 min.

**Configuraciones del modelo.** Todas se ajustan solo con días válidos anteriores al día
pronosticado:

| Configuración | Qué considera |
|---|---|
| **A** | Paciente estándar del artículo: parámetros promedio, sin ajustar a P001, y comidas absorbidas completas |
| **C3** | Ajuste con los últimos 3 días válidos: sensibilidad a la insulina (p3) común; glucosa basal y comidas propias de cada día |
| **P7** | Igual que C3, con los últimos 7 días válidos: p3 mejor determinada |
| **D11** | Ajuste con los últimos 14 días válidos, con una sola absorción de comidas y una sola glucosa basal (configuración del repositorio para pronosticar) |

El 7/10 no es válido, así que el pronóstico del 8/10 parte del equilibrio. El 9 y el 10 parten
del estado final del día anterior.

## Gráficas

### 8 de octubre

![Pronóstico 8 de octubre](figuras/pronostico_P001_2026-10-08.png)

### 9 de octubre

![Pronóstico 9 de octubre](figuras/pronostico_P001_2026-10-09.png)

### 10 de octubre

![Pronóstico 10 de octubre](figuras/pronostico_P001_2026-10-10.png)

*Cada figura tiene un panel por horizonte. La leyenda muestra el RMSD y el MARD de ese día.
Líneas verticales: comidas (g); abajo, bolos (U). Banda verde: 70–180 mg/dL.*

## Errores: los tres días juntos

**RMSD [mg/dL]** (menor es mejor):

| Configuración | 30 min | 60 min | 120 min | 240 min | Media |
|---|---|---|---|---|---|
| A | 20.6 | 32.1 | 38.1 | 38.3 | 32.3 |
| C3 | 16.7 | 25.1 | 29.8 | 31.7 | 25.8 |
| P7 | **15.8** | 24.0 | 29.7 | 30.8 | 25.1 |
| **D11** | 15.9 | **23.3** | **26.6** | **28.4** | **23.5** |

**MARD [%]** (menor es mejor):

| Configuración | 30 min | 60 min | 120 min | 240 min | Media |
|---|---|---|---|---|---|
| A | 13.9 | 21.6 | 27.0 | 29.2 | 22.9 |
| C3 | **11.7** | **17.7** | 24.1 | 27.7 | 20.3 |
| P7 | 11.9 | 17.9 | 24.6 | 28.5 | 20.7 |
| **D11** | 12.0 | 18.0 | **22.3** | **26.5** | **19.7** |

Lecturas comparadas: 138 a 30 min, 132 a 60 min, 120 a 120 min y 99 a 240 min.

*Referencias sin modelo (RMSD · MARD a 30 / 60 / 120 / 240 min):*
- *Persistencia, que repite la lectura actual: 16.5 · 11.2 % / 25.2 · 16.7 % / 34.6 · 24.5 % /
  43.4 · 35.1 %.*
- *Línea plana, que repite el promedio de 7 días: 28.7 · 24.1 % / 28.5 · 23.9 % / 27.1 · 23.1 % /
  28.5 · 26.1 %.*

## Errores por día

**RMSD [mg/dL]**

| Día | Configuración | 30 min | 60 min | 120 min | 240 min |
|---|---|---|---|---|---|
| 8/10 | A | 18.0 | 25.2 | 31.3 | 34.4 |
| | C3 | 16.5 | 25.6 | 32.4 | 38.5 |
| | P7 | **15.1** | **20.8** | **25.7** | 29.6 |
| | D11 | 16.6 | 23.5 | 25.8 | **29.3** |
| 9/10 | A | 25.6 | 42.5 | 49.4 | 46.3 |
| | C3 | 20.3 | 30.0 | 30.9 | **25.8** |
| | P7 | 19.1 | 30.3 | 34.9 | 30.4 |
| | D11 | **18.2** | **27.6** | **30.4** | 29.5 |
| 10/10 | A | 17.0 | 25.5 | 30.5 | 32.5 |
| | C3 | **12.2** | 18.1 | 25.6 | 29.6 |
| | P7 | 12.6 | 19.3 | 27.7 | 32.5 |
| | D11 | **12.2** | **17.6** | **22.9** | **26.2** |

**MARD [%]**

| Día | Configuración | 30 min | 60 min | 120 min | 240 min |
|---|---|---|---|---|---|
| 8/10 | A | 12.7 | 18.2 | 21.7 | 24.7 |
| | C3 | 11.7 | 18.2 | 25.0 | 30.7 |
| | P7 | 11.5 | 17.3 | 22.3 | 26.5 |
| | D11 | **11.1** | **15.9** | **17.3** | **21.9** |
| 9/10 | A | 16.9 | 27.5 | 35.9 | 38.0 |
| | C3 | **13.5** | **20.2** | **24.8** | **26.1** |
| | P7 | 13.6 | 20.4 | 26.9 | 29.3 |
| | D11 | 14.1 | 22.3 | 27.6 | 31.1 |
| 10/10 | A | 12.2 | 19.1 | 23.3 | 24.9 |
| | C3 | **9.9** | **14.9** | 22.6 | 26.5 |
| | P7 | 10.5 | 16.1 | 24.7 | 29.7 |
| | D11 | 10.8 | 15.9 | **22.2** | **26.4** |

## Lectura de los resultados

- **D11 es el más preciso en conjunto,** sobre todo a 2 y 4 horas: el error medio más bajo en
  RMSD (23.5 mg/dL) y en MARD (19.7 %). Su pronóstico es más suave y se mantiene cerca del nivel
  habitual del paciente.
- **A 30–60 min las cuatro configuraciones ajustadas quedan cerca.** Ahí lo que más pesa es la
  última lectura, que el filtro incorpora en todas.
- **P7 y A reproducen mejor los picos de comida grandes,** como la de 100 g del 8/10 a 120–240
  min. Pero también predicen picos que no ocurren (9 y 10 de octubre), y eso les suma error en
  promedio.
- **C3 tiene el MARD más bajo el 9 y el 10 a horizontes cortos:** se equivoca menos cuando la
  glucosa está baja, donde el MARD pesa más.
- **A, el paciente estándar, es el peor en casi todo.** Ajustar el modelo a P001 sí mejora el
  pronóstico.
- **Comparado con las referencias:**
  - D11 le gana a la persistencia en RMSD en todos los horizontes; en MARD, solo desde 2 horas.
  - Le gana a la línea plana a 30–120 min y empata con ella a 4 horas.

## Consideraciones

- **Son solo tres días:** diferencias de 1–2 mg/dL o de 1–2 puntos de MARD no son concluyentes.
  La evaluación más amplia del filtro (16 días de prueba, del 27/8 al 10/10) dio un RMSD medio
  de 27.5 mg/dL para D11 con el filtro ajustado, contra 31.9 de la persistencia.
- **Al simular hacia adelante, el modelo usa las comidas y los bolos registrados después del
  momento del pronóstico,** porque en esta evaluación ya se conocen. En tiempo real solo se
  conocerían las comidas anunciadas. Esto favorece a los modelos frente a las referencias.
- **Peso supuesto de 70 kg** y basal tratada como tasa constante.
- Datos de P001 en la plataforma Gemelo P7. Este documento solo trae resultados agregados.
