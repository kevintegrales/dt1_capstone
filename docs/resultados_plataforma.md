# Resultados con datos de la plataforma

> Generado por `scripts/platform_validation.py` el 2026-10-25 (7 min). No editar a mano. Solo resultados agregados: ningún dato crudo del paciente está en el repositorio.

**Paciente:** `HUPA-0027` (único autorizado para IA en la plataforma a la fecha). **Datos:** Hidalgo, J. I., Alvarado, J., Botella, M., Aramendi, A., Velasco, J. M., & Garnica, O. (2024). HUPA-UCM Diabetes Dataset (V1). Mendeley Data. https://doi.org/10.17632/3hbcscwz44.1 Licencia CC BY 4.0.

## 1. Datos y días válidos

- Días con datos: 788; **válidos con el criterio adaptado al sensor: 528** (la plataforma marca 0 porque mide cobertura sobre celdas de 5 min).
- Intervalo del sensor inferido: **15 min**.
- Motivos de días no válidos (un día puede tener varios): comidas con gramos: 216; bolos: 113; hueco: 87; cobertura: 58.
- Ventana analizada: **90 días seguidos con 81 válidos** (la de más días válidos; la más reciente si empatan).
- Basal: 79 de 90 días con la basal anotada ese día; el resto usa la estimación de los días previos (dosis diaria mediana 19 U).
- Ejercicio: 0 sesiones (la plataforma no trae actividades de este paciente).
- Peso: no disponible; se usa 70 kg (supuesto).
- Métricas de los datos en la ventana (días válidos): TIR 87 %, TBR<70 3.7 %, TAR>180 10 %, CV 30 %.

## 2. Ajuste de cada día

Mediana (rango intercuartil; n días) del RMSD y MARD sobre las lecturas medidas.

| Configuración | RMSD [mg/dL] | MARD [%] |
|---|---|---|
| Como el artículo (sin retardo del sensor) | 13.8 (p25–p75: 10.9–19.3; n = 81) | 9.9 (p25–p75: 7.0–12.6; n = 81) |
| Con el sensor (retardo de 10 min) | 14.1 (p25–p75: 10.3–19.2; n = 81) | 9.6 (p25–p75: 6.9–12.6; n = 81) |

- Comidas sospechosas (f > 2 o en la cota): 124 de 310 (40 %).
- Residuos del ajuste (insumo para calibrar el ruido del sensor, D8): desviación estándar 16.7 mg/dL; autocorrelación entre lecturas seguidas (mediana por día) 0.87.

## 3. Predecir el día siguiente

| Modo | RMSD [mg/dL] | MARD [%] | Pares de días |
|---|---|---|---|
| Modo artículo (reajusta Gb y comidas del día predicho) | 20.0 (p25–p75: 13.6–26.4; n = 74) | 13.5 (p25–p75: 8.8–16.8; n = 74) | 74 |
| Modo predicción, ajuste con 1 día | 51.1 (p25–p75: 37.7–65.8; n = 74) | 33.0 (p25–p75: 25.6–43.7; n = 74) | 74 |
| Modo predicción, ventana de 3 días + resorte (recomendado) | 52.8 (p25–p75: 44.3–65.0; n = 74) | 35.1 (p25–p75: 29.0–43.8; n = 74) | 74 |

Fracción de días bajo la meta RMSD < 25 mg/dL: modo artículo 69 %; predicción (3 días) 0 %.

## 4. Pronóstico desde la lectura actual

RMSD [mg/dL] juntando todos los días predichos; orígenes cada 30 min.

| Horizonte [min] | modelo (ventana 3 días) | modelo (1 día) | modelo + filtro de Kalman del MPC | persistencia |
|---|---|---|---|---|
| 30 | 20.2 | 22.9 | 19.8 | 16.3 |
| 60 | 33.2 | 35.4 | 30.7 | 26.8 |
| 120 | 46.7 | 46.9 | 43.6 | 39.3 |
| 240 | 56.5 | 55.1 | 54.4 | 47.8 |

La columna «modelo + filtro de Kalman del MPC» parte del estado que estima el filtro de Kalman del MPC (`mpc/estimation.py`), con los mismos parámetros y entradas que «modelo (ventana 3 días)». Su ruido de proceso, el ruido del sensor y el decaimiento de la perturbación se eligieron con la **primera mitad** de los días; en la **segunda mitad** (no usada para elegirlos):

| Horizonte [min] | modelo + filtro de Kalman del MPC | persistencia |
|---|---|---|
| 30 | 18.4 | 15.2 |
| 60 | 28.3 | 25.2 |
| 120 | 40.1 | 37.6 |
| 240 | 49.0 | 47.8 |

## 5. Estabilidad de los parámetros

- p3 con ajuste de 1 día: mediana 6.10e-06; cambio típico de un día al siguiente 116 %.
- p3 con ventana de 3 días + resorte: mediana 5.09e-06; cambio típico de un día al siguiente 27 %.
- p1 (1 día): mediana 1.88e-03; 41 % de los días ≈ 0.
- Gb (1 día): mediana 119 mg/dL (p25–p75: 95–148).

## 6. Por tipo de sesión (modo predicción, ventana de 3 días)

| Estrato | Ventanas | Lecturas | RMSD [mg/dL] | ¿Regla de respaldo? |
|---|---|---|---|---|
| sin ejercicio | 74 | 7922 | 60.9 | sí |
| aeróbico < 80 % VO2máx | 0 | 0 | — | — |
| aeróbico ≥ 80 % VO2máx | 0 | 0 | — | — |
| intervalos | 0 | 0 | — | — |
| fuerza | 0 | 0 | — | — |
