import sys, io, contextlib, types
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
src = (ROOT / "scripts/resultados_pruebas_finales.py").read_text(encoding="utf8")
src = src.replace('"MPC final", "MPC noche\\n(elegido)"]', '"MPC v3", "MPC"]')
src = src.replace('ax.axhline(10, color', 'ax.axhline(30, color')
src = src.replace('axes[0].text(-0.45, 10.8, "meta C4: 10 %"', 'axes[0].text(-0.45, 30.8, "meta C4: 30 %"')
src = src.replace('st.save(fig, "pruebas_finales_noches.png")', 'fig.savefig(OUT); plt.close(fig)')
src = src.replace('if __name__ == "__main__":', 'if False:')
m = types.ModuleType("rpf"); m.__file__ = str(ROOT / "scripts/resultados_pruebas_finales.py")
m.OUT = ROOT / "docs/informe_final_figuras/noches_meta30.png"
exec(compile(src, m.__file__, "exec"), m.__dict__)
m.st.setup()
with contextlib.redirect_stdout(io.StringIO()):
    df, gem = m.load(); pp = m.per_person(df); figdata = m.section_night(df, pp)
m.fig_night(figdata, pp)
print("ok", m.OUT)
