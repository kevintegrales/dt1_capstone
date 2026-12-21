"""Objetivo específico del Informe de Avance (secc. 2), medido por persona en la prueba final.

Para cada persona (promedio de sus 30 días): bajo 70 < 4 % del tiempo y sobre 180 < 25 % del tiempo
(ADA, Standards of Care 2026). Lee los runs.csv de las fases 1 y 2; no simula nada. Resultados simulados.
Escribe resultados/prueba_final/todo/objetivo_especifico.md.

Uso: python pruebas_finales/objetivo_especifico.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "resultados" / "prueba_final"
OUT = DATA / "todo" / "objetivo_especifico.md"
MUNDOS = {"cohorte": "Cohorte (Deichmann)", "uva": "UVA/Padova", "mgipsim": "mGIPsim"}
ENTREGADO = "MPC noche · 0,05 rescates · alarma 70"
STAR = {"cohorte": "Reglas 500/1800 · sin alarmas de noche",          # ★ realista de cada mundo (analisis.md, T1)
        "uva": "Habitual (titulada) · sin alarmas de noche",
        "mgipsim": "Habitual (titulada) · sin alarmas de noche"}
ORDEN = [ENTREGADO, "MPC final", "Reglas 500/1800 · sin alarmas de noche", "Reglas 500/1800",
         "Habitual (titulada) · sin alarmas de noche", "Habitual (titulada)",
         "Calculadora inteligente anclada · sin alarmas de noche", "Calculadora inteligente anclada",
         "Calculadora inteligente", "Política base del MPC (anclada)", "Calculadora calibrada + stock", "Reglas 500/1500"]


def wilson(k, n, z=1.96):
    ph = k / n
    d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d
    h = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def main():
    cols = ["mundo", "variante", "paciente", "tbr70", "tar180"]
    parts = sorted(DATA.glob("fase[12]/*_*-*/runs.csv"))
    df = pd.concat([pd.read_csv(p, usecols=cols) for p in parts], ignore_index=True)
    p = df.groupby(["mundo", "variante", "paciente"])[["tbr70", "tar180"]].mean().reset_index()
    p["hipo"] = p.tbr70 < 4
    p["hiper"] = p.tar180 < 25
    p["ambos"] = p.hipo & p.hiper
    lines = ["# Objetivo específico del Informe de Avance, por persona", "",
             "Generado por `pruebas_finales/objetivo_especifico.py`. Resultados **simulados**: fases 1 y 2, 300 personas por",
             "mundo, 30 días de evaluación cada una. Una persona cumple si el promedio de sus días tiene bajo 70 < 4 % y",
             "sobre 180 < 25 % del tiempo (Informe de Avance, secc. 2; ADA, Standards of Care 2026). Intervalo de Wilson",
             "al 95 %. ★ = calculadora realista del mundo.", ""]
    for w, name in MUNDOS.items():
        lines += [f"## {name}", "", "| Estrategia | Personas | Bajo 70 < 4 % | Sobre 180 < 25 % | Ambos [IC 95 %] | Sobre 180 medio |",
                  "|---|---|---|---|---|---|"]
        for v in ORDEN:
            q = p[(p.mundo == w) & (p.variante == v)]
            n, k = len(q), int(q.ambos.sum())
            lo, hi = wilson(k, n)
            label = v + (" ★" if v == STAR[w] else "") + (" (entregado)" if v == ENTREGADO else "")
            lines.append(f"| {label} | {n} | {100 * q.hipo.mean():.0f} % | {100 * q.hiper.mean():.0f} % | "
                         f"{100 * k / n:.0f} % [{lo:.0f}; {hi:.0f}] | {q.tar180.mean():.1f} % |")
        lines.append("")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
