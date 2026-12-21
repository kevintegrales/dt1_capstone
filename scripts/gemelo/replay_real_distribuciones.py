"""R1, alternativa sin ajuste: ¿las personas simuladas se parecen a las reales en su control diario?

Compara, por día, TIR (70–180), bajo 70, bajo 54, sobre 250 y CV de las personas reales de la plataforma (días
válidos, la caché de ``scripts/gemelo/replay_real.py`` en ``datos_locales/``) con las personas simuladas de las fases 1 y 2
de las pruebas finales viviendo con su **terapia habitual titulada** (``Habitual (titulada)``), en cada mundo.

Cada persona aporta la mediana de sus días; la tabla muestra la mediana y el rango intercuartil entre personas. Al
repositorio llega solo ``resultados/gemelo_datos_reales/replay_real/distribuciones.md`` (agregados).

    python scripts/gemelo/replay_real_distribuciones.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

OUT = ROOT / "resultados" / "gemelo_datos_reales" / "replay_real" / "distribuciones.md"
FINAL = ROOT / "resultados" / "prueba_final"
METRICS = ("tir", "tbr70", "tbr54", "tar250", "cv")
LABELS = {"tir": "TIR 70–180 (%)", "tbr70": "bajo 70 (%)", "tbr54": "bajo 54 (%)", "tar250": "sobre 250 (%)",
          "cv": "CV (%)"}
HABITUAL = "Habitual (titulada)"


def day_metrics(g):
    g = np.asarray(g, dtype=float)
    return {"tir": 100 * np.mean((g >= 70) & (g <= 180)), "tbr70": 100 * np.mean(g < 70), "tbr54": 100 * np.mean(g < 54),
            "tar250": 100 * np.mean(g > 250), "cv": 100 * np.std(g) / np.mean(g)}


def real_people():
    from replay_real import load_person
    from t1dsim.data.mcp_client import MCPClient

    client = MCPClient()
    client.initialize()
    out = {}
    for p in client.call("listar_pacientes")["pacientes"]:
        days, _ = load_person(client, p["codigo"], p)
        rows = [day_metrics(d.cgm) for d in days if d.valid]
        if rows:
            out[p["codigo"]] = {k: float(np.median([r[k] for r in rows])) for k in METRICS} | {"dias": len(rows)}
    return out


def simulated():
    frames = [pd.read_csv(p, usecols=["mundo", "variante", "paciente", "grupo", "sesion", *METRICS])
              for p in sorted(FINAL.glob("fase[0-9]/*/runs.csv"))]
    df = pd.concat(frames, ignore_index=True)
    df = df[df["variante"] == HABITUAL]
    return df


def fmt_iqr(v):
    v = np.asarray(v, dtype=float)
    v = v[np.isfinite(v)]
    if not v.size:
        return "—"
    return f"{np.median(v):.1f} [{np.percentile(v, 25):.1f}–{np.percentile(v, 75):.1f}]"


def main():
    real = real_people()
    sim = simulated()
    lines = ["# Control diario: personas reales frente a las simuladas", "",
             "Generado por `scripts/gemelo/replay_real_distribuciones.py`. Cada persona aporta la mediana de sus días; se "
             f"muestra la mediana [p25–p75] entre personas. Simuladas: fases 1 y 2 de las pruebas finales con «{HABITUAL}» "
             "(días de evaluación, sensor simulado). Reales: días válidos de la plataforma.", "",
             "| Grupo | Personas | " + " | ".join(LABELS[k] for k in METRICS) + " |", "|---|---|" + "---|" * len(METRICS)]
    lines.append(f"| reales (plataforma) | {len(real)} | "
                 + " | ".join(fmt_iqr([r[k] for r in real.values()]) for k in METRICS) + " |")
    for world, label in (("cohorte", "cohorte (Deichmann)"), ("uva", "UVA/Padova"), ("mgipsim", "mGIPsim")):
        w = sim[sim["mundo"] == world]
        for subset, mask in (("todos", np.ones(len(w), bool)), ("adultos", ~w["grupo"].str.startswith("menor de 20").to_numpy())):
            per = w[mask].groupby("paciente")[list(METRICS)].median()
            lines.append(f"| {label}, {subset} | {len(per)} | " + " | ".join(fmt_iqr(per[k]) for k in METRICS) + " |")
    lines += ["", "Por persona real (mediana de sus días válidos):", "",
              "| Persona | Días | " + " | ".join(LABELS[k] for k in METRICS) + " |", "|---|---|" + "---|" * len(METRICS)]
    for code, r in real.items():
        lines.append(f"| {code} | {r['dias']} | " + " | ".join(f"{r[k]:.1f}" for k in METRICS) + " |")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
