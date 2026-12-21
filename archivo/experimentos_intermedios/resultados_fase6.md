# Fase 6: cohorte de pacientes virtuales

Generado por `archivo/scripts/fase6.py`. Resultados **simulados**: pacientes sorteados alrededor de los seis del mundo de prueba, días de evaluación con sus efectos ocultos, sin revisiones mientras la persona duerme. Las calculadoras se calibran por paciente. ★ es la mejor calculadora: la de más tiempo en rango entre las que cumplen bajo 70 ≤ 4 % y bajo 54 ≤ 1 %. «Peor paciente» es el de más tiempo bajo 70 de la cohorte.

Perfiles: sedentario, sin ejercicio; moderado, ejercicio la mitad de los días; activo, ejercicio el 85 % de los días.

## Toda la cohorte

96 pacientes, 288 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 65.3 % | 2.7 % (11.0) | 0.34 % | 32.0 % | 3.5 | 0.3 | 3.5 | -4.4 [-6.8; -2.2] | promedio | no |
| Calculadora inteligente ★ | 69.7 % | 2.2 % (10.7) | 0.19 % | 28.1 % | 1.9 | 0.2 | 3.2 | — | promedio | sí |
| MPC final | 69.7 % | 1.1 % (10.3) | 0.03 % | 29.1 % | 1.7 | 2.0 | 4.0 | +0.1 [-0.8; +0.9] | promedio | sí |

## Perfil sedentario

36 pacientes, 108 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 65.8 % | 2.2 % (10.7) | 0.22 % | 32.0 % | 2.9 | 0.2 | 3.5 | -4.0 [-8.5; -0.3] | promedio | no |
| Calculadora inteligente ★ | 69.8 % | 1.3 % (6.6) | 0.03 % | 28.9 % | 1.3 | 0.1 | 3.2 | — | promedio | sí |
| MPC final | 71.4 % | 0.9 % (10.3) | 0.00 % | 27.7 % | 1.5 | 2.0 | 4.3 | +1.6 [+0.3; +2.9] | promedio | sí |

## Perfil moderado

30 pacientes, 90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 64.8 % | 2.6 % (9.3) | 0.42 % | 32.6 % | 3.5 | 0.3 | 3.5 | -4.5 [-9.0; -0.6] | promedio | no |
| Calculadora inteligente ★ | 69.3 % | 2.2 % (8.2) | 0.19 % | 28.5 % | 1.9 | 0.2 | 3.2 | — | promedio | sí |
| MPC final | 68.7 % | 1.2 % (4.0) | 0.03 % | 30.1 % | 1.8 | 2.0 | 3.9 | -0.6 [-2.1; +1.0] | promedio | sí |

## Perfil activo

30 pacientes, 90 días por estrategia.

| Estrategia | TIR | Bajo 70 (peor paciente) | Bajo 54 | Sobre 180 | Rescates/día | Colaciones/día | Bolos/día | Δ TIR vs mejor calculadora [IC 95 %] | Metas | Carga realista |
|---|---|---|---|---|---|---|---|---|---|---|
| Reglas 500/1800 | 65.1 % | 3.5 % (11.0) | 0.41 % | 31.4 % | 4.1 | 0.3 | 3.5 | -4.7 [-8.7; -1.1] | promedio | no |
| Calculadora inteligente ★ | 69.8 % | 3.3 % (10.7) | 0.37 % | 26.8 % | 2.6 | 0.4 | 3.2 | — | promedio | no |
| MPC final | 68.7 % | 1.3 % (6.4) | 0.08 % | 29.9 % | 1.9 | 2.0 | 3.9 | -1.1 [-2.8; +0.7] | promedio | sí |
