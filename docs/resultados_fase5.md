# Fase 5: la versión final en UVA/Padova

Generado por `scripts/fase5.py`. Resultados **simulados** en el simulador UVA/Padova (niños, adolescentes y adultos; sin ejercicio), días de evaluación, sin revisiones mientras la persona duerme. El gemelo y las calculadoras se ajustan solo con 28 días de historial de cada persona. ★ es la mejor calculadora: la de más tiempo en rango entre las que cumplen bajo 70 ≤ 4 % y bajo 54 ≤ 1 %.

«MPC final» es el MPC mejor con límite de 6 % de tiempo bajo 70 por decisión y rescate fijo de 15 g en la alarma, elegido en la Fase 3.

60 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 79.4 % | 1.1 % (4.4) | 0.03 % | 19.5 % | 1.8 | 0.2 | 3.5 | -0.7 [-3.0; +1.5] | promedio | sí |
| Reglas 500/1500 | 79.1 % | 1.2 % (4.4) | 0.12 % | 19.6 % | 2.0 | 0.2 | 3.5 | -1.0 [-3.2; +1.2] | promedio | sí |
| Habitual (titulada) ★ | 80.2 % | 1.7 % (5.1) | 0.23 % | 18.1 % | 2.1 | 0.2 | 3.3 | — | promedio | no |
| Calculadora calibrada + stock | 80.5 % | 4.2 % (10.6) | 0.84 % | 15.3 % | 4.7 | 0.1 | 3.2 | +0.4 [-4.9; +5.1] | no | no |
| Calculadora inteligente | 75.4 % | 1.6 % (13.9) | 0.17 % | 23.1 % | 1.1 | 0.1 | 3.4 | -4.8 [-11.9; +1.3] | promedio | sí |
| MPC mejor | 86.0 % | 2.0 % (5.2) | 0.23 % | 12.0 % | 1.5 | 2.0 | 4.7 | +5.8 [+2.1; +10.2] | promedio | sí |
| MPC final | 86.1 % | 2.8 % (8.0) | 0.47 % | 11.1 % | 2.2 | 2.0 | 4.7 | +5.9 [+2.5; +10.0] | promedio | no |
