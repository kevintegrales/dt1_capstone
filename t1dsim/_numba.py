"""Acceso a numba con respaldo en Python puro.

Las ecuaciones del modelo se escriben una sola vez, en estilo escalar (una fila a la vez),
y numba las compila a código de máquina. Si numba no está instalado, las mismas funciones
corren como Python normal: el resultado es idéntico, solo que mucho más lento.
"""

try:
    from numba import njit, prange

    HAVE_NUMBA = True
except ImportError:  # pragma: no cover - solo sin numba
    HAVE_NUMBA = False

    def njit(*args, **kwargs):
        if len(args) == 1 and callable(args[0]) and not kwargs:
            return args[0]

        def wrap(func):
            return func

        return wrap

    prange = range

__all__ = ["njit", "prange", "HAVE_NUMBA"]
