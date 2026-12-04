"""Carrito con total y descuento."""

from shopapp import config


def total(prices: list[float]) -> float:
    return round(sum(prices), 2)


def discounted(prices: list[float], pct: float) -> float:
    if not config.FEATURES.get("descuentos"):
        return total(prices)
    return round(total(prices) * (1 - pct / 100), 2)
