# Imputación de comidas no registradas: resultados

**Conclusión: imputar las comidas «obvias» no mejora el pronóstico del gemelo en ninguna de las cuatro ventanas
evaluadas (dos personas, dos ventanas de 90 días cada una).** Las diferencias son de décimas de mg/dL, muy por debajo
de la distancia entre el gemelo y la persistencia.

Datos: `resultados/gemelo_datos_reales/imputacion/<código>.json` (solo agregados). Código: `t1dsim/imputation.py` y
`scripts/gemelo/imputacion_comidas.py`.

## Qué se imputa

Un bolo de al menos 3 U sin comida registrada en ±90 min es candidato. Se imputa una comida solo si después la
glucosa sube al menos 30 mg/dL entre 30 y 120 min (un bolo de corrección la haría bajar). Los gramos salen de la
relación habitual gramos/unidad de la persona, descontando la parte del bolo que corrige glucosa alta.

| Persona   | Días | Bolos ≥ 3 U sin comida | Sin subida posterior | Imputadas | Gramos (mediana) |
|-----------|-----:|-----------------------:|---------------------:|----------:|-----------------:|
| HUPA-0027 |  788 |                    528 |                  428 |        72 |               40 |
| P001      |  673 |                    118 |                   65 |        50 |               49 |

En HUPA-0027 la gran mayoría de esos bolos son correcciones reales (glucosa mediana de 196 mg/dL al inyectar y
caída posterior), no comidas olvidadas: solo se imputa el 14 %. En P001 se imputa el 42 %.

## Cómo se evalúa

Protocolo D11: ajuste con los 14 días previos y pronóstico del día siguiente a 30, 60, 120 y 240 min, comparado con
la persistencia. Variantes:

- **sin**: datos tal como están registrados.
- **imp**: comidas imputadas en los días de ajuste, con absorción ajustable como cualquier comida.
- **fija**: comidas imputadas en el ajuste con absorción fija (no se les ajusta `f` ni `tau`).
- **todo**: como *imp*, y además las comidas imputadas del día pronosticado se entregan al gemelo. No es realizable
  en la práctica (usa glucosa futura para detectarlas); sirve de cota de lo máximo que se podría ganar.

## Resultados (RMSD en mg/dL)

| Persona · ventana | Imputadas | Días | 4 h sin | 4 h imp | 4 h fija | 4 h todo | 4 h persistencia |
|-------------------|----------:|-----:|--------:|--------:|---------:|---------:|-----------------:|
| HUPA-0027 · 1     |         7 |   74 |    37,3 |    37,4 |     38,0 |     37,3 |             47,8 |
| HUPA-0027 · 2     |         7 |   71 |    45,5 |    45,4 |     45,7 |     45,4 |             57,4 |
| P001 · 1          |         4 |   65 |    29,9 |    29,9 |     29,9 |     29,8 |             41,3 |
| P001 · 2          |         9 |   58 |    30,8 |    30,7 |     30,6 |     30,7 |             40,6 |

A 30, 60 y 120 min el patrón es el mismo: *imp* y *todo* quedan a ±0,2 mg/dL de *sin*; *fija* es igual o peor
(hasta +2,5 mg/dL a 60 min en HUPA-0027 · 2).

Parámetros del gemelo (mediana de los ajustes):

| Persona · ventana | p3 sin (×10⁻⁶) | p3 imp | p3 fija | f sin | f imp | f fija |
|-------------------|---------------:|-------:|--------:|------:|------:|-------:|
| HUPA-0027 · 1     |           1,69 |   1,68 |    2,46 |  0,27 |  0,28 |   0,50 |
| HUPA-0027 · 2     |           1,00 |   1,00 |    1,00 |  0,16 |  0,16 |   0,16 |
| P001 · 1          |           1,00 |   1,00 |    1,32 |  0,18 |  0,18 |   0,22 |
| P001 · 2          |           1,16 |   1,96 |   11,57 |  0,16 |  0,18 |   0,59 |

## Lectura

1. **Hay pocas comidas imputables por ventana** (4 a 9 en 90 días), así que su peso en un ajuste de 14 días es
   pequeño.
2. **La sensibilidad a la insulina (p3) sí se mueve cuando las comidas imputadas no se pueden «apagar»** (variante
   *fija*: hasta ×10 en P001 · 2, y la fracción absorbida `f` sube de 0,16 a 0,59). Es el efecto que se buscaba:
   sin la comida, el gemelo explica el bolo «sin efecto» bajando la sensibilidad. Pero ese cambio de parámetros no
   se traduce en mejor pronóstico.
3. **Ni siquiera la cota no realizable (*todo*) gana**: conocer las comidas imputadas del día pronosticado mejora a
   lo más 0,1 mg/dL a 4 h.
4. En tres de las cuatro ventanas p3 queda en su cota inferior (1,00 × 10⁻⁶) y `f` es muy baja (0,16–0,28): el
   ajuste está «apagando» comidas e insulina a la vez. Eso apunta a un problema de identificabilidad anterior a la
   imputación, y es más relevante para el pronóstico que las comidas faltantes.

## Limitaciones

- Solo dos personas y reglas de imputación conservadoras (exigen subida de glucosa). Reglas más laxas imputarían
  más, con más riesgo de inventar comidas donde hubo correcciones.
- La variante *sin* no reporta el subconjunto de «días afectados», así que la comparación se hace sobre todos los
  días de prueba; en los días afectados, *imp* y *todo* difieren en menos de 0,1 mg/dL.
- No se evaluó el efecto en lazo cerrado (MPC), solo en pronóstico.
