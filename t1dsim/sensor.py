"""Sensor CGM: glucosa intersticial con retardo, ruido y muestreo (Informe, ajuste 2).

El modelo entrega la glucosa en sangre G. El CGM mide la glucosa intersticial, que va algunos
minutos atrasada, tiene ruido y llega cada 5 o 15 minutos. El simulador la produce en dos
pasos:

1. **Retardo** (dentro de las ecuaciones, estado ``Gcgm``): dGcgm/dt = (G + r_an − Gcgm)/τs,
   con τs = 10 min por defecto (parámetro ``tau_s``).
2. **Ruido y muestreo** (aquí): modelo de Breton y Kovatchev (2008), el mismo que usa el
   simulador abierto simglucose. Cada 15 min se genera un proceso AR(1)

       e_k = 0.7·(e_{k-1} + w_k),   w_k ~ N(0, 1),

   que se transforma con una distribución Johnson SU, ε = ξ + λ·sinh((e − γ)/δ), con
   ξ = −5.47, λ = 15.9574, γ = −0.5444 y δ = 1.6898 (mg/dL). El ruido se interpola con splines
   cúbicos a la frecuencia del sensor, en tramos de 150 min, igual que simglucose. La
   lectura final se recorta al rango del sensor y se redondea.

La opción ``noise="ar1"`` usa un AR(1) gaussiano simple de desviación estándar ``ar1_sigma``.
Los parámetros por defecto son los de la literatura (sensores Dexcom/Guardian); para el
FreeStyle Libre 2 deben calibrarse con los residuos de la personalización (decisión D8).
"""

from dataclasses import dataclass

import numpy as np
from scipy.interpolate import interp1d

_KNOT_MIN = 15.0    # el modelo de ruido trabaja cada 15 min
_CHUNK_KNOTS = 10   # tramos de 10 intervalos (150 min), como simglucose


@dataclass(frozen=True)
class SensorModel:
    """Configuración del sensor."""

    sample_min: int = 5          # cada cuántos minutos llega una lectura (5 en vivo, 15 en historia)
    delay: bool = True           # usar la glucosa intersticial con retardo (Gcgm) o la de sangre (G)
    noise: str = "johnson"       # "johnson" (Breton-Kovatchev), "ar1" o "none"
    pacf: float = 0.7
    xi: float = -5.47
    lam: float = 15.9574
    gamma: float = -0.5444
    delta: float = 1.6898
    ar1_sigma: float = 10.0      # solo para noise="ar1" [mg/dL]
    noise_scale: float = 1.0     # el mundo de prueba usa otro ruido (p. ej. 1.5)
    lo: float = 40.0             # rango del FreeStyle Libre 2 [mg/dL]
    hi: float = 400.0
    rounding: bool = True
    dropout: float = 0.0         # probabilidad de que falte una lectura

    def noiseless(self):
        """El mismo sensor sin ruido ni pérdidas (para ajustar el modelo a los datos)."""
        return SensorModel(sample_min=self.sample_min, delay=self.delay, noise="none", lo=self.lo, hi=self.hi,
                           rounding=False)


class SensorNoise:
    """Secuencia de ruido de una fila. Es determinista: el ruido de un minuto no cambia al leer más."""

    def __init__(self, model, rng):
        self.model = model
        self.rng = rng
        self._e = None
        self._knots = []      # ruido (mg/dL) en los nudos de 15 min
        self._dropout = {}    # minuto -> ¿falta la lectura?

    def _extend(self, n_knots):
        m = self.model
        while len(self._knots) < n_knots:
            w = self.rng.standard_normal()
            if m.noise == "ar1":
                self._e = w if self._e is None else m.pacf * self._e + np.sqrt(1 - m.pacf ** 2) * w
                eps = m.ar1_sigma * self._e
            else:
                self._e = w if self._e is None else m.pacf * (self._e + w)
                eps = m.xi + m.lam * np.sinh((self._e - m.gamma) / m.delta)
            self._knots.append(eps)

    def noise_at(self, minutes):
        """Ruido [mg/dL] en los minutos pedidos."""
        minutes = np.asarray(minutes, dtype=float)
        if self.model.noise == "none" or minutes.size == 0:
            return np.zeros_like(minutes)
        chunk_len = _CHUNK_KNOTS * _KNOT_MIN
        chunks = np.floor(minutes / chunk_len).astype(int)
        self._extend((chunks.max() + 1) * _CHUNK_KNOTS + 1)
        out = np.empty_like(minutes)
        for c in np.unique(chunks):
            sel = chunks == c
            knots = np.array(self._knots[c * _CHUNK_KNOTS:(c + 1) * _CHUNK_KNOTS + 1])
            t_knots = c * chunk_len + np.arange(_CHUNK_KNOTS + 1) * _KNOT_MIN
            out[sel] = interp1d(t_knots, knots, kind="cubic")(minutes[sel])
        return out * self.model.noise_scale

    def read(self, base, times):
        """Lecturas en ``times`` a partir de la serie por minuto ``base`` (Gcgm o G). NaN si no hay dato."""
        m = self.model
        times = np.asarray(times, dtype=int)
        values = np.full(times.shape, np.nan)
        ok = (times >= 0) & (times < len(base))
        values[ok] = base[times[ok]]
        values = values + self.noise_at(times)
        values = np.clip(values, m.lo, m.hi)
        if m.rounding:
            values = np.round(values)
        if m.dropout > 0:
            for i, t in enumerate(times):
                if int(t) not in self._dropout:
                    self._dropout[int(t)] = self.rng.random() < m.dropout
                if self._dropout[int(t)]:
                    values[i] = np.nan
        return values


def cgm_readings(base, sensor=None, seed=None, t_start=0):
    """Lecturas de CGM de una o varias filas a partir de su glucosa por minuto.

    ``base``: (N, T + 1) o (T + 1,) con Gcgm (o G si el sensor no tiene retardo).
    Devuelve ``(tiempos, lecturas)`` con lecturas de forma (N, n_lecturas).
    """
    sensor = sensor or SensorModel()
    base = np.atleast_2d(base)
    times = np.arange(t_start, base.shape[1], sensor.sample_min)
    seeds = np.random.SeedSequence(seed).spawn(base.shape[0])
    values = np.vstack([SensorNoise(sensor, np.random.default_rng(s)).read(row, times)
                        for row, s in zip(base, seeds)])
    return times, values
