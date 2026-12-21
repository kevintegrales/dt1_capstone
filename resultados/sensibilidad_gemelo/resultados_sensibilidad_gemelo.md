# Sensibilidad de la personalización del gemelo (grupo A)

Generado por `scripts/gemelo/sensibilidad_gemelo.py`. Resultados **simulados**: 12 personas del modelo de Deichmann con los efectos ocultos del mundo de prueba (glucagón, sensibilidad que cambia en el día y de un día a otro, absorción acelerada por el ejercicio, colaciones sin anunciar y sensor ruidoso), con su terapia titulada y 28 días de historial. El gemelo se ajusta con los días 1–21 y se prueba en los días 22–28. Las personas se sortearon con semillas propias, distintas de las de evaluación.

Métricas (más bajo es mejor):

- **Error de la caída por 1 U** (`e_cf`): |ln(caída del gemelo / caída verdadera)|, la caída máxima de glucosa en 6 h tras 1 U desde el equilibrio. Es el «factor de corrección» del modelo y lo que importa para dosificar. Se muestra como % (e^x − 1); las diferencias, en puntos porcentuales (pp, ×100).
- **Error de p3** (`e_p3`): |ln(p3 ajustado / p3 verdadero)|, en %.
- **Pronóstico a h min** (`rmse_h`): RMSE [mg/dL] del pronóstico en los días de prueba, corrigiendo el nivel con el CGM en cada origen (cada 30 min), como lo usaría el MPC.
- **Error del ajuste** (`rmsd_fit`): RMSD [mg/dL] dentro de la muestra (mediana de las ventanas).

Las diferencias son **pareadas** (mismas personas y días) contra la configuración actual, con un intervalo del 95 % que remuestrea personas; * marca los intervalos que no incluyen el 0.

## 1. Configuración actual

`RECOMMENDED_SETTINGS` (resorte de comidas σ_f = 0,3 y σ_ln τ = 0,4; f = 1, τ_m = 45 min), ventanas de 3 días, p1 ajustado, retardo del sensor, 3 arranques, sin resorte sobre p3.

| Métrica | Media | Mediana | Peor persona |
|---|---|---|---|
| error de la caída por 1 U | 13 % | 7 % | 88 % |
| error de p3 | 16 % | 11 % | 70 % |
| pronóstico a 60 min | 49.6 | 50.9 | 90.9 |
| pronóstico a 120 min | 58.0 | 58.3 | 114.2 |
| pronóstico a 240 min | 56.9 | 56.3 | 114.0 |
| error del ajuste | 14.4 | 14.1 | 16.9 |

Sesgo de p3 (media de ln(ajustado/verdadero)): -5 %.

## 2. Un factor a la vez

Cada fila cambia **un** factor; el resto queda en la configuración actual. Diferencia media (configuración − actual) e IC del 95 %. Positivo = peor.

### días por ventana

| Nivel | Caída por 1 U | Δ | p3 | Δ | Pronóstico 120 min | Δ | Pronóstico 240 min | Δ | Ajuste |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 14 % | +1.1 pp [-1.0; +3.3] | 15 % | -1.0 pp [-5.5; +2.9] | 58.5 | +0.5 [-1.6; +2.4] | 57.2 | +0.3 [-1.7; +2.1] | 13.6 |
| 2 | 14 % | +0.6 pp [-1.6; +2.6] | 16 % | -0.1 pp [-4.8; +4.3] | 57.3 | -0.7 [-2.4; +1.0] | 56.0 | -0.9 [-3.0; +0.9] | 14.5 |
| 3 (actual) | 13 % | — | 16 % | — | 58.0 | — | 56.9 | — | 14.4 |
| 5 | 15 % | +1.5 pp [-0.3; +3.4] | 17 % | +0.1 pp [-3.0; +3.5] | 56.4 | -1.6 [-3.5; +0.0] | 55.2 | -1.7 [-3.7; +0.0] | 15.1 |
| 7 | 16 % | +3.0 pp [+1.4; +4.7] * | 16 % | -0.4 pp [-4.9; +3.8] | 56.4 | -1.6 [-4.2; +0.6] | 55.2 | -1.7 [-4.2; +0.6] | 14.8 |

### resorte de comidas: σ_f

| Nivel | Caída por 1 U | Δ | p3 | Δ | Pronóstico 120 min | Δ | Pronóstico 240 min | Δ | Ajuste |
|---|---|---|---|---|---|---|---|---|---|
| 0.1 | 15 % | +2.1 pp [+0.2; +4.2] * | 8 % | -7.5 pp [-11.3; -4.0] * | 56.9 | -1.1 [-3.5; +0.7] | 55.7 | -1.3 [-3.7; +0.6] | 15.0 |
| 0.2 | 14 % | +0.5 pp [-0.4; +1.4] | 12 % | -3.9 pp [-6.7; -1.4] * | 56.6 | -1.4 [-2.5; -0.3] * | 55.5 | -1.5 [-2.7; -0.4] * | 14.5 |
| 0.3 (actual) | 13 % | — | 16 % | — | 58.0 | — | 56.9 | — | 14.4 |
| 0.5 | 13 % | -0.1 pp [-0.7; +0.5] | 20 % | +2.6 pp [+1.2; +4.1] * | 58.6 | +0.6 [-1.4; +2.6] | 57.9 | +0.9 [-1.1; +3.2] | 14.3 |
| 1 | 13 % | -0.3 pp [-0.9; +0.3] | 19 % | +2.2 pp [-0.3; +4.7] | 58.6 | +0.6 [-2.5; +3.5] | 57.8 | +0.9 [-2.4; +4.1] | 14.3 |
| sin resorte (comidas) | 14 % | +0.8 pp [-0.8; +3.0] | 23 % | +5.4 pp [+2.8; +7.7] * | 59.2 | +1.1 [-1.6; +3.4] | 58.0 | +1.0 [-1.7; +3.7] | 14.2 |

### resorte de comidas: σ_ln τ

| Nivel | Caída por 1 U | Δ | p3 | Δ | Pronóstico 120 min | Δ | Pronóstico 240 min | Δ | Ajuste |
|---|---|---|---|---|---|---|---|---|---|
| 0.1 | 16 % | +2.5 pp [-2.0; +6.2] | 13 % | -2.6 pp [-9.3; +3.6] | 49.6 | -8.4 [-11.3; -5.5] * | 49.1 | -7.9 [-10.4; -5.4] * | 15.5 |
| 0.2 | 15 % | +1.8 pp [+0.0; +3.4] * | 12 % | -4.2 pp [-7.6; -1.1] * | 53.7 | -4.3 [-6.4; -2.4] * | 52.9 | -4.0 [-5.9; -2.3] * | 14.7 |
| 0.4 (actual) | 13 % | — | 16 % | — | 58.0 | — | 56.9 | — | 14.4 |
| 0.7 | 13 % | +0.2 pp [-0.8; +1.2] | 19 % | +2.1 pp [+0.6; +3.6] * | 58.4 | +0.4 [-0.3; +1.2] | 57.2 | +0.2 [-0.6; +1.0] | 14.4 |
| 1 | 13 % | +0.4 pp [-1.0; +2.2] | 20 % | +2.7 pp [+1.0; +4.4] * | 58.7 | +0.7 [-0.3; +1.8] | 57.5 | +0.5 [-0.5; +1.6] | 14.4 |

### f de referencia

| Nivel | Caída por 1 U | Δ | p3 | Δ | Pronóstico 120 min | Δ | Pronóstico 240 min | Δ | Ajuste |
|---|---|---|---|---|---|---|---|---|---|
| 0.7 | 13 % | -0.2 pp [-0.8; +0.5] | 22 % | +4.7 pp [+1.9; +7.3] * | 56.5 | -1.6 [-3.0; -0.4] * | 55.6 | -1.4 [-2.8; -0.2] * | 14.4 |
| 0.85 | 13 % | -0.0 pp [-0.4; +0.4] | 19 % | +2.3 pp [+0.9; +3.7] * | 57.2 | -0.8 [-1.5; -0.2] * | 56.1 | -0.8 [-1.5; -0.2] * | 14.4 |
| 1 (actual) | 13 % | — | 16 % | — | 58.0 | — | 56.9 | — | 14.4 |
| 1.15 | 14 % | +0.6 pp [-0.3; +1.3] | 14 % | -2.5 pp [-5.1; -0.3] * | 57.7 | -0.3 [-1.5; +0.8] | 56.6 | -0.4 [-1.7; +0.7] | 14.4 |
| 1.3 | 14 % | +1.1 pp [-0.1; +2.2] | 13 % | -3.5 pp [-7.6; +0.5] | 58.3 | +0.3 [-1.2; +1.8] | 57.2 | +0.2 [-1.4; +1.6] | 14.4 |

### τ_m de referencia [min]

| Nivel | Caída por 1 U | Δ | p3 | Δ | Pronóstico 120 min | Δ | Pronóstico 240 min | Δ | Ajuste |
|---|---|---|---|---|---|---|---|---|---|
| 25 | 13 % | -0.3 pp [-1.2; +0.7] | 20 % | +3.3 pp [+1.2; +5.3] * | 59.4 | +1.4 [+0.5; +2.2] * | 58.0 | +1.0 [+0.2; +1.9] * | 14.4 |
| 35 | 13 % | +0.1 pp [-0.3; +0.6] | 18 % | +0.9 pp [-0.3; +2.0] | 58.3 | +0.2 [-0.7; +1.0] | 57.0 | +0.1 [-0.9; +0.9] | 14.4 |
| 45 (actual) | 13 % | — | 16 % | — | 58.0 | — | 56.9 | — | 14.4 |
| 60 | 14 % | +0.6 pp [-0.1; +1.2] | 14 % | -1.9 pp [-3.8; -0.1] * | 56.8 | -1.2 [-1.7; -0.7] * | 55.8 | -1.2 [-1.7; -0.6] * | 14.4 |
| 75 | 13 % | +0.3 pp [-1.0; +1.5] | 13 % | -2.8 pp [-5.3; -0.3] * | 56.2 | -1.8 [-2.7; -1.0] * | 55.2 | -1.7 [-2.6; -0.9] * | 14.4 |

### resorte sobre p3: σ (ln)

| Nivel | Caída por 1 U | Δ | p3 | Δ | Pronóstico 120 min | Δ | Pronóstico 240 min | Δ | Ajuste |
|---|---|---|---|---|---|---|---|---|---|
| sin resorte (actual) | 13 % | — | 16 % | — | 58.0 | — | 56.9 | — | 14.4 |
| 0.25 | 15 % | +1.5 pp [+0.3; +2.9] * | 15 % | -1.2 pp [-2.8; +0.4] | 57.5 | -0.5 [-0.9; -0.2] * | 56.4 | -0.6 [-1.0; -0.2] * | 14.4 |
| 0.5 | 13 % | +0.4 pp [+0.1; +0.8] * | 16 % | -0.3 pp [-0.8; +0.1] | 57.9 | -0.1 [-0.3; +0.0] | 56.8 | -0.2 [-0.4; +0.0] | 14.4 |
| 1 | 13 % | +0.1 pp [+0.0; +0.2] * | 16 % | -0.1 pp [-0.2; +0.0] | 57.9 | -0.1 [-0.3; +0.1] | 56.8 | -0.1 [-0.3; +0.1] | 14.4 |
| 2 | 13 % | +0.0 pp [+0.0; +0.1] * | 16 % | -0.0 pp [-0.0; +0.0] | 58.0 | -0.0 [-0.2; +0.0] | 56.9 | -0.0 [-0.1; +0.0] | 14.4 |

### ajustar p1

| Nivel | Caída por 1 U | Δ | p3 | Δ | Pronóstico 120 min | Δ | Pronóstico 240 min | Δ | Ajuste |
|---|---|---|---|---|---|---|---|---|---|
| sí (actual) | 13 % | — | 16 % | — | 58.0 | — | 56.9 | — | 14.4 |
| no | 71 % | +41.3 pp [+25.7; +52.4] * | 25 % | +7.4 pp [-2.5; +15.6] | 52.5 | -5.5 [-7.8; -3.3] * | 52.1 | -4.8 [-6.8; -2.8] * | 15.4 |

### retardo del sensor en el ajuste

| Nivel | Caída por 1 U | Δ | p3 | Δ | Pronóstico 120 min | Δ | Pronóstico 240 min | Δ | Ajuste |
|---|---|---|---|---|---|---|---|---|---|
| sí (actual) | 13 % | — | 16 % | — | 58.0 | — | 56.9 | — | 14.4 |
| no | 26 % | +10.6 pp [+2.3; +18.1] * | 36 % | +15.2 pp [+7.6; +21.7] * | 53.7 | -4.3 [-7.5; -1.6] * | 53.9 | -3.0 [-6.2; -0.3] * | 16.3 |

### arranques del optimizador

| Nivel | Caída por 1 U | Δ | p3 | Δ | Pronóstico 120 min | Δ | Pronóstico 240 min | Δ | Ajuste |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 13 % | -0.1 pp [-1.3; +0.6] | 15 % | -0.9 pp [-2.1; -0.0] * | 57.4 | -0.6 [-1.2; -0.1] * | 56.3 | -0.7 [-1.4; -0.1] * | 14.4 |
| 3 (actual) | 13 % | — | 16 % | — | 58.0 | — | 56.9 | — | 14.4 |
| 5 | 13 % | -0.0 pp [-0.3; +0.2] | 17 % | +0.1 pp [-0.4; +0.8] | 58.0 | +0.0 [-0.1; +0.2] | 57.0 | +0.0 [-0.1; +0.2] | 14.4 |

### días de historial (dato, no hiperparámetro)

| Nivel | Caída por 1 U | Δ | p3 | Δ | Pronóstico 120 min | Δ | Pronóstico 240 min | Δ | Ajuste |
|---|---|---|---|---|---|---|---|---|---|
| 6 | 17 % | +3.1 pp [-4.6; +11.3] | 19 % | +2.2 pp [-5.7; +9.4] | 54.2 | -3.8 [-5.7; -2.1] * | 52.8 | -4.1 [-6.3; -2.1] * | 14.2 |
| 12 | 18 % | +4.6 pp [+1.4; +8.2] * | 18 % | +1.5 pp [-2.4; +6.0] | 56.3 | -1.7 [-3.5; +0.2] | 55.3 | -1.7 [-4.0; +0.5] | 14.2 |
| 21 (actual) | 13 % | — | 16 % | — | 58.0 | — | 56.9 | — | 14.4 |

### Resumen: cuánto puede empeorar o mejorar cada factor

Peor y mejor diferencia media dentro de los niveles probados.

| Factor | Caída por 1 U: peor / mejor | Pronóstico 120 min: peor / mejor |
|---|---|---|
| días por ventana | +3.0 / +0.0 pp | +0.5 / -1.6 mg/dL |
| resorte de comidas: σ_f | +2.1 / -0.3 pp | +1.1 / -1.4 mg/dL |
| resorte de comidas: σ_ln τ | +2.5 / +0.0 pp | +0.7 / -8.4 mg/dL |
| f de referencia | +1.1 / -0.2 pp | +0.3 / -1.6 mg/dL |
| τ_m de referencia [min] | +0.6 / -0.3 pp | +1.4 / -1.8 mg/dL |
| resorte sobre p3: σ (ln) | +1.5 / +0.0 pp | +0.0 / -0.5 mg/dL |
| ajustar p1 | +41.3 / +0.0 pp | +0.0 / -5.5 mg/dL |
| retardo del sensor en el ajuste | +10.6 / +0.0 pp | +0.0 / -4.3 mg/dL |
| arranques del optimizador | +0.0 / -0.1 pp | +0.0 / -0.6 mg/dL |
| días de historial (dato, no hiperparámetro) | +4.6 / +0.0 pp | +0.0 / -3.8 mg/dL |

![Un factor a la vez, dosificación](figuras/sensibilidad_gemelo_oat_dosis.png)

![Un factor a la vez, pronóstico](figuras/sensibilidad_gemelo_oat_pronostico.png)

## 3. Cribado de Morris

5 trayectorias, 4 niveles por factor, salto de 2 niveles; los factores se mueven todos a la vez dentro de sus rangos, así que aquí aparecen las interacciones. Niveles:

- días por ventana: 1, 3, 5, 7
- resorte de comidas: σ_f: 0.1, 0.215, 0.464, 1
- resorte de comidas: σ_ln τ: 0.1, 0.215, 0.464, 1
- f de referencia: 0.7, 0.9, 1.1, 1.3
- τ_m de referencia [min]: 25, 41.7, 58.3, 75
- resorte sobre p3: σ (ln): 0.25, 0.63, 1.59, 4
- ajustar p1: no, sí
- retardo del sensor en el ajuste: no, sí
- arranques del optimizador: 1, 2, 3, 5

μ*: efecto medio absoluto de mover el factor (cambio de la métrica promedio de las personas); μ: efecto medio con signo (positivo = subir el factor empeora); σ: dispersión del efecto (alto = depende de los demás factores). Ordenado por μ*.

### error de la caída por 1 U [pp]

| Factor | μ* [IC 95 %] | μ | σ |
|---|---|---|---|
| ajustar p1 | 38.2 [25.9; 49.4] | -38.2 | 4.1 |
| retardo del sensor en el ajuste | 29.5 [26.1; 33.6] | -29.5 | 1.1 |
| resorte de comidas: σ_ln τ | 8.0 [6.6; 9.6] | +8.0 | 5.7 |
| τ_m de referencia [min] | 7.8 [6.2; 9.6] | -6.6 | 10.1 |
| resorte de comidas: σ_f | 5.5 [3.5; 8.1] | -5.5 | 3.2 |
| días por ventana | 1.4 [1.0; 2.7] | +1.4 | 1.2 |
| f de referencia | 0.9 [0.5; 1.9] | +0.1 | 1.5 |
| resorte sobre p3: σ (ln) | 0.4 [0.3; 0.7] | +0.4 | 0.5 |
| arranques del optimizador | 0.1 [0.0; 0.4] | +0.1 | 0.3 |

### error de p3 [pp]

| Factor | μ* [IC 95 %] | μ | σ |
|---|---|---|---|
| retardo del sensor en el ajuste | 23.1 [15.4; 28.5] | -23.1 | 3.3 |
| τ_m de referencia [min] | 12.1 [10.1; 13.9] | -12.1 | 13.2 |
| resorte de comidas: σ_ln τ | 11.2 [7.8; 14.1] | +11.2 | 6.1 |
| resorte de comidas: σ_f | 7.0 [4.8; 9.6] | -5.6 | 7.2 |
| ajustar p1 | 6.4 [2.1; 11.5] | -6.4 | 3.3 |
| días por ventana | 1.3 [0.8; 2.9] | -0.0 | 1.6 |
| f de referencia | 1.2 [0.6; 3.1] | -1.2 | 0.8 |
| resorte sobre p3: σ (ln) | 0.4 [0.1; 0.7] | +0.4 | 0.4 |
| arranques del optimizador | 0.3 [0.1; 0.5] | +0.1 | 0.5 |

### pronóstico a 120 min [mg/dL]

| Factor | μ* [IC 95 %] | μ | σ |
|---|---|---|---|
| ajustar p1 | 4.5 [2.3; 6.6] | +4.5 | 1.8 |
| resorte de comidas: σ_ln τ | 4.0 [2.0; 6.1] | +4.0 | 2.4 |
| τ_m de referencia [min] | 3.3 [1.7; 5.0] | -3.3 | 2.1 |
| resorte de comidas: σ_f | 1.8 [1.0; 3.0] | +1.0 | 2.0 |
| retardo del sensor en el ajuste | 1.5 [1.1; 2.3] | -1.1 | 1.5 |
| días por ventana | 1.3 [0.5; 2.7] | -1.3 | 1.2 |
| f de referencia | 0.6 [0.2; 1.2] | +0.4 | 0.9 |
| arranques del optimizador | 0.2 [0.1; 0.4] | +0.1 | 0.4 |
| resorte sobre p3: σ (ln) | 0.1 [0.0; 0.2] | +0.0 | 0.1 |

### pronóstico a 240 min [mg/dL]

| Factor | μ* [IC 95 %] | μ | σ |
|---|---|---|---|
| resorte de comidas: σ_ln τ | 3.9 [2.4; 5.9] | +3.9 | 2.4 |
| ajustar p1 | 3.9 [2.0; 6.3] | +3.9 | 1.6 |
| τ_m de referencia [min] | 3.2 [1.8; 4.9] | -3.2 | 2.5 |
| resorte de comidas: σ_f | 2.1 [1.4; 3.9] | +1.3 | 2.2 |
| días por ventana | 1.4 [0.7; 3.0] | -1.4 | 1.4 |
| retardo del sensor en el ajuste | 1.3 [0.9; 2.5] | -1.1 | 1.4 |
| f de referencia | 0.6 [0.2; 1.1] | +0.4 | 0.9 |
| arranques del optimizador | 0.3 [0.2; 0.4] | +0.2 | 0.5 |
| resorte sobre p3: σ (ln) | 0.1 [0.0; 0.2] | +0.0 | 0.1 |

![Morris](figuras/sensibilidad_gemelo_morris.png)
