"""Reloj de la aplicación (se puede reemplazar en tests)."""

import time


def now() -> float:
    return time.time()


def elapsed(start: float) -> float:
    return now() - start
