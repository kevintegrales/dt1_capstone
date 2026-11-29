# Documentación del proyecto

**¿Por dónde empezar?** La [guía de lectura](guia_de_lectura.md) ([PDF](guia_de_lectura.pdf)) ordena los documentos, el código y las pruebas en un recorrido.

## Simulador

- [`simulador_explicado.md`](simulador_explicado.md) ([PDF](simulador_explicado.pdf)): **qué se implementó y cómo funciona**, fase por fase, con figuras (en `figuras/`). Los PDF se regeneran con `bash scripts/build_pdf.sh`.
- [`resultados_validacion.md`](resultados_validacion.md): resultados numéricos (generado por `scripts/validation_report.py`).
- [`resultados_plataforma.md`](resultados_plataforma.md): validación con datos reales de la plataforma, HUPA-0027 (generado por `scripts/platform_validation.py`; solo agregados).
- [`resultados_plataforma_ventana2.md`](resultados_plataforma_ventana2.md): lo mismo en una segunda ventana de 90 días que no se usó para decidir (prueba independiente; `scripts/platform_validation.py --ventana 2`).
- [`next_steps_prediction.pdf`](next_steps_prediction.pdf): plan de trabajo (en inglés) que llevó a la decisión D11; los resultados están en el Hallazgo 4 del documento explicativo.
- [`plan_implementacion_simulador.md`](plan_implementacion_simulador.md): plan de implementación del simulador de Deichmann (modelo *vanilla* y luego las modificaciones del Informe de Avance), con las correcciones a la guía hecha con IA, lo que necesitarán el MPC y el RL, y las decisiones tomadas.

## MPC

- [`mpc_explicado.md`](mpc_explicado.md) ([PDF](mpc_explicado.pdf)): **cómo decide el MPC**, cómo se validó y qué resultó.
- [`resultados_mpc.md`](resultados_mpc.md): MPC contra la calculadora en lazo cerrado (generado por `scripts/mpc_evaluation.py`).
- [`resultados_mpc_practica.md`](resultados_mpc_practica.md): validación «como en la práctica»: personas fijas con historial, gemelo ajustado solo con ese historial y calculadoras de uso común (generado por `scripts/mpc_validacion_practica.py`).
- [`resultados_mpc_practica_uva.md`](resultados_mpc_practica_uva.md): lo mismo con personas de otro modelo, UVA/Padova (`--uva`).
- [`informe_experimentos_mpc.md`](informe_experimentos_mpc.md) ([PDF](informe_experimentos_mpc.pdf)): resumen de los experimentos M29–M30 (oráculo, stock, rescates).
- [`informe_sensibilidad_gemelo.md`](informe_sensibilidad_gemelo.md) ([PDF](informe_sensibilidad_gemelo.pdf)): sensibilidad de los hiperparámetros de la personalización del gemelo (metodología y resultados).
- [`informe_oraculo_expansion.pdf`](informe_oraculo_expansion.pdf) (fuente: [`.tex`](informe_oraculo_expansion.tex); tablas: [`resultados_oraculo_expansion.md`](resultados_oraculo_expansion.md)): el oráculo repetido con el MPC actual y como fronteras TIR–hipoglicemia.
- [`oraculo_resumen.pdf`](oraculo_resumen.pdf) (fuente: [`.tex`](oraculo_resumen.tex)): resumen breve del experimento del oráculo, su formulación y sus resultados principales.
- [`informe_mpc_final.md`](informe_mpc_final.md) ([PDF](informe_mpc_final.pdf)): el MPC hoy, resultados unificados (M33); tablas en [`resultados_mpc_final.md`](resultados_mpc_final.md).
- [`informe_uva_gemelo.md`](informe_uva_gemelo.md) ([PDF](informe_uva_gemelo.pdf)): el gemelo y el MPC frente a personas UVA/Padova (M31); tablas completas en [`resultados_uva_gemelo.md`](resultados_uva_gemelo.md).
- [`resultados_experimentos_mpc.md`](resultados_experimentos_mpc.md): gemelo oráculo, stock de inyecciones e ingestas, y búsqueda de variantes del MPC (generado por `scripts/mpc_experiments.py`).
- [`pronostico_P001_octubre2026.md`](pronostico_P001_octubre2026.md): pronóstico a 30–240 min de P001 (8 al 10 de octubre de 2026) con el filtro de Kalman ajustado al paciente (`mpc/tuning.py`), para las configuraciones A, C3, P7 y D11. Incluye figuras con las lecturas del CGM de P001.
- [`plan_mpc.md`](plan_mpc.md): plan del MPC desde la Propuesta y el Informe, con sus decisiones.
- [`plan_mejoras_mpc.md`](plan_mejoras_mpc.md) ([PDF](plan_mejoras_mpc.pdf)): mejoras propuestas para ganarle a las calculadoras con una carga parecida (inyecciones y carbohidratos), cada una con su experimento y una estimación del resultado.


## RL (aprendizaje reforzado)

- [`resumen_rl.md`](resumen_rl.md): **resumen corto**: metodología, flujo, tiempo y resultados.
- [`resultados_rl.md`](resultados_rl.md): informe completo del RL frente al MPC (cohorte del MPC, 60 pacientes nuevos en Deichmann original y modificado, UVA/Padova) y qué atributos fisiológicos explican dónde gana o pierde.
- [`rl_explicado.md`](rl_explicado.md): cómo está hecho (semi-MDP por eventos, acción residual, escudo como máscara, PPO-Lagrangiano) y cómo reproducirlo.
## `referencias/` — literatura base

| Archivo | Qué es |
|---|---|
| `Deichmann2023_PLOSCompBiol.pdf` | Artículo original: Deichmann et al. (2023), *New model of glucose-insulin regulation characterizes effects of physical activity…*, PLoS Comput Biol 19(2): e1010289. Licencia CC BY 4.0. Código oficial: <https://gitlab.com/csb.ethz/t1d-exercise-model>. |
| `Deichmann2023_anotado.pdf` | El mismo artículo con notas al margen del equipo (conceptos matemáticos, código y dónde entra la propuesta RL + MPC). |

## `proyecto/` — documentos del equipo

| Archivo | Qué es |
|---|---|
| `Propuesta_modelamiento_RL_MPC.pdf` | Propuesta de modelamiento (4 oct 2026): asesor de bolos con RL y MPC sobre el simulador de Deichmann, con la lista completa de modificaciones posibles y sus prioridades. |
| `Informe_Avance_Oficial.pdf` | Informe de Avance oficial (16 oct 2026). Define **las modificaciones elegidas para la primera iteración** del simulador (Sección 5.2 y Anexo A). |
| `Guia_implementacion_simulador_IA.pdf` | Guía de implementación generada con IA (13 oct 2026). Se revisa y corrige en el plan de implementación. |
