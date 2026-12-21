# Rangos razonables para los parámetros por persona

*Rama `rangos-parametros`. Revisión breve de la literatura (~20 min de búsqueda) y una prueba rápida en mGIPsim. Las fuentes de PMC no se pudieron abrir desde esta red: se citan por PubMed, el editor o copias de las sociedades. Donde la cifra viene solo de un resumen o de material secundario, se marca con confianza **media** o **baja**.*

**Resumen.** Los supuestos actuales del asistente (rescate de 15 g bajo 70 con revisión a los 15 min, colación al dormir bajo 120, umbral de corrección 200, dormir a las 22:30) caen dentro de lo que dicen las guías. La alarma nocturna en 70 mg/dL es defendible: 70 es el valor de fábrica de los CGM y el umbral de hipoglucemia de nivel 1; bajar de 65 ya no tiene respaldo. El anclaje × [0,8; 1,25] equivale a uno o dos pasos de titulación clínica (10–20 % cada uno), así que es razonable. En la prueba rápida, un resorte sobre p3 informado por la literatura **no ayuda** (sección 3).

## 1. Tabla de parámetros

| Parámetro | Rango en la literatura | Valor por defecto recomendado | Rango permitido al personalizar | Riesgo de valores extremos | Fuentes y confianza |
|---|---|---|---|---|---|
| **Gramos por rescate** | Adultos: 15–20 g de carbohidrato rápido (regla 15-15). Niños: ≈ 0,3 g/kg (9 g a 30 kg; 15 g sobre 50 kg). Con sistemas automáticos, 5–10 g | 15 g adultos; 0,3 g/kg redondeado a 5 g (mín. 5, máx. 15) en niños | 10–20 g adultos; 0,2–0,3 g/kg niños | Pocos gramos: baja que se repite y más rescates. Muchos: hiperglucemia de rebote (sobretratamiento, muy común) | [1], [2]. Alta |
| **Revisión tras el rescate** | 15 min y repetir hasta salir de la baja; varias guías piden llegar a ≈ 100 mg/dL (5,6 mmol/L) | 15 min | 10–20 min | Más corto: el CGM aún no refleja el rescate (retraso de 5–10 min) y se sobretrata | [1]. Alta |
| **Rescates al día** | Adultos con DT1: ≈ 2 hipoglucemias sintomáticas por **semana** en promedio (más ≈ 4 asintomáticas); meta de consenso: < 4 % del tiempo bajo 70 y < 1 % bajo 54 | Tope 2 al día (como `REAL_RESCUES`) | 1–3 al día | Un tope alto esconde una terapia demasiado agresiva; > 1 al día de forma sostenida obliga a revisar la dosis (ADA: reevaluar tras nivel 2 o 3) | [3], [4], [5]. Media (cifra de revisión, no de un estudio único) |
| **Comidas al día** | 3 comidas principales; las guías actuales (ISPAD 2022) piden comidas regulares, colaciones mínimas e individualizadas según la insulina | 3 comidas | 2–4 comidas | Menos de 2: bolos grandes con más error; muchas comidas: más inyecciones con lápiz | [6], [7]. Media |
| **Colaciones al día** | Con MDI y análogos, no se exigen colaciones fijas; se usan antes del ejercicio o por hambre | 0–1 programadas; tope 3 al día (sin contar rescates), como el `SafetyConfig` actual | 0–3 | Colaciones sin bolo suben el TAR; obligarlas para evitar bajas tapa una basal excesiva | [6], [7]. Media |
| **Colación al dormir** | ISPAD 2022 **no la exige** y pide individualizar; un ensayo con niños pequeños encontró que la colación de rutina empeora la glucemia nocturna sin bajar las hipoglucemias. Con glucosa al dormir ≤ 100 mg/dL el riesgo de baja nocturna se duplica (45 % vs 22 %); con ≤ 150, × 1,7 | Solo si el CGM al dormir < 120 mg/dL (15 g; 20 g tras ejercicio por la tarde). No de rutina | Umbral 100–130 mg/dL; 10–20 g | Umbral alto (≥ 150): colación casi todas las noches y TAR nocturno; umbral bajo (< 100): bajas temprano en la noche (21–1 h) | [6], [7], [8]. Media |
| **Hora de dormir y sueño** | Adultos: ≥ 7 h de sueño; niños en edad escolar: 9–12 h. Las bajas nocturnas se concentran en la primera mitad de la noche tras ejercicio o con glucosa baja al acostarse | Dormir 22:30, levantarse 6:00 (7,5 h), como `BEDTIME_TOD` y `DAY_START_TOD` | Dormir 21:00–24:00; 7–9 h adultos, 9–11 h niños | Noches largas sin revisión: más tiempo de una baja sin tratar | Recomendación general de sueño (AASM/NSF; no revisada aquí), [8]. Media |
| **Alarma baja diurna** | Valor de fábrica 70 mg/dL (Dexcom G7, ajustable); alarma urgente fija en 55 mg/dL que no se puede apagar; alarma predictiva «Urgent Low Soon» (≤ 55 en 20 min), con ≈ 49 % de falsos positivos | 70 mg/dL | 65–80 mg/dL | Umbral ≥ 73: menos tiempo bajo 70 y bajo 54, pero más alarmas | [9], [10], [11]. Alta para los valores de fábrica; media para el efecto del umbral |
| **Alarma baja nocturna** | No hay umbral nocturno «oficial»; se recomienda personalizar las alertas por hora del día para reducir la fatiga. Los jóvenes con sistemas híbridos tienen 3–5 alarmas por noche; los cuidadores reportan privación de sueño | **70 mg/dL** (el valor de fábrica y el límite del nivel 1) en vez de 75; mantener la alarma urgente de 55 | 65–75 mg/dL. Bajo 65 no hay respaldo | Bajo 65: bajas largas sin tratar (de noche duran ≈ 60 min vs 35 de día); sobre 75: muchos despertares por lecturas de 70–75 sin hipoglucemia | [9], [10], [12], [13]. Media |
| **Frecuencia de bajas nocturnas** | Con CGM: bajas ≤ 60 mg/dL en ≈ 8,5 % de las noches (mediana por persona 7,4 %, RIC 3,7–12,1 %); con MDI, ≈ 0,8 eventos < 70 por semana de noche vs 3,8 de día | Referencia para validar el mundo de prueba: 1 noche con baja cada 1–2 semanas | — | Un mundo con bajas casi todas las noches es más duro que la vida real | [13], [14]. Media |
| **ICR (g/U)** | Adultos con MDI: media 15,9 ± 5,3 g/U (un estudio); regla del 500/TDD (numeradores 400–600 en uso). Niños pequeños: 20–50 g/U; adolescentes: 5–12 g/U (más resistentes) | 500/TDD titulado | Adultos 5–30 g/U; niños 5–50 g/U | Muy bajo (< 5 en adultos): bolos enormes, típico de un gemelo con insulina débil (mgipsim 1: 3,2 g/U vs 15,5 titulado) | [15], [16], [17]. Media |
| **Factor de corrección (mg/dL/U)** | Regla del 1800/TDD (1500 con insulina regular); en datos reales la mediana del ISF sigue bien al 1800/TDD en adultos (no así el ICR) | 1800/TDD titulado | Adultos 20–120 mg/dL/U (≈ 30–100 lo más común); niños hasta 200–300 | CF bajo: correcciones excesivas, sobre todo de noche | [15], [16]. Media |
| **Dosis diaria total (U/kg/día)** | Adultos ≈ 0,5–0,7 (medias de 0,56–0,67 en estudios); prepúberes 0,7–1,0 (ISPAD); adolescentes ≈ 1,0 (hasta 1,2–1,5); inicio en general 0,5–1,0 | 0,6 adultos; 0,8 niños; 1,0 adolescentes | 0,3–1,2 adultos; 0,5–1,5 niños y adolescentes | TDD > 1,5 U/kg en adultos: sospechar error de registro o resistencia; < 0,3: posible remisión («luna de miel») | [17], [18], [19]. Media |
| **Fracción basal** | Con MDI, típicamente 40–50 % de la TDD (30–50 % en las guías pediátricas); menor fracción basal se asocia a mejor HbA1c en SWEET | 45 % | 30–60 % | Basal > 60 %: bajas en ayunas y de noche, colaciones forzadas | [18], [20]. Media (el 40–50 % no se verificó en el texto de la guía) |
| **Paso de titulación de ICR y CF** | Guías pediátricas de bombas y protocolos: cambiar ICR o CF un **10 %** por ajuste (p. ej. CF 2,0 → 1,8 o 2,2 mmol/L/U); en la práctica 10–20 % | 10–20 % por visita | — | Pasos > 20–30 % causan oscilaciones; el protocolo del proyecto usa × 1,3 (paso grande, achicado al cambiar de sentido) | [21], [22]. Media (material de pacientes, no guía formal) |
| **Anclaje del ICR/CF del gemelo** | Un factor × 1,25 equivale a 1–2 pasos clínicos de 10–20 % | × [0,8; 1,25] de la terapia titulada | × [0,7; 1,4] como máximo | Más ancho: vuelve el problema de mGIPsim (ICR 3,2 vs 15,5); más estrecho: el gemelo no aporta nada | [21], [22] y `docs/compatibilidad_mpc_mgipsim.md`. Media |
| **Duración de acción del análogo rápido (lispro, aspart)** | Inicio 5–15 min; pico de concentración 30–90 min; pico de efecto 1–3 h; duración 3–5 h (hasta 4–6 h). Para calculadoras de bolo: «insulina activa» 4 h en niños (a veces 3) y 4,5–6 h en adultos (Walsh) | Insulina activa 4–5 h | 3–6 h | Duración corta en la calculadora: se apilan bolos y hay bajas | [23], [24], [25]. Media–alta |
| **Fiasp (aspart rápida)** | Inicio ≈ 5 min antes que aspart; efecto de los primeros 30 min ≈ 2 veces mayor; la mitad tardía del efecto llega ≈ 24 min antes | Igual que aspart con 10–20 % menos de tiempo al pico | — | — | [26]. Alta (ensayos de clamp) |

**Sobre la cinética de los modelos.** En el gemelo de Deichmann el efecto de 1 U llega a su máximo cerca de las 3 h y casi se acaba a las 6–8 h: está dentro del rango de la literatura para lispro/aspart (pico de efecto 1–3 h, duración 4–6 h), un poco lento. En mGIPsim, con `tmaxI` de 58–131 min, el efecto máximo llega a las 4–6 h y sigue a las 8 h: las personas con `tmaxI` > 90 min están en el borde lento o fuera del rango de los análogos rápidos (Hovorka 2004 usa ≈ 55 min). Por eso **la literatura no justifica hacer más lenta la insulina del gemelo**: un factor de tiempo sobre k1–k4 «según el tipo de insulina» lo dejaría prácticamente igual. Para imitar a mGIPsim habría que estimarlo con el historial, no con la literatura.

## 2. Implicancias para las pruebas finales

- **Umbral de la alarma nocturna (variante).** Probar **70 mg/dL** frente al 75 actual. Es el valor de fábrica de los CGM y el límite de la hipoglucemia de nivel 1, así que no es «hacer trampa». Una segunda variante en **65** es el mínimo defendible (Dexcom permite bajar la alerta y el umbral urgente es 55), siempre midiendo el tiempo bajo 54 de noche y la duración de las bajas nocturnas. No bajar de 65 ni quitar la alarma urgente de 55.
- **Colación al dormir.** Mantener la regla condicional: 15 g si el CGM al dormir está bajo **120 mg/dL** (20 g tras ejercicio por la tarde). No darla de rutina (ISPAD). Si se quiere una variante, 100 mg/dL (menos colaciones, más bajas temprano en la noche) y 130 (más conservadora).
- **Gramos del rescate.** 15 g en adultos; en niños, **0,3 g/kg** redondeado a 5 g (ya existe `rescue_g_per_kg`). Revisar a los 15 min.
- **Topes.** Rescates: 2 al día para calibrar (ya es `REAL_RESCUES`), con 3 como límite «tolerable». Colaciones: 3 al día sin contar rescates (ya está). Más de 1 rescate al día sostenido es señal de terapia demasiado agresiva, no algo normal.
- **Anclaje.** Mantener × [0,8; 1,25] de la terapia titulada: equivale a uno o dos pasos clínicos de 10–20 %. Si se quiere probar otra anchura, × [0,7; 1,4] como máximo.
- **Paso de titulación.** El protocolo usa × 1,3 por visita; es más grande que el 10–20 % habitual. No es un error (converge en menos semanas), pero conviene decirlo en el informe.

## 3. Prueba rápida en mGIPsim

**Qué se cambió.** Una opción nueva del ajuste, **apagada por defecto**: `FitSettings.p3_prior_sd` (y `p3_ref`), un resorte log-normal sobre p3 hacia el valor de la población, `ln(p3 / p3_ref) / p3_prior_sd`, en las mismas unidades que el error del CGM (`t1dsim/fit.py`). Con varios días se reparte para que cuente una sola vez. La motivación de la literatura: el factor de corrección de los adultos varía cerca de × 3 entre personas (≈ 30–100 mg/dL/U), así que una desviación de 0,5 en logaritmo (IC 95 % ≈ × 0,37–2,7) cubre esa variación sin dejar que p3 caiga 3–30 veces bajo la población, como pasaba. Se probaron dos variantes en `archivo/scripts/replay_perfiles.py --variante`:

- **`p3`**: resorte sobre p3 con desviación 0,5;
- **`lit`**: lo mismo y además un resorte sobre las comidas f ≈ 1 ± 0,15 (y tau_m ≈ 45 min, desviación 0,4 en logaritmo).

**Cómo.** `python archivo/scripts/replay_perfiles.py --solo-mgipsim --por-perfil 3 --dias 28 --variante {base,p3,lit}`: las mismas 9 personas de mGIPsim que el informe del replay (3 por perfil), 28 días de historial, los 14 días de prueba (15 a 28), ajuste de 14 días con comidas y Gb comunes (D11), 3 puntos de partida, hilos de NUMBA/OMP = 1 por proceso. Resultados en `archivo/experimentos_intermedios/rangos_parametros/`.

La corrida `base` reproduce al decimal la tabla de `archivo/experimentos_intermedios/replay_perfiles_mgipsim.md`, así que la comparación es limpia. Cómputo: 6,2 + 5,2 + 1,8 min (13 min; la última corrió con la máquina menos cargada).

**Todas las personas juntas** (RMSD en mg/dL; «sin futuro» es lo que ve el MPC):

| Variante | Ajuste (mediana) | Replay (mediana) | 60 min: persist. / gemelo | 120 min: persist. / gemelo | 240 min: persist. / gemelo |
|---|---:|---:|---:|---:|---:|
| base | 34,2 | 33,5 | 28,2 / 26,9 | 38,4 / 34,5 | 46,9 / 40,2 |
| `p3` | 34,2 | 33,4 | 28,2 / 26,9 | 38,4 / 34,5 | 46,9 / 40,2 |
| `lit` | 34,8 | 34,0 | 28,2 / 26,7 | 38,4 / 35,0 | 46,9 / 41,3 |

**Por persona:** caída de la glucosa 4 h después de 1 U en ayunas (persona de mGIPsim frente al gemelo, mediana de los 14 ajustes), p3 del gemelo (población: 2,78·10⁻⁵) y f común de las comidas.

| Persona | Perfil | ICR / CF titulados | Caída por 1 U: persona | Gemelo base: caída · p3 · f | Gemelo `lit`: caída · p3 · f |
|---|---|---|---:|---|---|
| mgipsim 220 | sedentario | 16,9 / 61 | −23,6 | −10,7 · 5,6e-6 · 0,03 | −5,0 · 1,6e-5 · 0,21 |
| mgipsim 221 | moderado | 16,1 / 58 | −13,8 | −0,4 · 1,0e-6 (cota) · 0,27 | −0,3 · 1,0e-6 · 0,33 |
| mgipsim 222 | activo | 15,5 / 56 | −22,2 | −0,5 · 1,0e-6 · 0,00 | −0,4 · 1,0e-6 · 0,04 |
| mgipsim 223 | sedentario | 22,4 / 81 | −33,4 | −0,7 · 1,0e-6 · 0,23 | −0,4 · 1,0e-6 · 0,51 |
| mgipsim 224 | moderado | 11,9 / 43 | −31,4 | −2,2 · 3,4e-6 · 0,20 | −2,7 · 7,7e-6 · 0,56 |
| mgipsim 225 | activo | 12,3 / 44 | −23,7 | −1,9 · 4,2e-6 · 0,37 | −2,4 · 6,0e-6 · 0,58 |
| mgipsim 226 | sedentario | 8,4 / 30 | −8,0 | −0,4 · 1,0e-6 · 0,15 | −0,4 · 1,0e-6 · 0,27 |
| mgipsim 227 | moderado | 8,8 / 32 | −10,8 | −0,4 · 1,0e-6 · 0,45 | −0,4 · 1,0e-6 · 0,53 |
| mgipsim 228 | activo | 11,0 / 40 | −23,6 | −2,9 · 7,4e-6 · 0,06 | −5,5 · 1,7e-5 · 0,57 |

La variante `p3` da casi lo mismo que la base en cada persona (p3 cambia < 1 %), por eso no se repite en la tabla. Los CF titulados (30–81 mg/dL/U) y los ICR (8–22 g/U) quedan dentro de los rangos de la literatura, mientras que el gemelo responde a 1 U con 0,3–11 mg/dL (un «CF» implícito de 3 a 80 veces menor que el titulado). No se alcanzó a recalibrar la calculadora en el gemelo de cada variante (ICR/CF implícitos); la caída por 1 U ya muestra que no cambiaría.

**Veredicto: no ayuda.**

1. **El resorte sobre p3 con un ancho de la literatura no mueve nada.** Con 14 días (≈ 4000 lecturas), un término a priori del tamaño de «una lectura» no compite con los datos: p3 se queda en la cota inferior (10⁻⁶, 28 veces bajo la población) en 5 de 9 personas. Para que mueva a p3 habría que darle un peso que ya no se justifica con la literatura (equivale a fijar p3).
2. **Sumar el resorte de comidas f ≈ 1 ± 0,15 cambia poco y en ambas direcciones.** f sube de 0,0–0,45 a 0,04–0,58 (sigue muy bajo 1) y en dos personas p3 se triplica (220 y 228) y la caída por 1 U se acerca algo a la real en una (228: −5,5 frente a −23,6), pero se aleja en la otra (220: −5,0 frente a −10,7 del base). El pronóstico mejora 0,2 mg/dL a 60 min y empeora 0,5–1,1 a 120–240 min; el replay empeora 0,5.
3. **Lectura.** La falta de calce no es un problema de «parámetros fuera de rango» que un prior pueda corregir: con la cinética fija de Deichmann, la mejor explicación de los datos de mGIPsim (insulina más lenta y glucosa que casi no vuelve sola) es una insulina débil y comidas chicas, y los datos ganan a cualquier prior razonable. Coincide con lo ya visto en `docs/compatibilidad_mpc_mgipsim.md` (más resorte de comidas no lo resuelve de forma pareja). Lo que sí funciona es **anclar la calculadora a la terapia titulada** (× [0,8; 1,25]), y la literatura respalda ese ancho (sección 2). Hacer más lenta la insulina del gemelo «según el tipo de insulina» tampoco tiene respaldo: los análogos rápidos de la literatura ya calzan con Deichmann (sección 1).

**Salvedades.** Solo 9 personas de mGIPsim, un solo ancho de cada resorte, ajuste en modo pronóstico (comidas y Gb comunes, D11), no el de dosificación de `fit_twin` (comidas libres con resorte), y no se recalibraron las calculadoras. La opción queda disponible (`FitSettings.p3_prior_sd`, apagada por defecto) por si se quiere probar con datos reales, donde el modelo calza mejor y el prior podría servir de estabilizador en ventanas cortas.

## Fuentes

1. ADA. *Hypoglycemia* (material para profesionales, 2025) y *Standards of Care in Diabetes—2025*, cap. 6. https://professional.diabetes.org/sites/dpro/files/2025-05/hypoglycemia-hcp-5-27-25.pdf · https://pubmed.ncbi.nlm.nih.gov/39651981/
2. Abraham MB et al. *ISPAD Clinical Practice Consensus Guidelines 2022: Assessment and management of hypoglycemia in children and adolescents with diabetes.* Pediatr Diabetes 2022;23:1322-40. Copia de ISPAD: https://ispad.org/asset/056427F5-B8B2-424D-86153CD0F6A1A33F ; resumen secundario: https://www.frontiersin.org/journals/endocrinology/articles/10.3389/fendo.2024.1387537/full
3. Cryer PE. *Hypoglycemia During Therapy of Diabetes* (Endotext). https://www.ncbi.nlm.nih.gov/books/NBK279100/
4. Nature Reviews Endocrinology, revisión sobre hipoglucemia (2014). https://link.springer.com/article/10.1038/nrendo.2014.170
5. Battelino T et al. *Clinical targets for CGM data interpretation: recommendations from the international consensus on time in range.* Diabetes Care 2019;42:1593-1603. https://pubmed.ncbi.nlm.nih.gov/31177185/
6. Annan SF et al. *ISPAD Clinical Practice Consensus Guidelines 2022: Nutritional management in children and adolescents with diabetes.* Copia de ISPAD: https://ispad.org/asset/D089A57E%2D7EF2%2D4466%2DA07D1F62D2F47120
7. Revisión de las recomendaciones de ISPAD (comidas regulares, colaciones mínimas, sin colación obligatoria al dormir), J Clin Res Pediatr Endocrinol 2024. https://www.jcrpe.org/pdf/cf9d60d6-523c-458a-a2e6-78728d3ffbb0/articles/jcrpe.galenos.2024.2024-1-15/245-255.pdf
8. Wilson DM et al. (DirecNet). *Bedtime glucose and nocturnal hypoglycemia in children with T1D* (CGM, 47 niños; ≤ 100 mg/dL: 45 % vs 22 %). https://www.pubmed.gov/16492699/ ; colaciones al dormir en adultos con MDI: https://ada.silverchair.com/care/article-pdf/26/1/9/648238/dc0103000009.pdf
9. Dexcom. *How do I customize Dexcom G7 alert settings?* (bajo 70 por defecto; urgente 55 fija). https://www.dexcom.com/en-us/faqs/how-do-i-customize-dexcom-g7-alert-settings
10. Puhr S et al. *Real-World Hypoglycemia Avoidance with a CGM System's Predictive Low Glucose Alert.* Diabetes Technol Ther 2019. https://pubmed.ncbi.nlm.nih.gov/30896290/
11. Umbrales de alarma y resultados en DT1 (≥ 73 mg/dL: 51 % y 65 % menos tiempo bajo 70 y 54). Healio, resumen del estudio: https://www.healio.com/news/endocrinology/20191122/cgm-alarm-settings-may-improve-glucose-outcomes-in-type-1-diabetes ; crítica de la alerta predictiva del G7: https://journals.sagepub.com/doi/full/10.1089/dia.2024.0344
12. Fatiga de alarmas: Kaylor (encuesta a cuidadores) https://diabetesonthenet.com/wp-content/uploads/4.-Kaylor.pdf ; revisión narrativa pediátrica (2025) https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12731774/ ; *Alarm fatigue and sleep deprivation* https://diabetesonthenet.com/diabetes-care-children-young-people/alarm-fatigue-and-sleep-deprivation/
13. JDRF CGM Study Group. *Prolonged nocturnal hypoglycemia is common during 12 months of CGM in children and adults with T1D* (8,5 % de las noches). Diabetes Care 2010. https://pmc.ncbi.nlm.nih.gov/articles/PMC2858162 (PMC bloqueado; resumen en PubMed)
14. Estudio con MDI y CGM (185 adultos y adolescentes; 0,8 vs 3,8 eventos/semana noche/día) y HypoDE. Copia institucional: https://fis.uni-bamberg.de/bitstreams/de6f934b-2847-45e7-9ca3-b592e7a7fb98/download
15. Walsh J, Roberts R, Bailey T. *Guidelines for optimal bolus calculator settings in adults.* J Diabetes Sci Technol 2011 (vía resumen). https://pmc.ncbi.nlm.nih.gov/articles/PMC3045234 ; y la regla 500/1800 en datos reales (Tidepool, no revisado por pares): https://www.diabettech.com/investigating-the-rules-of-500-and-1800-looking-at-real-world-data/
16. Estudio de regla de cálculo en adultos con MDI o bomba (ICR 15,9 ± 5,3 g/U). https://pmc.ncbi.nlm.nih.gov/articles/PMC2956816 (vía resumen)
17. Cengiz E et al. *ISPAD Clinical Practice Consensus Guidelines 2022: Insulin treatment in children and adolescents with diabetes.* Pediatr Diabetes 2022;23:1277-96. https://research.edgehill.ac.uk/en/publications/ispad-clinical-practice-consensus-guidelines-2022-insulin-treatme/ ; ejemplo docente de TDD: https://pressbooks.uiowa.edu/pedsendocrinology/?p=256
18. SWEET. *Basal and bolus insulin distribution according to treatment modality.* https://dev.nlk.cz/mdv/doc/pmid40303252
19. Dosis por edad en estudios (adultos 0,56–0,67; adolescentes 0,68–1,0 U/kg/día): https://pmc.ncbi.nlm.nih.gov/articles/PMC7047109/table/tb5 , https://pmc.ncbi.nlm.nih.gov/articles/PMC5851236/table/table1-1932296818757747 (vía resumen)
20. Revisión de dosis de inicio (0,5–1,0 U/kg/día; prepúberes 0,7–1,0). https://pmc.ncbi.nlm.nih.gov/articles/PMC6405385 (vía resumen)
21. Royal Children's Hospital Melbourne. *Pump therapy: dose adjustment* (cambiar ICR o ISF un 10 %). https://rch.org.au/diabetes/Diabetes-technology/Pump_therapy__dose_adjustment
22. Perth Children's Hospital. *Insulin therapy for families* (CF 2,0 → 1,8/2,2). https://pch.health.wa.gov.au/~/media/Files/Hospitals/PCH/General-documents/Patients-and-Families/Health-facts/Insulin-therapy-for-families.pdf
23. Cleveland Clinic. *Injectable insulin medications* (inicio 10–15 min, pico 1–3 h, duración 3–5 h). https://my.clevelandclinic.org/health/drugs/13902-injectable-insulin-medications ; AAFP 2004 (lispro pico 0,5–1,5 h, duración 4–6 h): https://www.aafp.org/pubs/afp/issues/2004/1201/p2081.html
24. Walsh J, Roberts R. *An accurate duration of insulin action prevents excessive insulin stacking* (4,5–6 h). https://www.diabetesnet.com/?p=2016
25. Estudio pediátrico de la insulina activa en calculadoras (4 h, a veces 3 h en niños; 4–6 h en adultos). https://pmc.ncbi.nlm.nih.gov/articles/PMC5478012 (vía resumen)
26. Heise T et al. Farmacocinética y farmacodinamia de la aspart rápida (Fiasp). Clin Pharmacokinet 2017. https://link.springer.com/10.1007/s40262-016-0473-5 ; clamp en DT1: https://pmc.ncbi.nlm.nih.gov/articles/PMC7187182
