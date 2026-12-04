"""Configuración global del proceso (estado de módulo)."""

MODE = "prod"
FEATURES: dict[str, bool] = {"descuentos": True}


def set_mode(mode: str) -> None:
    global MODE
    MODE = mode


def log_level() -> str:
    return "DEBUG" if MODE == "debug" else "INFO"
