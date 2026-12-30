from __future__ import annotations

from pydantic import BaseModel


class BuildError(BaseModel):
    message: str
