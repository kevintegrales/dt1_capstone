# Sensibilidad de la personalización del gemelo (grupo A)

Generado por `scripts/sensibilidad_gemelo.py`. Resultados **simulados**: 12 personas del modelo de Deichmann con los efectos ocultos del mundo de prueba (glucagón, sensibilidad que cambia en el día y de un día a otro, absorción acelerada por el ejercicio, colaciones sin anunciar y sensor ruidoso), con su terapia titulada y 28 días de historial. El gemelo se ajusta con los días 1–21 y se prueba en los días 22–28. Las personas se sortearon con semillas propias, distintas de las de evaluación.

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
| error de la caída por 1 U | 6 % | 5 % | 11 % |
| error de p3 | 9 % | 8 % | 21 % |
| pronóstico a 60 min | 56.0 | 57.1 | 90.9 |
| pronóstico a 120 min | 65.6 | 61.5 | 114.2 |
| pronóstico a 240 min | 64.6 | 57.2 | 114.0 |
| error del ajuste | 14.7 | 13.7 | 16.9 |

Sesgo de p3 (media de ln(ajustado/verdadero)): -8 %.
