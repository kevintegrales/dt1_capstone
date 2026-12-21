"""Conclusión de las pruebas finales (fases 1 y 2): tablas y figuras de ``resultados/prueba_final/resultados_pruebas_finales.md``.

Solo lee los CSV que ya existen (no simula nada):
    resultados/prueba_final/fase{1,2}/<mundo>_<desde>-<hasta>/{runs,gemelo}.csv

    python pruebas_finales/resultados_pruebas_finales.py            # imprime las tablas y guarda las figuras

Aplica las metas de ``pruebas_finales/METAS.md`` (mismas reglas que ``pruebas_finales/analizar.py``):
la persona es la unidad, Δ pareados con IC 95 % que remuestrean personas completas y Wilson para proporciones.
Figuras: ``resultados/prueba_final/figuras/pruebas_finales_*.png``. Todo es **simulado**.
"""

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import _style as st  # noqa: E402
from _style import plt  # noqa: E402

st.FIG_DIR = ROOT / "resultados" / "prueba_final" / "figuras"

DATA = ROOT / "resultados" / "prueba_final"
WORLDS = ("cohorte", "uva", "mgipsim")
WNAME = {"cohorte": "Cohorte (Deichmann)", "uva": "UVA/Padova", "mgipsim": "mGIPsim"}
FINAL = "MPC final"
NIGHT = "MPC noche · 0,05 rescates · alarma 70"          # elegida con la fase 1 (METAS.md 7.5)
NIGHT_DEF = "MPC noche · 0,1 rescates · alarma 70"       # valores por defecto de T12
BASE = "Política base del MPC (anclada)"
HAB = "Habitual (titulada)"
CALC_A = "Calculadora inteligente anclada"
REAL = "sin alarmas de noche"
REALISTIC = [f"{HAB} · {REAL}", f"{CALC_A} · {REAL}", f"Reglas 500/1800 · {REAL}"]
EXERCISE = ("aerobic_low", "aerobic_high", "intervals", "strength")
SESSION = {"none": "sin ejercicio", "aerobic_low": "aeróbico suave", "aerobic_high": "aeróbico intenso",
           "intervals": "intervalos", "strength": "fuerza"}
CHILE = {"menor de 20": 0.17, "adulto": 0.83}
NBOOT = 4000
COLS = ["tir", "tbr70", "tbr54", "tar180", "tar250", "rescates", "inyecciones", "ingestas"]


# ---------------------------------------------------------------------------- datos
def load():
    parts = sorted(DATA.glob("fase[12]/*_*-*/runs.csv"))
    df = pd.concat([pd.read_csv(p).assign(fase=p.parts[-3]) for p in parts], ignore_index=True)
    df["edad"] = np.where(df.grupo.str.startswith("menor"), "menor de 20", "adulto")
    df["perfil"] = df.grupo.str.split(" · ").str[1]
    df["desp"] = (df.alarmas_noche > 0).astype(float)
    gem = pd.concat([pd.read_csv(p) for p in sorted(DATA.glob("fase[12]/*_*-*/gemelo.csv"))], ignore_index=True)
    return df, gem


def per_person(d):
    """Promedios por persona y estrategia (la persona es la unidad de METAS.md)."""
    agg = {c: (c, "mean") for c in COLS}
    agg.update(desp=("desp", "mean"), ev54=("evento54_noche", "mean"), dias=("tir", "size"),
               edad=("edad", "first"), perfil=("perfil", "first"), fase=("fase", "first"))
    p = d.groupby(["mundo", "variante", "paciente"]).agg(**agg).reset_index()
    p["colaciones"] = p.ingestas - p.rescates
    p["s1"] = (p.tbr70 <= 4) & (p.tbr54 <= 1)
    return p


def wilson(k, n, z=1.96):
    if n == 0:
        return float("nan"), float("nan")
    q = k / n
    d = 1 + z * z / n
    c = (q + z * z / (2 * n)) / d
    h = z * math.sqrt(q * (1 - q) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def summary(p):
    n, ok = len(p), int(p.s1.sum())
    lo, hi = wilson(ok, n)
    s = {k: float(p[k].mean()) for k in ("tir", "tbr70", "tbr54", "tar180", "tar250", "rescates", "inyecciones",
                                          "colaciones")}
    s.update(n=n, s2=100 * ok / n, s2_lo=lo, s2_hi=hi, desp=100 * p.desp.mean(), ev54=100 * p.ev54.mean(),
             tir70=100 * (p.tir > 70).mean())
    s["S1"] = s["tbr70"] <= 4 and s["tbr54"] <= 1
    s["S2"] = s["s2"] >= 95 and s["s2_lo"] >= 90
    s["S3"] = s["ev54"] <= 8.5
    s["N1"] = s["S1"] and s["S2"] and s["S3"]
    s["C123"] = s["rescates"] <= 2 and s["inyecciones"] <= 6 and s["colaciones"] <= 3
    s["C4"] = s["desp"] <= 10
    return s


def pivot(pp, world, metric):
    return pp[pp.mundo == world].pivot(index="paciente", columns="variante", values=metric)


def boot(values, stat=np.mean, seed=0, strata=None, weights=None):
    """IC 95 % remuestreando personas (con estratos por edad y pesos de Chile si se piden)."""
    rng = np.random.default_rng(seed)
    v = np.asarray(values, float)
    if strata is None:
        est = stat(v)
        bs = [stat(v[rng.integers(len(v), size=len(v))]) for _ in range(NBOOT)]
    else:
        strata = np.asarray(strata)
        groups = {g: v[strata == g] for g in weights}
        est = sum(weights[g] * stat(x) for g, x in groups.items())
        bs = [sum(weights[g] * stat(x[rng.integers(len(x), size=len(x))]) for g, x in groups.items())
              for _ in range(NBOOT)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return float(est), float(lo), float(hi)


def fmt(d, nd=1):
    return f"{d[0]:+.{nd}f} [{d[1]:+.{nd}f}; {d[2]:+.{nd}f}]"


def star_realistic(pp, world):
    """Igual que analizar.py (bench.best_calculator con carga): entre las 3 sin alarmas, las que cumplen S1 en
    promedio y C1–C3 → la de más TIR; si ninguna, la de menos bajo 70."""
    ss = {v: summary(pp[(pp.mundo == world) & (pp.variante == v)]) for v in REALISTIC}
    ok = [v for v in REALISTIC if ss[v]["S1"] and ss[v]["C123"]]
    return max(ok, key=lambda v: ss[v]["tir"]) if ok else min(REALISTIC, key=lambda v: ss[v]["tbr70"])


def mdtable(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def yn(b):
    return "sí" if b else "**no**"


# ---------------------------------------------------------------------------- 1. veredicto
def verdict(pp, world, star, variant, subset=None):
    q = pp[(pp.mundo == world)] if subset is None else pp[(pp.mundo == world) & subset]
    s = summary(q[q.variante == variant])
    ss = summary(q[q.variante == star])
    tir = q.pivot(index="paciente", columns="variante", values="tir")
    gt = q.pivot(index="paciente", columns="variante", values="tir").gt(70)
    e1 = boot(tir[variant] - tir[star])
    e2 = boot((gt[variant].astype(float) - gt[star].astype(float)) * 100)
    e3 = boot(tir[variant] - tir[BASE])
    edad = q[q.variante == variant].set_index("paciente").edad.reindex(tir.index)
    e1cl = boot(tir[variant] - tir[star], strata=edad, weights=CHILE) if edad.nunique() == 2 else None
    lvl2 = s["C123"] and s["C4"]
    return s, ss, e1, e2, e3, e1cl, lvl2


def section_verdict(pp):
    rows, explo = [], []
    for fase_name, subset in (("fases 1 + 2", None), ("solo fase 2", pp.fase == "fase2")):
        for w in WORLDS:
            star = star_realistic(pp if subset is None else pp[subset], w)
            for v in (FINAL, NIGHT):
                s, ss, e1, e2, e3, e1cl, lvl2 = verdict(pp, w, star, v, subset)
                nivel = "1 ✗" if not s["N1"] else ("2 ✗ (solo C4)" if s["C123"] and not s["C4"] else
                                                     ("2 ✗" if not lvl2 else "3"))
                rows.append([fase_name, WNAME[w], v.replace("MPC noche · 0,05 rescates · alarma 70", "MPC noche ★"),
                             s["n"], f"{s['tbr70']:.2f} / {s['tbr54']:.2f}",
                             f"{s['s2']:.0f} [{s['s2_lo']:.0f}; {s['s2_hi']:.0f}]", f"{s['ev54']:.1f}",
                             f"{s['rescates']:.2f} / {s['inyecciones']:.1f} / {s['colaciones']:.1f}",
                             f"{s['desp']:.0f}", nivel])
                e1_ok = e1[1] > -2
                explo.append([fase_name, WNAME[w], v.replace("MPC noche · 0,05 rescates · alarma 70", "MPC noche ★"),
                              star.replace(f" · {REAL}", " (s/a)"), f"{s['tir']:.1f} vs {ss['tir']:.1f}", fmt(e1),
                              ("no inferior" + (" y mejor" if e1[1] > 0 else "")) if e1_ok else "no demuestra",
                              f"{s['tir70']:.0f} vs {ss['tir70']:.0f} ({fmt(e2, 0)})", fmt(e3),
                              fmt(e1cl) if e1cl else "—",
                              "no se juzga (nivel 1 ✗)" if not s["N1"] else "exploratorio"])
    print("\n### Veredicto (nivel alcanzado)\n")
    print(mdtable(["Datos", "Mundo", "Estrategia", "Personas", "Bajo 70 / bajo 54 (%)", "S2 % [IC]",
                   "Noches evento < 54 (%)", "Rescates / bolos / colaciones", "Noches con despertar (%)",
                   "Se detiene en"], rows))
    print("\n### Nivel 3 si se ignora C4 (exploratorio)\n")
    print(mdtable(["Datos", "Mundo", "Estrategia", "★ realista", "TIR MPC vs ★", "E1 Δ TIR [IC]", "E1",
                   "E2 % TIR > 70 (Δ [IC])", "E3 Δ vs base [IC]", "E1 Chile [IC]", "Estado"], explo))


def section_star(pp):
    print("\n### Comparadores (★ realista y calculadoras), fases 1 + 2\n")
    rows = []
    for w in WORLDS:
        star = star_realistic(pp, w)
        for v in REALISTIC + [HAB, CALC_A, BASE, FINAL, NIGHT]:
            s = summary(pp[(pp.mundo == w) & (pp.variante == v)])
            rows.append([WNAME[w], v + (" ★" if v == star else ""), f"{s['tir']:.1f}", f"{s['tbr70']:.2f}",
                         f"{s['tbr54']:.2f}", f"{s['s2']:.0f} [{s['s2_lo']:.0f}; {s['s2_hi']:.0f}]",
                         f"{s['ev54']:.1f}", f"{s['desp']:.0f}", yn(s["N1"])])
    print(mdtable(["Mundo", "Estrategia", "TIR", "Bajo 70", "Bajo 54", "S2 % [IC]", "Noches ev. < 54",
                   "Noches desp.", "Nivel 1"], rows))


# ---------------------------------------------------------------------------- 2. despertares
def night_breakdown(df):
    d = df.copy()
    esp = d.despertares_espontaneos
    resc_mpc = d.rescates_noche - esp            # alarmas de la estrategia que terminan en rescate
    chk = d.alarmas_noche - d.rescates_noche     # alarmas sin rescate (solo revisar)
    d["n_esp"] = esp > 0
    d["n_resc_prev"] = ~d.n_esp & (resc_mpc > 0) & (d.gmin_noche >= 70)
    d["n_resc_bajo"] = ~d.n_esp & (resc_mpc > 0) & (d.gmin_noche < 70)
    d["n_chk"] = ~d.n_esp & (resc_mpc <= 0) & (chk > 0)
    d["n_ev"] = d.evento54_noche > 0
    d["n_ev_o_desp"] = d.n_ev | (d.alarmas_noche > 0)
    d["col_dormir"] = d.colacion_dormir > 0
    return d


def section_night(df, pp):
    d = night_breakdown(df)
    out, figdata = [], {}
    for w in WORLDS:
        star = star_realistic(pp, w)
        for v in (star, HAB, FINAL, NIGHT):
            g = d[(d.mundo == w) & (d.variante == v)]
            per = g.groupby("paciente").desp.mean()
            r = {k: 100 * g[k].mean() for k in ("desp", "n_esp", "n_resc_prev", "n_resc_bajo", "n_chk", "n_ev",
                                                 "n_ev_o_desp", "col_dormir")}
            r.update(alarmas100=100 * g.alarmas_noche.mean(), tbr70n=g.tbr70_noche.mean(),
                     pers_ok=100 * (per <= 0.10).mean(), med=100 * per.median(),
                     g_dormir=g.colacion_dormir[g.colacion_dormir > 0].mean() if g.col_dormir.any() else 0.0)
            figdata[(w, v)] = r
            out.append([WNAME[w], v + (" ★" if v == star else ""), f"{r['desp']:.0f}", f"{r['n_esp']:.1f}",
                        f"{r['n_resc_prev']:.1f}", f"{r['n_resc_bajo']:.1f}", f"{r['n_chk']:.1f}",
                        f"{r['alarmas100']:.0f}", f"{r['n_ev']:.1f}", f"{r['n_ev_o_desp']:.0f}", f"{r['tbr70n']:.2f}",
                        f"{r['col_dormir']:.0f} % ({r['g_dormir']:.0f} g)", f"{r['pers_ok']:.0f} % (mediana {r['med']:.0f} %)"])
    print("\n### Noches con despertar, por causa (% de las noches)\n")
    print(mdtable(["Mundo", "Estrategia", "Noches con despertar", "Espontáneo (≥ 20 min < 54)",
                   "Alarma + rescate, sangre ≥ 70 toda la noche", "Alarma + rescate, sangre < 70", "Alarma sin rescate",
                   "Despertares / 100 noches", "Noches con evento < 54", "Despertar o evento < 54",
                   "Bajo 70 nocturno (% tiempo)", "Colación al dormir (noches, g)", "Personas con ≤ 10 % (mediana)"],
                  out))
    # MPC noche: despertar según el tipo de día (ejercicio la tarde anterior)
    rows = []
    for w in ("cohorte", "mgipsim"):
        g = d[(d.mundo == w) & (d.variante == NIGHT)]
        rows.append([WNAME[w]] + [f"{100 * g[g.sesion == s].desp.mean():.0f}" for s in SESSION])
    print("\n### MPC noche ★: noches con despertar según el tipo de día (%)\n")
    print(mdtable(["Mundo"] + list(SESSION.values()), rows))
    return figdata


# ---------------------------------------------------------------------------- 3. R2
def section_twin(pp, gem):
    res = {}
    print("\n### R2: calidad del gemelo y ganancia del MPC noche ★ (Spearman ρ por persona)\n")
    rows = []
    for w in WORLDS:
        star = star_realistic(pp, w)
        tir, s1 = pivot(pp, w, "tir"), pivot(pp, w, "s1")
        x = pd.DataFrame({"g_star": tir[NIGHT] - tir[star], "g_base": tir[NIGHT] - tir[BASE],
                          "g_hab": tir[NIGHT] - tir[HAB], "s1": s1[NIGHT].astype(bool),
                          "s1_star": s1[star].astype(bool), "s1_hab": s1[HAB].astype(bool),
                          "s1_calc": s1[CALC_A].astype(bool)})
        x = x.join(gem[gem.mundo == w].set_index("paciente")[["rmsd_ajuste", "icr_gemelo_rel", "cf_gemelo_rel"]])
        x["desajuste"] = np.abs(np.log(x.icr_gemelo_rel)) + np.abs(np.log(x.cf_gemelo_rel))
        res[w] = x
        for c, lab in (("rmsd_ajuste", "RMSD del ajuste (mg/dL)"), ("icr_gemelo_rel", "ICR gemelo / receta"),
                       ("cf_gemelo_rel", "CF gemelo / receta"), ("desajuste", "|log ICR| + |log CF|")):
            if x[c].notna().sum() < 10:
                continue
            r = [spearmanr(x[c], x[k])[0] for k in ("g_star", "g_base", "s1")]
            rows.append([WNAME[w], lab, f"{x[c].median():.2f}", f"{r[0]:+.2f}", f"{r[1]:+.2f}", f"{r[2]:+.2f}",
                         f"{x[c][~x.s1].median():.2f}" if (~x.s1).any() else "—", f"{x[c][x.s1].median():.2f}"])
    print(mdtable(["Mundo", "Calidad del gemelo", "Mediana", "ρ con Δ TIR vs ★", "ρ con Δ TIR vs base",
                   "ρ con cumplir S1", "Mediana en quienes fallan S1", "Mediana en quienes cumplen"], rows))
    for w in ("uva", "mgipsim"):
        x = res[w].copy()
        x["q"] = pd.qcut(x.rmsd_ajuste, 4, labels=["Q1 (mejor)", "Q2", "Q3", "Q4 (peor)"])
        t = x.groupby("q", observed=True).agg(rmsd=("rmsd_ajuste", "median"), n=("s1", "size"), s1=("s1", "mean"),
                                              gs=("g_star", "mean"), gb=("g_base", "mean"))
        print(f"\n#### {WNAME[w]}: por cuartil del RMSD del ajuste\n")
        print(mdtable(["Cuartil", "RMSD mediano", "Personas", "Cumplen S1 (MPC noche)", "Δ TIR vs ★", "Δ TIR vs base"],
                      [[q, f"{r.rmsd:.1f}", r.n, f"{100 * r.s1:.0f} %", f"{r.gs:+.1f}", f"{r.gb:+.1f}"]
                       for q, r in t.iterrows()]))
    x = res["mgipsim"]
    print("\n#### mGIPsim: ¿quiénes fallan S1 con el MPC noche ★?\n")
    f = ~x.s1
    print(mdtable(["Fallan S1 con MPC noche", "también con la ★ realista", "también con la habitual (con alarmas)",
                   "también con la calculadora anclada"],
                  [[int(f.sum()), int((f & ~x.s1_star).sum()), int((f & ~x.s1_hab).sum()),
                    int((f & ~x.s1_calc).sum())]]))
    rows = []
    for thr in (14.0, 14.5, 15.0, 15.5, 16.0, 17.0, 18.0, None):
        keep = x.rmsd_ajuste <= thr if thr else pd.Series(True, index=x.index)
        k, n = int(x.s1[keep].sum()), int(keep.sum())
        lo, hi = wilson(k, n)
        comb_h = np.where(keep, x.s1, x.s1_hab).mean()
        comb_c = np.where(keep, x.s1, x.s1_calc).mean()
        rows.append([f"≤ {thr}" if thr else "todas", f"{100 * n / len(x):.0f} %", f"{100 * k / n:.0f} % [{lo:.0f}; {hi:.0f}]",
                     f"{100 * comb_c:.0f} %", f"{100 * comb_h:.0f} %"])
    print("\n#### mGIPsim: regla «MPC solo si el gemelo pasa» con umbral en el RMSD del ajuste (exploratorio)\n")
    print(mdtable(["RMSD ≤", "Personas que usan el MPC", "De ellas cumplen S1 [IC]",
                   "Todas: MPC o calculadora anclada", "Todas: MPC o habitual (con alarmas)"], rows))
    # S2 de todas las estrategias en mGIPsim: ¿alguna llega al 95 %?
    rows = []
    for v in sorted(pp[pp.mundo == "mgipsim"].variante.unique()):
        q = pp[(pp.mundo == "mgipsim") & (pp.variante == v)]
        if len(q) < 300:
            continue
        s = summary(q)
        rows.append((s["s2"], [v, f"{s['s2']:.0f} [{s['s2_lo']:.0f}; {s['s2_hi']:.0f}]", f"{s['tir']:.1f}"]))
    print("\n#### mGIPsim: % de personas que cumplen S1, todas las estrategias con 300 personas (mejores 6)\n")
    print(mdtable(["Estrategia", "S2 % [IC]", "TIR"], [r for _, r in sorted(rows, reverse=True)[:6]]))
    return res


# ---------------------------------------------------------------------------- 4. subgrupos
def sub_row(pp, w, star, mask, label):
    q = pp[(pp.mundo == w) & mask]
    s, ss = summary(q[q.variante == NIGHT]), summary(q[q.variante == star])
    tir = q.pivot(index="paciente", columns="variante", values="tir")
    d = boot(tir[NIGHT] - tir[star])
    return [WNAME[w], label, s["n"], f"{s['tir']:.1f}", f"{s['tbr70']:.2f} / {s['tbr54']:.2f}",
            f"{s['s2']:.0f} [{s['s2_lo']:.0f}; {s['s2_hi']:.0f}]", f"{ss['s2']:.0f}", f"{s['desp']:.0f}", fmt(d)], d


def section_subgroups(df, pp):
    rows, forest = [], []
    for w in ("cohorte", "uva"):
        star = star_realistic(pp, w)
        for g in ("menor de 20", "adulto"):
            r, d = sub_row(pp, w, star, pp.edad == g, g)
            rows.append(r)
            forest.append((f"{WNAME[w]} · {g}", d))
    star = star_realistic(pp, "cohorte")
    for g in ("sedentario", "moderado", "activo"):
        r, d = sub_row(pp, "cohorte", star, pp.perfil == g, f"perfil {g}")
        rows.append(r)
        forest.append((f"Cohorte · {g}", d))
    print("\n### Subgrupos: MPC noche ★ contra la ★ realista (por persona)\n")
    print(mdtable(["Mundo", "Subgrupo", "Personas", "TIR", "Bajo 70 / bajo 54", "S2 % [IC]", "S2 ★ %",
                   "Noches desp. %", "Δ TIR vs ★ [IC]"], rows))
    # mGIPsim por tipo de sesión: promedio por persona en sus 6 días de ese tipo
    star = star_realistic(pp, "mgipsim")
    m = df[(df.mundo == "mgipsim") & df.variante.isin([NIGHT, star])]
    rows = []
    for s, lab in SESSION.items():
        q = per_person(m[m.sesion == s])
        a, b = summary(q[q.variante == NIGHT]), summary(q[q.variante == star])
        t = q.pivot(index="paciente", columns="variante", values="tir")
        t70 = q.pivot(index="paciente", columns="variante", values="tbr70")
        d, d70 = boot(t[NIGHT] - t[star]), boot(t70[NIGHT] - t70[star])
        rows.append([lab, f"{a['tir']:.1f} vs {b['tir']:.1f}", fmt(d), f"{a['tbr70']:.2f} vs {b['tbr70']:.2f}", fmt(d70, 2),
                     f"{a['tbr54']:.2f}", f"{a['s2']:.0f} vs {b['s2']:.0f}", f"{a['desp']:.0f}"])
        forest.append((f"mGIPsim · {lab}", d))
    print("\n### mGIPsim por tipo de día (6 días por persona y tipo): MPC noche ★ contra la ★ realista\n")
    print(mdtable(["Tipo de día", "TIR MPC vs ★", "Δ TIR [IC]", "Bajo 70 MPC vs ★", "Δ bajo 70 [IC]", "Bajo 54 MPC",
                   "% personas S1 en esos días (MPC vs ★)", "Noches desp. MPC %"], rows))
    # cohorte: tipo de día también (el ejercicio es lo que el gemelo no conoce)
    star = star_realistic(pp, "cohorte")
    m = df[(df.mundo == "cohorte") & df.variante.isin([NIGHT, star])]
    rows = []
    for s, lab in SESSION.items():
        q = per_person(m[m.sesion == s])
        a, b = summary(q[q.variante == NIGHT]), summary(q[q.variante == star])
        rows.append([lab, a["n"], f"{a['tir']:.1f} vs {b['tir']:.1f}", f"{a['tbr70']:.2f} vs {b['tbr70']:.2f}",
                     f"{a['desp']:.0f} vs {b['desp']:.0f}"])
    print("\n### Cohorte por tipo de día: MPC noche ★ contra la ★ realista\n")
    print(mdtable(["Tipo de día", "Personas con ese día", "TIR", "Bajo 70", "Noches desp. %"], rows))
    # Chile
    rows = []
    for w in ("cohorte", "uva"):
        star = star_realistic(pp, w)
        for v in (FINAL, NIGHT):
            q = pp[(pp.mundo == w) & (pp.variante == v)].set_index("paciente")
            tir = pivot(pp, w, "tir")
            e = q.edad.reindex(tir.index)
            t70 = boot(q.tbr70.reindex(tir.index), strata=e, weights=CHILE)
            t54 = boot(q.tbr54.reindex(tir.index), strata=e, weights=CHILE)
            s2 = boot(q.s1.reindex(tir.index).astype(float) * 100, strata=e, weights=CHILE)
            e1 = boot(tir[v] - tir[star], strata=e, weights=CHILE)
            raw = summary(q.reset_index())
            rows.append([WNAME[w], v.replace(NIGHT, "MPC noche ★"), f"{raw['tbr70']:.2f} → {t70[0]:.2f}",
                         f"{raw['tbr54']:.2f} → {t54[0]:.2f}", f"{raw['s2']:.1f} → {s2[0]:.1f} [{s2[1]:.1f}; {s2[2]:.1f}]",
                         fmt(boot(tir[v] - tir[star])) + " → " + fmt(e1)])
    print("\n### Reponderado a Chile (83 % adultos): sin reponderar → reponderado\n")
    print(mdtable(["Mundo", "Estrategia", "Bajo 70 (S1)", "Bajo 54 (S1)", "S2 % [IC]", "E1 Δ TIR vs ★ [IC]"], rows))
    return forest


# ---------------------------------------------------------------------------- 5. exploratorias
def section_explo(df, pp):
    """Δ pareado de cada variante contra su referencia natural, en las personas y días que tienen ambas."""
    tests = [
        ("T2", "MPC mejor", FINAL, None), ("T3", "MPC final · ≤ 0,1 rescates nocturnos", FINAL, None),
        ("T4", "MPC final · ejercicio 180 min antes", FINAL, EXERCISE),
        ("T4", "MPC final · ejercicio 45 min antes", FINAL, EXERCISE),
        ("T4", "MPC final · ejercicio sin anunciar", FINAL, EXERCISE),
        ("T4", f"{CALC_A} · ejercicio sin anunciar", CALC_A, EXERCISE),
        ("T5", "MPC final · ejercicio solo hora y tipo", FINAL, EXERCISE),
        ("T6", "MPC final · sesión no ocurre", FINAL, EXERCISE), ("T6", "MPC final · sesión se atrasa", FINAL, EXERCISE),
        ("T6", f"{CALC_A} · sesión no ocurre", CALC_A, EXERCISE),
        ("T7", "MPC final · TBR ≤ 6 %", FINAL, None), ("T7", "MPC final · TBR ≤ 8 %", FINAL, None),
        ("T8", "MPC final · comidas irregulares", FINAL, None), ("T8", f"{CALC_A} · comidas irregulares", CALC_A, None),
        ("T9", "MPC final · sensor peor", FINAL, None), ("T9", f"{CALC_A} · sensor peor", CALC_A, None),
        ("T11", NIGHT, FINAL, None),
        ("T12", "MPC noche · ≤ 1 rescate", NIGHT_DEF, None), ("T12", "MPC noche · ≤ 2 rescates", NIGHT_DEF, None),
        ("T12", "MPC noche · 1 colación", NIGHT_DEF, None), ("T12", "MPC noche · 3 colaciones", NIGHT_DEF, None),
        ("T12", "MPC noche · 4 comidas", NIGHT_DEF, None), ("T12", "MPC noche · dormir 23:30", NIGHT_DEF, None),
    ]
    rows = []
    key = ["paciente", "seed"]
    for w in WORLDS:
        dw = df[df.mundo == w]
        for tid, v, ref, sess in tests:
            a = dw[dw.variante == v]
            if a.empty:
                continue
            b = dw[dw.variante == ref]
            if sess:
                a, b = a[a.sesion.isin(sess)], b[b.sesion.isin(sess)]
            m = a.merge(b, on=key, suffixes=("", "_r"))
            per = m.assign(dt=m.tir - m.tir_r, d70=m.tbr70 - m.tbr70_r, dd=m.desp - m.desp_r).groupby("paciente")
            dt, d70, dd = boot(per.dt.mean()), boot(per.d70.mean()), boot(per.dd.mean() * 100)
            clear = dt[1] > 0 or dt[2] < 0
            rel = "≥ 5 (relevante)" if abs(dt[0]) >= 5 else ("1–5" if abs(dt[0]) >= 1 else "< 1 (no relevante)")
            rows.append([tid, WNAME[w], v, ref.replace(NIGHT_DEF, "MPC noche (0,1 · 70)"), per.ngroups, fmt(dt),
                         fmt(d70, 2), fmt(dd, 0), "sí" if clear else "no", rel])
    print("\n### Exploratorias: Δ contra la referencia (TIR y bajo 70 en puntos; noches con despertar en puntos %)\n")
    print(mdtable(["Prueba", "Mundo", "Variante", "Referencia", "Personas", "Δ TIR [IC]", "Δ bajo 70 [IC]",
                   "Δ noches desp. [IC]", "Clara (IC sin 0)", "Tamaño TIR"], rows))


# ---------------------------------------------------------------------------- figuras
def fig_tir_tbr(pp):
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.4), sharey=False)
    for ax, w in zip(axes, WORLDS):
        star = star_realistic(pp, w)
        groups = [(REALISTIC, "Calculadoras sin alarmas de noche", dict(mfc="none", mec=st.REF_DARK, c=st.REF_DARK)),
                  ([HAB, CALC_A, "Reglas 500/1800", "Calculadora inteligente", "Calculadora calibrada + stock"],
                   "Calculadoras con alarmas", dict(c=st.REF, mec=st.REF)),
                  ([BASE], "Política base del MPC", dict(c=st.AQUA, mec=st.AQUA)),
                  ([FINAL], "MPC final", dict(c=st.RAMP3[0], mec=st.BLUE)),
                  ([NIGHT], "MPC noche (elegido)", dict(c=st.BLUE, mec=st.BLUE))]
        for names, lab, kw in groups:
            xs, ys = [], []
            for v in names:
                s = summary(pp[(pp.mundo == w) & (pp.variante == v)])
                xs.append(s["tbr70"])
                ys.append(s["tir"])
            ax.plot(xs, ys, "o", ms=7, ls="none", label=lab, mew=1.4, **kw)
        s = summary(pp[(pp.mundo == w) & (pp.variante == star)])
        ax.plot([s["tbr70"]], [s["tir"]], "o", ms=13, mfc="none", mec=st.ORANGE, mew=1.6, label="★ realista")
        ax.axvline(4, color=st.REF_DARK, lw=0.8)
        ax.text(4, 0.55, " meta S1: 4 %", fontsize=7, color=st.INK2, va="center", transform=ax.get_xaxis_transform())
        ax.set_title(WNAME[w])
        ax.set_xlabel("Tiempo bajo 70 mg/dL (%)")
        if w == "mgipsim":
            ax.set_xlim(0, 10)
            ax.text(9.8, ax.get_ylim()[0] + 4, "2 calculadoras fuera\n(bajo 70 de 19 y 29 %)", fontsize=6.5,
                    color=st.INK2, ha="right", va="bottom")
    axes[0].set_ylabel("Tiempo en rango 70–180 (%)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=6, fontsize=7, bbox_to_anchor=(0.5, -0.04))
    fig.suptitle("TIR contra tiempo bajo 70 por estrategia (300 personas por mundo, 30 días cada una; simulado)",
                 fontsize=9, color=st.INK)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    st.save(fig, "pruebas_finales_tir_bajo70.png")


def fig_s2(pp):
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
    names = [f"Reglas 500/1800 · {REAL}", f"{CALC_A} · {REAL}", f"{HAB} · {REAL}", CALC_A, HAB, BASE, FINAL, NIGHT]
    labels = ["Reglas 500/1800 (s/a)", "Calc. anclada (s/a)", "Habitual (s/a)", "Calc. anclada", "Habitual",
              "Política base MPC", "MPC final", "MPC noche (elegido)"]
    for ax, w in zip(axes, WORLDS):
        star = star_realistic(pp, w)
        for i, v in enumerate(names):
            s = summary(pp[(pp.mundo == w) & (pp.variante == v)])
            c = st.BLUE if v.startswith("MPC") else (st.ORANGE if v == star else st.REF_DARK)
            ax.plot([s["s2_lo"], s["s2_hi"]], [i, i], color=c, lw=2)
            ax.plot([s["s2"]], [i], "o", color=c, ms=6)
        ax.axvline(95, color=st.REF_DARK, lw=0.8)
        ax.axvline(90, color=st.REF, lw=0.8, ls="--")
        ax.set_xlim(0, 101)
        ax.set_title(WNAME[w])
        ax.set_xlabel("% de personas que cumplen S1 [IC 95 %]")
    axes[0].set_yticks(range(len(names)))
    axes[0].set_yticklabels(labels)
    axes[0].text(95, len(names) - 0.4, "95 % ", ha="right", fontsize=7, color=st.INK2)
    fig.suptitle("S2: personas con bajo 70 ≤ 4 % y bajo 54 ≤ 1 % (naranjo: ★ realista; s/a: sin alarmas de noche)",
                 fontsize=9, color=st.INK)
    fig.tight_layout()
    st.save(fig, "pruebas_finales_s2.png")


def fig_night(figdata, pp):
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.3), sharey=True)
    parts = [("n_esp", "Despertar espontáneo (≥ 20 min bajo 54)", st.ORANGE),
             ("n_resc_bajo", "Alarma + rescate, sangre < 70", st.BLUE),
             ("n_resc_prev", "Alarma + rescate preventivo (sangre ≥ 70)", st.RAMP3[0]),
             ("n_chk", "Alarma sin rescate", st.REF)]
    for ax, w in zip(axes, WORLDS):
        star = star_realistic(pp, w)
        vs = [star, HAB, FINAL, NIGHT]
        labs = ["★ realista\n(sin alarmas)", "Habitual\n(con alarmas)", "MPC final", "MPC noche\n(elegido)"]
        for i, v in enumerate(vs):
            r, bottom = figdata[(w, v)], 0
            for k, lab, c in parts:
                ax.bar(i, r[k], bottom=bottom, color=c, width=0.62, edgecolor=st.SURFACE, linewidth=1,
                       label=lab if (w == "cohorte" and i == 3) else None)
                bottom += r[k]
            ax.plot([i - 0.31, i + 0.31], [r["n_ev"]] * 2, color=st.INK, lw=1.6,
                    label="Noches con evento < 54 (≥ 15 min)" if (w == "cohorte" and i == 3) else None)
            ax.text(i, bottom + 1, f"{r['desp']:.0f} %", ha="center", fontsize=7, color=st.INK2)
        ax.axhline(10, color=st.REF_DARK, lw=0.8, ls="--")
        ax.grid(axis="x", visible=False)
        ax.set_ylim(0, 68)
        ax.set_xticks(range(4))
        ax.set_xticklabels(labs, fontsize=7)
        ax.set_title(WNAME[w])
    axes[0].set_ylabel("% de las noches")
    axes[0].text(-0.45, 10.8, "meta C4: 10 %", fontsize=7, color=st.INK2, ha="left")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, fontsize=7, bbox_to_anchor=(0.5, -0.08))
    fig.suptitle("Noches con algún despertar, por causa (simulado)", fontsize=9, color=st.INK)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    st.save(fig, "pruebas_finales_noches.png")


def fig_twin(res):
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2))
    x = res["mgipsim"]
    for ax, c, lab, logx in ((axes[0], "rmsd_ajuste", "RMSD del ajuste del gemelo (mg/dL)", False),
                             (axes[1], "icr_gemelo_rel", "ICR del gemelo / ICR de la receta (log)", True)):
        for ok, col, name in ((True, st.BLUE, "cumple S1"), (False, st.ORANGE, "no cumple S1")):
            q = x[x.s1 == ok]
            ax.plot(q[c], q.g_star, "o", ms=4.5, color=col, alpha=0.75, mec=st.SURFACE, mew=0.6, label=name)
        ax.axhline(0, color=st.REF_DARK, lw=0.8)
        ax.set_xlabel(lab)
        if logx:
            ax.set_xscale("log")
    axes[0].set_ylabel("Δ TIR MPC noche − ★ realista (puntos)")
    axes[0].legend(fontsize=7, loc="upper right")
    axes[0].set_title("mGIPsim: calidad del ajuste vs ganancia")
    axes[1].set_title("mGIPsim: desajuste de la insulina vs ganancia")
    for w, col in (("uva", st.AQUA), ("mgipsim", st.BLUE)):
        q = res[w].copy()
        q["q"] = pd.qcut(q.rmsd_ajuste, 4, labels=False)
        t = q.groupby("q").agg(r=("rmsd_ajuste", "median"), s1=("s1", "mean"), n=("s1", "size"))
        lo, hi = zip(*[wilson(int(round(a * n)), n) for a, n in zip(t.s1, t.n)])
        axes[2].errorbar(np.arange(4) + (0.08 if w == "mgipsim" else -0.08), 100 * t.s1,
                         yerr=np.clip([100 * t.s1 - np.array(lo), np.array(hi) - 100 * t.s1], 0, None), fmt="o-", color=col, ms=5,
                         lw=1.5, capsize=0, label=WNAME[w])
    axes[2].axhline(95, color=st.REF_DARK, lw=0.8)
    axes[2].set_xticks(range(4))
    axes[2].set_xticklabels(["Q1\n(mejor)", "Q2", "Q3", "Q4\n(peor)"])
    axes[2].set_xlabel("Cuartil del RMSD del ajuste")
    axes[2].set_ylabel("% personas que cumplen S1")
    axes[2].set_ylim(50, 101)
    axes[2].legend(fontsize=7, loc="lower left")
    axes[2].set_title("Cumplir S1 según la calidad del gemelo")
    fig.tight_layout()
    st.save(fig, "pruebas_finales_gemelo.png")


def fig_forest(forest):
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    for i, (lab, d) in enumerate(reversed(forest)):
        ax.plot([d[1], d[2]], [i, i], color=st.BLUE, lw=2)
        ax.plot([d[0]], [i], "o", color=st.BLUE, ms=5)
    ax.axvline(0, color=st.REF_DARK, lw=0.8)
    ax.axvline(-2, color=st.REF, lw=0.8, ls="--")
    ax.text(-2, -0.6, "margen E1: −2 ", ha="right", fontsize=7, color=st.INK2)
    ax.set_yticks(range(len(forest)))
    ax.set_yticklabels([lab for lab, _ in reversed(forest)], fontsize=7.5)
    ax.set_xlabel("Δ TIR MPC noche − ★ realista (puntos, IC 95 %)")
    ax.set_title("Subgrupos: Δ TIR contra la ★ realista (simulado)")
    fig.tight_layout()
    st.save(fig, "pruebas_finales_subgrupos.png")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    st.setup()
    df, gem = load()
    pp = per_person(df)
    print(f"{df.paciente.nunique()} personas, {len(df)} días; ★ realista: "
          + ", ".join(f"{w}: {star_realistic(pp, w)}" for w in WORLDS))
    section_star(pp)
    section_verdict(pp)
    figdata = section_night(df, pp)
    res = section_twin(pp, gem)
    forest = section_subgroups(df, pp)
    section_explo(df, pp)
    print("\nFiguras:")
    fig_tir_tbr(pp)
    fig_s2(pp)
    fig_night(figdata, pp)
    fig_twin(res)
    fig_forest(forest)


if __name__ == "__main__":
    main()
