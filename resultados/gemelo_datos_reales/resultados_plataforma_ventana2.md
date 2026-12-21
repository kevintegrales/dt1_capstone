# Resultados con datos de la plataforma (ventana 2)

> Generado por `scripts/gemelo/platform_validation.py --ventana 2` el 2026-10-25 (26 min). No editar a mano. Solo resultados agregados: ningún dato crudo del paciente está en el repositorio.

**Paciente:** `HUPA-0027` (único autorizado para IA en la plataforma a la fecha). **Datos:** Hidalgo, J. I., Alvarado, J., Botella, M., Aramendi, A., Velasco, J. M., & Garnica, O. (2024). HUPA-UCM Diabetes Dataset (V1). Mendeley Data. https://doi.org/10.17632/3hbcscwz44.1 Licencia CC BY 4.0.

## 1. Datos y días válidos

- Días con datos: 788; **válidos con el criterio adaptado al sensor: 528** (la plataforma marca 0 porque mide cobertura sobre celdas de 5 min).
- Intervalo del sensor inferido: **15 min**.
- Motivos de días no válidos (un día puede tener varios): comidas con gramos: 216; bolos: 113; hueco: 87; cobertura: 58.
- Ventana analizada (la número 2 sin cruzarse con las anteriores; la más reciente si empatan): **90 días seguidos, del 2020-08-14 al 2020-11-11, con 79 válidos**.
- Comidas registradas en la ventana: 346; sin gramos: **0** (no hay comidas sin gramos que imputar).
- Bolos de 4 U o más en los días válidos, según dónde quedó anotada la comida, y cambio medio de la glucosa 60 min después del bolo: con comida a ±15 min: 113 (glucosa a los 60 min: +19 mg/dL); comida anotada 15–180 min después: 75 (glucosa a los 60 min: -21 mg/dL); comida anotada 15–180 min antes: 4 (glucosa a los 60 min: -9 mg/dL); sin comida cerca: 14 (glucosa a los 60 min: -22 mg/dL). Si la glucosa baja cuando la comida se anotó después, el prebolo es real y los tiempos de bolos y comidas son coherentes (no están corridos).
- Basal: 68 de 90 días con la basal anotada ese día; el resto usa la estimación de los días previos (dosis diaria mediana 19 U).
- Ejercicio: 0 sesiones (la plataforma no trae actividades de este paciente).
- Peso: no disponible; se usa 70 kg (supuesto).
- Métricas de los datos en la ventana (días válidos): TIR 80 %, TBR<70 6.4 %, TAR>180 13 %, CV 34 %, desviación estándar 45 mg/dL.

## 2. Ajuste de cada día

Mediana (rango intercuartil; n días) del RMSD y MARD sobre las lecturas medidas. Cada comida con su f y su tau_m, y cada día con su Gb (describe el día, no lo predice).

| Configuración | RMSD [mg/dL] | MARD [%] |
|---|---|---|
| Como el artículo (sin retardo del sensor) | 17.8 (p25–p75: 13.7–22.9; n = 79) | 12.1 (p25–p75: 8.9–15.8; n = 79) |
| Con el sensor (retardo de 10 min) | 17.3 (p25–p75: 13.7–22.3; n = 79) | 11.0 (p25–p75: 9.0–15.4; n = 79) |

- Comidas sospechosas (f > 2 o en la cota): 122 de 325 (38 %).
- Residuos del ajuste (insumo para calibrar el ruido del sensor, D8): desviación estándar 21.0 mg/dL; autocorrelación entre lecturas seguidas (mediana por día) 0.88.

## 3. Predecir el día siguiente

Día d+1 completo sin mirar su CGM; sí se conocen sus comidas (hora y gramos), bolos y basal. Las dos primeras filas no usan el modelo y sirven de referencia.

| Predictor | RMSD [mg/dL] | MARD [%] | Pares de días |
|---|---|---|---|
| Referencia: línea plana en la media de los 7 días previos | 42.0 (p25–p75: 35.4–52.2; n = 71) | — | 71 |
| Referencia: regresión lineal sobre los registros (14 días previos) | 42.2 (p25–p75: 35.8–51.2; n = 71) | — | 71 |
| Modo artículo (reajusta Gb y comidas del día predicho; no es una predicción) | 24.0 (p25–p75: 17.6–40.0; n = 71) | 16.6 (p25–p75: 11.7–22.3; n = 71) | 71 |
| Modo predicción, ajuste con 1 día | 65.0 (p25–p75: 50.7–82.3; n = 71) | 39.5 (p25–p75: 30.5–49.7; n = 71) | 71 |
| Modo predicción, ventana de 3 días + resorte (recomendado hasta D11) | 63.6 (p25–p75: 50.3–89.2; n = 71) | 44.3 (p25–p75: 32.6–56.6; n = 71) | 71 |
| **Modo predicción D11: ventana de 14 días, comidas y Gb comunes (recomendado)** | **44.3 (p25–p75: 35.0–53.6; n = 71)** | 29.5 (p25–p75: 24.7–37.5; n = 71) | 71 |

Fracción de días bajo la meta RMSD < 25 mg/dL: modo artículo 55 %; predicción con 3 días 0 %; predicción D11 3 %; línea plana 4 %.

## 4. Pronóstico desde la lectura actual

RMSD [mg/dL] juntando todos los días predichos; orígenes cada 30 min. Las dos últimas columnas no usan el modelo.

| Horizonte [min] | modelo D11 (nivel + tendencia) | modelo D11 + filtro de Kalman del MPC | modelo D11 (solo nivel) | modelo anterior (3 días, solo nivel) | persistencia | tendencia de las lecturas |
|---|---|---|---|---|---|---|
| 30 | 17.8 | 16.7 | 19.8 | 24.8 | 19.3 | 17.4 |
| 60 | 29.4 | 28.5 | 30.8 | 40.2 | 31.2 | 30.4 |
| 120 | 39.9 | 39.5 | 40.6 | 56.5 | 44.8 | 44.8 |
| 240 | 45.5 | 45.5 | 45.6 | 71.4 | 57.4 | 58.2 |

«modelo D11 + filtro de Kalman del MPC» parte del estado que estima el filtro de Kalman del MPC (`mpc/estimation.py`: nivel, tendencia por la perturbación d y sensibilidad), con los mismos parámetros y entradas que el modelo D11 y la configuración para lecturas cada 15 min (`mpc.config.PLATFORM_15MIN`: R = 4², ruido de d de 0.8 mg/kg/min por √min y d que se apaga en 15 min).

## 5. Parámetros

- p3 con ajuste de 1 día: mediana 7.29e-06; cambio típico de un día al siguiente 166 %.
- p3 con ventana de 3 días + resorte: mediana 6.25e-06; cambio típico 27 %.
- p3 con D11 (14 días, comunes): mediana 1.00e-06; cambio típico 0 %; **en la cota inferior (1e-06) en 62 % de las ventanas**. Un p3 tan bajo sirve para pronosticar, pero no para dosificar (ver documento explicativo, Hallazgo 4).
- p1 (1 día): mediana 5.49e-13; 56 % de los días ≈ 0. Con D11: mediana 1.22e-02; 3 % ≈ 0.
- Gb (1 día): mediana 129 mg/dL (p25–p75: 73–170). Con D11: 130 (122–141).
- Comidas con D11 (comunes): f mediana 0.16 (0.10–0.34); tau_m mediana 150 min (89 % de las ventanas en la cota de 150).

## 6. Por tipo de sesión (modo predicción D11)

| Estrato | Ventanas | Lecturas | RMSD [mg/dL] | ¿Regla de respaldo? |
|---|---|---|---|---|
| sin ejercicio | 71 | 7778 | 47.1 | sí |
| aeróbico < 80 % VO2máx | 0 | 0 | — | — |
| aeróbico ≥ 80 % VO2máx | 0 | 0 | — | — |
| intervalos | 0 | 0 | — | — |
| fuerza | 0 | 0 | — | — |
