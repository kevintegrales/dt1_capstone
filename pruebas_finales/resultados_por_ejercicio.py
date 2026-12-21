"""MPC entregado contra la ★ realista, por perfil de ejercicio (cohorte) y por tipo de día (cohorte y mGIPsim).

Lee los runs.csv de las fases 1 y 2; no simula nada. Resultados simulados. Escribe
resultados/prueba_final/todo/por_ejercicio.md.

Uso: python pruebas_finales/resultados_por_ejercicio.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "resultados" / "prueba_final"
MPC = "MPC noche · 0,05 rescates · alarma 70"
STAR = {"cohorte": "Reglas 500/1800 · sin alarmas de noche", "mgipsim": "Habitual (titulada) · sin alarmas de noche"}
PERFIL = [("sedentario", "Sedentario"), ("moderado", "Moderado"), ("activo", "Activo")]
SESION = [("none", "Sin ejercicio"), ("aerobic_low", "Aeróbico suave"), ("aerobic_high", "Aeróbico intenso"),
          ("intervals", "Intervalos"), ("strength", "Fuerza")]
COLS = ["mundo", "variante", "paciente", "grupo", "sesion", "tir", "tbr70", "tbr54", "rescates", "alarmas_noche"]


def per_person(d):
    p = d.groupby(["variante", "paciente"]).agg(tir=("tir", "mean"), tbr70=("tbr70", "mean"), tbr54=("tbr54", "mean"),
                                                resc=("rescates", "mean"), desp=("desp", "mean")).reset_index()
    p["s1"] = (p.tbr70 <= 4) & (p.tbr54 <= 1)
    return p


def boot_ci(x, n=4000, seed=0):
    rng = np.random.default_rng(seed)
    x = np.asarray(x)
    m = rng.choice(x, (n, len(x))).mean(axis=1)
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def row(d, star):
    p = per_person(d)
    a = p[p.variante == MPC].set_index("paciente")
    b = p[p.variante == star].set_index("paciente")
    idx = a.index.intersection(b.index)
    a, b = a.loc[idx], b.loc[idx]
    dm, lo, hi = boot_ci(a.tir - b.tir)
    return dict(n=len(idx), tir=a.tir.mean(), tir_s=b.tir.mean(), d=dm, lo=lo, hi=hi, b70=a.tbr70.mean(),
                b70_s=b.tbr70.mean(), s1=100 * a.s1.mean(), s1_s=100 * b.s1.mean(), resc=a.resc.mean(),
                desp=100 * a.desp.mean())


def main():
    parts = sorted(DATA.glob("fase[12]/*_*-*/runs.csv"))
    df = pd.concat([pd.read_csv(p, usecols=COLS) for p in parts], ignore_index=True)
    df = df[df.mundo.isin(["cohorte", "mgipsim"])]
    df["desp"] = (df.alarmas_noche > 0).astype(float)
    df["perfil"] = df.grupo.str.split(" · ").str[1]
    blocks = []
    coh = df[df.mundo == "cohorte"]
    blocks.append(("Cohorte, por perfil de ejercicio de la persona", "cohorte",
                   [(lab, coh[coh.perfil == k]) for k, lab in PERFIL] + [("Todas", coh)]))
    blocks.append(("Cohorte, por tipo de día", "cohorte", [(lab, coh[coh.sesion == k]) for k, lab in SESION]))
    mg = df[df.mundo == "mgipsim"]
    blocks.append(("mGIPsim, por tipo de día", "mgipsim", [(lab, mg[mg.sesion == k]) for k, lab in SESION] + [("Todos", mg)]))

    md = ["# MPC entregado por perfil de ejercicio y tipo de día", "",
          "Generado por `pruebas_finales/resultados_por_ejercicio.py`. Simulado; fases 1 y 2. ★ = calculadora realista del mundo.",
          "Δ TIR pareado por persona, IC 95 % con remuestreo de personas. Por tipo de día, cada persona aporta sus días de",
          "ese tipo.", ""]
    for title, w, groups in blocks:
        md += [f"## {title}", "", "| Grupo | Personas | TIR MPC (★) | Bajo 70 MPC (★) | Δ TIR [IC] | S1 MPC (★) | Rescates | Noches desp. |",
               "|---|---|---|---|---|---|---|---|"]
        for lab, d in groups:
            r = row(d, STAR[w])
            md.append(f"| {lab} | {r['n']} | {r['tir']:.1f} ({r['tir_s']:.1f}) | {r['b70']:.2f} ({r['b70_s']:.2f}) | "
                      f"{r['d']:+.1f} [{r['lo']:+.1f}; {r['hi']:+.1f}] | {r['s1']:.0f} ({r['s1_s']:.0f}) | {r['resc']:.2f} | {r['desp']:.0f} |")
        md.append("")
    (DATA / "todo" / "por_ejercicio.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
