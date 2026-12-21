# Estado del trabajo en el MPC (rama `claude/mpc-stock-oraculo`)

Nota para otra sesión que revise esta rama. Fecha: 1 de noviembre de 2026.

## Qué hay en la rama

**Con `main`.** `main` está en `4f76e8d` (merge del 25-10, que incluye la validación «como en la práctica»,
M27–M28). Esta rama tiene esos commits más todo lo de abajo, **sin pasar todavía a `main`**. El usuario debe aprobar
ese push.

**Decisiones nuevas** (detalle en `archivo/planes_y_bitacoras/plan_mpc.md`, secc. 7):

| ID | Qué | Dónde |
|---|---|---|
| M29 | Stock de bolos e ingestas, precio sombra, horizontes de día y de noche, ventana del objetivo, cola proyectada, presupuesto diario de TBR y experimento del gemelo oráculo | `mpc/{config,shield,record,events,controller,rollout,strategies,closed_loop}.py`, `scripts/control_mpc/mpc_experiments.py` |
| M30 | Presupuesto de rescates, regla de los 15 inteligente y alarma menos sensible. **Ajuste actual**: `CURRENT_MPC`, `CURRENT_SAFETY` y `CURRENT_CALC` en `mpc/config.py` (variante «R1 + rescates ≤ 3») | `archivo/documentos_previos/informe_experimentos_mpc.pdf` |
| M31 | Gemelo y MPC frente a 15 personas UVA/Padova (5 niños, 5 adolescentes, 5 adultos): pronóstico, respuesta a una comida y a un bolo, lazo cerrado | `scripts/control_mpc/uva_gemelo.py`, `archivo/documentos_previos/informe_uva_gemelo.pdf` |
| M32 | En curso. Topes realistas (literatura + 1): ≤ 6 bolos, ≤ 3 colaciones y ≤ 2 rescates al día. Calculadora inteligente: rescate confirmado con 2 o 3 lecturas, no repite si la glucosa sube y se calibra con ≤ 2 rescates al día | `CalculatorSettings.rescue_confirm`, `rescue_skip_rising`; `SafetyConfig.snacks_exclude_rescues`; etapa `realista` de `scripts/control_mpc/mpc_experiments.py` |

Todas las opciones nuevas vienen **apagadas por defecto**: las evaluaciones anteriores dan lo mismo.
`pytest` → 196 pruebas.

## Hallazgos principales (simulados)

1. **Gemelo oráculo.** Con el modelo exacto del paciente, el MPC no le gana en TIR a la calculadora. El límite está
   en el controlador (lo prudente que es), no en Deichmann.
2. **Mundo de Deichmann, 300 días.** R1 + rescates ≤ 3 (el ajuste actual) logra TIR 73,7 %, contra 71,2 % de la
   calculadora calibrada y ~66,5 % de las reglas 500/1800 y 500/1500. Deja 2,7 % bajo 70, contra 4,6 % de la
   calculadora.
3. **UVA/Padova, 15 personas.**
   - Personalizar el gemelo es indispensable: sin ajustar, predice peor que la persistencia.
   - El gemelo subestima el efecto de la insulina en ~1,7 veces.
   - El ajuste actual deja demasiada hipoglicemia (3,9 % bajo 70).
   - El MPC con TBR ≤ 4 %, stock y rescates ≤ 3 gana +7 puntos de TIR a las reglas, sin más hipoglicemia.
4. **Rescates de la calculadora** (~5 al día). El stock no era la causa:
   - el 60 % ocurría con la glucosa real sobre 70 (ruido del sensor);
   - un tercio eran repeticiones del mismo episodio.

   Con 3 lecturas bajan a ~2,3 al día.

## En curso al escribir esto

- `python scripts/control_mpc/mpc_experiments.py --etapas realista --dias 10 --top-rescates 2`: confirmación en 300 días (semillas
  de evaluación) de las calculadoras y de las variantes «realistas» del MPC. Después,
  `--etapas realista_conf --solo "R1 realista, 3 lecturas"`.
- Luego, `python scripts/control_mpc/uva_gemelo.py --personas 5 --dias 10`: agrega a las 15 personas UVA/Padova la calculadora
  inteligente (3 lecturas) y los MPC R1 y «conservadora» realistas.
- Búsqueda (30 días, ya hecha):
  - la calculadora inteligente con 3 lecturas logra TIR 70,5 % y 2,3 rescates al día, contra 72,7 % y 5,0 de la
    anterior;
  - el «R1 realista, 3 lecturas» logra 69,3 % y 2,3 rescates;
  - la «conservadora realista, 3 lecturas» es la única que cumple todos los topes: 66,8 % y 1,5 rescates.

## Resultado de M32 (ya terminado)

**Mundo de Deichmann, 300 días** (topes: ≤ 2 rescates, ≤ 6 bolos y ≤ 3 colaciones al día):

- Calculadora inteligente (3 lecturas): TIR 69,5 %, 3,5 % bajo 70 y 2,3 rescates al día.
- R1 realista (3 lecturas): 68,7 %, 2,5 % y 2,1 rescates.
- Conservadora realista (3 lecturas): 66,3 %, 1,2 % y 1,4 rescates. Es la única que cumple todos los topes.
- R1 con la alarma normal: 72,7 %, 0,7 % y 3,2 rescates.

Hay un intercambio claro entre TIR y rescates.

**UVA/Padova, 15 personas, 150 días:**

- Conservadora realista: TIR 84,1 %, 2,4 % bajo 70 y 1,5 rescates al día.
- Reglas 500/1800: 79,6 %, 1,5 % y 2,2 rescates.
- Calculadora inteligente: 75,9 % y 1,0 rescate.
- R1 realista: 81,0 %, con 3,65 % bajo 70 (demasiado).

**Candidata por defecto: conservadora realista con 3 lecturas.** Cumple los topes en los dos mundos.

## M33: criterios unificados (resumen en `resultados/diseno_mpc/resultados_mpc_final.md`)

Las estrategias con nombre están en `mpc/presets.py`. `scripts/control_mpc/mpc_resumen_final.py` las compara en los dos mundos
con los mismos criterios.

**Mejor MPC hoy: «MPC realista · sin presupuesto TBR · rescates ≤ 1,5 · colaciones ≤ 2».** Es la conservadora
realista con ≤ 2 colaciones. Mira 5 h hacia adelante (de noche, hasta las 7:00) y tolera ≤ 4 % bajo 70 por decisión.

- **Mundo de Deichmann:** TIR 66,6 %, igual a las reglas 500/1800. Deja 1,4 % bajo 70 (las reglas, 3,1 %) y hace
  1,6 rescates al día (las reglas, 3,8).
- **UVA/Padova:** TIR 84,8 %, +5,2 puntos sobre las reglas 500/1800 (IC +2,5 a +8,5). Hace 1,8 rescates y 2
  colaciones al día.



- Elegir con el usuario el ajuste por defecto: R1 contra la versión conservadora, que es TBR ≤ 4 % por decisión, sin
  presupuesto diario de TBR ni alarma menos sensible, más stock y rescates. Luego actualizar `CURRENT_*`.
- PDF corto con los resultados de M32.
- Pasar la rama a `main`, con la aprobación del usuario.
- Ideas sin implementar:
  - ajustar el presupuesto a cada persona según su historial;
  - mejorar el efecto de la insulina en el gemelo;
  - afinar el filtro para UVA/Padova;
  - anticipar las comidas típicas antes de rescatar.

## Para reproducir

```bash
pip install -e ".[dev]" && pytest
python scripts/control_mpc/mpc_experiments.py --etapas realista --dias 10   # reanuda desde resultados/diseno_mpc/runs.csv
python scripts/control_mpc/uva_gemelo.py --personas 5 --dias 10             # cachea lo pesado en datos_locales/ (fuera de git)
```

Los datos de cada simulación están en `resultados/diseno_mpc/runs.csv` y `resultados/diseno_mpc/uva_gemelo/runs.csv`. Los reportes
completos están en `resultados/diseno_mpc/resultados_experimentos_mpc.md` y `resultados/diseno_mpc/resultados_uva_gemelo.md`.
