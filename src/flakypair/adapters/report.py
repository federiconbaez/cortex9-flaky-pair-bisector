"""Reportes de hallazgos: texto legible y JSON."""

from __future__ import annotations

import json
from collections.abc import Sequence

from flakypair.domain.model import Finding, Kind


class TextReport:
    """Implementa ports.Report para personas."""

    def write(self, findings: Sequence[Finding], runs: int) -> str:
        lines: list[str] = []
        for f in findings:
            if f.kind is Kind.BROKEN:
                lines.append(f"ROTO      {f.test}\n          falla también solo: no depende del orden")
                continue
            verb = "lo contamina" if f.kind is Kind.VICTIM else "lo prepara"
            state = "confirmado" if f.confirmed else "SIN CONFIRMAR"
            lines.append(
                f"{f.kind.value.upper():<9} {f.test}  ({f.runs} corridas entre {f.searched} previos, {state})"
            )
            if f.culprits:
                for c in f.culprits:
                    lines.append(f"          {verb}: {c}")
                order = " ".join([*f.culprits, f.test])
                lines.append(f"          reproducir: pytest -p no:randomly {order}")
            if f.note:
                lines.append(f"          {f.note}")
        pairs = sum(1 for f in findings if f.kind is not Kind.BROKEN and f.culprits)
        lines.append(f"{pairs} dependencias de orden en {runs} corridas de pytest")
        return "\n".join(lines) + "\n"


class JsonReport:
    """Implementa ports.Report para máquinas."""

    def write(self, findings: Sequence[Finding], runs: int) -> str:
        data = {
            "runs": runs,
            "findings": [
                {
                    "test": f.test,
                    "kind": f.kind.name.lower(),
                    "culprits": f.culprits,
                    "runs": f.runs,
                    "confirmed": f.confirmed,
                    "searched": f.searched,
                    "note": f.note,
                }
                for f in findings
            ],
        }
        return json.dumps(data, indent=2, ensure_ascii=False) + "\n"
