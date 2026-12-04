"""Plugin de pytest: correr una lista exacta de tests en orden, barajar con semilla y anotar los resultados.

Solo depende de pytest y de la biblioteca estándar, para poder cargarse en el entorno del proyecto
(`-p flakypair.adapters.pytest_plugin`) aunque flakypair esté instalado en otro.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("flakypair")
    group.addoption(
        "--flakypair-order", metavar="ARCHIVO", help="correr solo estos ids, en este orden (uno por línea)"
    )
    group.addoption(
        "--flakypair-shuffle", metavar="SEMILLA", type=int, help="barajar la suite con esta semilla"
    )
    group.addoption(
        "--flakypair-report", metavar="ARCHIVO", help="escribir el orden corrido y los fallidos en JSON"
    )
    group.addoption(
        "--flakypair-collect", metavar="ARCHIVO", help="escribir los ids recolectados, uno por línea"
    )


class _Recorder:
    def __init__(self) -> None:
        self.order: list[str] = []
        self.failed: set[str] = set()

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        if report.failed:
            self.failed.add(report.nodeid)


_recorder = pytest.StashKey[_Recorder]()


def pytest_configure(config: pytest.Config) -> None:
    rec = _Recorder()
    config.stash[_recorder] = rec
    config.pluginmanager.register(rec, "flakypair-recorder")


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    order_file = config.getoption("--flakypair-order")
    seed = config.getoption("--flakypair-shuffle")
    if order_file:
        wanted = [line for line in Path(order_file).read_text().splitlines() if line]
        by_id = {it.nodeid: it for it in items}
        missing = [w for w in wanted if w not in by_id]
        if missing:
            raise pytest.UsageError(f"flakypair: no se recolectaron {missing[:3]}")
        keep = set(wanted)
        config.hook.pytest_deselected(items=[it for it in items if it.nodeid not in keep])
        items[:] = [by_id[w] for w in wanted]
    elif seed is not None:
        random.Random(seed).shuffle(items)
    collect = config.getoption("--flakypair-collect")
    if collect:
        Path(collect).write_text("".join(it.nodeid + "\n" for it in items))
    config.stash[_recorder].order = [it.nodeid for it in items]


def pytest_sessionfinish(session: pytest.Session) -> None:
    path = session.config.getoption("--flakypair-report")
    if path:
        rec = session.config.stash[_recorder]
        Path(path).write_text(json.dumps({"order": rec.order, "failed": sorted(rec.failed)}))
