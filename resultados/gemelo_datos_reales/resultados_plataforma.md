# Resultados con datos de la plataforma

> Generado por `scripts/gemelo/platform_validation.py` el 2026-10-25 (26 min). No editar a mano. Solo resultados agregados: ningún dato crudo del paciente está en el repositorio.

**Paciente:** `HUPA-0027` (único autorizado para IA en la plataforma a la fecha). **Datos:** Hidalgo, J. I., Alvarado, J., Botella, M., Aramendi, A., Velasco, J. M., & Garnica, O. (2024). HUPA-UCM Diabetes Dataset (V1). Mendeley Data. https://doi.org/10.17632/3hbcscwz44.1 Licencia CC BY 4.0.

## 1. Datos y días válidos

- Días con datos: 788; **válidos con el criterio adaptado al sensor: 528** (la plataforma marca 0 porque mide cobertura sobre celdas de 5 min).
- Intervalo del sensor inferido: **15 min**.
- Motivos de días no válidos (un día puede tener varios): comidas con gramos: 216; bolos: 113; hueco: 87; cobertura: 58.
- Ventana analizada (la de más días válidos; la más reciente si empatan): **90 días seguidos, del 2020-03-07 al 2020-06-04, con 81 válidos**.
- Comidas registradas en la ventana: 329; sin gramos: **0** (no hay comidas sin gramos que imputar).
- Bolos de 4 U o más en los días válidos, según dónde quedó anotada la comida, y cambio medio de la glucosa 60 min después del bolo: con comida a ±15 min: 119 (glucosa a los 60 min: +14 mg/dL); comida anotada 15–180 min después: 79 (glucosa a los 60 min: -25 mg/dL); comida anotada 15–180 min antes: 12 (glucosa a los 60 min: +12 mg/dL); sin comida cerca: 11 (glucosa a los 60 min: -25 mg/dL). Si la glucosa baja cuando la comida se anotó después, el prebolo es real y los tiempos de bolos y comidas son coherentes (no están corridos).
- Basal: 79 de 90 días con la basal anotada ese día; el resto usa la estimación de los días previos (dosis diaria mediana 19 U).
- Ejercicio: 0 sesiones (la plataforma no trae actividades de este paciente).
- Peso: no disponible; se usa 70 kg (supuesto).
- Métricas de los datos en la ventana (días válidos): TIR 87 %, TBR<70 3.7 %, TAR>180 10 %, CV 30 %, desviación estándar 39 mg/dL.

## 2. Ajuste de cada día

Mediana (rango intercuartil; n días) del RMSD y MARD sobre las lecturas medidas. Cada comida con su f y su tau_m, y cada día con su Gb (describe el día, no lo predice).

| Configuración | RMSD [mg/dL] | MARD [%] |
|---|---|---|
| Como el artículo (sin retardo del sensor) | 13.8 (p25–p75: 10.9–19.3; n = 81) | 9.9 (p25–p75: 7.0–12.6; n = 81) |
| Con el sensor (retardo de 10 min) | 14.1 (p25–p75: 10.3–19.2; n = 81) | 9.6 (p25–p75: 6.9–12.6; n = 81) |

- Comidas sospechosas (f > 2 o en la cota): 124 de 310 (40 %).
- Residuos del ajuste (insumo para calibrar el ruido del sensor, D8): desviación estándar 16.7 mg/dL; autocorrelación entre lecturas seguidas (mediana por día) 0.87.

## 3. Predecir el día siguiente

Día d+1 completo sin mirar su CGM; sí se conocen sus comidas (hora y gramos), bolos y basal. Las dos primeras filas no usan el modelo y sirven de referencia.

| Predictor | RMSD [mg/dL] | MARD [%] | Pares de días |
|---|---|---|---|
| Referencia: línea plana en la media de los 7 días previos | 36.0 (p25–p75: 31.6–42.9; n = 74) | — | 74 |
| Referencia: regresión lineal sobre los registros (14 días previos) | 34.3 (p25–p75: 29.1–45.0; n = 74) | — | 74 |
| Modo artículo (reajusta Gb y comidas del día predicho; no es una predicción) | 20.0 (p25–p75: 13.6–26.4; n = 74) | 13.5 (p25–p75: 8.8–16.8; n = 74) | 74 |
| Modo predicción, ajuste con 1 día | 51.1 (p25–p75: 37.7–65.8; n = 74) | 33.0 (p25–p75: 25.6–43.7; n = 74) | 74 |
| Modo predicción, ventana de 3 días + resorte (recomendado hasta D11) | 52.8 (p25–p75: 44.3–65.0; n = 74) | 35.1 (p25–p75: 29.0–43.8; n = 74) | 74 |
| **Modo predicción D11: ventana de 14 días, comidas y Gb comunes (recomendado)** | **35.4 (p25–p75: 29.6–44.2; n = 74)** | 24.7 (p25–p75: 19.9–31.0; n = 74) | 74 |

Fracción de días bajo la meta RMSD < 25 mg/dL: modo artículo 69 %; predicción con 3 días 0 %; predicción D11 8 %; línea plana 7 %.

## 4. Pronóstico desde la lectura actual

RMSD [mg/dL] juntando todos los días predichos; orígenes cada 30 min. Las dos últimas columnas no usan el modelo.

| Horizonte [min] | modelo D11 (nivel + tendencia) | modelo D11 + filtro de Kalman del MPC | modelo D11 (solo nivel) | modelo anterior (3 días, solo nivel) | persistencia | tendencia de las lecturas |
|---|---|---|---|---|---|---|
| 30 | 15.4 | 14.3 | 17.2 | 20.2 | 16.3 | 14.4 |
| 60 | 25.2 | 24.4 | 26.5 | 33.2 | 26.8 | 25.7 |
| 120 | 33.9 | 33.7 | 34.3 | 46.7 | 39.3 | 39.3 |
| 240 | 37.3 | 37.3 | 37.4 | 56.5 | 47.8 | 48.6 |

«modelo D11 + filtro de Kalman del MPC» parte del estado que estima el filtro de Kalman del MPC (`mpc/estimation.py`: nivel, tendencia por la perturbación d y sensibilidad), con los mismos parámetros y entradas que el modelo D11 y la configuración para lecturas cada 15 min (`mpc.config.PLATFORM_15MIN`: R = 4², ruido de d de 0.8 mg/kg/min por √min y d que se apaga en 15 min).

Su ruido de proceso, el ruido del sensor y el decaimiento de d se eligieron con la **primera mitad** de esta ventana; en la **segunda mitad** (no usada para elegirlos):

| Horizonte [min] | modelo D11 (nivel + tendencia) | modelo D11 + filtro de Kalman del MPC | persistencia |
|---|---|---|---|
| 30 | 14.7 | 13.4 | 15.2 |
| 60 | 24.1 | 22.9 | 25.2 |
| 120 | 32.9 | 32.6 | 37.6 |
| 240 | 37.4 | 37.4 | 47.8 |

## 5. Parámetros

- p3 con ajuste de 1 día: mediana 6.10e-06; cambio típico de un día al siguiente 116 %.
- p3 con ventana de 3 días + resorte: mediana 5.09e-06; cambio típico 27 %.
- p3 con D11 (14 días, comunes): mediana 1.69e-06; cambio típico 4 %; **en la cota inferior (1e-06) en 39 % de las ventanas**. Un p3 tan bajo sirve para pronosticar, pero no para dosificar (ver documento explicativo, Hallazgo 4).
- p1 (1 día): mediana 1.88e-03; 41 % de los días ≈ 0. Con D11: mediana 1.54e-02; 1 % ≈ 0.
- Gb (1 día): mediana 119 mg/dL (p25–p75: 95–148). Con D11: 126 (121–132).
- Comidas con D11 (comunes): f mediana 0.27 (0.20–0.49); tau_m mediana 150 min (85 % de las ventanas en la cota de 150).

## 6. Por tipo de sesión (modo predicción D11)

| Estrato | Ventanas | Lecturas | RMSD [mg/dL] | ¿Regla de respaldo? |
|---|---|---|---|---|
| sin ejercicio | 74 | 7922 | 39.3 | sí |
| aeróbico < 80 % VO2máx | 0 | 0 | — | — |
| aeróbico ≥ 80 % VO2máx | 0 | 0 | — | — |
| intervalos | 0 | 0 | — | — |
| fuerza | 0 | 0 | — | — |
