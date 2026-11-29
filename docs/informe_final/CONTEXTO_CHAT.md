# Contexto para continuar el trabajo: Modelamiento y Resultados del Informe Final

Este documento resume una conversación con una IA para que otra IA (u otra sesión) pueda continuarla sin perder contexto.

## 1. Quién y qué

- **Usuario:** Kevin Cardemil, integrante del grupo del capstone *"Asistente digital para la dosificación de insulina"* (IMT2116 – Taller de Matemáticas Aplicadas, PUC, 2° semestre 2026; contraparte UC Christus). Grupo: Amaranta Ballesteros, Kevin Cardemil, Felipe Vega, Vicente Martínez.
- **Tarea de Kevin:** escribir los capítulos **5. Modelamiento** y **6. Resultados** del **Informe Final**. Él mismo escribió Modelamiento (y los anexos A y B) en el Informe de Avance, y quiere que el informe final **se base en lo que escribió en el avance**.
- **Extensión:** el informe completo tiene ~20 páginas; a Kevin le corresponde ~40 % (**≈ 8 páginas**). **Para la primera versión, no omitir nada** (aunque se pase de 8 páginas); después Kevin dirá qué recortar, idealmente lo que no afecte el entendimiento del modelo.
- **Idioma:** español formal.

## 2. Preferencias del usuario (respetarlas)

- Respuestas concisas, pocos párrafos, sin terminología avanzada salvo conceptos matemáticos rigurosos.
- No hacer preguntas personales.
- No recomendar qué escribir en sus *apuntes* personales salvo que lo pida (el informe sí se redacta, porque lo pidió).
- Si pregunta *cómo hacer* algo (código, matemáticas) sin apuro, guiarlo pedagógicamente en vez de dar la respuesta directa.
- Matemáticas en LaTeX/markdown cuando se responde texto en el chat.

## 3. Archivos de entrada (copiados en `docs/informe_final/insumos/`)

| Archivo | Qué es |
|---|---|
| `Informe_Avance_UCChristus.docx` | Informe de Avance entregado (base para el estilo y contenido de Modelamiento). |
| `Informe_Final_UCChristus_borrador.docx` | Borrador actual del Informe Final del grupo (secciones de otros integrantes, y 6.3–6.5 ya iniciadas). |
| `Rubrica_Informe_Avance.pdf`, `Rubrica_Informe_Final.pdf` | Rúbricas. |
| `paper_entregado.pdf` | **"Paper"** de 42 páginas con todo el detalle del modelo, pruebas y mejoras. Es la fuente principal para redactar. Ojo: es una versión distinta (más reciente o no) de `docs/paper/paper.pdf` del repo; usar la entregada por Kevin. Fuente LaTeX en `docs/paper/paper.tex`. |

Para leer los .docx: `pandoc archivo.docx -t markdown --wrap=none`.

## 4. Qué pide la rúbrica del Informe Final para estas secciones

- **Modelamiento (20 %):** describir y justificar los modelos **desarrollados** (en pasado), compatibles con objetivos y datos; **diagrama BPMN** de la estrategia; **mecanismos de validación y evaluación utilizados**; **herramientas y software empleados** (esto es nuevo respecto al avance); el lector debe entender cómo se construyó y evaluó el modelo.
- **Resultados (20 %):** resultados y pruebas de concepto que muestren la factibilidad; **interpretación crítica** (fortalezas, limitaciones, mejoras); **coherencia con los objetivos**.
- **Objetivo específico del proyecto** (sección 2 del informe): evaluar por simulación en **≥ 5 pacientes**; para cada uno, **< 4 % del tiempo bajo 70 mg/dL** y **< 25 % sobre 180 mg/dL** (Standards of Care ADA 2026). Resultados debe decir explícitamente si se cumplió.

## 5. Diferencias identificadas entre avance y final

- Pasar todo de futuro ("se hará") a pasado ("se hizo"), describiendo el MPC realmente implementado y **cómo y por qué cambió** respecto a lo propuesto.
- Sección 5.4 (validación) pasa de plan a descripción de lo hecho (mundos de prueba, criterios, comparación con calculadoras).
- Agregar herramientas/software (el Anexo D del avance solo cubría captura de datos).
- Resultados es un capítulo completamente nuevo.
- **RL:** en un principio Kevin pidió omitirlo, pero luego decidió **incluirlo como trabajo hecho** (alternativa implementada, no elegida). Va en el BPMN y en el informe (subsección corta en Modelamiento y en Resultados; detalle posiblemente en anexo, como el Anexo B del avance).

### Resumen de lo que escribió Kevin en el avance (cap. 5 y anexos)

- **5 (intro):** asesor de dosificación por **eventos** (comida, ejercicio planificado, revisión cada 30 min, alarma de glucosa baja); recomienda insulina rápida, carbohidratos o nada, y cuándo. Prioridad: evitar hipoglicemia (≤ 4 % bajo 70, ≤ 1 % bajo 54), luego maximizar TIR 70–180 (Battelino 2019). Supuestos: humano en el lazo, lápiz con dosis discretas, basal fija, ejercicio planificado, parámetros de ejercicio poblacionales.
- **5.1 Enfoque:** gemelo digital + MPC; RL como extensión. BPMN de 5 pasos: (1) registro en web + CGM + Strava, (2) limpieza y exclusión de días con huecos, (3) calibrar gemelo (válido si RMSD < 25 mg/dL) y construir calculadora/MPC/RL, (4) validar en los mismos escenarios y escoger si supera a la calculadora, (5) entregar estrategia y reporte.
- **5.2 Gemelo:** modelo de Deichmann et al. (2023), 14 estados, extiende el modelo mínimo de Cobelli (1999); captura ejercicio (consumo agudo, sensibilidad hasta 48 h, glucógeno). Preferido sobre UVA/Padova (comercial) y simglucose (sin ejercicio). Ajustes: FC de Strava → escala de acelerometría (Swain & Leutholtz 1997); modelo de sensor CGM (Breton & Kovatchev 2008); basal como tasa fija; reimplementación RK4 paso 1 min vectorizado. Personalización por mínimos cuadrados de p1, p3, Gb y absorción de comidas con un día, predecir el siguiente, cada 24 h.
- **5.3 MPC:** estima el estado con filtro de Kalman *unscented*; enumera hasta 198 acciones (0–10 U, 6 porciones de carbohidratos, instante del bolo 0/15/30 min) tras un escudo de seguridad; simula N escenarios en horizonte 4–6 h; minimiza tiempo sobre 180 s.a. cota superior Clopper–Pearson 95 % de P(bajo 70) ≤ 5 %; 20 escenarios por acción y 200 para las 5 mejores (~5 000 simulaciones/comida).
- **5.4 Validación:** (1) simulador: ajustar un día y predecir el siguiente, RMSD < 25 y MARD < 10 %; (2) mundo de prueba distinto (paciente con parámetros muestreados, otro ruido, efectos ocultos como glucagón); (3) comparación con calculadora + reducciones de Riddell (2017), práctica actual, MPC y RL; métricas TIR, TBR, TAR, LBGI, HBGI, CV.
- **Anexo A:** ajustes al modelo y ciclo del MPC (escudo: no inyectar bajo ~90 o bajando, 2–3 h entre correcciones, topes de IOB e inyecciones; Kalman corrige solo glucosa y una perturbación).
- **Anexo B:** RL propuesto con tres recompensas (binaria, binaria + Kovatchev, solo Kovatchev) y verificación con el gemelo.

## 6. Lo que ya está en el borrador del Informe Final (cap. 6, escrito por el grupo)

- **6.3 Ejercicio:** pruebas de anuncio de ejercicio (todo / hora y tipo / sin anuncio); el MPC solo necesita hora de inicio y tipo; riesgos si el anuncio no se cumple; dosificación por franjas horarias. *Inconsistencia: dice "cuatro modalidades" y enumera tres.*
- **6.4 Sensibilidad (experimento oráculo O0–O3):** tabla con TIR/bajo 70/sobre 180/rescates. *Inconsistencia: afirma que la calculadora "cumple las metas", pero tiene 4,6 % bajo 70 (> 4 %); MPC-O0 tiene 28,8 % sobre 180 (> 25 %).*
- **6.5 Limitaciones:** solo título.
- Faltan 6.1 y 6.2.
- Fuera de la parte de Kevin: la portada aún dice "Informe de Avance" y la sección 4 tiene texto de relleno.

## 7. Trabajo hecho en esta sesión

- **BPMN nuevo:** `docs/informe_final_figuras/bpmn_estrategia.svg` (editable) y `.png` (3×). Basado en la Fig. 5.1 del avance, con letra más grande (≈ 8,7 pt títulos a 7" de ancho, antes ≈ 6,2 pt) y layout más compacto. Incluye tres ramas en paralelo: **Calculadora**, **MPC** y **RL (alternativa) · Política con PPO** (borde sólido, porque se implementó). Para re-renderizar: script de Playwright que carga el SVG y hace screenshot (ver historial; basta abrir el SVG en Chromium a `deviceScaleFactor: 3`).
- **Hallazgos sobre el RL del repo** (`rl/`, `docs/resumen_rl.md`, `docs/rl_explicado.md`, `docs/resultados_rl.md`, `docs/experimentos_rl/`):
  - Semi-MDP por eventos (mismos eventos que el MPC, ~55 decisiones/día); observación solo con lo registrado.
  - Acción **residual sobre la calculadora**: Δ ∈ {−3…+3} U, carbohidratos extra {0,10,15,20,30,45} g, instante del bolo {0,15,30} min (126 acciones); el escudo del MPC como máscara (MaskablePPO).
  - **PPO-Lagrangiano** (multiplicadores para metas de bajo 70, bajo 54 y rescates), shaping con riesgo de Kovatchev; inicio por imitación de la calculadora; currículo.
  - Versiones v1–v4, presets por tipo de paciente (p1, p3) y v1-K (recompensa de Kovatchev).
  - Resultado: v1 sube TIR +6,5 [+4,1; +9,8] sobre el mejor MPC en la cohorte de diseño, pero con más hipoglicemia; en 60 pacientes nuevos solo 60 % cumple bajo 70 ≤ 4 % (MPC 98 %); al exigir la meta (v4) la ventaja deja de ser significativa. **No generaliza** fuera de su población; el MPC sí porque planifica con el gemelo de cada persona. v1-K: mismo TIR pero casi el doble de hipoglicemia.

## 8. Próximos pasos

1. Leer `paper_entregado.pdf` completo (42 páginas; leer por tramos de ≤ 20 páginas).
2. Proponer el índice de los capítulos 5 y 6 (y anexos) a partir del paper, conservando la estructura y redacción del avance donde siga siendo válida.
3. Redactar la primera versión completa (sin omitir), coherente con la rúbrica y con el objetivo específico; corregir las inconsistencias de 6.3 y 6.4.
4. Luego, recortar a ~8 páginas según indique Kevin.

Rama de trabajo en git: `claude/nifty-mayer-4gw945` (repo `kevintegrales/dt1_capstone`).

## 9. Avance posterior: primera versión en el Word

- Se leyó `paper_entregado.pdf` completo. Ojo: el paper **reformula el objetivo específico** (600 personas virtuales, 300 en UVA/Padova y 300 en mGIPsim, 30 días cada una, con meta por persona S2), mientras que la sección 2 del Word (de otra persona) aún dice «al menos cinco pacientes».
- Se generó la **primera versión completa** (sin omitir) de los capítulos 5 y 6 y de los Anexos A y B, insertada en el Informe Final: `docs/informe_final/salida/Informe_Final_UCChristus_v1.docx` (fuera de git; también enviado a Kevin). Cap. 5 ≈ 9 páginas, cap. 6 ≈ 12, anexos ≈ 3.
- Lo que estaba escrito antes en el cap. 6 (6.3 Ejercicio, 6.4 Sensibilidad/oráculo, 6.5 Limitaciones) se movió al final del documento bajo el título **«Previo y pendiente de revisar»**; su contenido quedó incorporado y corregido en 6.2 y 6.6.
- Fuentes editables en `docs/informe_final/fuente/`: `sec5.md`, `sec6.md`, `anexos.md` (Markdown con LaTeX) y `merge.py`, que los convierte con pandoc y los inserta en el Word original (estilos Heading2/3, Times New Roman, tablas con bordes, viñetas numId 2, imágenes). Las figuras salen del PDF del paper (`pdfimages`) y del BPMN; el ciclo del MPC (Fig. A.1) sale del Informe de Avance.
- Índice actual: 5 (intro con calculadora de bolo), 5.1 Enfoque y BPMN, 5.2 Gemelo (Tabla 5.1 modificaciones), 5.3 Personalización y Kalman, 5.4 MPC (formulación, salvaguardas, reglas de la noche), 5.5 Evolución del MPC (Tablas 5.2–5.3), 5.6 RL, 5.7 Validación y evaluación (mundos, población, comparación, métricas, metas Tabla 5.5), 5.8 Herramientas y software. 6.1 Fases 3–6, 6.2 Ejercicio, 6.3 Prueba final, 6.4 Cohorte de Deichmann, 6.5 Datos reales, 6.6 Complementarios (Morris, oráculo, límite), 6.7 RL, 6.8 Discusión (objetivo, fortalezas, debilidades, limitaciones, mejoras). Anexo A (modelo, Kalman, formulación MPC), Anexo B (RL).
- Pendiente: que Kevin revise y diga qué recortar para llegar a ~8 páginas; actualizar la sección 2 (objetivo) con el grupo; agregar a Referencias Hovorka et al. (2004), Grassi et al. (2019) si se citan; la vista previa con LibreOffice no muestra las ecuaciones (falta el módulo Math), en Word sí deberían verse.
