# Recorte de los capítulos 5 (Modelamiento) y 6 (Resultados) a 10 páginas

Instrucciones para la IA que haga el recorte. Contexto general en `CONTEXTO_CHAT.md`.

## Punto de partida y meta

- Versión actual: `docs/informe_final/salida/Informe_Final_UCChristus_v1.docx` (cap. 5 ≈ 9 págs., cap. 6 ≈ 12,5 págs., Anexos A y B ≈ 3 págs.). Fuentes editables: `docs/informe_final/fuente/sec5.md`, `sec6.md`, `anexos.md`; se reinsertan en el Word con `merge.py` (ver `CONTEXTO_CHAT.md`, sección 9).
- **Meta: caps. 5 + 6 ≤ 10 páginas en total.** Reparto sugerido: **cap. 5 ≈ 4,5 págs. y cap. 6 ≈ 5,5 págs.** Los anexos no cuentan para el límite, salvo que Kevin diga otra cosa: confirmar con él. Lo que se saque del cuerpo, si es útil, va al anexo, no se pierde.
- Criterio general: quedarse con lo que la rúbrica exige y con lo necesario para **entender cómo funciona el modelo**. Sacar la historia del desarrollo, las cifras secundarias y los experimentos exploratorios.

## Lo que la rúbrica exige (no se puede sacar)

- **Modelamiento (20 %):** modelos desarrollados y su justificación; **BPMN**; **mecanismos de validación y evaluación usados**; **herramientas y software**; que el lector entienda cómo se construyó y evaluó.
- **Resultados (20 %):** resultados y pruebas de concepto; **interpretación crítica** (fortalezas, limitaciones, mejoras); **coherencia con los objetivos** (decir explícitamente si se cumplió el objetivo específico).

## Capítulo 5: Modelamiento (≈ 4,5 págs.)

| Sección actual | Decisión | Qué dejar |
|:--|:--|:--|
| Intro 5 | **Mantener, condensar** | Qué recomienda el asesor, ante qué eventos, prioridad (hipo primero, luego TIR), supuestos y la frase «todo el control es simulado». La fórmula de la calculadora de bolo en **una línea** (es la línea base de toda la comparación). |
| 5.1 Enfoque y BPMN | **Mantener** | Figura 5.1 (BPMN), los 5 pasos y por qué se eligió el MPC. **Eliminar** la analogía del ajedrez y la Figura 5.2 (o pasarla a anexo). |
| 5.2 Gemelo de Deichmann | **Mantener, condensar** | Qué es el modelo, por qué se eligió, que se verificó contra el código de los autores. La **Tabla 5.1** puede reducirse a una lista de 1 línea por modificación, o moverse al Anexo A dejando una frase. |
| 5.3 Personalización y Kalman | **Condensar fuerte** | Qué parámetros se ajustan ($p_1$, $p_3$, $G_b$, absorción), con cuántos días, y la idea de los **dos juegos de parámetros** (uno pronostica, otro dosifica) en 2–3 líneas. Kalman: **un párrafo** con qué estima ($d$ y $s$) y para qué. **Mover al anexo:** la analogía del auto, la fórmula de $K$ y el detalle de «qué se actualiza y cada cuánto». |
| 5.4 MPC | **Mantener (núcleo)** | Ciclo de decisión (enumerar → escudo → simular escenarios con política base → elegir), **la formulación (problema de optimización con la restricción de hipoglicemia)**, certificación 20/200 y la idea de que la hipo es restricción y no peso. Salvaguardas (anclaje y **tope de dosis**) en un párrafo corto: son clave para interpretar los resultados. Reglas de la noche: 1–2 líneas. |
| 5.5 Evolución del MPC | **Reducir mucho** | Un párrafo que nombre las versiones (propuesta → v1 → v2 → v3 → entregado) y los 3 cambios importantes: restricción de tiempo en vez de probabilidad (M26), presupuestos de carga (M30–M33), anclaje y tope (S0). **Eliminar Tabla 5.2**, o pasarla a anexo. La **Tabla 5.3** (versiones) puede quedar si es corta, porque los resultados citan v2/v3. |
| 5.6 RL | **Reducir a ~1 párrafo** | Qué es (residuo sobre la calculadora, mismo escudo como máscara, PPO-Lagrangiano). El detalle ya está en el Anexo B. |
| 5.7 Validación y evaluación | **Mantener, condensar** | Validación del gemelo con datos reales (1 frase); mundo de diseño vs. **simuladores de prueba** (Tabla 5.4, se puede achicar); población amplia (2–3 líneas); separación validación/prueba (1–2 líneas); comparación justa y **calculadora realista**; métricas (1 párrafo); **Tabla 5.5 de metas** (necesaria, porque los resultados se juzgan con ella). **Eliminar:** la Figura 5.3 (mundo de diseño) y los detalles de sobremuestreo y reponderación. |
| 5.8 Herramientas y software | **Mantener, condensar** | Lo pide la rúbrica: un párrafo corto (Python, NumPy/Numba/SciPy, simglucose y py-mgipsim, Gymnasium/SB3/PyTorch, nube con Modal). |

## Capítulo 6: Resultados (≈ 5,5 págs.)

| Sección actual | Decisión | Qué dejar |
|:--|:--|:--|
| 6.1 Fases 3–6 | **Reducir** | La Tabla 6.1 **o** la Figura 6.1, no ambas. Un párrafo: era alentador, pero con pocos pacientes y días, y eso motivó la prueba final. |
| 6.2 Ejercicio | **Mantener, condensar** | Es una motivación de la contraparte. Conclusión: anunciar hora y tipo antes del bolo de la comida previa; con anuncio 2,4 % bajo 70 vs 11,3 % sin anuncio. Figura 6.2 opcional. **Eliminar** las cifras de T4 (o 1 línea). |
| 6.3 Prueba final | **Mantener (núcleo)** | **Tabla 6.2** y **Figura 6.3**; veredicto por simulador (UVA/Padova cumple la seguridad; mGIPsim no) en forma breve; «lo que agrega el MPC es seguridad, no rango»; la noche en 3–4 líneas (no cumple C4, despertares mayormente preventivos). **Eliminar o mover:** decisiones certificadas, Figura 6.4 (noches), Figura 6.5 (calidad del gemelo; dejar 2 líneas con la conclusión), Figura 6.6 (subgrupos; dejar 1 línea: la pérdida se concentra en los días con ejercicio de mGIPsim) y pruebas de robustez (1 línea o eliminar). |
| 6.4 Cohorte de Deichmann | **Reducir a 1 párrafo** | Que es optimista y no cuenta para concluir; que en días con ejercicio el MPC gana en seguridad y TIR (evidencia complementaria). **Eliminar Tabla 6.3**, o dejar solo la fila de mGIPsim «aeróbico intenso −16,2». |
| 6.5 Datos reales | **Mantener, condensar** | El gemelo le gana a la persistencia (10 personas); **Tabla 6.4** (se puede reducir a 4 filas); mGIPsim no reproduce el ejercicio real. El párrafo del RMSD < 25 queda en 1–2 líneas (conecta con el criterio del avance). |
| 6.6 Complementarios | **Reducir fuerte** | **Oráculo:** dejar la Tabla 6.6, porque responde «¿modelo o controlador?» y ya estaba en el borrador del grupo; la Figura 6.8 es opcional. **Morris:** 2–3 líneas con la conclusión (ajustar $p_1$ y el retardo del sensor es lo que importa; conflicto entre pronosticar y dosificar). **Eliminar** Tabla 6.5 y Figura 6.7. **Sensibilidad del límite:** 1–2 líneas o eliminar. |
| 6.7 RL | **Reducir** | Un párrafo con la conclusión y la Tabla 6.7 reducida (solo Mejor MPC, RL v1 y RL v4, o solo las dos filas de pacientes nuevos). |
| 6.8 Discusión | **Mantener (obligatorio por rúbrica)** | **Tabla 6.8 (objetivo específico)**: es la evidencia de coherencia con los objetivos. Fortalezas, debilidades, limitaciones y mejoras **en un párrafo corto cada una**, o en viñetas. Las limitaciones pueden dejarse en 4–5 viñetas. |

## Figuras y tablas: prioridad

- **Imprescindibles:** Figura 5.1 (BPMN), Tabla 5.5 (metas), Tabla 6.2 + Figura 6.3 (prueba final), Tabla 6.8 (objetivo).
- **Recomendables:** Tabla 5.4 (mundos), Tabla 6.4 (datos reales), Tabla 6.6 (oráculo), Figura 6.2 (ejercicio), Tabla 6.7 reducida (RL).
- **Prescindibles o al anexo:** Figuras 5.2, 5.3, 6.1 (o Tabla 6.1), 6.4, 6.5, 6.6, 6.7, 6.8; Tablas 5.1, 5.2, 6.3, 6.5.

## Cuidados al recortar

- Renumerar las figuras y tablas, y revisar las referencias cruzadas («Sección 6.x», «Tabla 5.x», «Anexo A»).
- No perder las salvedades que sostienen la honestidad del resultado: todo es simulado; la cohorte de Deichmann no cuenta para concluir; mGIPsim no reproduce el ejercicio real; el tope de dosis limita el TIR.
- Mantener la redacción formal en español y el estilo del Informe de Avance.
- Pendientes fuera del recorte: alinear la sección 2 (objetivo) con el grupo y agregar Hovorka et al. (2004) a las Referencias.
