"""Análisis exploratorio de datos (EDA) para justificar los supuestos del gemelo y del MPC.

Contrasta con los datos de la plataforma (P001 y los pacientes de HUPA-UCM) tres supuestos de la formulación y
valida los días que genera el mundo de prueba:

* H1 · **Noche.** La hipoglicemia se concentra de noche y, mientras la persona duerme, nadie la rescata: los
  episodios duran más y casi no tienen ingestas anotadas. Motiva el tope de rescates esperados al dormir
  (``rescue_limit_night``) y que el MPC planifique la noche en la decisión de la hora de dormir.
* H2 · **Sensor.** El CGM (FreeStyle Libre, registrado en LibreView en Chile) no mide la glucosa en sangre: va
  atrasado y su error es lento (autocorrelado), no ruido blanco. Motiva el estado de retardo ``Gcgm`` con
  ``tau_s`` como hiperparámetro y el ruido AR(1) de Breton-Kovatchev.
* H3 · **Stock diario.** Las comidas, los bolos y las ingestas extra por día son estables y acotados. Motiva el
  stock del día (≤ 8 bolos, ≤ 4 ingestas extra, día desde las 6:00).
* G · **Datos generados.** Los días del mundo de prueba (``mpc.closed_loop.make_day_plan``) se comparan con los
  reales: horas, número y gramos de las comidas.

Uso (la primera vez descarga los datos; credenciales solo por entorno, ver t1dsim/data/mcp_client.py):

    DM1LAB_MCP_TOKEN=… DM1LAB_CF_ID=… DM1LAB_CF_SECRET=… python scripts/datos/eda_supuestos.py

Los datos crudos quedan en ``datos_locales/eda/`` (fuera de git). Al repositorio llegan solo resultados agregados:
resultados/exploracion_datos/resultados_eda_supuestos.md y resultados/exploracion_datos/figuras/eda_*.png.
"""

import argparse
import pickle
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
for _d in ("control_rl", "control_mpc", "gemelo", ""):   # módulos compartidos entre scripts
    sys.path.insert(0, str(ROOT / "scripts" / _d))

import _style as S  # noqa: E402
from _style import plt  # noqa: E402

S.FIG_DIR = ROOT / "resultados" / "exploracion_datos" / "figuras"

CACHE = ROOT / "datos_locales" / "eda"
OUT_MD = ROOT / "resultados" / "exploracion_datos" / "resultados_eda_supuestos.md"
TOOLS = ("serie_glucosa", "tratamientos", "actividades", "calidad_dias")
MAIN = ("P001", "HUPA-0027")                 # los dos pacientes con historiales largos que usa el proyecto
NIGHT = (0, 6)                               # noche del consenso internacional (Battelino et al. 2019): 00–06 h
DAY_START_H = 6                              # el día del stock empieza a las 6:00 (mpc/config.py)
STOCK_BOLUSES = 8                            # SafetyConfig: ≤ 8 bolos al día contando los de comida
STOCK_SNACKS = 4                             # SafetyConfig: ≤ 4 ingestas extra al día
TAUS = (1, 5, 10, 15, 20, 30)                # min: retardo del sensor que se prueba en el gemelo
TAU_MODEL = 10.0
KEY_RESCUE_G = 15.0                          # g: rescate del gemelo en la figura clave 4 (la regla de los 15)
MIN_RESCUES = 5                              # ingestas tipo rescate mínimas para usar la demora de un paciente
ONSET_RISE = 10.0                            # mg/dL: subida que marca la respuesta a un rescate
SIGMA_PLANNER = 12.0                         # mg/dL: escala del error del CGM que usa el planificador (FitSettings)


# ---------------------------------------------------------------- datos

def download(codes):
    from t1dsim.data.mcp_client import MCPClient

    CACHE.mkdir(parents=True, exist_ok=True)
    client = MCPClient(timeout=300)
    client.initialize()
    pats = {p["codigo"]: p for p in client.call("listar_pacientes")["pacientes"]}
    with open(CACHE / "pacientes.pkl", "wb") as fh:
        pickle.dump(pats, fh)
    for cod in codes or pats:
        for tool in TOOLS:
            f = CACHE / f"{tool}_{cod}.pkl"
            if f.exists():
                continue
            df, meta = client.table(tool, codigo=cod, desde=pats[cod]["primer_dia"], hasta=pats[cod]["ultimo_dia"],
                                    orden="asc")
            with open(f, "wb") as fh:
                pickle.dump((df, meta), fh)
            print(f"  descargado {cod} {tool}: {len(df)} filas")
    return pats


def load(cod, tool):
    with open(CACHE / f"{tool}_{cod}.pkl", "rb") as fh:
        return pickle.load(fh)[0]


def local_naive(s):
    """Hora local sin zona (la columna ya viene en la zona del paciente)."""
    return pd.to_datetime(s.astype(str).str[:19])


def glucose(cod):
    g = load(cod, "serie_glucosa")
    g = g[g["observado"].astype(bool) & g["glucosa_mg_dl"].notna()].copy()
    g["tu"] = pd.to_datetime(g["hora_utc"], utc=True)
    g["tl"] = local_naive(g["hora_local"])
    g["min"] = ((g["tu"] - g["tu"].iloc[0]).dt.total_seconds() / 60).round().astype(int)
    g["y"] = g["glucosa_mg_dl"].astype(float)
    return g.reset_index(drop=True)


def treatments(cod):
    t = load(cod, "tratamientos").copy()
    t["tu"] = pd.to_datetime(t["hora_utc"], utc=True)
    t["tl"] = local_naive(t["hora_local"])
    t["stock_day"] = (t["tl"] - pd.Timedelta(hours=DAY_START_H)).dt.date
    return t


class CachedClient:
    """Cliente falso que sirve las tablas de la caché (para reusar build_days sin red)."""

    def __init__(self, pats):
        self.pats = pats

    def call(self, name, **kw):
        return {"pacientes": list(self.pats.values())}

    def table(self, tool, codigo, desde, hasta, **kw):
        if tool == "ejercicio_5min":
            return pd.DataFrame(), {}
        df = load(codigo, tool)
        col = {"serie_glucosa": "hora_local", "tratamientos": "hora_local", "actividades": "inicio_local",
               "calidad_dias": "dia"}[tool]
        if df.empty:
            return df, {}
        day = df[col].astype(str).str[:10]
        return df[(day >= str(desde)) & (day <= str(hasta))].reset_index(drop=True), {}


# ---------------------------------------------------------------- H1: noche

def episodes(g, thr=70.0, min_dur=15, max_gap=30):
    """Episodios bajo ``thr``: lecturas seguidas bajo el umbral (sin huecos de más de ``max_gap`` min) que duran
    al menos ``min_dur`` min (consenso: ≥ 15 min). Duración = desde la primera lectura baja hasta la primera
    lectura ≥ umbral (o la última baja si hay un hueco)."""
    y, m, tl = g["y"].to_numpy(), g["min"].to_numpy(), g["tl"].to_numpy()
    low = y < thr
    out, i, n = [], 0, len(y)
    while i < n:
        if not low[i]:
            i += 1
            continue
        j = i
        while j + 1 < n and low[j + 1] and m[j + 1] - m[j] <= max_gap:
            j += 1
        end = m[j + 1] if (j + 1 < n and m[j + 1] - m[j] <= max_gap) else m[j]
        dur = end - m[i]
        if dur >= min_dur:
            out.append({"start_min": m[i], "end_min": end, "dur": dur, "nadir": y[i:j + 1].min(),
                        "start_local": pd.Timestamp(tl[i]), "tu": g["tu"].iloc[i]})
        i = j + 1
    return pd.DataFrame(out)


def is_night(hours):
    return (hours >= NIGHT[0]) & (hours < NIGHT[1])


def night_analysis(cod):
    g, t = glucose(cod), treatments(cod)
    g["h"] = g["tl"].dt.hour
    by_hour = g.groupby("h")["y"].agg(tbr70=lambda v: 100 * np.mean(v < 70), tbr54=lambda v: 100 * np.mean(v < 54))
    night = is_night(g["h"])
    ep = episodes(g)
    intakes = t[t["tipo"].isin(["meal", "rescue_carbs"]) & (t["carbohidratos_g"].fillna(0) > 0)]["tu"].sort_values()
    t0 = g["tu"].iloc[0]
    intake_min = ((intakes - t0).dt.total_seconds() / 60).to_numpy()
    if len(ep):
        ep["night"] = is_night(ep["start_local"].dt.hour)
        # ¿hubo una ingesta anotada entre 15 min antes del inicio y el fin del episodio? (un rescate)
        ep["rescued"] = [bool(np.any((intake_min >= a - 15) & (intake_min <= b))) for a, b in
                         zip(ep["start_min"], ep["end_min"])]
    nights = g[night].groupby(g["tl"].dt.date).size()
    nights = nights[nights >= 0.7 * 6 * 60 / 15]        # noches con al menos 70 % de cobertura (sensor de 15 min)
    ep_n = ep[ep["night"]] if len(ep) else ep
    nights_with = set(ep_n["start_local"].dt.date) if len(ep_n) else set()
    frac_nights = 100 * np.mean([d in nights_with for d in nights.index]) if len(nights) else np.nan
    return {
        "cod": cod, "by_hour": by_hour, "episodes": ep,
        "tbr70_night": 100 * np.mean(g.loc[night, "y"] < 70), "tbr70_day": 100 * np.mean(g.loc[~night, "y"] < 70),
        "tbr54_night": 100 * np.mean(g.loc[night, "y"] < 54), "tbr54_day": 100 * np.mean(g.loc[~night, "y"] < 54),
        "n_nights": len(nights), "frac_nights_with_ep": frac_nights,
        "hours_obs": len(g),
    }


# ---------------------------------------------------------------- H2: sensor

def sensor_stats(cod, pats):
    g = glucose(cod)
    y, m = g["y"].to_numpy(), g["min"].to_numpy()
    d = np.diff(m)
    res = {"cod": cod}
    # intervalo del sensor por día (5 o 15 min): el mayor intervalo estándar con ≥ 25 % de las separaciones
    from t1dsim.data.platform import day_sensor_interval
    g["date"] = g["tl"].dt.date
    per_day = g.groupby("date")["min"].apply(lambda s: day_sensor_interval(s.to_numpy(), 15.0))
    res["interval_by_day"] = per_day
    res["share_15"] = 100 * np.mean(per_day == 15)
    res["share_5"] = 100 * np.mean(per_day == 5)
    gaps = d[d > 30]
    res["gaps_gt2h_per_month"] = np.sum(d > 120) / max(1, (m[-1] - m[0]) / (60 * 24 * 30.4))
    res["gaps"] = gaps
    res["lo_readings_pct"] = 100 * np.mean(y <= 40)
    # ruido blanco de alta frecuencia: segunda diferencia en tríos equiespaciados
    for step in (5, 15):
        i = np.arange(1, len(y) - 1)
        ok = (m[i] - m[i - 1] == step) & (m[i + 1] - m[i] == step)
        e = y[i][ok] - (y[i - 1][ok] + y[i + 1][ok]) / 2
        mad = 1.4826 * np.median(np.abs(e - np.median(e))) if e.size else np.nan
        res[f"sigma_wn_{step}"] = mad / np.sqrt(1.5) if e.size else np.nan
        res[f"n_trip_{step}"] = int(ok.sum())
    # cobertura (fracción de casillas de 15 min con lectura) por día
    q = load(cod, "calidad_dias")
    res["days"] = len(q)
    return res


def rescue_response(cod, pre=30, post=90, step=5):
    """CGM alrededor de ingestas tipo rescate (≤ 30 g, con el CGM < 80 y bajando en los 20 min previos).

    Devuelve la matriz de trayectorias relativas al valor en la ingesta (interpoladas cada ``step`` min) y el
    tiempo hasta el mínimo después de la ingesta. Si el CGM sigue bajando después de comer, ese atraso suma el
    inicio de la absorción y el retardo del sensor.
    """
    g, t = glucose(cod), treatments(cod)
    s_t = ((g["tu"] - g["tu"].iloc[0]).dt.total_seconds() / 60).to_numpy()
    y = g["y"].to_numpy()
    intakes = t[t["tipo"].isin(["meal", "rescue_carbs"]) & (t["carbohidratos_g"].between(1, 30))]
    grid = np.arange(-pre, post + 1, step)
    trajs, nadirs, onsets, grams = [], [], [], []
    for tu, gr in zip(intakes["tu"], intakes["carbohidratos_g"]):
        t_ev = (tu - g["tu"].iloc[0]).total_seconds() / 60
        w = (s_t >= t_ev - pre - 5) & (s_t <= t_ev + post + 5)
        tw, yw = s_t[w], y[w]
        if tw.size < 6 or tw.min() > t_ev - 15 or tw.max() < t_ev + 60 or np.max(np.diff(tw)) > 20:
            continue
        yi = np.interp(t_ev + grid, tw, yw)
        y0, y_m20 = np.interp(t_ev, tw, yw), np.interp(t_ev - 20, tw, yw)
        if y0 >= 80 or y0 - y_m20 >= -3:        # no estaba bajo ni bajando
            continue
        trajs.append(yi - y0)
        after = grid >= 0
        nadirs.append(grid[after][np.argmin(yi[after])])
        rise = np.flatnonzero(after & (yi - y0 >= ONSET_RISE))
        onsets.append(grid[rise[0]] if rise.size else np.nan)
        grams.append(float(gr))
    return {"grid": grid, "trajs": np.array(trajs), "nadir": np.array(nadirs), "onset": np.array(onsets),
            "grams": np.array(grams)}


def gemelo_onset(grams, taus=TAUS, rescue_tau=20.0):
    """Minutos desde una ingesta de ``grams`` g hasta que la glucosa del gemelo sube ONSET_RISE mg/dL, en sangre
    (G) y en el sensor (Gcgm) para cada τs. Absorción de rescate de 20 min (mpc/config.py, decisión M11)."""
    from t1dsim.params import load_original, update
    from t1dsim.sensor import SensorModel
    from t1dsim.synthetic import synthetic_day

    out = {}
    for tau in taus:
        p = update(load_original("T1D-V1"), tau_s=float(tau))
        _, tr = synthetic_day(p, meals=[(120, grams, 1.0, rescue_tau)], boluses=[(0, 2.0)], n_minutes=400,
                              sensor=SensorModel(noise="none"), G0=110)
        on = {k: int(np.argmax(tr[k][120:] >= tr[k][120] + ONSET_RISE)) for k in ("G", "Gcgm")}
        out[tau] = on
    return out


def tau_profile(cod, pats, n_days=25, seed=0):
    """RMSD del ajuste del gemelo a días válidos con distintos retardos del sensor (comidas con resorte)."""
    from t1dsim.data.platform import PlatformSource, build_days
    from t1dsim.fit import FitSettings, fit_day
    from t1dsim.params import load_original, update

    days = build_days(PlatformSource(CachedClient(pats)), cod, pats[cod]["primer_dia"], pats[cod]["ultimo_dia"])
    valid = [d for d in days if d.valid]
    rng = np.random.default_rng(seed)
    sel = [valid[i] for i in sorted(rng.choice(len(valid), min(n_days, len(valid)), replace=False))]
    base = load_original("T1D-V1")
    settings = FitSettings(n_starts=2, meal_prior_sd=(0.3, 0.4))
    rmsd, resid_sd, resid_ac = {}, [], []
    for tau in TAUS:
        fits = [fit_day(d, update(base, tau_s=float(tau)), settings) for d in sel]
        rmsd[tau] = np.array([f.rmsd for f in fits])
        if tau == TAU_MODEL:
            for f in fits:
                r = np.asarray(f.residuals, float)
                resid_sd.append(np.std(r))
                resid_ac.append(np.corrcoef(r[:-1], r[1:])[0, 1])
    return {"cod": cod, "n_valid": len(valid), "n_days": len(sel), "rmsd": rmsd,
            "resid_sd": np.array(resid_sd), "resid_ac": np.array(resid_ac)}


# ---------------------------------------------------------------- H3: stock

def daily_counts(cod, min_cov=0.7):
    """Por día del stock (6:00 a 6:00): bolos, ingestas, ingestas sin bolo, gramos y U rápidas.

    Solo días con registro: CGM con ≥ 70 % de cobertura (casillas de 15 min), al menos una comida y un bolo.
    """
    t, g = treatments(cod), glucose(cod)
    g["stock_day"] = (g["tl"] - pd.Timedelta(hours=DAY_START_H)).dt.date
    cov = g.groupby("stock_day")["tl"].apply(lambda s: s.dt.floor("15min").nunique() / 96)
    meals = t[t["tipo"].isin(["meal", "rescue_carbs"]) & (t["carbohidratos_g"].fillna(0) > 0)]
    bol = t[(t["tipo"] == "rapid_insulin") & (t["insulina_u"].fillna(0) > 0)]
    epoch = pd.Timestamp("2000-01-01", tz="UTC")
    bol_min = ((bol["tu"] - epoch).dt.total_seconds() / 60).to_numpy()
    m_t = ((meals["tu"] - epoch).dt.total_seconds() / 60).to_numpy()
    with_bolus = np.array([np.any(np.abs(bol_min - x) <= 30) for x in m_t]) if len(m_t) else np.zeros(0, bool)
    meals = meals.assign(with_bolus=with_bolus)
    rows = []
    for day, c in cov.items():
        mm, bb = meals[meals["stock_day"] == day], bol[bol["stock_day"] == day]
        if c < min_cov or len(mm) == 0 or len(bb) == 0:
            continue
        rows.append({"day": day, "boluses": len(bb), "intakes": len(mm), "snacks": int((~mm["with_bolus"]).sum()),
                     "carbs": mm["carbohidratos_g"].sum(), "insulin": bb["insulina_u"].sum()})
    return pd.DataFrame(rows), meals


# ---------------------------------------------------------------- G: días generados

def synthetic_days(daily_carbs, n=2000, seed=0):
    """Días del mundo de prueba (make_day_plan, sin ejercicio) para comparar con los reales."""
    from mpc.closed_loop import DAY_START_TOD, make_day_plan

    class P:  # make_day_plan solo usa daily_carbs
        pass

    p = P()
    p.daily_carbs = daily_carbs
    rng = np.random.default_rng(seed)
    hours, grams, totals = [], [], []
    for k in range(n):
        plan = make_day_plan(rng, p, "none", seed=k)
        hours += [((m.t + DAY_START_TOD) / 60) % 24 for m in plan.meals]
        grams += [m.grams_true for m in plan.meals]
        totals.append(sum(m.grams_true for m in plan.meals))
    return np.array(hours), np.array(grams), np.array(totals)


# ---------------------------------------------------------------- figuras

COLORS = {"P001": S.BLUE, "HUPA-0027": S.ORANGE}
OTHER_GRAYS = {"HUPA-0017": "#d6d5d0", "HUPA-0023": "#b3b2ac", "HUPA-0026": "#8a8983", "HUPA-0028": "#5f5e59"}


def color_of(cod):
    return COLORS.get(cod) or OTHER_GRAYS.get(cod, S.REF)


def fig_night(res, others, rest=()):
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 3.9), gridspec_kw={"width_ratios": [1.5, 1, 1.6]})
    ax = axes[0]
    for r in res:
        bh = r["by_hour"]
        ax.plot(bh.index + 0.5, bh["tbr70"], color=COLORS[r["cod"]], label=r["cod"], marker="o", ms=3)
    if others is not None:
        ax.plot(others.index + 0.5, others.values, color=S.REF, lw=1.5, ls="--", label="Otros HUPA (0017, 0023, 0026, 0028)")
    S.shade(ax, NIGHT[0], NIGHT[1], label="Noche (00–06 h)")
    S.hline(ax, 4, "meta TBR < 4 %", x=13)
    ax.set_xlim(0, 24)
    ax.set_ylim(0, None)
    ax.set_xticks(range(0, 25, 3))
    ax.set_xlabel("Hora local")
    ax.set_ylabel("Tiempo bajo 70 mg/dL [%]")
    ax.set_title("A · Hipoglicemia según la hora del día")
    ax.legend(loc="upper right", fontsize=7)

    ax = axes[1]
    labels, data, cols = [], [], []
    for r in res:
        ep = r["episodes"]
        for nflag, name in ((False, "día"), (True, "noche")):
            labels.append(f"{r['cod']}\n{name}")
            data.append(ep.loc[ep["night"] == nflag, "dur"].to_numpy())
            cols.append(COLORS[r["cod"]])
    bp = ax.boxplot(data, patch_artist=True, showfliers=False, widths=0.6, medianprops={"color": S.INK})
    for patch, c, k in zip(bp["boxes"], cols, range(len(cols))):
        patch.set_facecolor(c)
        patch.set_alpha(0.35 if k % 2 == 0 else 0.85)
        patch.set_edgecolor(c)
    ax.set_xticks(range(1, len(labels) + 1))
    ax.set_xticklabels(labels, fontsize=7)
    ax.set_ylabel("Duración del episodio < 70 [min]")
    ax.set_title("B · Los episodios nocturnos duran más")

    ax = axes[2]
    allr = list(res) + sorted(rest, key=lambda r: r["cod"])
    x = np.arange(len(allr))
    wdt = 0.38
    for xi, r in zip(x, allr):
        ep = r["episodes"]
        col = COLORS.get(r["cod"], S.REF_DARK)
        for side, flag in ((-1, False), (1, True)):
            sub = ep.loc[ep["night"] == flag] if len(ep) else ep
            xb = xi + side * wdt / 2
            if len(sub) == 0:
                ax.text(xb, 1, "sin\nepis.", ha="center", fontsize=6, color=S.INK2)
                continue
            v = 100 * sub["rescued"].mean()
            ax.bar(xb, v, wdt, color=col, alpha=0.85 if flag else 0.35, lw=0)
            ax.text(xb, v + 1, f"{v:.0f} %", ha="center", fontsize=6.5, color=S.INK2)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=S.REF_DARK, alpha=0.35, label="día (barra clara)"),
                       Patch(color=S.REF_DARK, alpha=0.85, label="noche (barra oscura)")], fontsize=7, loc="upper right")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{r['cod'].replace('HUPA-', 'HUPA\n')}\nn = {int((~r['episodes']['night']).sum()) if len(r['episodes']) else 0}"
                        f" / {int(r['episodes']['night'].sum()) if len(r['episodes']) else 0}" for r in allr], fontsize=6.5)
    ax.set_ylabel("Episodios con ingesta anotada [%]")
    ax.set_title("C · De noche casi nadie rescata (n = episodios día / noche)")
    ax.set_ylim(0, 60)
    fig.tight_layout()
    return S.save(fig, "eda_noche.png")


def fig_sensor(sens, resc, taus, onset_sim):
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.4))
    ax = axes[0, 0]
    for cod, r in resc.items():
        grid, tr = r["grid"], r["trajs"]
        if len(tr) == 0:
            continue
        med, lo, hi = np.median(tr, 0), np.percentile(tr, 25, 0), np.percentile(tr, 75, 0)
        ax.fill_between(grid, lo, hi, color=COLORS[cod], alpha=0.15, lw=0)
        ax.plot(grid, med, color=COLORS[cod], label=f"{cod} (n = {len(tr)} ingestas)")
    ax.axvline(0, color=S.REF_DARK, lw=0.8)
    ax.axhline(ONSET_RISE, color=S.REF, lw=0.8, ls="--")
    ax.text(-29, ONSET_RISE + 1, f"+{ONSET_RISE:.0f} mg/dL", color=S.INK2, fontsize=7)
    ax.set_xlabel("Minutos desde la ingesta tipo rescate (≤ 30 g, CGM < 80 y bajando)")
    ax.set_ylabel("CGM − CGM en la ingesta [mg/dL]")
    ax.set_title("A · Respuesta del CGM a un rescate (mediana y p25–p75)")
    ax.legend(fontsize=7, loc="upper left")

    ax = axes[0, 1]
    for grams, ls in sorted(onset_sim.items()):
        ax.plot(TAUS, [onset_sim[grams][t]["Gcgm"] for t in TAUS], color=S.INK2, ls=ls_for(grams), marker="o", ms=3,
                label=f"gemelo, sensor ({grams:.0f} g)")
    g_blood = onset_sim[min(onset_sim)][TAUS[0]]["G"]
    ax.axhline(g_blood, color=S.REF, lw=1, ls=":")
    ax.text(TAUS[-1], g_blood - 2.2, f"glucosa en sangre: {g_blood} min ", color=S.INK2, fontsize=7, ha="right")
    for cod, r in resc.items():
        on = r["onset"][np.isfinite(r["onset"])]
        m = np.median(on)
        ax.axhspan(m - 0.4, m + 0.4, color=COLORS[cod], alpha=0.9, lw=0)
        ax.text(TAUS[0], m + 0.8, f"{cod} observado: {m:.0f} min", color=S.INK2, fontsize=7)
    ax.axvline(TAU_MODEL, color=S.REF_DARK, lw=0.8, ls="--")
    ax.set_xlabel("Retardo del sensor τs en el gemelo [min]")
    ax.set_ylabel(f"Minutos hasta subir {ONSET_RISE:.0f} mg/dL")
    ax.set_title("B · Sin retardo del sensor el gemelo respondería demasiado rápido")
    ax.legend(fontsize=7, loc="lower right")

    ax = axes[1, 0]
    for cod, r in taus.items():
        med = [np.median(r["rmsd"][t]) for t in TAUS]
        rel = 100 * (np.array(med) / med[TAUS.index(int(TAU_MODEL))] - 1)
        ax.plot(TAUS, rel, color=COLORS[cod], marker="o", ms=4, label=f"{cod} ({r['n_days']} días)")
    ax.axvline(TAU_MODEL, color=S.REF_DARK, lw=0.8, ls="--")
    ax.axhline(0, color=S.REF, lw=0.8)
    ax.set_ylim(-6, 6)
    ax.set_xlabel("Retardo del sensor τs en el gemelo [min]")
    ax.set_ylabel("RMSD del ajuste vs τs = 10 [%]")
    ax.set_title("C · El ajuste de un día no identifica τs (perfil plano)")
    ax.legend(fontsize=7)

    ax = axes[1, 1]
    cods = list(sens)
    x = np.arange(len(cods))
    wn = [sens[c]["sigma_wn_15"] for c in cods]
    res_sd = [np.median(taus[c]["resid_sd"]) for c in cods]
    ax.bar(x - 0.2, wn, 0.38, color=S.REF, label="ruido blanco del CGM (2.ª diferencia)")
    ax.bar(x + 0.2, res_sd, 0.38, color=[COLORS.get(c, S.BLUE) for c in cods], label="error gemelo − CGM (ajuste)")
    ax.axhline(SIGMA_PLANNER, color=S.REF_DARK, lw=0.8, ls="--")
    ax.text(-0.45, SIGMA_PLANNER + 0.4, "σ del planificador = 12 mg/dL", color=S.INK2, fontsize=7)
    for xi, c in zip(x, cods):
        ax.text(xi + 0.2, res_sd[xi] + 0.4, f"ρ₁ = {np.median(taus[c]['resid_ac']):.2f}", ha="center", fontsize=7,
                color=S.INK2)
    ax.set_xticks(x)
    ax.set_xticklabels(cods)
    ax.set_ylabel("Desviación estándar [mg/dL]")
    ax.set_title("D · El error es lento (autocorrelado), no ruido blanco")
    ax.legend(fontsize=7, loc="upper right")
    ax.set_ylim(0, max(res_sd + [SIGMA_PLANNER]) * 1.4)
    fig.tight_layout()
    return S.save(fig, "eda_sensor.png")


def tau_from_onset(sim, onset):
    """τs del gemelo cuya demora hasta +10 mg/dL iguala la observada (interpolación lineal en la curva)."""
    x = np.array(TAUS, float)
    y = np.array([sim[t]["Gcgm"] for t in TAUS], float)
    return float(np.interp(onset, y, x))


def ls_for(grams):
    return "-" if grams <= 15 else "--"


def fig_sensor_quality(sens):
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 3.2), gridspec_kw={"width_ratios": [2, 1]})
    ax = axes[0]
    s = sens["P001"]["interval_by_day"]
    idx = pd.to_datetime(pd.Index(s.index))
    month = pd.Series(s.values, index=idx).groupby(idx.to_period("M"))
    share5 = month.apply(lambda v: 100 * np.mean(v == 5))
    share15 = month.apply(lambda v: 100 * np.mean(v == 15))
    xs = np.arange(len(share5))
    ax.bar(xs, share15, color=S.BLUE, label="días con lecturas cada 15 min (historial del Libre)")
    ax.bar(xs, share5, bottom=share15, color=S.AQUA, label="días con lecturas cada 5 min")
    ax.set_xticks(xs[::3])
    ax.set_xticklabels([str(p) for p in share5.index[::3]], fontsize=7)
    ax.set_ylabel("Días del mes [%]")
    ax.set_title("A · P001 (Chile, LibreView): el intervalo del sensor cambia en el tiempo")
    ax.legend(fontsize=7, loc="lower left")
    ax = axes[1]
    for cod in ["P001", "HUPA-0027"] + sorted(c for c in sens if c not in COLORS):
        gaps = sens[cod]["gaps"]
        gaps = np.sort(gaps[gaps > 30])
        if len(gaps) < 5:
            continue
        ax.plot(gaps / 60, 1 - np.arange(len(gaps)) / len(gaps), color=color_of(cod), lw=2 if cod in COLORS else 1.3,
                label=f"{cod}: {sens[cod]['gaps_gt2h_per_month']:.1f} huecos > 2 h al mes")
    ax.set_xscale("log")
    ax.set_xlabel("Hueco sin lecturas [h]")
    ax.set_ylabel("Fracción de huecos > 30 min mayores que x")
    ax.set_title("B · Huecos del sensor")
    ax.legend(fontsize=7)
    fig.tight_layout()
    return S.save(fig, "eda_sensor_calidad.png")


def _header(fig, result, hypothesis):
    """Encabezado de una figura clave: el resultado (título) y la hipótesis que respalda (pie)."""
    fig.suptitle(result, x=0.01, ha="left", fontsize=10.5, fontweight="bold", color=S.INK)
    fig.text(0.01, 0.005, hypothesis, ha="left", va="bottom", fontsize=8, color=S.INK2)


def key_figures(night, others_night, resc, onset_sim):
    """Las cuatro figuras clave, una por resultado, cada una con la hipótesis que valida."""
    allr = list(night) + sorted((r for r in others_night if r["cod"] != "HUPA-0017"), key=lambda r: r["cod"])

    # 1 · duración de los episodios, día y noche, todos los pacientes
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    data, pos, cols, alphas, ticks, labels = [], [], [], [], [], []
    for k, r in enumerate(allr):
        ep = r["episodes"]
        n_d = int((~ep["night"]).sum()) if len(ep) else 0
        n_n = int(ep["night"].sum()) if len(ep) else 0
        for side, flag, n in ((-0.2, False, n_d), (0.2, True, n_n)):
            if n >= 3:
                data.append(ep.loc[ep["night"] == flag, "dur"].to_numpy())
                pos.append(k + side)
                cols.append(color_of(r["cod"]))
                alphas.append(0.85 if flag else 0.35)
            else:
                ax.text(k + side, 8, "sin\nepis." if n == 0 else f"n={n}", ha="center", fontsize=6.5, color=S.INK2)
        ticks.append(k)
        labels.append(f"{r['cod']}\nn = {n_d} / {n_n}")
    bp = ax.boxplot(data, positions=pos, patch_artist=True, showfliers=False, widths=0.34,
                    medianprops={"color": S.INK})
    for patch, c, a in zip(bp["boxes"], cols, alphas):
        patch.set_facecolor(c)
        patch.set_alpha(a)
        patch.set_edgecolor(c)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=S.REF_DARK, alpha=0.35, label="día (caja clara)"),
                       Patch(color=S.REF_DARK, alpha=0.85, label="noche, 00–06 h (caja oscura)")], fontsize=7.5,
              loc="upper left")
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels, fontsize=7)
    ax.set_xlim(-0.6, len(allr) - 0.4)
    ax.set_ylabel("Duración del episodio < 70 mg/dL [min]")
    ax.set_title("n = episodios de día / de noche (≥ 15 min bajo 70 mg/dL)", fontsize=8, fontweight="normal",
                 color=S.INK2)
    _header(fig, "De noche, los episodios de hipoglicemia duran más que de día",
            "Hipótesis H1 (rescates nocturnos): mientras la persona duerme nadie corrige la hipoglicemia, así que la "
            "noche\ndebe protegerse en la decisión de la hora de dormir (tope de rescates esperados al dormir, «MPC "
            "noche»),\nsin contar con rescates nocturnos. HUPA-0023 tiene muy pocos episodios nocturnos (3).")
    fig.tight_layout(rect=(0, 0.1, 1, 0.96))
    S.save(fig, "eda_clave_1_duracion_noche.png")

    # 2 · episodios con ingesta anotada, día y noche, todos los pacientes
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    w = 0.38
    for xi, r in enumerate(allr):
        ep = r["episodes"]
        for side, flag in ((-1, False), (1, True)):
            sub = ep.loc[ep["night"] == flag] if len(ep) else ep
            xb = xi + side * w / 2
            if len(sub) == 0:
                ax.text(xb, 1, "sin\nepis.", ha="center", fontsize=6.5, color=S.INK2)
                continue
            v = 100 * sub["rescued"].mean()
            ax.bar(xb, v, w, color=color_of(r["cod"]), alpha=0.85 if flag else 0.35, lw=0)
            ax.text(xb, v + 1, f"{v:.0f} %", ha="center", fontsize=7, color=S.INK2)
    ax.legend(handles=[Patch(color=S.REF_DARK, alpha=0.35, label="día (barra clara)"),
                       Patch(color=S.REF_DARK, alpha=0.85, label="noche, 00–06 h (barra oscura)")], fontsize=7.5,
              loc="upper right")
    ax.set_xticks(range(len(allr)))
    ax.set_xticklabels([f"{r['cod']}\nn = {int((~r['episodes']['night']).sum()) if len(r['episodes']) else 0} / "
                        f"{int(r['episodes']['night'].sum()) if len(r['episodes']) else 0}" for r in allr], fontsize=7)
    ax.set_ylim(0, 60)
    ax.set_ylabel("Episodios con una ingesta anotada [%]")
    ax.set_title("Ingesta anotada entre 15 min antes del inicio y el fin del episodio · n = episodios día / noche",
                 fontsize=8, fontweight="normal", color=S.INK2)
    _header(fig, "De noche casi ningún episodio de hipoglicemia se rescata",
            "Hipótesis H1 (rescates nocturnos): un plan que cuente con rescates durante la noche no se cumple en la "
            "práctica. HUPA-0023 tiene muy pocos episodios nocturnos (3);\nHUPA-0028 casi no anota "
            "ingestas (176 comidas en 594 días).")
    fig.tight_layout(rect=(0, 0.1, 1, 0.96))
    S.save(fig, "eda_clave_2_rescates_noche.png")

    # 3 · respuesta del CGM a un rescate, todos los pacientes con ingestas tipo rescate (sin HUPA-0017: no tiene)
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    cross = {}
    for cod, r in resc.items():
        grid, tr = r["grid"], r["trajs"]
        med = np.median(tr, 0)
        main = cod in COLORS
        few = "" if len(tr) >= MIN_RESCUES else ", no concluyente"
        ax.plot(grid, med, color=color_of(cod), lw=2.2 if main else 1.4, label=f"{cod} ({len(tr)} ingestas{few})")
        k = np.flatnonzero((grid >= 0) & (med >= ONSET_RISE))
        if k.size and k[0] > 0:
            x = float(np.interp(ONSET_RISE, [med[k[0] - 1], med[k[0]]], [grid[k[0] - 1], grid[k[0]]]))
            cross[cod] = x
            ax.plot([x], [ONSET_RISE], "o", color=color_of(cod), ms=7, mec=S.SURFACE, mew=1.2, zorder=5)
    # rótulos de los cruces en una franja bajo las curvas, separados al menos 8 min para que no se tapen
    y_lab = -22.0
    xs, last = [], -1e9
    for cod, x in sorted(cross.items(), key=lambda kv: kv[1]):
        xl = max(x, last + 8.0)
        xs.append((cod, x, xl))
        last = xl
    shift = max(0.0, xs[-1][2] - 88.0) if xs else 0.0
    for cod, x, xl in xs:
        xl -= shift
        ax.plot([x, x, xl], [ONSET_RISE, y_lab + 5, y_lab + 2.2], color=color_of(cod), lw=0.9, zorder=4)
        ax.text(xl, y_lab, f"{x:.0f} min", ha="center", va="center", fontsize=7.5, color=S.INK,
                bbox={"boxstyle": "round,pad=0.25", "fc": S.SURFACE, "ec": color_of(cod), "lw": 1.0})
    ax.axvline(0, color=S.REF_DARK, lw=0.8)
    ax.axhline(ONSET_RISE, color=S.REF, lw=0.8, ls="--")
    ax.text(90, ONSET_RISE - 3.5, f"+{ONSET_RISE:.0f} mg/dL", color=S.INK2, fontsize=7, ha="right")
    ax.set_ylim(y_lab - 6, None)
    ax.set_xlabel("Minutos desde la ingesta tipo rescate (≤ 30 g, CGM < 80 mg/dL y bajando)")
    ax.set_ylabel("CGM − CGM en la ingesta [mg/dL]")
    ax.set_title(f"Línea: mediana de las trayectorias del CGM · punto: minuto en que la mediana sube "
                 f"{ONSET_RISE:.0f} mg/dL", fontsize=8, fontweight="normal", color=S.INK2)
    ax.legend(fontsize=7.5, loc="upper left")
    ok = {c: x for c, x in cross.items() if len(resc[c]["trajs"]) >= MIN_RESCUES}
    _header(fig, f"El CGM tarda {min(ok.values()):.0f}–{max(ok.values()):.0f} min en reflejar un rescate",
            "Hipótesis H2 (retardo del CGM): el sensor mide la glucosa intersticial, que va atrasada respecto de la "
            "sangre; el gemelo debe incluir un estado de retardo\n(dG_CGM/dt = (G − G_CGM)/τs) en vez de comparar "
            "el CGM directamente con la glucosa en sangre. HUPA-0017 no tiene ingestas tipo rescate.")
    fig.tight_layout(rect=(0, 0.1, 1, 0.96))
    S.save(fig, "eda_clave_3_respuesta_rescate.png")

    # 4 · demora observada (los mismos cruces de +10 mg/dL de la figura 3) vs gemelo según τs
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    sim15 = onset_sim[KEY_RESCUE_G]
    ax.plot(TAUS, [sim15[t]["Gcgm"] for t in TAUS], color=S.INK2, lw=1.8,
            label=f"gemelo, lectura del sensor (rescate de {KEY_RESCUE_G:.0f} g)")
    g_blood = sim15[TAUS[0]]["G"]
    ax.axhline(g_blood, color=S.REF, lw=1, ls=":")
    ax.text(TAUS[0], g_blood - 1.8, f"gemelo, glucosa en sangre (sin sensor): {g_blood} min", color=S.INK2,
            fontsize=7)
    tau_of = {}
    for cod, x in sorted(cross.items(), key=lambda kv: kv[1]):
        r = resc[cod]
        t_hat = tau_from_onset(sim15, x)
        tau_of[cod] = t_hat
        main = cod in COLORS
        ax.axhline(x, color=color_of(cod), lw=1.6 if main else 1.0, zorder=1)
        ax.plot([t_hat], [x], "o", color=color_of(cod), ms=8, mec=S.SURFACE, mew=1.3, zorder=5)
        few = "" if len(r["trajs"]) >= MIN_RESCUES else ", no concluyente"
        ax.text(TAUS[-1] + 0.8, x, f"{cod}: {x:.0f} min\n{len(r['trajs'])} rescates de ~{np.median(r['grams']):.0f} g"
                f"{few}", fontsize=7, color=S.INK2, va="center", ha="left")
        t_txt = "≈ 0" if t_hat <= TAUS[0] + 0.5 else f"≈ {t_hat:.0f}"
        ax.annotate(f"τs {t_txt}", (t_hat, x), xytext=(0, 7), textcoords="offset points", fontsize=7.5,
                    color=S.INK, ha="center", va="bottom", fontweight="bold",
                    bbox={"boxstyle": "round,pad=0.15", "fc": S.SURFACE, "ec": "none", "alpha": 0.9})
    ax.axvline(TAU_MODEL, color=S.REF_DARK, lw=0.8, ls="--")
    ax.text(TAU_MODEL + 0.4, 36.2, "τs del gemelo = 10 min", color=S.INK2, fontsize=7)
    ax.set_xlim(-1, 31)
    ax.set_ylim(9.5, 37.5)
    ax.set_xlabel("Retardo del sensor τs en el gemelo [min]")
    ax.set_ylabel(f"Minutos hasta subir {ONSET_RISE:.0f} mg/dL tras el rescate")
    ax.set_title("Línea horizontal: demora observada (figura 3) · punto: τs del gemelo que la reproduce, con la "
                 f"curva del rescate de {KEY_RESCUE_G:.0f} g", fontsize=7.5, fontweight="normal", color=S.INK2)
    ax.legend(fontsize=7.5, loc="upper left", bbox_to_anchor=(0, 0.93), framealpha=0.9)
    th = [t for c, t in tau_of.items() if len(resc[c]["trajs"]) >= MIN_RESCUES]
    th_main = [tau_of[c] for c in COLORS if c in tau_of]
    zero = [c for c, t in tau_of.items() if t <= TAUS[0] + 0.5 and len(resc[c]["trajs"]) >= MIN_RESCUES]
    where = ("dentro del rango de P001 y HUPA-0027" if min(th_main) <= TAU_MODEL <= max(th_main)
             else "justo en el borde inferior del rango de P001 y HUPA-0027" if min(th_main) - TAU_MODEL <= 2
             else "bajo el rango de P001 y HUPA-0027")
    fmt = lambda t: "0" if t <= TAUS[0] + 0.5 else f"{t:.0f}"
    _header(fig, f"En P001 y HUPA-0027 la demora del CGM solo se reproduce con un retardo τs ≈ "
                 f"{fmt(min(th_main))}–{fmt(max(th_main))} min",
            f"Hipótesis H2 (retardo del CGM): sin retardo el gemelo sube 10 mg/dL a los {g_blood} min, antes que P001 "
            f"y HUPA-0027. Con todos los pacientes con ≥ {MIN_RESCUES} rescates el rango\nes τs ≈ "
            f"{fmt(min(th))}–{fmt(max(th))} min"
            + (f" ({', '.join(zero)} responde sin retardo, con pocos rescates)" if zero else "")
            + f". El valor usado, 10 min, queda {where}; su sensibilidad a 15 y 20 min se evaluó en la fase 3.")
    fig.tight_layout(rect=(0, 0.1, 1, 0.96))
    S.save(fig, "eda_clave_4_retardo_tau.png")


def fig_stock(daily, daily_all):
    fig, axes = plt.subplots(1, 3, figsize=(15, 3.9), gridspec_kw={"width_ratios": [1.25, 1.25, 1]})
    for ax, col, cap, title in ((axes[0], "boluses", STOCK_BOLUSES, "A · Bolos por día (tope del stock: 8)"),
                                (axes[1], "snacks", STOCK_SNACKS, "B · Ingestas sin bolo por día (tope: 4)")):
        bins = np.arange(-0.5, max(cap, max(d[col].max() for d in daily_all.values())) + 1.5)
        n = len(daily_all)
        w = 0.84 / n
        for k, (cod, d) in enumerate(daily_all.items()):
            h, _ = np.histogram(d[col], bins=bins)
            ax.bar(bins[:-1] + 0.5 + (k - (n - 1) / 2) * w, 100 * h / len(d), w, color=color_of(cod), lw=0,
                   label=f"{cod} ({len(d)} d): media {d[col].mean():.1f}, p95 {d[col].quantile(.95):.0f}")
        ax.axvline(cap + 0.5, color=S.REF_DARK, lw=1, ls="--")
        ax.set_xlabel("Cantidad por día (6:00 a 6:00)")
        ax.set_ylabel("Días [%]")
        ax.set_title(title)
        ax.legend(fontsize=6.5)
    ax = axes[2]
    for cod, d in daily.items():
        d = d.sort_values("day")
        roll = d.set_index(pd.to_datetime(d["day"]))["carbs"].rolling("28D", min_periods=10)
        ax.plot(roll.mean().index, roll.mean().values, color=COLORS[cod], label=f"{cod}: media móvil 28 días")
        ax.fill_between(roll.mean().index, roll.quantile(0.25).values, roll.quantile(0.75).values, color=COLORS[cod],
                        alpha=0.15, lw=0)
    ax.set_ylabel("Carbohidratos del día [g]")
    ax.set_title("C · El consumo diario cambia en meses, no de un día a otro")
    ax.legend(fontsize=7)
    for lab in ax.get_xticklabels():
        lab.set_fontsize(7)
    fig.tight_layout()
    return S.save(fig, "eda_stock.png")


def fig_generated(meals_by, daily, synth):
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.6))
    ax = axes[0]
    bins = np.arange(0, 24.01, 0.5)
    for cod, m in meals_by.items():
        h = m["tl"].dt.hour + m["tl"].dt.minute / 60
        ax.hist(h, bins=bins, density=True, histtype="step", lw=1.8, color=COLORS[cod], label=f"{cod} (real)")
    ax.hist(synth[cod_first(synth)]["hours"], bins=bins, density=True, color=S.REF, alpha=0.5,
            label="mundo de prueba (make_day_plan)")
    ax.set_xticks(range(0, 25, 3))
    ax.set_xlabel("Hora de la ingesta")
    ax.set_ylabel("Densidad")
    ax.set_title("A · Horas de las comidas")
    ax.legend(fontsize=7)

    ax = axes[1]
    for cod, d in daily.items():
        v = np.sort(d["carbs"].to_numpy())
        ax.plot(v, np.arange(1, len(v) + 1) / len(v), color=COLORS[cod], label=f"{cod} (real)")
        sv = np.sort(synth[cod]["totals"])
        ax.plot(sv, np.arange(1, len(sv) + 1) / len(sv), color=COLORS[cod], ls="--", lw=1.2,
                label=f"{cod} (generado, {synth[cod]['daily']:.0f} g/día)")
    ax.set_xlabel("Carbohidratos del día [g]")
    ax.set_ylabel("Fracción acumulada de días")
    ax.set_title("B · Carbohidratos diarios: real vs generado")
    ax.legend(fontsize=7)

    ax = axes[2]
    x = np.arange(1, 11)
    for k, (cod, d) in enumerate(daily.items()):
        h = np.array([np.mean(d["intakes"] == i) for i in x]) * 100
        ax.bar(x + (k - 0.5) * 0.4, h, 0.4, color=COLORS[cod], label=f"{cod} (real): media {d['intakes'].mean():.1f}")
    ax.axvline(3, color=S.REF_DARK, lw=1, ls="--")
    ax.text(3.15, ax.get_ylim()[1] * 0.9, "generado: 3 siempre", color=S.INK2, fontsize=7)
    ax.set_xticks(x)
    ax.set_xlabel("Ingestas con gramos por día")
    ax.set_ylabel("Días [%]")
    ax.set_title("C · Número de ingestas por día")
    ax.legend(fontsize=7, loc="upper right")
    fig.tight_layout()
    return S.save(fig, "eda_generacion.png")


def cod_first(d):
    return next(iter(d))


# ---------------------------------------------------------------- informe

def pct(v, q):
    return float(np.percentile(v, q))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dias-tau", type=int, default=25, help="días válidos por paciente para el perfil de τs")
    args = ap.parse_args()
    t_start = time.time()
    if not (CACHE / "pacientes.pkl").exists():
        download(None)
    with open(CACHE / "pacientes.pkl", "rb") as fh:
        pats = pickle.load(fh)
    missing = [c for c in pats for tool in TOOLS if not (CACHE / f"{tool}_{c}.pkl").exists()]
    if missing:
        download(sorted(set(missing)))
    S.setup()

    print("Inventario")
    inv = []
    for cod, p in pats.items():
        g = glucose(cod)
        t = treatments(cod)
        inv.append({"cod": cod, "origen": p["origen"], "zona": p["zona"], "desde": p["primer_dia"],
                    "hasta": p["ultimo_dia"], "dias": p["dias_con_calidad"], "lecturas": len(g),
                    "comidas": int((t["tipo"] == "meal").sum()), "bolos": int((t["tipo"] == "rapid_insulin").sum()),
                    "basal": int((t["tipo"] == "basal_insulin").sum()), "fuente": ", ".join(sorted(t["fuente"].unique())),
                    "media": g["y"].mean(), "cv": 100 * g["y"].std() / g["y"].mean(),
                    "tir": 100 * g["y"].between(70, 180).mean(), "tbr": 100 * (g["y"] < 70).mean(),
                    "tar": 100 * (g["y"] > 180).mean()})

    print("H1 · noche")
    night = [night_analysis(c) for c in MAIN]
    others = [c for c in pats if c not in MAIN]
    og = pd.concat([glucose(c) for c in others]) if others else None
    others_hour = og.groupby(og["tl"].dt.hour)["y"].apply(lambda v: 100 * np.mean(v < 70)) if og is not None else None
    others_night = [night_analysis(c) for c in others]
    fig_night(night, others_hour, others_night)

    print("H2 · sensor")
    sens = {c: sensor_stats(c, pats) for c in pats}
    resc = {c: rescue_response(c) for c in MAIN}
    taus = {}
    for c in MAIN:
        t0 = time.time()
        taus[c] = tau_profile(c, pats, n_days=args.dias_tau)
        print(f"  perfil τs {c}: {time.time() - t0:.0f} s")
    onset_sim = {g: gemelo_onset(g) for g in (15.0, 20.0)}
    fig_sensor({c: sens[c] for c in MAIN}, resc, taus, onset_sim)
    resc_all = dict(resc)
    for c in sorted(pats):
        if c not in resc_all and c != "HUPA-0017":
            r = rescue_response(c)
            if len(r["trajs"]) and np.isfinite(r["onset"]).any():
                resc_all[c] = r
    key_figures(night, others_night, resc_all, onset_sim)
    fig_sensor_quality(sens)

    print("H3 · stock")
    daily, meals_by = {}, {}
    for c in MAIN:
        daily[c], meals_by[c] = daily_counts(c)
    daily_all = dict(daily)
    for c in sorted(pats):
        if c not in daily_all:
            d, _ = daily_counts(c)
            if len(d) >= 5:
                daily_all[c] = d
    fig_stock(daily, daily_all)

    print("G · datos generados")
    synth = {}
    for c in MAIN:
        dc = float(daily[c]["carbs"].median())
        h, gr, tot = synthetic_days(dc)
        synth[c] = {"hours": h, "grams": gr, "totals": tot, "daily": dc}
    fig_generated(meals_by, daily, synth)

    write_report(inv, night, others_night, sens, resc, taus, onset_sim, daily, daily_all, meals_by, synth,
                 time.time() - t_start)


def write_report(inv, night, others_night, sens, resc, taus, onset_sim, daily, daily_all, meals_by, synth, elapsed):
    L = []
    w = L.append
    w("# Análisis exploratorio: datos que respaldan los supuestos del gemelo y del MPC")
    w("")
    w(f"> Generado por `scripts/datos/eda_supuestos.py` el {date.today().isoformat()} ({elapsed / 60:.0f} min). No editar a "
      "mano. Solo resultados agregados: ningún dato crudo de los pacientes está en el repositorio.")
    w("")
    w("**Datos.** Plataforma del equipo (servidor MCP «Gemelo P7»), solo pacientes autorizados para uso con IA. P001 "
      "es un paciente real de la plataforma (Chile, FreeStyle Libre vía LibreView). Los HUPA son del conjunto público "
      "HUPA-UCM: Hidalgo, J. I., Alvarado, J., Botella, M., Aramendi, A., Velasco, J. M., & Garnica, O. (2024). "
      "*HUPA-UCM Diabetes Dataset* (V1). Mendeley Data. https://doi.org/10.17632/3hbcscwz44.1 (CC BY 4.0). Solo se "
      "usan lecturas medidas del CGM (`observado = True`), nunca las interpoladas.")
    w("")
    w("## 0. Inventario")
    w("")
    w("| Paciente | Origen | Zona | Período | Días | Lecturas CGM | Comidas | Bolos | Basal | Media [mg/dL] | CV [%] | "
      "TIR [%] | TBR<70 [%] | TAR>180 [%] |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in inv:
        w(f"| {r['cod']} | {r['origen']} | {r['zona']} | {r['desde']} a {r['hasta']} | {r['dias']} | {r['lecturas']:,} | "
          f"{r['comidas']} | {r['bolos']} | {r['basal']} | {r['media']:.0f} | {r['cv']:.0f} | {r['tir']:.0f} | "
          f"{r['tbr']:.1f} | {r['tar']:.0f} |".replace(",", "."))
    w("")
    w("El análisis se centra en **P001** y **HUPA-0027**, los dos historiales largos (≈ 2 años cada uno) que usa el "
      "proyecto para personalizar el gemelo. Los otros cuatro HUPA son cortos o tienen pocos registros de comidas y "
      "sirven de contraste.")
    w("")

    w("## Figuras clave")
    w("")
    w("Cuatro figuras, cada una con un resultado (título) y la hipótesis que respalda (pie). El detalle está en "
      "las secciones 1 y 2.")
    w("")
    w("| Figura | Resultado que muestra | Hipótesis que valida |")
    w("|---|---|---|")
    w("| [1](figuras/eda_clave_1_duracion_noche.png) | De noche los episodios < 70 mg/dL duran más que de día (5 "
      "pacientes; sin HUPA-0017, que no tiene episodios nocturnos) | H1 · Proteger la noche al dormir, sin contar con rescates nocturnos |")
    w("| [2](figuras/eda_clave_2_rescates_noche.png) | De noche casi ningún episodio tiene una ingesta anotada (5 "
      "pacientes) | H1 · Proteger la noche al dormir, sin contar con rescates nocturnos |")
    w("| [3](figuras/eda_clave_3_respuesta_rescate.png) | El CGM tarda 12–28 min en subir 10 mg/dL tras un rescate (P001 "
      "y HUPA-0023, 0026, 0027 y 0028) | "
      "H2 · El gemelo necesita un estado de retardo del sensor |")
    w("| [4](figuras/eda_clave_4_retardo_tau.png) | Con las mismas demoras de la figura 3, el gemelo las reproduce con "
      "τs ≈ 7–19 min en P001 y HUPA-0027 (0–19 min con todos; HUPA-0026 responde sin retardo), con un rescate de 15 g; "
      "sin retardo el gemelo respondería a los 12 min | H2 · τs es un hiperparámetro acotado por los datos (10 min, "
      "dentro del rango) |")
    w("")
    for f in ("eda_clave_1_duracion_noche", "eda_clave_2_rescates_noche", "eda_clave_3_respuesta_rescate",
              "eda_clave_4_retardo_tau"):
        w(f"![{f}](figuras/{f}.png)")
        w("")

    # H1
    w("## 1. H1 · La hipoglicemia nocturna es más frecuente, dura más y no se rescata")
    w("")
    w("**Supuesto del modelo.** En la decisión de la hora de dormir el MPC limita los rescates esperados durante la "
      "noche (`rescue_limit_night`, «MPC noche») y usa un horizonte largo: despertar a la persona para comer cuesta "
      "más que un rescate de día, así que la noche se protege antes de dormir y no con rescates.")
    w("")
    w("![Hipoglicemia nocturna](figuras/eda_noche.png)")
    w("")
    w("*A: tiempo bajo 70 mg/dL por hora local (sombreado: 00–06 h, la noche del consenso internacional). B: duración "
      "de los episodios < 70 mg/dL (≥ 15 min). C: episodios con una ingesta anotada entre 15 min antes del inicio y el "
      "fin del episodio.*")
    w("")
    w("| Paciente | TBR<70 noche | TBR<70 día | TBR<54 noche | TBR<54 día | Episodios noche / día | Duración mediana "
      "noche / día [min] | Con ingesta noche / día | Noches con ≥ 1 episodio |")
    w("|---|---|---|---|---|---|---|---|---|")
    for r in night + others_night:
        ep = r["episodes"]
        if not len(ep):
            continue
        n, d = ep[ep["night"]], ep[~ep["night"]]
        if len(n) < 5 or len(d) < 5:      # historiales cortos: sin episodios suficientes para comparar
            continue
        w(f"| {r['cod']} | {r['tbr70_night']:.1f} % | {r['tbr70_day']:.1f} % | {r['tbr54_night']:.2f} % | "
          f"{r['tbr54_day']:.2f} % | {len(n)} / {len(d)} | {n['dur'].median():.0f} / {d['dur'].median():.0f} | "
          f"{100 * n['rescued'].mean():.0f} % / {100 * d['rescued'].mean():.0f} % | "
          f"{r['frac_nights_with_ep']:.0f} % de {r['n_nights']} |")
    w("")
    p, h = night[0], night[1]
    pe, he = p["episodes"], h["episodes"]
    ratio = p["tbr70_night"] / p["tbr70_day"]
    w("**Lectura.**")
    w("")
    w(f"- En **P001** el tiempo bajo 70 es **{ratio:.1f} veces** mayor de noche ({p['tbr70_night']:.1f} %) que de día "
      f"({p['tbr70_day']:.1f} %), con un máximo entre la 1 y las 4 de la mañana. La noche sola ya supera la meta "
      "de TBR < 4 % del Informe.")
    w(f"- En **HUPA-0027** el TBR nocturno ({h['tbr70_night']:.1f} %) es parecido al diurno ({h['tbr70_day']:.1f} %); "
      "su peak está en la tarde (14–17 h). La concentración nocturna **no es universal**: es fuerte en P001 y en "
      "HUPA-0026, débil en HUPA-0027 y HUPA-0028. Por eso el tope nocturno es un parámetro del MPC y no una regla fija.")
    w(f"- Lo que sí se repite en los dos pacientes es **cómo terminan los episodios**: de noche la mediana dura "
      f"{pe.loc[pe['night'], 'dur'].median():.0f} min en P001 y {he.loc[he['night'], 'dur'].median():.0f} min en "
      f"HUPA-0027, contra {pe.loc[~pe['night'], 'dur'].median():.0f} y {he.loc[~he['night'], 'dur'].median():.0f} min "
      f"de día, y solo el {100 * pe.loc[pe['night'], 'rescued'].mean():.0f} % y el "
      f"{100 * he.loc[he['night'], 'rescued'].mean():.0f} % tienen una ingesta anotada (de día, "
      f"{100 * pe.loc[~pe['night'], 'rescued'].mean():.0f} % y {100 * he.loc[~he['night'], 'rescued'].mean():.0f} %). "
      "Mientras la persona duerme, la hipoglicemia se resuelve sola, lento, o no se resuelve.")
    w("- **Los otros HUPA (panel C) siguen el mismo patrón:** en HUPA-0023 y HUPA-0026 la fracción de episodios con "
      "ingesta anotada también cae de noche (50 → 33 % y 15 → 5 %). HUPA-0017 no tiene episodios nocturnos y HUPA-0023 "
      "solo 3, así que no permiten concluir. HUPA-0028 casi no anota ingestas (176 comidas en 594 días), por lo que "
      "su 1 % / 0 % refleja falta de registro más que falta de rescates.")
    w("- **Veredicto: H1 se valida.** Un plan que cuente con rescates nocturnos no se cumple en la práctica, así que "
      "el riesgo de la noche debe cubrirse en la decisión de la hora de dormir. Esto respalda el tope de rescates "
      "esperados al dormir y la alarma nocturna más baja del «MPC noche».")
    w("- *Limitación:* una ingesta no anotada no aparece; el porcentaje de rescates es una cota inferior. Algunos "
      "episodios nocturnos cortos pueden ser artefactos por compresión del sensor (ver H2), lo que refuerza no "
      "reaccionar a una sola lectura nocturna.")
    w("")

    # H2
    w("## 2. H2 · El CGM va atrasado y su error es lento: retardo del sensor como hiperparámetro")
    w("")
    w("**Supuesto del modelo.** El gemelo no compara el CGM con la glucosa en sangre $G$ sino con un estado "
      "intersticial que la sigue con retardo,")
    w("")
    w("$$\\frac{dG_{CGM}}{dt} = \\frac{G - G_{CGM}}{\\tau_s}, \\qquad \\tau_s = 10 \\text{ min (fijo, no se ajusta)},$$")
    w("")
    w("y el ruido del sensor es autocorrelado (Breton y Kovatchev 2008: $e_k = 0.7\\,(e_{k-1} + w_k)$, transformado "
      "con una Johnson SU). El planificador usa una escala de error del CGM de $\\sigma = 12$ mg/dL.")
    w("")
    w("**Cómo se midió sin glucemias de referencia.** La plataforma no tiene glucemias capilares, así que el error "
      "del CGM no se puede medir contra la sangre. Se usaron tres pruebas indirectas: (i) la demora con que el CGM "
      "responde a una ingesta tipo rescate, comparada con la que predice el gemelo para cada $\\tau_s$; (ii) el "
      "perfil del error de ajuste del gemelo según $\\tau_s$; (iii) el ruido de alta frecuencia del CGM (segunda "
      "diferencia de tríos de lecturas, $e_k = y_k - (y_{k-1} + y_{k+1})/2$, cuya varianza es $1.5\\,\\sigma^2$ si "
      "el ruido es blanco) frente al error total del gemelo ajustado.")
    w("")
    w("![Sensor](figuras/eda_sensor.png)")
    w("")
    w(f"*A: CGM alrededor de una ingesta tipo rescate (≤ 30 g, CGM < 80 mg/dL y bajando en los 20 min previos), "
      f"relativo al valor en la ingesta. B: minutos hasta que la glucosa sube {ONSET_RISE:.0f} mg/dL tras la ingesta: "
      "observado (mediana de cada paciente) y en el gemelo (rescate de 15 o 20 g con absorción de 20 min, decisión "
      "M11) para cada τs; la línea punteada es la glucosa en sangre del gemelo, sin sensor. C: RMSD mediano del "
      "ajuste del gemelo a días válidos (p1, p3, Gb y comidas con resorte) según τs, relativo a τs = 10 min. D: ruido "
      "blanco del CGM (lecturas cada 15 min, estimador robusto) contra el error del gemelo ajustado (desviación "
      "estándar de los residuos y autocorrelación entre lecturas seguidas, ρ₁).*")
    w("")
    w("| Paciente | Ingestas tipo rescate | Gramos (mediana) | Minutos hasta +10 mg/dL (mediana, p25–p75) |")
    w("|---|---|---|---|")
    for c, r in resc.items():
        on = r["onset"][np.isfinite(r["onset"])]
        w(f"| {c} | {len(r['trajs'])} | {np.median(r['grams']):.0f} g | {np.median(on):.0f} "
          f"({pct(on, 25):.0f}–{pct(on, 75):.0f}) |")
    w("")
    w("| Gemelo (rescate de 15 g) | Sangre | " + " | ".join(f"τs = {t}" for t in TAUS) + " |")
    w("|---|---|" + "---|" * len(TAUS))
    o15 = onset_sim[15.0]
    w(f"| Minutos hasta +10 mg/dL | {o15[TAUS[0]]['G']} | " + " | ".join(str(o15[t]["Gcgm"]) for t in TAUS) + " |")
    w("")
    w("| Paciente | Días ajustados | " + " | ".join(f"τs = {t} min" for t in TAUS) + " |")
    w("|---|---|" + "---|" * len(TAUS))
    for c, r in taus.items():
        w(f"| {c} | {r['n_days']} de {r['n_valid']} válidos | " +
          " | ".join(f"{np.median(r['rmsd'][t]):.2f}" for t in TAUS) + " |")
    w("")
    w("*RMSD mediano del ajuste [mg/dL].*")
    w("")
    w("![Calidad del sensor](figuras/eda_sensor_calidad.png)")
    w("")
    w("*A: fracción de días de cada mes de P001 cuyo intervalo del sensor es 15 min (historial del FreeStyle Libre) o "
      "5 min. B: distribución de los huecos sin lecturas de más de 30 min.*")
    w("")
    w("| Paciente | Días cada 15 / 5 min | Huecos > 2 h al mes | Lecturas en el piso (≤ 40) | Ruido blanco σ (15 min) | "
      "Ruido blanco σ (5 min) |")
    w("|---|---|---|---|---|---|")
    for c, s in sens.items():
        s5 = f"{s['sigma_wn_5']:.1f} mg/dL (n = {s['n_trip_5']})" if s["n_trip_5"] >= 30 else "— (sin tramos de 5 min)"
        w(f"| {c} | {s['share_15']:.0f} % / {s['share_5']:.0f} % | {s['gaps_gt2h_per_month']:.1f} | "
          f"{s['lo_readings_pct']:.2f} % | {s['sigma_wn_15']:.1f} mg/dL | {s5} |")
    w("")
    on_p = np.median(resc["P001"]["onset"][np.isfinite(resc["P001"]["onset"])])
    on_h = np.median(resc["HUPA-0027"]["onset"][np.isfinite(resc["HUPA-0027"]["onset"])])
    tau_hat = {(c, g): tau_from_onset(onset_sim[g], on) for c, on in (("P001", on_p), ("HUPA-0027", on_h))
               for g in onset_sim}
    lo_t, hi_t = min(tau_hat.values()), max(tau_hat.values())
    spread = {c: 100 * (max(np.median(r["rmsd"][t]) for t in TAUS[1:5]) / min(np.median(r["rmsd"][t]) for t in TAUS[1:5]) - 1)
              for c, r in taus.items()}
    ac_all = np.median(np.r_[taus["P001"]["resid_ac"], taus["HUPA-0027"]["resid_ac"]])
    w("**Lectura.**")
    w("")
    w(f"- **El CGM llega tarde.** Tras una ingesta tipo rescate el CGM deja de bajar, pero tarda una mediana de "
      f"{on_p:.0f} min (P001) y {on_h:.0f} min (HUPA-0027) en subir 10 mg/dL. En el gemelo, la glucosa **en sangre** "
      f"sube 10 mg/dL a los {o15[TAUS[0]]['G']} min de un rescate de 15 g: sin retardo del sensor, el gemelo "
      f"respondería un {100 * (1 - o15[TAUS[0]]['G'] / np.mean([on_p, on_h])):.0f} % antes de lo observado. La demora "
      f"real se reproduce con τs ≈ {lo_t:.0f}–{hi_t:.0f} min según el paciente y los gramos del rescate (15 o 20 g; "
      f"P001: {tau_hat[('P001', 15.0)]:.0f}–{tau_hat[('P001', 20.0)]:.0f} min, HUPA-0027: "
      f"{tau_hat[('HUPA-0027', 15.0)]:.0f}–{tau_hat[('HUPA-0027', 20.0)]:.0f} min; panel B). El τs = 10 min del "
      "gemelo está en el extremo bajo de ese rango, que coincide con los 5–15 min de la literatura para el "
      "FreeStyle Libre más el suavizado del historial. El riesgo de quedarse corto está medido: en la fase 3, con "
      "el mundo de prueba con τs = 15 y 20 min y el gemelo con 10, el MPC sigue cumpliendo las metas (bajo 70 de "
      "1,9 % y 2,6 %; `archivo/experimentos_intermedios/resultados_fase3.md`).")
    w(f"- **El error no es ruido blanco.** El ruido de alta frecuencia del CGM es de solo ≈ "
      f"{np.mean([sens[c]['sigma_wn_15'] for c in MAIN]):.0f} mg/dL: el historial del Libre viene suavizado. Pero el "
      f"error entre el gemelo ajustado y el CGM es de {np.median(taus['P001']['resid_sd']):.0f}–"
      f"{np.median(taus['HUPA-0027']['resid_sd']):.0f} mg/dL con autocorrelación ρ₁ ≈ {ac_all:.2f}: lento y "
      "persistente. Un suavizado así también agrega atraso. Ambas cosas respaldan modelar el sensor con un estado "
      "de retardo y ruido autocorrelado (AR(1)), no con ruido blanco, y que el σ = 12 mg/dL del planificador quede "
      "entre el ruido puro del sensor y el error total del modelo.")
    w(f"- **τs no se identifica con el ajuste de un día.** Entre τs = 5 y 20 min el RMSD del ajuste cambia menos de "
      f"{max(spread.values()):.0f} % (panel C): el tiempo de absorción de cada comida ($\\tau_m$) compensa el "
      "retardo. Por eso τs no se ajusta por paciente: queda como **hiperparámetro** fijo, calibrado con la respuesta "
      "a rescates (panel B), y su sensibilidad se evalúa aparte (`archivo/scripts/fase3.py`: τs = 5, 15 y 20 min).")
    w(f"- **El sensor de Chile no es el de la literatura.** P001 (FreeStyle Libre vía LibreView) tiene "
      f"{sens['P001']['share_15']:.0f} % de días con lecturas cada 15 min y {sens['P001']['share_5']:.0f} % cada 5 min, "
      f"según el mes (panel A de la segunda figura), y {sens['P001']['gaps_gt2h_per_month']:.1f} huecos de más de 2 h "
      "al mes (cambios de sensor, teléfono lejos). Los sensores de la literatura (Dexcom, Guardian) miden cada 5 min. "
      "Esto respalda inferir el intervalo del sensor día por día (`day_sensor_interval`), pedir cobertura mínima a "
      "los días con que se ajusta el gemelo y usar un retardo en el modelo: con lecturas cada 15 min, el MPC ve "
      "tarde una caída.")
    w(f"- **Veredicto: H2 se valida.** Los datos muestran atraso, error autocorrelado y un muestreo irregular, y la "
      f"demora observada tras un rescate solo se reproduce con un retardo de {lo_t:.0f}–{hi_t:.0f} min: sin retardo "
      "el gemelo respondería demasiado rápido. τs es un hiperparámetro con sustento, no un valor medido con "
      "precisión. *Limitación:* sin glucemias "
      "capilares el retardo se separa de la absorción solo a través del gemelo (absorción de rescate de 20 min); "
      "la hora anotada de la ingesta puede estar corrida algunos minutos.")
    w("")

    # H3
    w("## 3. H3 · Comidas y bolos diarios estables y acotados: stock diario")
    w("")
    w(f"**Supuesto del modelo.** El MPC administra un stock por día, que empieza a las 6:00: como máximo "
      f"{STOCK_BOLUSES} bolos contando los de comida, con inyecciones reservadas para las comidas que faltan, y "
      f"{STOCK_SNACKS} ingestas extra (colaciones, pre-ejercicio, rescates), una guardada para un rescate. "
      "(Topes de la configuración de esa fecha; la versión entregada usa 6 bolos y 2 colaciones.)")
    w("")
    w("![Stock diario](figuras/eda_stock.png)")
    w("")
    w("*Días del stock (6:00 a 6:00) con registro: CGM con ≥ 70 % de cobertura y al menos una comida y un bolo "
      "anotados. Ingesta sin bolo: comida o rescate sin bolo rápido a ±30 min. C: media móvil de 28 días de los "
      "carbohidratos diarios (banda: p25–p75 de la ventana).*")
    w("")
    w("| Paciente | Días | Bolos/día media (p50, p95, máx) | Ingestas/día media (p50, p95) | Sin bolo/día media "
      "(p95) | Días dentro del tope de bolos / ingestas extra | Carbohidratos [g/día] mediana (CV entre días) | Insulina "
      "rápida [U/día] mediana (CV) |")
    w("|---|---|---|---|---|---|---|---|")
    for c, d in daily_all.items():
        w(f"| {c} | {len(d)} | {d['boluses'].mean():.1f} ({d['boluses'].median():.0f}, {d['boluses'].quantile(.95):.0f}, "
          f"{d['boluses'].max()}) | {d['intakes'].mean():.1f} ({d['intakes'].median():.0f}, "
          f"{d['intakes'].quantile(.95):.0f}) | {d['snacks'].mean():.1f} ({d['snacks'].quantile(.95):.0f}) | "
          f"{100 * np.mean(d['boluses'] <= STOCK_BOLUSES):.0f} % / {100 * np.mean(d['snacks'] <= STOCK_SNACKS):.0f} % | "
          f"{d['carbs'].median():.0f} ({100 * d['carbs'].std() / d['carbs'].mean():.0f} %) | "
          f"{d['insulin'].median():.1f} ({100 * d['insulin'].std() / d['insulin'].mean():.0f} %) |")
    w("")
    dp, dh = daily["P001"], daily["HUPA-0027"]
    daily_drift = {}
    w("**Lectura.**")
    w("")
    w(f"- Las personas reales usan pocas inyecciones: {dp['boluses'].mean():.1f} bolos al día en P001 y "
      f"{dh['boluses'].mean():.1f} en HUPA-0027 (máximo {dp['boluses'].max()} y {dh['boluses'].max()}), y el tope de "
      f"{STOCK_BOLUSES} cubre el {100 * np.mean(dp['boluses'] <= STOCK_BOLUSES):.0f} % de los días de P001 y el "
      f"{100 * np.mean(dh['boluses'] <= STOCK_BOLUSES):.0f} % de los de HUPA-0027. El stock no restringe a la persona: impide que el MPC recomiende más inyecciones de las que "
      "alguien con lápiz acepta en la práctica.")
    rest = {c: d for c, d in daily_all.items() if c not in daily}
    if rest:
        w(f"- **Los otros HUPA confirman el rango** (paneles A y B; {sum(len(d) for d in rest.values())} días con "
          f"registro en total): {min(d['boluses'].mean() for d in rest.values()):.1f}–"
          f"{max(d['boluses'].mean() for d in rest.values()):.1f} bolos al día, máximo "
          f"{max(d['boluses'].max() for d in rest.values())}, y {min(d['snacks'].mean() for d in rest.values()):.1f}–"
          f"{max(d['snacks'].mean() for d in rest.values()):.1f} ingestas sin bolo; todos sus días quedan dentro de "
          "ambos topes. Son historiales cortos (12 a 44 días con registro), así que pesan menos que P001 y HUPA-0027.")
    w(f"- Las ingestas sin bolo son frecuentes en P001 ({dp['snacks'].mean():.1f} al día) y el tope de "
      f"{STOCK_SNACKS} cubre el {100 * np.mean(dp['snacks'] <= STOCK_SNACKS):.0f} % de sus días "
      f"({100 * np.mean(dh['snacks'] <= STOCK_SNACKS):.0f} % en HUPA-0027): es un recurso que se gasta y conviene "
      "repartirlo en el día, la idea del stock.")
    def drift(d):
        x = d.sort_values("day").set_index(pd.to_datetime(d.sort_values("day")["day"]))["carbs"]
        r = x.rolling("28D", min_periods=10).mean().dropna()
        consec = x[x.index.to_series().diff().dt.days == 1]
        prev = x.shift(1)[consec.index]
        return r.min(), r.max(), float(np.corrcoef(consec, prev)[0, 1]) if len(consec) > 10 else np.nan
    for c, d in daily.items():
        lo_r, hi_r, ac1 = drift(d)
        daily_drift[c] = (lo_r, hi_r, ac1)
    w(f"- Los totales diarios varían bastante entre días (CV de los carbohidratos "
      f"{100 * dp['carbs'].std() / dp['carbs'].mean():.0f} % en P001 y "
      f"{100 * dh['carbs'].std() / dh['carbs'].mean():.0f} % en HUPA-0027) y poco se parecen al día anterior "
      f"(correlación entre días seguidos {daily_drift['P001'][2]:.2f} y {daily_drift['HUPA-0027'][2]:.2f}), pero "
      f"su media de 28 días se mueve lento: {daily_drift['P001'][0]:.0f}–{daily_drift['P001'][1]:.0f} g/día en P001 "
      f"y {daily_drift['HUPA-0027'][0]:.0f}–{daily_drift['HUPA-0027'][1]:.0f} g/día en HUPA-0027 a lo largo de "
      "meses (panel C). El día es la escala natural para un presupuesto: lo que se gasta en la mañana no vuelve "
      "hasta el día siguiente, con reservas para las comidas que faltan. Como el nivel cambia en meses, el patrón "
      "de comidas y los topes se reaprenden de una ventana reciente y no se fijan una vez.")
    w("- **Veredicto: H3 se valida.** Los topes del stock están por sobre el uso real en casi todos los días, así que "
      "no deforman la conducta, y hacen explícita una restricción de capacidad que el MPC sin stock ignoraba.")
    w("")

    # G
    w("## 4. Datos generados: los días del mundo de prueba frente a los reales")
    w("")
    w("**Diseño.** El MPC se evalúa en lazo cerrado con días generados por `mpc.closed_loop.make_day_plan`: tres "
      "comidas en ventanas de una hora (7–8, 13–14 y 19:30–20:30 h) que se llevan el 25, 40 y 35 % de los "
      "carbohidratos del día, con una variación log-normal de σ = 0,2 por comida y un error de conteo de σ = 0,25. "
      "Para comparar se generaron 2000 días con los carbohidratos diarios medianos de cada paciente.")
    w("")
    w("![Datos generados](figuras/eda_generacion.png)")
    w("")
    w("| Paciente | Carbohidratos/día real p10–p90 | Generado p10–p90 | Ingestas/día real (media) | Generado | "
      "Ingestas reales fuera de las tres ventanas |")
    w("|---|---|---|---|---|---|")
    for c, d in daily.items():
        m = meals_by[c]
        hh = m["tl"].dt.hour + m["tl"].dt.minute / 60
        inside = ((hh >= 7) & (hh < 8)) | ((hh >= 13) & (hh < 14)) | ((hh >= 19.5) & (hh < 20.5))
        w(f"| {c} | {pct(d['carbs'], 10):.0f}–{pct(d['carbs'], 90):.0f} g | {pct(synth[c]['totals'], 10):.0f}–"
          f"{pct(synth[c]['totals'], 90):.0f} g | {d['intakes'].mean():.1f} | 3 | {100 * (1 - inside.mean()):.0f} % |")
    w("")
    w("**Lectura.**")
    w("")
    w("- **Coherente:** la cantidad diaria generada está centrada en la mediana real y los picos de almuerzo y cena "
      "caen en horas parecidas (13–14 h y 20–21 h). Para comparar estrategias de dosificación en igualdad de "
      "condiciones, el diseño cumple su objetivo.")
    w("- **Refutado en parte: el desayuno.** El de HUPA-0027 se concentra entre 9 y 10 h, no entre 7 y 8, y en "
      "ambos pacientes hay ingestas repartidas durante toda la tarde. El patrón de comidas que usa el MPC con datos "
      "reales se aprende del historial (`mpc/meal_pattern.py`), no de estas ventanas fijas.")
    w("- **Más regular que la realidad:** los días reales tienen más dispersión en los gramos diarios, de 2 a 6 "
      "ingestas y la mayoría de las comidas fuera de las ventanas de una hora (comidas corridas, colaciones). El "
      "mundo de prueba subestima esa variabilidad. Por eso el proyecto agrega variantes (`irregular_meals`: comidas "
      "corridas y omitidas; `add_afternoon_meal`; colaciones ocultas y comidas sin registrar) y valida además con "
      "replay de los días reales (`resultados/gemelo_datos_reales/resultados_replay_real.md`).")
    w("")

    w("## 5. Resumen")
    w("")
    w("| Supuesto | Evidencia | Veredicto | Dónde está en el modelo |")
    w("|---|---|---|---|")
    w(f"| H1 · Evitar rescates nocturnos: proteger la noche al dormir | P001: TBR nocturno {p['tbr70_night']:.1f} % "
      f"contra {p['tbr70_day']:.1f} % de día; en ambos pacientes los episodios nocturnos duran más y menos de "
      f"{max(100 * pe.loc[pe['night'], 'rescued'].mean(), 100 * he.loc[he['night'], 'rescued'].mean()):.0f} % tiene "
      "una ingesta anotada | Validado (la concentración nocturna depende del paciente) | `rescue_limit_night`, "
      "`alarm_cgm_max_night` (`mpc/presets.py`, «MPC noche») |")
    w(f"| H2 · Retardo del CGM como hiperparámetro | El CGM tarda {on_p:.0f}–{on_h:.0f} min en responder a un "
      f"rescate (la sangre del gemelo, {o15[TAUS[0]]['G']} min); error autocorrelado (ρ₁ ≈ {ac_all:.2f}); "
      f"el ajuste no identifica τs entre 5 y 20 min | Validado: τs ≈ {lo_t:.0f}–{hi_t:.0f} min; 10 min es el extremo bajo, "
      "con sensibilidad evaluada | `tau_s` "
      "(`t1dsim/params.py`), `SensorModel` (`t1dsim/sensor.py`) |")
    w(f"| H3 · Stock diario | {dp['boluses'].mean():.1f} y {dh['boluses'].mean():.1f} bolos al día; el tope de 8 "
      f"cubre el {min(100 * np.mean(dp['boluses'] <= 8), 100 * np.mean(dh['boluses'] <= 8)):.0f} % de los días; "
      "media de 28 días que cambia en meses, no entre días seguidos | Validado | `SafetyConfig(stock=True)`, `max_snacks_per_day` (`mpc/config.py`) |")
    w("| Días generados | Centrados en la cantidad diaria real; menos variables en horas y número de ingestas | "
      "Coherente, con sesgo conocido y mitigado | `make_day_plan`, `irregular_meals` (`mpc/closed_loop.py`) |")
    w("")
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"  {OUT_MD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
