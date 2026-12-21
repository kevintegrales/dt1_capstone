# Modelos entrenados del aprendizaje reforzado

| Carpeta | Qué es |
|---|---|
| `v1` | Primera política, entrenada con 6 pacientes |
| `v2` | `v1` con 100 pacientes más. Tiene un error de normalización; se conserva porque aparece en las tablas |
| `v3` | `v1` con penalizaciones por paciente |
| `v4` | `v1` con la población, corregida |
| `v1k`, `preset0` a `preset4` | Variantes exploratorias; los `preset` son una política por tipo de paciente |

Cada carpeta tiene `final.zip` (la red), `final_vecnorm.pkl` (normalización), `final_lambdas.json` (penalizaciones) y
`args.json` (cómo se entrenó). Detalle: [`resultados/rl/resultados_rl.md`](../resultados/rl/resultados_rl.md).

Los `.pkl` pueden ejecutar código al abrirse: conviene cargar solo los de este repositorio.
