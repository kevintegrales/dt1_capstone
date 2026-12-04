"""Noches con algún despertar, por causa: solo MPC v3 y MPC, con los colores de la presentación (morado y gris)."""
import sys, io, contextlib, types
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
src = (ROOT / "scripts/resultados_pruebas_finales.py").read_text(encoding="utf8")
src = src.replace('if __name__ == "__main__":', 'if False:')
m = types.ModuleType("rpf"); m.__file__ = str(ROOT / "scripts/resultados_pruebas_finales.py")
exec(compile(src, m.__file__, "exec"), m.__dict__)
m.st.setup()
with contextlib.redirect_stdout(io.StringIO()):
    df, gem = m.load(); pp = m.per_person(df); figdata = m.section_night(df, pp)

OUT = ROOT / "docs/informe_final_figuras/noches_mpc.png"
plt.rcParams["font.family"] = ["Inter", "DejaVu Sans"]
MORADO, MORADO_CLARO, GRIS, GRIS_CLARO, TINTA = "#7b2d8e", "#c9a3d6", "#9e9e9e", "#dcdcdc", "#222222"
parts = [("n_esp", "Despertar espontáneo (≥ 20 min bajo 54)", GRIS),
         ("n_resc_bajo", "Alarma + rescate, sangre < 70", MORADO),
         ("n_resc_prev", "Alarma + rescate preventivo (sangre ≥ 70)", MORADO_CLARO),
         ("n_chk", "Alarma sin rescate", GRIS_CLARO)]
fig, axes = plt.subplots(1, 3, figsize=(10, 4.6), sharey=True, dpi=200)
for ax, w in zip(axes, m.WORLDS):
    for i, v in enumerate([m.FINAL, m.NIGHT]):
        r, bottom = figdata[(w, v)], 0
        for k, lab, c in parts:
            ax.bar(i, r[k], bottom=bottom, color=c, width=0.6, edgecolor="white", linewidth=1.2,
                   label=lab if (w == m.WORLDS[0] and i == 1) else None)
            bottom += r[k]
        ax.plot([i - 0.3, i + 0.3], [r["n_ev"]] * 2, color=TINTA, lw=2.2,
                label="Noches con evento < 54 (≥ 15 min)" if (w == m.WORLDS[0] and i == 1) else None)
        ax.text(i, bottom + 1.2, f"{r['desp']:.0f} %", ha="center", fontsize=16, fontweight="bold", color=TINTA,
                bbox=dict(facecolor="white", edgecolor="none", pad=1), zorder=5)
    ax.axhline(20, color="#333", lw=1.3, ls="--", zorder=3)
    ax.set_xlim(-0.6, 1.6)
    ax.set_ylim(0, 56)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["MPC v3", "MPC"], fontsize=13)
    ax.set_title(m.WNAME[w], fontsize=14, fontweight="bold")
    ax.tick_params(axis="y", labelsize=11)
    ax.grid(axis="x", visible=False)
    ax.set_facecolor("white")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
axes[0].set_ylabel("% de las noches", fontsize=12)
axes[0].text(-0.55, 21, "Meta: 20 %", fontsize=11, color="#444", ha="left")
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=2, fontsize=10.5, frameon=False, bbox_to_anchor=(0.5, 0.0))
fig.suptitle("Noches con algún despertar, por causa (simulado)", fontsize=15, color=TINTA)
fig.tight_layout(rect=(0, 0.2, 1, 1))
fig.savefig(OUT, facecolor="white")
print("ok", OUT)
