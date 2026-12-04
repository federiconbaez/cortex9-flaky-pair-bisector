"""Registro de medios de pago (se llena al importar plugins)."""

PAYMENTS: dict[str, float] = {}


def register(name: str, fee: float) -> None:
    PAYMENTS[name] = fee


def fee(name: str, amount: float) -> float:
    return round(amount * PAYMENTS[name], 2)
