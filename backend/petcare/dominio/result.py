from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Result:
    """Resultado de una operación de negocio: éxito con valor o fallo."""

    ok: bool
    valor: Any = None
    error: str | None = None

    @classmethod
    def exito(cls, valor: Any = None) -> "Result":
        return cls(ok=True, valor=valor)

    @classmethod
    def fallo(cls, error: str) -> "Result":
        return cls(ok=False, error=error)
