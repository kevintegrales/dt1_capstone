# Sesiones anunciadas que no ocurren o se mueven de hora

Generado por `scripts/control_mpc/ejercicio_desvios.py`. Resultados **simulados**: MPC final en el mundo de Deichmann (6 pacientes), días de evaluación con ejercicio, 120 días por combinación (los mismos días en todas). La sesión se anuncia a las 6:00 (todo, o solo hora y tipo) o no se anuncia; después la sesión real se cumple, no ocurre, se atrasa de 60 a 120 min o se adelanta de 45 a 75 min. El MPC no se entera del cambio: solo ve lo que mide el reloj. La ventana va desde que empieza la sesión real (la anunciada si no ocurre) hasta 4 h después de que termina. Diferencias pareadas; el intervalo de 95 % remuestrea pacientes.

## Bajo 70 ventana

| Anuncio | se cumple | no ocurre | se atrasa 1–2 h | se adelanta 45–75 min |
|---|---|---|---|---|
| todo | 2.4 % | 0.1 % | 7.3 % | 1.1 % |
| hora y tipo | 2.2 % | 0.1 % | 7.8 % | 1.3 % |
| sin anunciar | 11.3 % | 2.2 % | 10.7 % | 8.8 % |

## Bajo 54 ventana

| Anuncio | se cumple | no ocurre | se atrasa 1–2 h | se adelanta 45–75 min |
|---|---|---|---|---|
| todo | 0.12 % | 0.00 % | 1.85 % | 0.00 % |
| hora y tipo | 0.06 % | 0.00 % | 2.10 % | 0.00 % |
| sin anunciar | 2.96 % | 0.01 % | 2.90 % | 1.28 % |

## Rescates ventana

| Anuncio | se cumple | no ocurre | se atrasa 1–2 h | se adelanta 45–75 min |
|---|---|---|---|---|
| todo | 0.52 | 0.10 | 1.00 | 0.29 |
| hora y tipo | 0.53 | 0.14 | 0.96 | 0.29 |
| sin anunciar | 1.24 | 0.41 | 1.31 | 1.09 |

## Sobre 180 ventana

| Anuncio | se cumple | no ocurre | se atrasa 1–2 h | se adelanta 45–75 min |
|---|---|---|---|---|
| todo | 25.4 % | 52.0 % | 26.3 % | 36.9 % |
| hora y tipo | 26.1 % | 51.7 % | 25.9 % | 37.3 % |
| sin anunciar | 16.2 % | 26.6 % | 17.4 % | 24.2 % |

## TIR día

| Anuncio | se cumple | no ocurre | se atrasa 1–2 h | se adelanta 45–75 min |
|---|---|---|---|---|
| todo | 69.0 % | 64.2 % | 64.7 % | 70.2 % |
| hora y tipo | 69.0 % | 64.3 % | 64.5 % | 70.0 % |
| sin anunciar | 69.9 % | 70.0 % | 68.4 % | 71.8 % |

## Bajo 70 día

| Anuncio | se cumple | no ocurre | se atrasa 1–2 h | se adelanta 45–75 min |
|---|---|---|---|---|
| todo | 1.5 % | 0.9 % | 2.4 % | 1.1 % |
| hora y tipo | 1.4 % | 0.8 % | 2.5 % | 1.2 % |
| sin anunciar | 3.3 % | 1.5 % | 2.9 % | 2.8 % |

## Rescates/día

| Anuncio | se cumple | no ocurre | se atrasa 1–2 h | se adelanta 45–75 min |
|---|---|---|---|---|
| todo | 1.64 | 1.17 | 2.08 | 1.47 |
| hora y tipo | 1.64 | 1.20 | 2.01 | 1.52 |
| sin anunciar | 2.45 | 1.45 | 2.38 | 2.33 |

## Despertares/noche

| Anuncio | se cumple | no ocurre | se atrasa 1–2 h | se adelanta 45–75 min |
|---|---|---|---|---|
| todo | 0.58 | 0.44 | 0.79 | 0.52 |
| hora y tipo | 0.57 | 0.46 | 0.76 | 0.53 |
| sin anunciar | 0.93 | 0.53 | 0.91 | 0.84 |

## Diferencia contra «sin anunciar» con el mismo desvío (bajo 70 en la ventana; rescates en la ventana)

| Anuncio | se cumple | no ocurre | se atrasa 1–2 h | se adelanta 45–75 min |
|---|---|---|---|---|
| todo | -8.9 [-12.1; -6.0]; -0.7 [-0.8; -0.6] | -2.1 [-2.6; -1.5]; -0.3 [-0.4; -0.2] | -3.4 [-4.4; -2.4]; -0.3 [-0.5; -0.1] | -7.7 [-9.5; -6.0]; -0.8 [-0.9; -0.7] |
| hora y tipo | -9.1 [-11.9; -6.4]; -0.7 [-0.8; -0.6] | -2.1 [-2.8; -1.5]; -0.3 [-0.3; -0.2] | -2.9 [-3.9; -2.0]; -0.3 [-0.5; -0.2] | -7.6 [-9.3; -5.9]; -0.8 [-0.9; -0.7] |

## Por tipo de sesión: bajo 70 en la ventana

**se cumple**

| Anuncio | aeróbico < 80 % | aeróbico ≥ 80 % | intervalos | fuerza |
|---|---|---|---|---|
| todo | 2.8 % | 2.9 % | 2.2 % | 1.7 % |
| hora y tipo | 3.7 % | 2.5 % | 1.7 % | 0.9 % |
| sin anunciar | 14.7 % | 18.7 % | 6.5 % | 5.3 % |

**no ocurre**

| Anuncio | aeróbico < 80 % | aeróbico ≥ 80 % | intervalos | fuerza |
|---|---|---|---|---|
| todo | 0.0 % | 0.5 % | 0.0 % | 0.0 % |
| hora y tipo | 0.0 % | 0.3 % | 0.0 % | 0.0 % |
| sin anunciar | 1.9 % | 5.2 % | 0.5 % | 1.2 % |

**se atrasa 1–2 h**

| Anuncio | aeróbico < 80 % | aeróbico ≥ 80 % | intervalos | fuerza |
|---|---|---|---|---|
| todo | 12.7 % | 12.7 % | 1.1 % | 2.8 % |
| hora y tipo | 13.0 % | 14.8 % | 1.7 % | 1.9 % |
| sin anunciar | 15.1 % | 15.7 % | 8.2 % | 4.0 % |

**se adelanta 45–75 min**

| Anuncio | aeróbico < 80 % | aeróbico ≥ 80 % | intervalos | fuerza |
|---|---|---|---|---|
| todo | 0.9 % | 2.0 % | 1.0 % | 0.5 % |
| hora y tipo | 0.9 % | 2.1 % | 1.4 % | 0.6 % |
| sin anunciar | 9.9 % | 13.7 % | 6.3 % | 5.4 % |
