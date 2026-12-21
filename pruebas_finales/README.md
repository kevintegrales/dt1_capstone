# Prueba final

La evaluación principal del informe (secciones 5.4 y 6.2): el MPC contra las calculadoras de bolo en 900 personas
simuladas, 300 en cada uno de tres simuladores, durante 30 días por persona.

**Para leer**

| Documento | Qué responde |
|---|---|
| [`METAS.md`](METAS.md) | Qué tiene que cumplir el MPC, cómo se mide y qué se concluye en cada caso |
| [`POBLACION.md`](POBLACION.md) | Cómo se arman las personas simuladas y a quién representan |
| [Resultados](../resultados/prueba_final/README.md) | Qué pasó |

**Código**

| Archivo | Qué hace |
|---|---|
| `correr.py`, `persona.py` | Definen las pruebas (T1 a T12) y simulan a una persona completa |
| `fases.py`, `modal_app.py`, `correr_tramo.sh` | Reparten las simulaciones, en un computador o en la nube |
| `unir.py`, `analizar.py` | Juntan los días y aplican las metas a cada prueba |
| `resultados_pruebas_finales.py` | Tablas y figuras del informe (Tabla 4 y Fig. 5) |
| `objetivo_especifico.py`, `resultados_por_ejercicio.py` | Objetivo del proyecto por persona, y resultados por tipo de ejercicio |

Los tres últimos solo leen las simulaciones guardadas y tardan segundos o pocos minutos.
