# Instrucciones para correr las pruebas finales

Para quien corre las simulaciones (Vicente). Léelo entero una vez antes de empezar: primero viene el panorama, y
después los pasos uno por uno. Puedes trabajar con una IA (Claude Code u otra). Al final hay un mensaje para
pegarle. Igual conviene que tú entiendas qué está pasando, para decidir cuándo seguir, cuándo parar y qué reportar.

---

## 1. El panorama

**Qué es el proyecto.** Un asistente de dosificación de insulina para personas con diabetes tipo 1 que usan
lápices. Tiene dos partes: un **gemelo digital** (el modelo de Deichmann ajustado al historial de cada persona) y un
**MPC**, un controlador que en cada momento importante (comida, alarma, hora de dormir, ejercicio) simula 200
futuros posibles con el gemelo y elige la dosis o la colación. Lo comparamos contra **calculadoras de bolo**, que es
lo que usa la gente hoy. Todo es **simulado**: ninguna persona real recibe una dosis.

**Qué se prueba.** Si el MPC es seguro (poca hipoglucemia), realista (pocos rescates, pocos despertares de noche) y
si mejora el tiempo en rango frente a la mejor calculadora. Las metas exactas están en `pruebas_finales/METAS.md`.

**Dónde se prueba.** En tres simuladores distintos, para que el resultado no dependa de uno:

| Mundo | Qué es | Personas |
|---|---|---|
| `cohorte` | el modelo de Deichmann con efectos que el gemelo no conoce | 1 de cada 3 menor de 20; con o sin ejercicio |
| `uva` | UVA/Padova (simglucose), otra fisiología, sin ejercicio | 1 de cada 3 menor de 20 |
| `mgipsim` | Hovorka extendido (py-mgipsim), otra fisiología, con ejercicio | solo adultos |

Cada persona simulada se arma con covariables (edad, peso, dieta y dosis diaria) parecidas a las de las personas con
DT1 en Chile, pero más dispersas, para explorar muchos perfiles (`pruebas_finales/POBLACION.md`). **Cada persona vive
30 días** con cada estrategia, y todas las estrategias viven exactamente los mismos días: las comparaciones son
pareadas.

**Qué es una «estrategia».** El MPC en su versión final y varias variantes (sin anunciar el ejercicio, comidas
irregulares, sensor peor…), y las calculadoras. Para ver la lista:
`python pruebas_finales/correr.py --listar --mundo mgipsim`. Las pruebas se llaman T1 a T12.

**Las fases.** En vez de una corrida gigante, corremos bloques de personas nuevas. Cada bloque es una muestra
equilibrada de **todos** los perfiles. La primera fase da un resultado preliminar de todo y las siguientes lo
**pulen**: más personas, intervalos más angostos.

| Fase | Personas por mundo | Para qué | Obligatoria | Costo en Modal | Tiempo en Modal |
|---|---|---|---|---|---|
| 0 · piloto | 3 (días de ajuste) | revisar que todo corra y medir el costo real | sí | < 1 USD | < 1 h |
| 1 · exploración | 100 (personas 30–129) | primer resultado de todas las pruebas; elige la versión de la noche | sí | 10–20 USD | 2–4 h |
| 2 · pulido | 200 más (130–329) | resultado principal: 300 por mundo | sí | 20–40 USD | 4–8 h |
| 3 · pulido extra 1 | 200 más (330–529) | intervalos más angostos y subgrupos más grandes | no | 20–40 USD | 4–8 h |
| 4 y 5 | 200 más cada una | ídem | no | 20–40 USD c/u | 4–8 h c/u |

Los costos usan los tiempos medidos el 2026-11-22 con la batería final (0,35–0,63 núcleo·h por persona). El rango alto es por si el MPC
final (con lo que falta de S0) resulta el doble de lento.

**Por qué Modal.** Modal arrienda computadores por segundo. Cada persona corre en su propio contenedor de 1 núcleo,
hasta 100 a la vez. El plan gratuito (Starter) incluye **30 USD de crédito al mes**. Con eso, las fases 1 y 2 caben
en horas, no en días. El presupuesto del proyecto es de **48 horas** de reloj: alcanza de sobra para las fases 0 a 2
y para varias opcionales. Lo que limita ahora es el **crédito**: las fases 1 y 2 juntas pueden pasar un poco de
30 USD (ver paso 6).

**Lo que no puedes cambiar.** Ni el código ni las estrategias durante una fase. Si algo se ve roto, se detiene, se
anota en `archivo/planes_y_bitacoras/pruebas_finales/BITACORA.md` y se avisa a Kevin. Cambiar el MPC después de ver resultados de evaluación
invalida la prueba (`METAS.md`, sección 7).

---

## 2. Antes de empezar

- [ ] **S0 está terminada** («S0 TERMINADA» en `archivo/planes_y_bitacoras/pruebas_finales/BITACORA.md`, 2026-11-22): el MPC final, los
      candidatos de la noche, el arreglo de la dosis en mGIPsim, el anclaje en todos los mundos y las pruebas T11 y
      T12 ya están en la rama `pruebas-finales`.
- [ ] Un computador con Python 3.11 o más nuevo, git y conexión estable. En Windows, usa **Git Bash** para que los
      comandos funcionen tal cual. El computador solo coordina: el cómputo
      ocurre en Modal. Si se apaga, se relanza y sigue donde quedó.
- [ ] Una cuenta de Modal (https://modal.com, con GitHub o Google). El plan gratuito basta para empezar.
- [ ] Acceso al repositorio `kevintegrales/dt1_capstone` con permiso para subir una rama.

---

## 3. Preparar el computador (una vez)

```bash
git clone https://github.com/kevintegrales/dt1_capstone.git
```

```bash
cd dt1_capstone
```

```bash
git checkout pruebas-finales
```

```bash
python -m venv .venv
```

En Windows: `.venv\Scripts\activate`. En Mac o Linux:

```bash
source .venv/bin/activate
```

```bash
pip install -e ".[dev]" modal
```

```bash
python -m pytest -q tests/test_poblacion.py tests/test_pruebas_finales.py
```

Todo debe pasar. Después, conecta Modal. Esto abre el navegador para que entres a tu cuenta, y el token queda
guardado en tu computador. **No lo pegues en el chat ni lo subas al repositorio.**

```bash
modal token new
```

Crea la carpeta de los registros (git no la sube; son para ti):

```bash
mkdir -p pruebas_finales/logs
```

Crea tu rama de resultados:

```bash
git checkout -b pruebas-finales/resultados
```

---

## 4. Fase 0 · piloto (obligatoria; se puede antes de S0)

```bash
modal run pruebas_finales/modal_app.py --fase 0 2>&1 | tee pruebas_finales/logs/fase0.log
```

Corre 3 personas por mundo con días de **ajuste** (no cuentan para los resultados). Verás una línea por persona
terminada:

```
[ 0.41 h] 4/9 · mgipsim mgipsim a0001 (de Patient_12): 642 días, 0 errores, 24.6 min · faltan ≈ 0.4 h · CPU 1.9 núcleo·h ≈ 0.10 USD en Modal
```

Qué revisar:
1. **0 errores** en todas las personas. Si hay errores, mira `resultados/prueba_final_piloto/fase0/*/errores.csv`,
   anótalo en la bitácora y avisa. No sigas.
2. **El tiempo por persona.** Con `python pruebas_finales/fases.py --listar` ves cuánto lleva cada fase. En
   `resultados/prueba_final_piloto/fase0/<mundo>_0-3/personas.csv` está la CPU de cada persona. Si el promedio es
   más del doble de 0,4 núcleo·h (≈ 50 min por persona), avisa antes de la fase 1: el costo se dispara.
3. En Modal (https://modal.com → Usage), revisa el **costo real** de la fase 0. Si es más de 3 veces el estimado
   que imprimió el programa, avisa.

Sube el piloto:

```bash
git add resultados/prueba_final_piloto archivo/planes_y_bitacoras/pruebas_finales/BITACORA.md
```

```bash
git commit -m "Pruebas finales: piloto en Modal (fase 0)"
```

```bash
git push -u origin pruebas-finales/resultados
```

---

## 5. Fase 1 · exploración (después de «S0 TERMINADA»)

Antes de lanzar, trae la versión final del código y vuelve a tu rama:

```bash
git fetch origin && git merge --no-edit origin/pruebas-finales
```

Lanza la fase:

```bash
modal run pruebas_finales/modal_app.py --fase 1 --limite-usd 22 2>&1 | tee pruebas_finales/logs/fase1.log
```

- Son 300 personas: 100 por mundo, en tandas de hasta 100 contenedores a la vez. Toma ≈ 2–4 h.
- `--limite-usd 22`: el programa deja de lanzar personas cuando el costo **estimado** llega a 22 USD. Lo que
  falte se completa relanzando el mismo comando.
- **Si se corta** (se apagó el computador, se cayó internet): lanza el mismo comando. Solo corre lo que falta.
- Cada persona que termina se guarda en `resultados/prueba_final/fase1/<mundo>_30-130/runs.csv`.

Al terminar (la última línea dice `FIN FASE 1`):

```bash
python pruebas_finales/fases.py --listar
```

Debe decir 100 de 100 en los tres mundos. Después:

```bash
python pruebas_finales/unir.py --carpeta final/fase1
```

Debe terminar sin errores, con 300 personas. Sube los resultados:

```bash
git add resultados/prueba_final archivo/planes_y_bitacoras/pruebas_finales/BITACORA.md
```

```bash
git commit -m "Pruebas finales: fase 1 (exploración, 100 personas por mundo)"
```

```bash
git push
```

Genera el análisis preliminar (tablas por prueba con las metas) y súbelo junto con los resultados:

```bash
python pruebas_finales/analizar.py --carpeta final/fase1
```

**Avisa a Kevin.** Él (o una IA) mira el resultado preliminar en `resultados/prueba_final/fase1/analisis.md`. Solo hay dos salidas: seguir con la fase 2, o
detenerse por un error o por un problema de seguridad grave (`METAS.md`, sección 7).

---

## 6. Fase 2 · pulido (obligatoria)

```bash
modal run pruebas_finales/modal_app.py --fase 2 --limite-usd 45 2>&1 | tee pruebas_finales/logs/fase2.log
```

Son 600 personas y ≈ 4–8 h. **Sobre el crédito:** las fases 0 a 2 juntas cuestan ≈ 31–61 USD y el plan gratuito
da 30 USD al mes, así que la fase 2 casi seguro necesita más crédito. Hay tres opciones, de más simple a menos:
1. Correr la fase 2 **desde el 1 de diciembre**, con el crédito nuevo.
2. Agregar un medio de pago en Modal y poner un **límite de gasto** en Settings → Usage/Billing.
3. Correr la fase 2 sin Modal (sección 9).

Cuando termine: `fases.py --listar`, después `unir.py --carpeta final/fase2`, y commit y push igual que en la fase 1.
Avisa a Kevin.

---

## 7. Fases 3, 4 y 5 · opcionales (mientras alcance)

Sirven para achicar los intervalos y tener subgrupos más grandes: menores de 20, cada perfil de ejercicio, cada tipo
de sesión. **Solo si:** las fases 1 y 2 terminaron sin errores, quedan **al menos 6 horas** del presupuesto de 48 h y
**hay crédito**.

```bash
modal run pruebas_finales/modal_app.py --fase 3 --limite-usd 20 2>&1 | tee pruebas_finales/logs/fase3.log
```

Si una fase opcional queda a medias, no pasa nada: se analiza con lo que alcanzó, porque cada persona es una muestra
completa. Igual sube lo que haya.

---

## 8. Calendario sugerido (48 h)

| Hora | Qué |
|---|---|
| 0 | Preparar el computador y la fase 0 (≈ 1 h) |
| 1–2 | Revisar el piloto y subirlo. Esperar «S0 TERMINADA» si aún no está |
| 2–6 | Fase 1 → subir → avisar |
| 6–7 | Kevin revisa el preliminar y la elección de la noche |
| 7–15 | Fase 2 → subir → avisar |
| 15–48 | Fases 3, 4 y 5 mientras haya crédito y tiempo. Dejar al menos 4 h al final para el análisis |

---

## 9. Si Modal no funciona

Las mismas fases corren en cualquier computador, con los mismos resultados (son deterministas):

```bash
python pruebas_finales/fases.py --fase 1 --mundos mgipsim --local --procesos 4 2>&1 | tee pruebas_finales/logs/fase1_mgipsim.log
```

Con 4 núcleos, la fase 1 toma ≈ 10–19 h por mundo, el doble en el peor caso. Conviene una sesión (o un computador)
**por mundo**: `--mundos cohorte`, `--mundos uva` y `--mundos mgipsim`. Cada mundo escribe en su propia carpeta, así
que las ramas no chocan. No partas un mismo mundo entre dos computadores.

---

## 10. Problemas comunes

| Problema | Qué hacer |
|---|---|
| `cambió ['bateria'] desde que empezó la fase` | Alguien cambió el código a mitad de la fase. No uses `--forzar`. Avisa a Kevin |
| Una persona «falló entera» | Relanza el mismo comando: se reintenta. Si vuelve a fallar, anótala en la bitácora con el error |
| Días en `errores.csv` | Copia 2–3 líneas a la bitácora y avisa. El resto de la persona sí se guardó |
| Modal pide pagar o se detiene por crédito | Para. Revisa el paso 6 |
| `modal: command not found` | Activa el entorno (`source .venv/bin/activate`) y repite `pip install modal` |
| `unir.py` dice «día repetido» | Se corrió dos veces lo mismo en dos computadores. Avisa: no borres nada a mano |

---

## 11. Qué subir y qué no

- **Sí:** `resultados/prueba_final/**` (runs.csv, errores.csv, personas.csv, meta.json),
  `resultados/prueba_final_piloto/**` y `archivo/planes_y_bitacoras/pruebas_finales/BITACORA.md`. Los registros de `pruebas_finales/logs/`
  quedan en tu computador; copia a la bitácora lo importante.
- **Nunca:** `datos_locales/`, `.env`, `secrets/`, el token de Modal ni datos de personas reales.

En la bitácora, una entrada por fase: fecha y hora, comando, personas, días, errores, horas, costo estimado y costo
real (de modal.com → Usage).

---

## 12. Mensaje para tu IA

Pega esto en Claude Code (u otra IA con acceso a una terminal) **dentro de la carpeta del repositorio**:

```text
Eres mi asistente para correr las pruebas finales de un capstone (asistente de insulina con MPC, todo simulado).
Lee primero pruebas_finales/INSTRUCCIONES.md completo, y después METAS.md, POBLACION.md y la sección 4 de PLAN.md.
Tu trabajo es ejecutar las fases EXACTAMENTE como dicen las instrucciones, en orden, y explicarme en una o dos frases
qué hace cada comando antes de correrlo.
Reglas:
1. No cambies código, estrategias ni configuraciones. Si algo falla, detente, muéstrame el error, anótalo en
   archivo/planes_y_bitacoras/pruebas_finales/BITACORA.md (fecha, hora, comando, error) y espera mis instrucciones.
2. Nunca uses --forzar. Nunca subas datos_locales/, .env, secrets/ ni el token de Modal.
3. Después de cada fase: corre fases.py --listar y unir.py --carpeta final/fase<N>, escribe una entrada en la
   bitácora (personas, días, errores, horas y costo estimado) y haz commit y push solo de resultados/final*,
   y la bitácora, en la rama pruebas-finales/resultados.
4. Antes de la fase 1, confirma conmigo que Kevin escribió «S0 TERMINADA» en la bitácora de origin/pruebas-finales.
5. Antes de cada fase opcional, pregúntame si seguimos: dime cuántas horas quedan del presupuesto de 48 h y cuánto
   crédito de Modal estimas que queda.
6. Si una fase se corta, relanza el mismo comando. No borres resultados a mano.
Al final de cada fase, dame un resumen de 5 líneas: qué corrió, cuántas personas y días, errores, tiempo y costo.
```
