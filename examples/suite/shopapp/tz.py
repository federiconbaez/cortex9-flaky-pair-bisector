"""Zona horaria desde el entorno."""

import os


def current() -> str:
    return os.environ.get("SHOP_TZ", "America/Argentina/Buenos_Aires")


def is_local() -> bool:
    return current().startswith("America/")
