# Población de las pruebas finales

Código: `mpc/poblacion.py`. Pruebas: `tests/test_poblacion.py`. Gráfico: artefacto «Perfiles simulados y Chile».

## Por qué no solo variaciones de los pacientes publicados

Hasta la Fase 6, cada persona simulada era una persona publicada con ±30 % en algunos parámetros. Eso explora
**alrededor** de cada una, no el espacio de perfiles, y deja huecos que cambian lo que se puede concluir:

- La cohorte de Deichmann salía de 5 niños y 1 adulto: el 83 % eran menores de 20 años.
- En mGIPsim todos pesaban 64–85 kg.
- Los carbohidratos del día casi no variaban: en UVA/Padova, 169–231 g para todos, y en mGIPsim, siempre 3 g/kg.
- Las personas simuladas eran un 51 % menores de 20. En Chile son ≈ 17 % de las personas con DT1.

Una población amplia es lo correcto para este trabajo, porque la pregunta es si el asistente sirve a **las personas
que lo usarían**, no a seis pacientes de un artículo. Hay tres condiciones para hacerlo bien:

1. **Plausible:** cada persona tiene que poder existir. Por eso se rechazan las combinaciones con una dosis diaria de
   insulina fuera de lo que se ve en personas reales de su edad.
2. **Declarada:** cada supuesto queda escrito abajo, con su fuente o como supuesto propio.
3. **Separada de lo anterior:** la población original sigue disponible (`--poblacion original`) y los resultados de
   las fases anteriores se reproducen igual.

Lo que **no** cambia: la fisiología de cada simulador (sus ecuaciones), los pacientes publicados como punto de
partida y la regla de que cada mundo es otro modelo.

## Cómo se arma cada persona

**Paso 1, covariables.** Las mismas para la persona `k` en los tres mundos:

| Covariable | Adultos | Menores de 20 | Fuente |
|---|---|---|---|
| Proporción | 2 de cada 3 | 1 de cada 3 (`k % 3 == 0`). En Chile son 17 %; se sobremuestrean para tener un subgrupo de tamaño útil y se reponderan en el análisis | IDF Atlas 2025: 42 558 personas con DT1 en Chile, 7 309 menores de 20 |
| Edad | normal(36; 13), recortada a 20–75 años | uniforme entre 6 y 19,9 años | adultos chilenos con DT1: 33 ± 13 años (Grassi et al. 2019) |
| Peso | IMC × talla². IMC normal(25,0; 5,1), recortado a 17–42. Talla normal(1,65; 0,09) m | mediana según la edad (21 kg a los 6 años, 63 kg a los 19), ± 20 % | IMC 25,0 ± 3,4 en 205 adultos chilenos con DT1 (Grassi et al. 2019), con 1,5 veces su desviación para explorar. En la población chilena general, 74 % tiene sobrepeso u obesidad (ENS 2016-17). La talla y las medianas por edad son supuestos |
| Carbohidratos del día | mediana 210 g, ± 25 %, recortado a 90–350 g | mediana 0,10 × (1000 + 100 × edad) g, ± 20 % | 45–50 % de la energía desde carbohidratos (ISPAD 2022). Es un supuesto declarado |
| Dosis diaria buscada | mediana 0,65 U/kg/día, ± 25 %; se acepta de 0,3 a 1,2 | mediana 0,9; se acepta de 0,5 a 1,5 | `docs/rangos_parametros.md` [19], [20]. Rango más ancho que lo típico para explorar |
| Perfil de ejercicio (cohorte) | sedentario, moderado o activo, rotando con `(k // 3) % 3` | igual | como en la Fase 6 |

**Paso 2, fisiología de cada simulador.**

| Mundo | Parte de | Qué se sortea | Filtro |
|---|---|---|---|
| Cohorte (Deichmann) | menores: uno de los 5 niños del artículo. Adultos: la población de Deichmann o HUPA-0027 | p1 y p3 (± 40 %; p3 ligado en parte a la dosis por kilo), Gb (± 12 mg/dL), peso, basal (45 % de la dosis diaria) y carbohidratos de las covariables | por construcción, la dosis está en su rango |
| UVA/Padova | niños (< 13 años), adolescentes o adultos del simulador, del grupo que corresponde | utilización (Vmx ± 45 %), producción (kp3 ± 35 %) y absorción (± 30 %). El peso es el de las covariables, a lo más el doble o la mitad del publicado | se rechaza si la basal de equilibrio da una dosis diaria fuera del rango de su edad |
| mGIPsim | uno de los 20 adultos del simulador. **Solo adultos**: el modelo es de adultos | sensibilidad (kb ± 45 %), producción (± 20 %), velocidad de la insulina (tmaxI ± 25 %) y de la comida (tmaxG ± 25 %). Volúmenes y producción escalados al peso | igual que UVA/Padova |

Resultado, con 300 personas por mundo (percentiles 5–95):

| | Cohorte | UVA/Padova | mGIPsim |
|---|---|---|---|
| Menores de 20 | 33 % | 33 % | 0 % |
| Peso, adultos | 48–97 kg | 48–97 kg | 47–98 kg |
| Peso, menores | 21–74 kg | 21–74 kg | — |
| Dosis diaria, adultos | 0,43–0,91 U/kg/día | 0,59–0,93 | 0,36–1,13 |
| Dosis diaria, menores | 0,60–1,36 | 0,55–0,96 | — |
| Carbohidratos | 128–334 g/día | 128–334 | 134–317 |

**Composición total:** 22 % menores de 20, cerca del 17 % de Chile. Los resultados se reportan por grupo de edad y
reponderados a la composición de Chile (`METAS.md`, sección 6).

## Semillas

La población amplia usa semillas propias: evaluación desde 20 000 000 y ajuste desde 40 000 000. No tocan las de las
fases anteriores, ni la titulación ni el historial (≈ 0,7–7,7 millones), y el ajuste nunca coincide con la evaluación
(`tests/test_poblacion.py`).

## Lo que la población todavía no cubre

- **Velocidad de la insulina en la cohorte:** es la misma que la del gemelo. Por eso la cohorte sigue siendo el
  mundo optimista. En mGIPsim sí varía.
- **Niños en mGIPsim:** el modelo es de adultos.
- Fenómeno del alba, gastroparesia, embarazo, adultos mayores de 75 y obesidad severa (IMC > 42).
- La conducta (errores al contar carbohidratos, bolos olvidados) no es parte de la población: son pruebas de
  robustez aparte (`REVISION.md`, sección 4).

## Fuentes

- Grassi B, Tapia L, Aracena I, Astudillo R, Kara F, Aliste M, Onetto MT, Matamala P. *Características clínicas,
  esquemas de tratamiento, grado de control y variables asociadas a este en una cohorte de adultos con diabetes
  mellitus tipo 1 en un centro terciario.* Rev Med Chile 2019; 147: 451-457. 205 adultos: edad 33 ± 13 años,
  IMC 25,0 ± 3,4, HbA1c 8,01 ± 1,67 %, 29 % con HbA1c ≤ 7 %, 82 % con múltiples inyecciones, 24 % con monitor flash.
- Ministerio de Salud de Chile. *Encuesta Nacional de Salud 2016-2017, primeros resultados* (estado nutricional:
  39,8 % sobrepeso, 31,2 % obesidad, 3,2 % obesidad mórbida).
- International Diabetes Federation. *IDF Diabetes Atlas*, 11.ª ed. (2025), Chile.
- `docs/rangos_parametros.md`: dosis diaria por edad y fracción basal.
