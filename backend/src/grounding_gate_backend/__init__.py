from __future__ import annotations

import uvicorn

from .app import app

__all__ = ["app", "main"]


def main() -> None:
    uvicorn.run("grounding_gate_backend.app:app", host="0.0.0.0", port=8000, reload=False)
